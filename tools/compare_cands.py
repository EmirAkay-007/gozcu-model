"""Aday sınırının izleri kaçırıp kaçırmadığını ölçer: aynı videoda hattı iki ayarla yan yana çalıştırır
(A: eski, 64 aday tam çözünürlük; B: kartın varsayılanı, 8 aday yarım çözünürlük) ve A'nın her uzun
izini aynı karelerde B'de arar.

Gerçek nesne listesi olmadan doğruluk ölçülemez; bu araç onun yerine şunu söyler: B, A'nın gördüğü
hangi izleri görmüyor? Kaybolan izler karelerden kırpılıp tek bir görselde toplanır, gözle "gerçek
hedef mi, bulut/çatı mı" diye bakılır.

Karşılaştırma onaylanmış BÜTÜN izler üzerinden yapılır (perception.py yalnız en tehlikeli 3 izi
raporlar; orada listeden düşmek kaybolmak demek değildir). Kareler kartla aynı: --stride 3.

Kullanım (laptopta, .venv-board içinde; LiteRT gerekir):
  python tools/compare_cands.py klip1.mp4 klip2.mp4 --model models/v1/gozcu_v1_cls96_fp32_b8.tflite
Çıktı (--out, varsayılan results/cand_cmp): <klip>_kaybolan.jpg, <klip>_izler.csv, ozet.txt
"""
from __future__ import annotations
import argparse, csv, os, sys, time
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gozcu.pipeline as pipeline  # noqa: E402
from gozcu.classify import LiteRTClassifier  # noqa: E402
from gozcu.pipeline import Perception  # noqa: E402

pipeline.MAX_TRACKS_OUT = 10_000   # bu araçta bütün onaylanmış izler raporlansın
CLS_AD = {0: "bilinmeyen", 1: "hava_araci", 2: "dron", 3: "kus"}
TILE = 128


def parse_cfg(s: str) -> tuple[int, int]:
    k, scale = s.split(",")
    return int(k), int(scale)


def run_video(path, clf, cfgs, stride, hfov):
    """Her ayar için {kare_no: [rapor, ...]} ve aday sayıları; ayrıca kare boyutu."""
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise SystemExit(f"açılamadı: {path}")
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    pers = [Perception(clf, W, H, hfov, max_cands=k, cand_scale=s) for k, s in cfgs]
    tracks = [{} for _ in cfgs]
    ncand = [[] for _ in cfgs]
    ms = [[] for _ in cfgs]
    i = -1
    while True:
        ok, fr = cap.read()
        i += 1
        if not ok:
            break
        if i % stride:
            continue
        gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        for j, per in enumerate(pers):
            r = per.step(gray, i / fps)
            tracks[j][i] = r["tracks"]
            ncand[j].append(r["n_cand"])
            ms[j].append(r["ms"]["total"])
    cap.release()
    return tracks, ncand, ms, (W, H)


def track_paths(frames: dict) -> dict:
    """{iz_id: [(kare_no, rapor), ...]}"""
    out = {}
    for f in sorted(frames):
        for t in frames[f]:
            out.setdefault(t["Tk_ID"], []).append((f, t))
    return out


def match_frac(path, other_frames, tol):
    """İzin raporlandığı karelerin kaçında diğer koşuda tol derece içinde bir iz var."""
    hit = 0
    for f, t in path:
        for o in other_frames.get(f, []):
            if abs(o["Tk_AZ"] - t["Tk_AZ"]) <= tol and abs(o["Tk_EL"] - t["Tk_EL"]) <= tol:
                hit += 1
                break
    return hit / len(path)


def describe(path):
    cls = [t["Tk_CLS"] for _, t in path]
    c = max(set(cls), key=cls.count)
    return {"sinif": CLS_AD.get(c, str(c)), "guven": float(np.median([t["Tk_CONF"] for _, t in path])),
            "px": float(np.median([t["Tk_PX"] for _, t in path])), "kare": len(path),
            "ilk": path[0][0], "son": path[-1][0]}


def grab_frames(path, wanted):
    cap = cv2.VideoCapture(path)
    got, i = {}, -1
    last = max(wanted) if wanted else -1
    while i < last:
        ok, fr = cap.read()
        i += 1
        if not ok:
            break
        if i in wanted:
            got[i] = fr
    cap.release()
    return got


