"""Gözcü algı uygulaması (kartın Linux tarafı, düz Python sürümü).

kamera/video -> gökyüzü maskesi -> adaylar -> LiteRT sınıflandırıcı -> takip -> JSON

Görüntü kaynağı tek parametre (--source):
  klip.mp4                       video dosyası (test; --realtime ile kamera gibi davranır)
  /dev/video0  ya da  0          USB kamera
  http://<laptop-ip>:8090/cam.mjpg   laptop kamerasının Wi-Fi yayını (laptopta ffmpeg; board/README.md)

Çıkış (--out, birden fazla verilebilir):
  -                              her kare bir JSON satırı, standart çıktıya
  udp://<ip>:<port>              aynı JSON, UDP ile
  dosya.jsonl                    aynı JSON, dosyaya
  bridge                         MCU'ya, UNO Q'nun Bridge'i üzerinden (board/bridge_out.py): her
                                 karede en tehlikeli iz (gozcu_trk) ve 20 Hz heartbeat (gozcu_hb)

Mesaj (sözleşme alan adlarıyla): {"type": "gozcu", "frame", "t", "G_FPS", "G_LAT_MS", "G_TEMP",
  "G_NTRK", "tracks": [{"Tk_ID", "Tk_CLS", "Tk_CONF", "Tk_AZ", "Tk_EL", "Tk_RATE", "Tk_PX", "Tk_TAU"}, ...],
  "n_cand"}
G_LAT_MS: karenin yakalandığı andan JSON'un çıktığı ana kadar geçen süre (canlı kaynakta). Kameranın
kendi gecikmesini içermez; o, LED testiyle ölçülür.

Varsayılan ayar, kart hız raporundaki (12 Aralık) seçilen ayardır: en çok 8 aday, adaylar yarım
çözünürlükte, 3 iş parçacığı (bir çekirdek video akışı ve Bridge için boş kalır). Eski davranış:
  --max-cands 64 --cand-scale 1 --threads 4

Canlı kaynak (kamera, http yayını) koparsa ya da --timeout-ms boyunca kare gelmezse program kapanmaz:
kaynağı yeniden açmayı dener, bağlantı gelince izleri sıfırlayıp devam eder. Bu sürede JSON çıkmaz;
MCU "algı verisi bayat" watchdog'u ile güvenli moda geçer. Video dosyası bitince program biter.

Gecikme ölçümü (gozcu-gcs mcu/latency_test): --latency-roi X,Y,W,H ile her karede o bölgenin
ortalama parlaklığı JSON'a (L_LEVEL) ve --out bridge ile MCU'ya (gozcu_lat) gider; algı hattı aynen
çalışır, yani ölçülen gecikme gerçek iş yükü altındaki gecikmedir. Bölgeyi bulmak için
--snapshot kare.jpg: ilk kareyi 100 px'lik ızgarayla kaydeder ve çıkar.

Kullanım (kartta, .venv-board içinde):
  python board/perception.py --source klip.mp4 --model models/v1/gozcu_v1_cls96_fp32_b8.tflite --out sonuc.jsonl
Bitince (ya da Ctrl+C ile durdurulunca) standart hata çıkışına özet yazar: kare/s, gecikme ve aşama
süreleri (p50/p95), en uzun çıkış aralığı ve yeniden bağlanma sayısı.
"""
from __future__ import annotations
import argparse, json, os, socket, sys, threading, time
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))   # board/bridge_out.py
from gozcu.classify import LiteRTClassifier  # noqa: E402
from gozcu.pipeline import Perception  # noqa: E402


def cpu_temp_c() -> float | None:
    for z in range(8):
        p = f"/sys/class/thermal/thermal_zone{z}/temp"
        try:
            with open(p) as f:
                return int(f.read().strip()) / 1000.0
        except (OSError, ValueError):
            continue
    return None


