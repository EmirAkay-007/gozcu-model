"""Halmstad görünür-bant (Video_V) videolarını doğrular ve bir manifest CSV yazar.

Kontroller:
  * Etiket kare sayısı == videodan gerçekten okunan kare sayısı (CAP_PROP_FRAME_COUNT'a güvenilmez)
  * Video kendi sınıfı dışında kutu içeriyor mu
  * Kutu boyutu dağılımı (max(w,h), piksel dilimleri)

Kullanım:
  python tools/check_halmstad.py data/raw/halmstad --out data/manifests/halmstad_v.csv
"""
import argparse, collections, csv, glob, os, sys
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from halmstad_labels import load_labels

ap = argparse.ArgumentParser()
ap.add_argument("root", help="drone-detection-dataset klonunun kökü")
ap.add_argument("--out", default="data/manifests/halmstad_v.csv")
a = ap.parse_args()

desc = pd.read_excel(os.path.join(a.root, "Data/Video_dataset_description.xlsx"), header=0)
desc.columns = ["sensor", "cls", "num", "dist", "binnum", "src"]
desc = desc[desc.sensor == "V"].set_index(["cls", "num"])

rows, problems = [], []
sizes = collections.defaultdict(list)
for mat in sorted(glob.glob(os.path.join(a.root, "Data/Video_V/V_*_LABELS.mat"))):
    name = os.path.basename(mat).replace("_LABELS.mat", "")
    cls, num = name.split("_")[1], int(name.split("_")[2])
    cap = cv2.VideoCapture(mat.replace("_LABELS.mat", ".mp4"))
    n = 0
    while cap.grab():
        n += 1
    cap.release()
    lab = load_labels(mat)
    own = lab.get(cls, [])
    other = sum(len(b) for k, v in lab.items() if k != cls for b in v)
    boxes = [b for fr in own for b in fr]
    px = [float(max(b[2], b[3])) for b in boxes]
    sizes[cls] += px
    meta = desc.loc[(cls, num)] if (cls, num) in desc.index else None
    src = "" if meta is None or pd.isna(meta["src"]) else str(meta["src"])
    ok = len(own) == n and other == 0
    if not ok:
        problems.append((name, f"kare={n}", f"etiket={len(own)}", f"baska_sinif_kutu={other}"))
    rows.append(dict(
        video=name, cls=cls, frames=n, label_frames=len(own), n_boxes=len(boxes),
        multi_box_frames=sum(1 for fr in own if len(fr) > 1),
        median_box_px=round(float(np.median(px)), 1) if px else "",
        dist=None if meta is None else meta["dist"], source=src,
        youtube=("youtube" in src.lower()), ok=ok))

os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
with open(a.out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

df = pd.DataFrame(rows)
print(f"video: {len(df)}   sorunlu: {len(problems)}")
for p in problems:
    print("   ", *p)
print("\nSınıf x mesafe (video sayısı):")
print(pd.crosstab(df.cls, df.dist))
print("\nKutu boyutu max(w,h) dağılımı (etiket kutusu, gevşek olabilir):")
bins = [0, 8, 16, 32, 64, 1e9]
names = ["<8", "8-16", "16-32", "32-64", ">64"]
for c in sorted(sizes):
    h = np.histogram(sizes[c], bins=bins)[0]
    print(f"  {c:11s} kutu={len(sizes[c]):6d} medyan={np.median(sizes[c]):5.1f}px  " +
          "  ".join(f"{k}:{v}" for k, v in zip(names, h)))
print(f"\nmanifest yazıldı: {a.out}")
