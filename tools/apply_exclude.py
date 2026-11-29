"""E4-1: hariç tutma listesini bir kırpıntı setine uygular ve yeni sürümü kurar.

Kırpıntılar yeniden üretilmez ve kopyalanmaz: listede olmayan her kırpıntı, kaynak setteki
dosyaya göreli sembolik bağ olarak yeni klasöre girer. Böylece v0 ile v1 arasındaki tek fark
listedeki kırpıntılardır; iki setteki metrikler doğrudan karşılaştırılabilir.

Liste (data/manifests/exclude_v1.csv) sütunları:
  file   kaynak setin köküne göre yol, ör. train/arka_plan/V_DRONE_040_f0310_n...png
  split  train / val / test
  neden  nesne_gorsel     gözle: kuş/dron silueti ya da düz gökte belirgin koyu leke
         nesne_hareket    gözle belirsiz; kamera sabitken merkezdeki leke komşu karelerde yerinde durmuyor
         hedef_pencerede  etiketli hedef kırpma penceresinin içinde ama merkezde değil
                          (build_crops_halmstad.py yalnız aday merkezini kutudan uzak tutuyordu)
  ref    inceleme PDF'indeki numara (H... = hedef_pencerede)
  puan   seçimde kullanılan hedef puanı (train: fold modeli ile v0'ın büyüğü; val/test: v0)

Listedeki her dosya kaynak sette bulunmalıdır; bulunmazsa betik durur (yanlış sete uygulanmasın).

Kullanım
  python tools/apply_exclude.py --src data/crops/halmstad_v0 --exclude data/manifests/exclude_v1.csv \
      --out data/crops/halmstad_v1
"""
from __future__ import annotations
import argparse, os, shutil
import pandas as pd

CLASSES = ["arka_plan", "dron", "hava_araci", "kus"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="data/crops/halmstad_v0")
    ap.add_argument("--exclude", default="data/manifests/exclude_v1.csv")
    ap.add_argument("--out", default="data/crops/halmstad_v1")
    ap.add_argument("--force", action="store_true", help="var olan çıktı klasörünü silip yeniden kur")
    a = ap.parse_args()
    src, out = os.path.abspath(a.src), os.path.abspath(a.out)

    meta = pd.read_csv(os.path.join(src, "crops.csv"))
    ex = pd.read_csv(a.exclude)
    if not ex.file.is_unique:
        raise SystemExit("listede tekrar eden dosya var")
    missing = sorted(set(ex.file) - set(meta.file))
    if missing:
        raise SystemExit(f"listedeki {len(missing)} dosya kaynak sette yok, ör. {missing[:3]}")
    if os.path.exists(out):
        if not a.force:
            raise SystemExit(f"{out} zaten var; yeniden kurmak için --force")
        shutil.rmtree(out)

    keep = meta[~meta.file.isin(set(ex.file))]
    for part in ("train", "val", "test"):
        for c in CLASSES:
            os.makedirs(os.path.join(out, part, c))
    for f in keep.file:
        dst = os.path.join(out, f)
        os.symlink(os.path.relpath(os.path.join(src, f), os.path.dirname(dst)), dst)
    keep.to_csv(os.path.join(out, "crops.csv"), index=False)
    for extra in ("sessions.csv", "folds.csv"):
        if os.path.exists(os.path.join(src, extra)):
            shutil.copy(os.path.join(src, extra), os.path.join(out, extra))

    by = lambda d: d.groupby(["cls", "split"]).size().unstack(fill_value=0).reindex(CLASSES, fill_value=0)
    lines = [f"{os.path.basename(out)} = {os.path.basename(src)} - {os.path.basename(a.exclude)}", "",
             "Çıkarılan (neden x bölme):",
             pd.crosstab(ex.neden, ex.split, margins=True, margins_name="toplam").to_string(), "",
             "Kalan kırpıntı (sınıf x bölme):", by(keep).to_string(), "",
             "arka_plan, zemine göre (kalan):",
             keep[keep.cls == "arka_plan"].groupby(["loc", "split"]).size().unstack(fill_value=0).to_string()]
    txt = "\n".join(lines)
    with open(os.path.join(out, "summary.txt"), "w") as f:
        f.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
