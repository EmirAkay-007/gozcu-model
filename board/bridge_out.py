"""MPU -> MCU over the UNO Q's Bridge: arduino-router, MessagePack-RPC on a Unix socket.

perception.py --out bridge uses this. Two notifications, both of whole numbers only (the
sketch takes them as int32_t; no float conversion to worry about):

  gozcu_hb   [counter]                                   20 Hz, from its own thread:
             "the MPU is alive" (the MCU's watchdog: silent for 150 ms -> safe mode)
  gozcu_trk  [frame, n, id, cls, az*100, el*100, px*10, tau*100]   every processed frame:
             the most threatening track (n = 0: none, the rest 0 and tau -100). Its arrival
             is "perception is fresh" (the MCU's second watchdog: 350 ms).
  gozcu_lat  [frame, level]   with --latency-roi only, just before gozcu_trk: the mean
             brightness (0-255) of the LED's patch, for gozcu-gcs mcu/latency_test.

Notifications (msgpack-rpc type 2) do not wait for an answer, so a slow or missing MCU never
holds up perception. The router forwards them to the sketch that registered the method with
Bridge.provide_safe() (mcu/gozcu_link.h in gozcu-gcs). No App Lab Python is needed: this
speaks to the router's socket directly, as the UNO Q user manual's custom client does.

Check the link on the board (the sketch must be running):
  python board/bridge_out.py --check            # is gozcu_trk registered? heartbeats for 3 s
  python board/bridge_out.py --fake-threat 12   # a drone closing in, τ 10 -> 0, then gone
  python board/bridge_out.py --fake-threat 12 --from above   # from above: a descent to refuse low
"""
from __future__ import annotations
import argparse, itertools, socket, sys, threading, time

import msgpack

SOCKET = "/var/run/arduino-router.sock"
HB_S = 0.05  # 20 Hz
INT32 = 2**31 - 1


def _i32(x: float) -> int:
    return max(-INT32, min(INT32, int(round(x))))


def track_params(frame: int, tracks: list[dict]) -> list[int]:
    """gozcu_trk's parameters from a perception message's tracks (most threatening first)."""
    if not tracks:
        return [frame & INT32, 0, 0, 0, 0, 0, 0, -100]
    t = tracks[0]
    return [frame & INT32, len(tracks), int(t["Tk_ID"]), int(t["Tk_CLS"]), _i32(t["Tk_AZ"] * 100),
            _i32(t["Tk_EL"] * 100), _i32(t["Tk_PX"] * 10), _i32(t["Tk_TAU"] * 100)]


class RouterLink:
    """One connection to arduino-router; reconnects by itself. Thread-safe."""

    RETRY_S = 0.5

    def __init__(self, path: str = SOCKET):
        self.path = path
        self._sock: socket.socket | None = None
        self._lock = threading.Lock()
        self._next_try = 0.0
        self._ids = itertools.count(1)
        self.sent = self.failed = 0
        self.connected_once = False

    def _connect(self) -> socket.socket | None:
        if self._sock is not None:
            return self._sock
        if time.monotonic() < self._next_try:
            return None
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.settimeout(1.0)
            s.connect(self.path)
        except OSError as e:
            self._next_try = time.monotonic() + self.RETRY_S
            print(f"bridge: cannot reach the router at {self.path}: {e}", file=sys.stderr, flush=True)
            return None
        if self.connected_once:
            print("bridge: router reached again", file=sys.stderr, flush=True)
        self.connected_once = True
        self._sock = s
        return s

    def _drop(self) -> None:
        if self._sock is not None:
            self._sock.close()
        self._sock = None
        self._next_try = time.monotonic() + self.RETRY_S

    def notify(self, method: str, *params) -> bool:
        data = msgpack.packb([2, method, list(params)])
        with self._lock:
            s = self._connect()
            if s is None:
                self.failed += 1
                return False
            try:
                s.sendall(data)
            except OSError as e:
                print(f"bridge: send failed ({e}), reconnecting", file=sys.stderr, flush=True)
                self._drop()
                self.failed += 1
                return False
            self.sent += 1
            return True

    def call(self, method: str, *params, timeout: float = 2.0):
        """A request that waits for its answer: (error, result). For --check only."""
        msgid = next(self._ids)
        with self._lock:
            s = self._connect()
            if s is None:
                return "router unreachable", None
            s.sendall(msgpack.packb([0, msgid, method, list(params)]))
            unpacker = msgpack.Unpacker(raw=False)
            end = time.monotonic() + timeout
            while time.monotonic() < end:
                try:
                    chunk = s.recv(4096)
                except socket.timeout:
                    continue
                if not chunk:
                    self._drop()
                    return "router closed the connection", None
                unpacker.feed(chunk)
                for msg in unpacker:
                    if isinstance(msg, list) and len(msg) == 4 and msg[0] == 1 and msg[1] == msgid:
                        return msg[2], msg[3]
            return "no answer", None