def tile(frame, cam, t, label):
    u, v = cam.to_pixels(t["Tk_AZ"], t["Tk_EL"])
    half = max(32, int(t["Tk_PX"] * 3))
    H, W = frame.shape[:2]
    x0, y0 = int(np.clip(u - half, 0, W - 2 * half)), int(np.clip(v - half, 0, H - 2 * half))
    crop = cv2.resize(frame[y0:y0 + 2 * half, x0:x0 + 2 * half], (TILE, TILE), interpolation=cv2.INTER_NEAREST)
    c = (int((u - x0) * TILE / (2 * half)), int((v - y0) * TILE / (2 * half)))
    cv2.circle(crop, c, max(6, int(t["Tk_PX"] * TILE / (2 * half)) + 4), (0, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(crop, label, (2, TILE - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 255, 255), 1, cv2.LINE_AA)
    return crop


def sheet(rows, title):
    """rows: [(başlık, [karo, karo, karo]), ...] -> tek görsel."""
    if not rows:
        img = np.zeros((40, 3 * TILE + 260, 3), np.uint8)
        cv2.putText(img, title + ": yok", (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        return img
    out = [np.zeros((30, 3 * TILE + 260, 3), np.uint8)]
    cv2.putText(out[0], title, (6, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    for text, tiles in rows:
        line = np.zeros((TILE, 260, 3), np.uint8)
        for k, part in enumerate(text.split("|")):
            cv2.putText(line, part.strip(), (6, 22 + 20 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1,
                        cv2.LINE_AA)
        tiles = tiles + [np.zeros((TILE, TILE, 3), np.uint8)] * (3 - len(tiles))
        out.append(np.hstack([line] + tiles))
    return np.vstack(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--model", required=True)
    ap.add_argument("--a", default="64,1", help="A ayarı: aday_sınırı,ölçek (1 tam, 2 yarım)")
    ap.add_argument("--b", default="8,2", help="B ayarı (kartın varsayılanı)")
    ap.add_argument("--stride", type=int, default=3)
    ap.add_argument("--hfov", type=float, default=70.0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--min-frames", type=int, default=5, help="uzun iz: en az bu kadar işlenen karede raporlanmış")
    ap.add_argument("--tol-deg", type=float, default=1.0, help="iki iz aynı sayılırken AZ/EL farkı sınırı")
    ap.add_argument("--lost-below", type=float, default=0.5, help="eşleşme oranı bunun altındaysa iz kaybolmuş")
    ap.add_argument("--max-rows", type=int, default=16)
    ap.add_argument("--out", default="results/cand_cmp")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cfgs = [parse_cfg(a.a), parse_cfg(a.b)]
    clf = LiteRTClassifier(a.model, a.threads)
    summary = [f"A = {cfgs[0][0]} aday, {'tam' if cfgs[0][1] == 1 else 'yarım'} çöz. | "
               f"B = {cfgs[1][0]} aday, {'tam' if cfgs[1][1] == 1 else 'yarım'} çöz. | stride {a.stride}, "
               f"uzun iz >= {a.min_frames} kare, tolerans {a.tol_deg}°, kayıp < %{a.lost_below * 100:.0f} eşleşme"]
    tot = {"a": 0, "lost": 0, "b": 0, "gained": 0}
    lost_cls_all = {}
    for vid in a.videos:
        name = os.path.splitext(os.path.basename(vid))[0]
        t0 = time.time()
        (fa, fb), ncand, ms, (W, H) = run_video(vid, clf, cfgs, a.stride, a.hfov)
        cam = pipeline.Camera(W, H, a.hfov)
        pa = {k: v for k, v in track_paths(fa).items() if len(v) >= a.min_frames}
        pb = {k: v for k, v in track_paths(fb).items() if len(v) >= a.min_frames}
        rows_csv, lost, kept = [], [], []
        for tid, path in pa.items():
            m = match_frac(path, fb, a.tol_deg)
            d = describe(path) | {"kosu": "A", "iz": tid, "eslesme": round(m, 2)}
            rows_csv.append(d)
            (lost if m < a.lost_below else kept).append((tid, path, d))
        gained = 0
        for tid, path in pb.items():
            m = match_frac(path, fa, a.tol_deg)
            rows_csv.append(describe(path) | {"kosu": "B", "iz": tid, "eslesme": round(m, 2)})
            gained += m < a.lost_below
        with open(os.path.join(a.out, f"{name}_izler.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["kosu", "iz", "sinif", "guven", "px", "kare", "ilk", "son", "eslesme"])
            w.writeheader()
            w.writerows(rows_csv)
        lost.sort(key=lambda x: -x[2]["kare"])
        kept.sort(key=lambda x: -x[2]["kare"])
        show = lost[:a.max_rows] + kept[:6]
        picks = {tid: [path[0], path[len(path) // 2], path[-1]] for tid, path, _ in show}
        frames = grab_frames(vid, {f for p in picks.values() for f, _ in p})

        def rows_for(items):
            rs = []
            for tid, path, d in items:
                tiles = [tile(frames[f], cam, t, f"k{f}") for f, t in picks[tid] if f in frames]
                rs.append((f"A iz {tid}: {d['sinif']} {d['guven']:.2f} | {d['kare']} kare, {d['px']:.0f} px"
                           f" | B'de eslesme %{d['eslesme'] * 100:.0f}", tiles))
            return rs
        img = np.vstack([sheet(rows_for(lost[:a.max_rows]), f"{name}: B'de KAYBOLAN izler ({len(lost)})"),
                         sheet(rows_for(kept[:6]), "karsilastirma icin: B'de de gorulen izler")])
        cv2.imwrite(os.path.join(a.out, f"{name}_kaybolan.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        lost_cls = {}
        for _, _, d in lost:
            lost_cls[d["sinif"]] = lost_cls.get(d["sinif"], 0) + 1
            lost_cls_all[d["sinif"]] = lost_cls_all.get(d["sinif"], 0) + 1
        line = (f"{name}: {len(fa)} kare | aday ort A {np.mean(ncand[0]):.1f} B {np.mean(ncand[1]):.1f} | "
                f"uzun iz A {len(pa)} B {len(pb)} | B'de kaybolan {len(lost)} {lost_cls} | yalnız B'de {gained} | "
                f"süre ms/kare A {np.median(ms[0]):.0f} B {np.median(ms[1]):.0f} | {time.time() - t0:.0f} s")
        print(line, flush=True)
        summary.append(line)
        tot["a"] += len(pa); tot["lost"] += len(lost); tot["b"] += len(pb); tot["gained"] += gained
    summary.append(f"TOPLAM: uzun iz A {tot['a']}, B {tot['b']} | B'de kaybolan {tot['lost']} {lost_cls_all} | "
                   f"yalnız B'de {tot['gained']}")
    print(summary[-1])
    with open(os.path.join(a.out, "ozet.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(summary) + "\n")


if __name__ == "__main__":
    main()
