"""E4-1: train bölmesini oturum bazında k parçaya ayırır ve her parça için ayrı bir veri seti kurar.

Neden: v0 modeli train kırpıntılarını eğitimde gördüğü için onları ezberlemiştir. arka_plan'a
yanlışlıkla girmiş etiketsiz bir kuşa da rahatça "arka plan" der, yani train'deki etiket hatalarını
v0 ile bulamayız. Çözüm: train'i oturum bazında parçalara bölmek. Her parça, o parçanın
oturumlarını hiç görmemiş bir modelle puanlanır (out-of-fold). Bölme oturum bazında, çünkü aynı
oturumun ardışık klipleri neredeyse aynı görüntüleri içerir; video bazında bölersek model
puanlanacak sahneyi yine görmüş olur.

Dosya kopyalanmaz; klasörler asıl kırpıntılara göreli sembolik bağlardan oluşur.

  data/crops/halmstad_v0_fold{k}/
    train/<sınıf>/   k dışındaki train oturumları   -> fold modeli bununla eğitilir
    val/<sınıf>/     asıl val, aynen                -> erken durdurma
    oof/<sınıf>/     k parçasının train oturumları  -> model bunları hiç görmez, puanlama burada
    crops.csv        oof satırları, split=oof       -> tools/eval_cls.py --split oof bunu okur
  data/crops/halmstad_v0/folds.csv   oturum -> parça

Parça ataması: her kaynak sınıf (AIRPLANE, BIRD, DRONE, HELICOPTER) içinde oturumlar kırpıntı
sayısına göre büyükten küçüğe sıralanır ve her biri o anda en hafif parçaya verilir. Rastgelelik
yoktur; aynı crops.csv her zaman aynı bölmeyi verir.

Kullanım
  python tools/make_folds.py --data data/crops/halmstad_v0 --k 2
"""
from __future__ import annotations
import argparse, os, shutil
import pandas as pd

CLASSES = ["arka_plan", "dron", "hava_araci", "kus"]


def assign_folds(train: pd.DataFrame, k: int) -> pd.DataFrame:
    sizes = train.groupby("session").size().rename("n").reset_index()
    sizes["group"] = sizes.session.str.rsplit("_", n=1).str[0]  # DRONE_s07 -> DRONE
    rows = []
    for group, g in sizes.groupby("group", sort=True):
        load = [0] * k
        for _, r in g.sort_values(["n", "session"], ascending=[False, True]).iterrows():
            f = min(range(k), key=lambda i: (load[i], i))
            load[f] += r.n
            rows.append((r.session, group, int(r.n), f))
    return pd.DataFrame(rows, columns=["session", "group", "n", "fold"]).sort_values("session")


def link(src_root: str, rel_src: str, dst_root: str, rel_dst: str) -> None:
    dst = os.path.join(dst_root, rel_dst)
    target = os.path.relpath(os.path.join(src_root, rel_src), os.path.dirname(dst))
    os.symlink(target, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/crops/halmstad_v0")
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--force", action="store_true", help="var olan fold klasörlerini silip yeniden kur")
    a = ap.parse_args()
    src = os.path.abspath(a.data)
    meta = pd.read_csv(os.path.join(src, "crops.csv"))
    train = meta[meta.split == "train"]
    val = meta[meta.split == "val"]

    folds = assign_folds(train, a.k)
    folds.to_csv(os.path.join(src, "folds.csv"), index=False)
    fold_of = dict(zip(folds.session, folds.fold))

    for k in range(a.k):
        dst = f"{src}_fold{k}"
        if os.path.exists(dst):
            if not a.force:
                raise SystemExit(f"{dst} zaten var; yeniden kurmak için --force")
            shutil.rmtree(dst)
        for part in ("train", "val", "oof"):
            for c in CLASSES:
                os.makedirs(os.path.join(dst, part, c))
        held = train[train.session.map(fold_of) == k]
        kept = train[train.session.map(fold_of) != k]
        for _, r in kept.iterrows():
            link(src, r.file, dst, r.file)  # train/<sınıf>/x.png
        for _, r in val.iterrows():
            link(src, r.file, dst, r.file)  # val/<sınıf>/x.png
        oof = held.copy()
        oof["file"] = "oof/" + oof.file.str.split("/", n=1).str[1]
        oof["split"] = "oof"
        for (_, r), (_, o) in zip(held.iterrows(), oof.iterrows()):
            link(src, r.file, dst, o.file)
        oof.to_csv(os.path.join(dst, "crops.csv"), index=False)

        print(f"\n== fold{k}: {dst}")
        print("   oof oturumları:", " ".join(folds[folds.fold == k].session))
        n = pd.concat({"train": kept.groupby("cls").size(), "oof": held.groupby("cls").size()},
                      axis=1).reindex(CLASSES).fillna(0).astype(int)
        print(n.T.to_string())
    print(f"\noturum -> parça: {os.path.join(src, 'folds.csv')}")


if __name__ == "__main__":
    main()