class BridgeOut:
    """perception.py's --out bridge: a track notification per frame and a heartbeat thread."""

    def __init__(self, link: RouterLink | None = None, hb_s: float = HB_S):
        self.link = link or RouterLink()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._beat, args=(hb_s,), daemon=True)
        self._thread.start()

    def _beat(self, period: float) -> None:
        n = 0
        t_next = time.monotonic()
        while not self._stop.is_set():
            self.link.notify("gozcu_hb", n & INT32)
            n += 1
            t_next += period
            self._stop.wait(max(0.0, t_next - time.monotonic()))

    def __call__(self, msg: dict) -> None:
        frame = int(msg["frame"]) & INT32
        if "L_LEVEL" in msg:
            self.link.notify("gozcu_lat", frame, int(msg["L_LEVEL"]))
        self.link.notify("gozcu_trk", *track_params(frame, msg["tracks"]))

    def close(self) -> None:
        self._stop.set()
        self._thread.join(timeout=1.0)


def _check(link: RouterLink) -> int:
    err, _ = link.call("gozcu_trk", *track_params(0, []))
    if err is not None:
        print(f"gozcu_trk: {err}  -> is the sketch running, and does it call gozcu_link::begin()?")
        return 1
    print("gozcu_trk: the sketch answered")
    out = BridgeOut(link)
    time.sleep(3.0)
    out.close()
    print(f"heartbeats: {link.sent} sent, {link.failed} failed in 3 s (expected ~60 sent, 0 failed)")
    return 0 if link.failed == 0 else 1


# Where the fake drone comes from, as (Tk_AZ, Tk_EL) in degrees, and what the MCU should choose:
FAKE_FROM = {
    "right": (10.0, 2.0),  # turn left
    "left": (-10.0, 2.0),  # turn right
    "above": (0.0, 10.0),  # descend: refused below 70 m above home (30 m minimum after -40 m)
    "below": (0.0, -10.0),  # climb: refused under 12 m/s airspeed
}


def fake_track_id(now: float | None = None) -> int:
    """A new track id for every run, 1000-9999 from the clock: the MCU proposes only once for
    a track id it has decided on, so two runs with the same id would leave the second without
    a proposal. Perception's own ids start at 1."""
    return 1000 + int(time.time() if now is None else now) % 9000


def _fake_threat(link: RouterLink, seconds: float, side: str = "right") -> int:
    """A drone closing in from `side`: τ 10 s -> 0 over 10 s, then nothing; 10 Hz."""
    az, el = FAKE_FROM[side]
    tid = fake_track_id()
    print(f"fake drone ({side}): track id {tid}, AZ {az:+.0f}°, EL {el:+.0f}°", flush=True)
    out = BridgeOut(link)
    t0, frame = time.monotonic(), 0
    while (t := time.monotonic() - t0) < seconds:
        tracks = []
        if t < 10.0:
            tau = 10.0 - t
            tracks = [{"Tk_ID": tid, "Tk_CLS": 2, "Tk_AZ": az, "Tk_EL": el, "Tk_PX": 20.0 + 3 * t,
                       "Tk_TAU": tau if t >= 1.0 else -2.0}]
        out({"frame": frame, "tracks": tracks})
        print(f"t {t:4.1f} s: " + (f"τ {tracks[0]['Tk_TAU']:5.1f}" if tracks else "no track"), flush=True)
        frame += 1
        time.sleep(0.1)
    out.close()
    print(f"sent {link.sent}, failed {link.failed}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Check Gözcü's Bridge link to the MCU")
    ap.add_argument("--socket", default=SOCKET)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="is the sketch there? then 3 s of heartbeats")
    g.add_argument("--fake-threat", type=float, metavar="S", help="send a closing drone for S seconds")
    ap.add_argument("--from", dest="side", choices=sorted(FAKE_FROM), default="right",
                    help="where the fake drone comes from: right (turn left), left (turn right), "
                    "above (descend) or below (climb)")
    a = ap.parse_args()
    link = RouterLink(a.socket)
    return _check(link) if a.check else _fake_threat(link, a.fake_threat, a.side)


if __name__ == "__main__":
    sys.exit(main())