class LatestFrame:
    """Canlı kaynakta arka planda okur ve yalnız EN YENİ kareyi tutar. Okuma işlemeden hızlıysa eski
    kareler atılır; böylece gecikme kuyrukta birikmez (algı her zaman en taze kareyi işler).

    reopen verilirse (canlı kaynak) okuma hatasında bitmez: kaynağı kapatır, RETRY_S aralıklarla
    reopen() ile yeniden açmayı dener; açılınca reconnects bir artar."""

    RETRY_S = 0.5

    def __init__(self, cap: cv2.VideoCapture, pace_fps: float | None = None, reopen=None):
        self.cap, self.pace, self.reopen = cap, pace_fps, reopen
        self.lock = threading.Lock()
        self.item = None          # (kare_no, yakalama_zamanı, kare)
        self.done = False
        self.n = 0
        self.reconnects = 0
        threading.Thread(target=self._run, daemon=True).start()

    def _reconnect(self):
        print("kaynak koptu, yeniden bağlanılıyor...", file=sys.stderr, flush=True)
        self.cap.release()
        t0 = time.monotonic()
        while True:
            time.sleep(self.RETRY_S)
            cap = self.reopen()
            if cap is not None:
                self.cap = cap
                self.reconnects += 1
                print(f"kaynak geri geldi ({time.monotonic() - t0:.1f} s sonra)", file=sys.stderr, flush=True)
                return

    def _run(self):
        t_next = time.monotonic()
        while True:
            ok, fr = self.cap.read()
            if not ok:
                if self.reopen is None:
                    self.done = True
                    return
                self._reconnect()
                continue
            if self.pace:                      # dosyayı kamera hızında oynat
                t_next += 1.0 / self.pace
                time.sleep(max(0.0, t_next - time.monotonic()))
            with self.lock:
                self.item = (self.n, time.monotonic(), fr)
            self.n += 1

    def get(self, last_no: int):
        while True:
            with self.lock:
                it = self.item
            if it is not None and it[0] != last_no:
                return it
            if self.done:
                return None
            time.sleep(0.001)


def is_live(src: str) -> bool:
    return src.isdigit() or src.startswith("/dev/video") or "://" in src


def try_open(src: str, width: int, height: int, timeout_ms: int):
    """Kaynağı açar; açılamazsa None. http/rtsp gibi ağ kaynaklarında açma ve okuma zaman aşımı
    timeout_ms olur (OpenCV FFmpeg varsayılanı ~30 s: yayın takılınca program 30 s kör kalıyordu)."""
    if src.isdigit() or src.startswith("/dev/video"):
        cap = cv2.VideoCapture(int(src) if src.isdigit() else src, cv2.CAP_V4L2)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    elif "://" in src:
        cap = cv2.VideoCapture(src, cv2.CAP_FFMPEG, [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, timeout_ms,
                                                     cv2.CAP_PROP_READ_TIMEOUT_MSEC, timeout_ms])
    else:
        cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        cap.release()
        return None
    return cap


def make_outputs(specs):
    """Her çıkış (line, msg) alır: line JSON metni, msg aynı mesajın sözlüğü."""
    outs = []
    for s in specs:
        if s == "-":
            outs.append(lambda line, msg: (sys.stdout.write(line + "\n"), sys.stdout.flush()))
        elif s.startswith("udp://"):
            host, port = s[6:].rsplit(":", 1)
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            addr = (host, int(port))
            outs.append(lambda line, msg, sock=sock, addr=addr: sock.sendto(line.encode(), addr))
        elif s == "bridge":
            from bridge_out import BridgeOut   # board/ içinde; msgpack gerekir
            bridge = BridgeOut()
            outs.append(lambda line, msg, bridge=bridge: bridge(msg))
        else:
            f = open(s, "w", encoding="utf-8")
            outs.append(lambda line, msg, f=f: (f.write(line + "\n"), f.flush()))
    return outs


