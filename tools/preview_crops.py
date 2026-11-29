"""Kırpıntı setinden sınıf ve boyut dilimine göre örnek mozaik üretir (göz kontrolü).

Her satır bir sınıf; ilk sütunlar küçük (<8 px), sonrakiler büyük nesneler.
Kullanım:  python tools/preview_crops.py data/crops/halmstad_v0 data/crops_preview.jpg [--split train]
"""
import argparse, os, random
import cv2, numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("out")
ap.add_argument("--split", default="train"); ap.add_argument("--per-row", type=int, default=12)
ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()
random.seed(a.seed)
df = pd.read_csv(os.path.join(a.root, "crops.csv"))
df = df[df.split == a.split]
rows = []
for c in ["dron", "kus", "hava_araci", "arka_plan"]:
    d = df[df.cls == c].sort_values("obj_px")
    if d.empty:
        continue
    q = np.linspace(0, len(d) - 1, a.per_row).astype(int)        # boyut sırasına göre eşit aralıklı
    tiles = []
    for _, r in d.iloc[q].iterrows():
        im = cv2.imread(os.path.join(a.root, r.file), cv2.IMREAD_GRAYSCALE)
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        cv2.putText(im, f"{r.obj_px:.0f}px", (3, 12), 0, 0.4, (0, 255, 255), 1)
        cv2.putText(im, c[:5], (3, 124), 0, 0.4, (0, 255, 0), 1)
        tiles.append(cv2.copyMakeBorder(im, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(40, 40, 40)))
    rows.append(np.hstack(tiles))
cv2.imwrite(a.out, np.vstack(rows))
print("yazildi", a.out)
