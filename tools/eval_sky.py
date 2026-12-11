"""E5: gökyüzü maskesi Halmstad'da gerçek hedefleri kesiyor mu?

Maskenin en tehlikeli hatası, gökyüzündeki bir hedefi "yer" sayıp aday üretiminden çıkarmaktır:
o hedef sınıflandırıcıya hiç ulaşmaz. Bu betik etiketli her kutunun merkezinin maskenin içinde
kalıp kalmadığını sayar (sınıf ve piksel boyuna göre). Maskenin ne kadar alan bıraktığını ve
640x512 karede kaç ms sürdüğünü de raporlar.

Kullanım
  python tools/eval_sky.py <drone-detection-dataset kökü> [--stride 30] [--out runs/sky]
"""
from __future__ import annotations
import argparse, os, sys, time
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gozcu.sky import sky_mask  # noqa: E402
from halmstad_labels import load_labels  # noqa: E402  (tools/ klasörü betikle aynı yerde)

BINS = [0, 8, 16, 32, 64, 1e9]
NAMES = ["<8", "8-16", "16-32", "32-64", ">64"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="drone-detection-dataset klonunun kökü")
    ap.add_argument("--manifest", default="data/manifests/halmstad_v.csv")
    ap.add_argument("--stride", type=int, default=30, help="kaç karede bir ölçülsün")
    ap.add_argument("--out", default="runs/sky")
    ap.add_argument("--examples", type=int, default=24, help="maskenin hedefi kestiği örnek sayısı (mozaik)")
    a = ap.parse_args()
    vdir = os.path.join(a.root, "Data/Video_V")
    man = pd.read_csv(a.manifest)
    man = man[~man.youtube & man.ok]
    os.makedirs(a.out, exist_ok=True)

    rows, fr_rows, miss_tiles, times = [], [], [], []
    for v in man.itertuples():
        lab = load_labels(os.path.join(vdir, v.video + "_LABELS.mat"))
        cap = cv2.VideoCapture(os.path.join(vdir, v.video + ".mp4"))
        i = -1
        while True:
            ok, fr = cap.read()
            i += 1
            if not ok:
                break
            if i % a.stride:
                continue
            boxes = [(c, b) for c, frs in lab.items() if i < len(frs) for b in frs[i]]
            if not boxes:
                continue
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            t0 = time.perf_counter()
            m = sky_mask(g)
            size = (g.shape[1], g.shape[0])
            times.append((time.perf_counter() - t0) * 1000)
            fr_rows.append((v.video, i, float(m.mean())))
            for c, (x, y, w, h) in boxes:
                cx = int(np.clip(round(x - 1 + w / 2), 0, g.shape[1] - 1))
                cy = int(np.clip(round(y - 1 + h / 2), 0, g.shape[0] - 1))
                inside = bool(m[cy, cx])
                rows.append((v.video, v.cls, i, c, float(max(w, h)), inside))
                if not inside and len(miss_tiles) < a.examples:
                    vis = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
                    ov = vis.copy(); ov[~m] = (0, 0, 200)
                    vis = cv2.addWeighted(vis, 0.6, ov, 0.4, 0)
                    cv2.rectangle(vis, (int(x - 1), int(y - 1)), (int(x - 1 + w), int(y - 1 + h)), (0, 255, 0), 2)
                    cv2.putText(vis, f"{v.video} f{i}", (6, 22), 0, 0.6, (0, 255, 255), 2)
                    miss_tiles.append(cv2.resize(vis, (320, int(320 * g.shape[0] / g.shape[1]))))
        cap.release()

    d = pd.DataFrame(rows, columns=["video", "vcls", "frame", "cls", "px", "inside"])
    d["bin"] = pd.cut(d.px, BINS, labels=NAMES, right=False)
    d.to_csv(os.path.join(a.out, "sky_targets.csv"), index=False)
    f = pd.DataFrame(fr_rows, columns=["video", "frame", "sky_frac"])

    L = [f"Gökyüzü maskesi, Halmstad (YouTube hariç {len(man)} video, her {a.stride}. kare)", "",
         f"kare: {len(f)}   etiketli hedef: {len(d)}",
         f"hedef merkezi maskenin İÇİNDE: {d.inside.mean():.4f}  ({int((~d.inside).sum())} hedef dışarıda)", "",
         "sınıfa göre (içeride oranı, n):"]
    for c, g in d.groupby("cls"):
        L.append(f"  {c:11s} {g.inside.mean():.4f}  ({len(g)})")
    L.append("piksel boyuna göre (içeride oranı, n):")
    for b, g in d.groupby("bin", observed=True):
        L.append(f"  {b:6s} {g.inside.mean():.4f}  ({len(g)})")
    L += ["", "maskede kalan gökyüzü oranı (kare başına): "
          + " ".join(f"p{q}={f.sky_frac.quantile(q / 100):.2f}" for q in (5, 25, 50, 75, 95)),
          f"süre, {size[0]}x{size[1]} kare (bu bilgisayarda): "
          f"medyan {np.median(times):.2f} ms, p95 {np.percentile(times, 95):.2f} ms"]
    txt = "\n".join(L)
    open(os.path.join(a.out, "eval_sky.txt"), "w").write(txt + "\n")
    print(txt)
    if miss_tiles:
        while len(miss_tiles) % 4:
            miss_tiles.append(np.zeros_like(miss_tiles[0]))
        cv2.imwrite(os.path.join(a.out, "sky_misses.jpg"),
                    np.vstack([np.hstack(miss_tiles[k:k + 4]) for k in range(0, len(miss_tiles), 4)]))
        print("maskenin dışında kalan hedef örnekleri:", os.path.join(a.out, "sky_misses.jpg"))


if __name__ == "__main__":
    main()