def save_snapshot(cap, path: str) -> None:
    """İlk kareyi 100 px'lik ızgara ve koordinatlarla kaydeder: --latency-roi için LED'in yeri."""
    ok, fr = cap.read()
    if not ok:
        raise SystemExit("kare okunamadı")
    H, W = fr.shape[:2]
    for x in range(0, W, 100):
        cv2.line(fr, (x, 0), (x, H - 1), (0, 255, 255), 1)
        cv2.putText(fr, str(x), (x + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    for y in range(0, H, 100):
        cv2.line(fr, (0, y), (W - 1, y), (0, 255, 255), 1)
        cv2.putText(fr, str(y), (2, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    cv2.imwrite(path, fr)
    print(f"{path}: {W}x{H}; LED'in bölgesini X,Y,W,H olarak --latency-roi'ye ver (ör. 610,330,20,20)",
          file=sys.stderr)


def pct(v, q):
    return float(np.percentile(v, q)) if len(v) else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--model", required=True, help=".tflite (FP32 ya da INT8; sabit batch, ör. b8)")
    ap.add_argument("--threads", type=int, default=3, help="sınıflandırıcının iş parçacığı sayısı")
    ap.add_argument("--max-cands", type=int, default=8, help="karede en çok aday (8 = karede 1 batch)")
    ap.add_argument("--cand-scale", type=int, choices=(1, 2), default=2,
                    help="aday üretimi: 1 = tam çözünürlük, 2 = yarım çözünürlük")
    ap.add_argument("--timeout-ms", type=int, default=1000,
                    help="ağ kaynağında bu kadar kare gelmezse koptu say ve yeniden bağlan")
    ap.add_argument("--hfov", type=float, default=70.0, help="kameranın yatay görüş açısı, derece")
    ap.add_argument("--no-sky", action="store_true", help="gökyüzü maskesini kapat")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--realtime", action="store_true", help="video dosyasını kamera hızında oynat, yetişemeyen kareleri at")
    ap.add_argument("--stride", type=int, default=1, help="dosyada (realtime değilken) kaç karede bir işlensin")
    ap.add_argument("--duration", type=float, default=0, help="saniye; 0 = kaynak bitene kadar")
    ap.add_argument("--out", action="append", default=[], help="-, udp://ip:port, dosya.jsonl ya da bridge")
    ap.add_argument("--latency-roi", help="X,Y,W,H: gecikme testi için LED'in bölgesi (piksel)")
    ap.add_argument("--snapshot", metavar="JPG", help="ilk kareyi ızgarayla kaydet ve çık (ROI'yi bulmak için)")
    a = ap.parse_args()

    live = is_live(a.source)
    cap = try_open(a.source, a.width, a.height, a.timeout_ms)
    if cap is None:
        raise SystemExit(f"kaynak açılamadı: {a.source}")
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if a.snapshot:
        return save_snapshot(cap, a.snapshot)
    roi = None
    if a.latency_roi:
        x, y, w, h = (int(v) for v in a.latency_roi.split(","))
        if not (0 <= x < x + w <= W and 0 <= y < y + h <= H):
            raise SystemExit(f"--latency-roi {a.latency_roi} kare dışında ({W}x{H})")
        roi = (slice(y, y + h), slice(x, x + w))
    fps_src = cap.get(cv2.CAP_PROP_FPS) or 30.0
    clf = LiteRTClassifier(a.model, a.threads)
    per = Perception(clf, W, H, a.hfov, use_sky=not a.no_sky, max_cands=a.max_cands, cand_scale=a.cand_scale)
    outs = make_outputs(a.out)
    reopen = (lambda: try_open(a.source, a.width, a.height, a.timeout_ms)) if live else None
    reader = (LatestFrame(cap, fps_src if (a.realtime and not live) else None, reopen)
              if (live or a.realtime) else None)
    print(f"kaynak {a.source}: {W}x{H} @ {fps_src:.1f} fps, {'canlı' if live else 'dosya'}"
          f"{' (gerçek zamanlı)' if a.realtime else ''}; model {os.path.basename(a.model)} (batch {clf.batch})",
          file=sys.stderr)
    print(f"ayar: en çok {a.max_cands} aday, aday üretimi {'yarım' if a.cand_scale == 2 else 'tam'} çözünürlükte,"
          f" {a.threads} iş parçacığı, gökyüzü maskesi {'kapalı' if a.no_sky else 'açık'}", file=sys.stderr)

    lat, stage, n_done, fps_ema, last_no, t_start, i = [], {}, 0, None, -1, time.monotonic(), -1
    t_prev, gap_max, seen_reconnects = None, 0.0, 0
    temp, t_temp = cpu_temp_c(), 0.0
    try:
        while True:
            if reader is not None:
                it = reader.get(last_no)
                if it is None:
                    break
                last_no, t_cap, fr = it
                frame_no = last_no
                if reader.reconnects != seen_reconnects:   # kopukluk sonrası eski izler geçersiz
                    seen_reconnects = reader.reconnects
                    per.reset_tracking()
                    t_prev, fps_ema = None, None
            else:
                ok, fr = cap.read()
                i += 1
                if not ok:
                    break
                if i % a.stride:
                    continue
                frame_no, t_cap = i, time.monotonic()
            if fr.shape[1] != W or fr.shape[0] != H:      # yeniden bağlanınca boyut değiştiyse
                fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
            gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            t_frame = frame_no / fps_src if not live else t_cap   # takip için kare zamanı
            r = per.step(gray, t_frame)
            now = time.monotonic()
            if t_prev is not None:
                gap_max = max(gap_max, now - t_prev)
                inst = 1.0 / max(now - t_prev, 1e-6)
                fps_ema = inst if fps_ema is None else 0.9 * fps_ema + 0.1 * inst
            t_prev = now
            if now - t_temp > 1.0:
                temp, t_temp = cpu_temp_c(), now
            lat_ms = (now - t_cap) * 1000
            if roi is not None:
                lat_level = int(gray[roi].mean() + 0.5)
            msg = {"type": "gozcu", "frame": frame_no, "t": round(t_frame, 3),
                   "G_FPS": round(fps_ema or 0.0, 2), "G_LAT_MS": round(lat_ms, 1),
                   "G_TEMP": round(temp, 1) if temp is not None else None,
                   "G_NTRK": r["G_NTRK"], "tracks": r["tracks"], "n_cand": r["n_cand"]}
            if roi is not None:
                msg["L_LEVEL"] = lat_level
            line = json.dumps(msg, separators=(",", ":"))
            for o in outs:
                o(line, msg)
            lat.append(lat_ms)
            for k, v in r["ms"].items():
                stage.setdefault(k, []).append(v)
            n_done += 1
            if a.duration and now - t_start >= a.duration:
                break
    except KeyboardInterrupt:
        print("\ndurduruldu (Ctrl+C)", file=sys.stderr)

    el = time.monotonic() - t_start
    print(f"\nÖZET: {n_done} kare, {el:.1f} s, ortalama {n_done / max(el, 1e-6):.2f} kare/s"
          + (f" (kaynak {reader.n} kare verdi; işlenmeyen kareler atıldı)" if reader is not None else ""), file=sys.stderr)
    print(f"  gecikme (yakalama -> çıkış) ms: p50 {pct(lat, 50):.1f}  p95 {pct(lat, 95):.1f}  maks {max(lat) if lat else float('nan'):.1f}",
          file=sys.stderr)
    print(f"  en uzun çıkış aralığı (kopukluklar hariç) ms: {gap_max * 1000:.1f}"
          + (f"; yeniden bağlanma: {reader.reconnects}" if reader is not None and live else ""), file=sys.stderr)
    for k in ("sky", "cand", "cls", "track", "total"):
        print(f"  {k:6s} ms: p50 {pct(stage.get(k, []), 50):7.2f}  p95 {pct(stage.get(k, []), 95):7.2f}", file=sys.stderr)
    if temp is not None:
        print(f"  işlemci sıcaklığı (son): {temp:.1f} °C", file=sys.stderr)


if __name__ == "__main__":
    code = main()
    # Kare okuyucu daemon bir iş parçacığı ve bu anda OpenCV'nin read()'inin içinde olabilir. Kartta
    # (Python 3.13) yorumlayıcı kapanırken böyle bir iş parçacığı pthread_exit ile bitiriliyor; bu,
    # OpenCV'nin catch(...)'inden geçerken süreci ÖZET'ten sonra çökertiyordu ("FATAL: exception not
    # rethrown", Aborted). Çıktılar her satırda flush ediliyor, ÖZET yazıldı: kapanışı atlayıp çık.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(code or 0)
