"""Eğitilmiş sınıflandırıcıyı Gözcü'nün ihtiyaç duyduğu ölçülerle değerlendirir.

Ultralytics'in verdiği top1 doğruluğu tek başına yanıltıcıdır: arka_plan çoğunlukta olduğu için
her şeye "arka_plan" diyen model bile yüksek top1 alabilir. Bu betik şunları raporlar:

  1. Hedef algılama (ikili görünüm: hedef = dron/kus/hava_araci, değil = arka_plan)
       - piksel boyu dilimine göre hedef recall'u   (<8, 8-16, 16-32, 32-64, >64 px)
       - arka plan yanlış alarm oranı, gökyüzü / doku zeminine göre ayrı
       - eşik tablosu: "1 - p(arka_plan) >= t ise hedef" kuralı için t = 0.3 ... 0.9
  2. Sınıf düzeyi: 4x4 karışıklık matrisi (sayı ve satır yüzdesi), sınıf bazında precision/recall
  3. Gözcü'ye özel oranlar: kuş->dron, kuş->hava_araci, dron->kuş
  4. Çıktılar: rapor (txt), karışıklık matrisi (png), tahminler (csv), hata örnekleri mozaiği (jpg)

Kullanım
  python tools/eval_cls.py runs/cls/e3_v0_y11n_96/weights/best.pt --data data/crops/halmstad_v0 --split test
"""
from __future__ import annotations
import argparse, os
import cv2
import numpy as np
import pandas as pd

TARGETS = ["dron", "kus", "hava_araci"]
ORDER = ["dron", "kus", "hava_araci", "arka_plan"]
BINS = [0, 8, 16, 32, 64, 1e9]
BIN_NAMES = ["<8", "8-16", "16-32", "32-64", ">64"]


def predict(weights, files, imgsz, device, batch):
    from ultralytics import YOLO
    m = YOLO(weights)
    names = m.names
    probs = []
    for i in range(0, len(files), batch):
        res = m.predict(files[i:i + batch], imgsz=imgsz, device=device, verbose=False)
        probs += [r.probs.data.float().cpu().numpy() for r in res]
    p = np.stack(probs)
    cols = [names[k] for k in range(len(names))]
    return pd.DataFrame(p, columns=cols)


def error_mosaic(df, root, out, pairs, per=10):
    rows = []
    for t, pr in pairs:
        d = df[(df.cls == t) & (df.pred == pr)].sort_values("conf", ascending=False).head(per)
        tiles = []
        for _, r in d.iterrows():
            im = cv2.cvtColor(cv2.imread(os.path.join(root, r.file), cv2.IMREAD_GRAYSCALE), cv2.COLOR_GRAY2BGR)
            cv2.putText(im, f"{r.obj_px:.0f}px {r.conf:.2f}", (3, 12), 0, 0.4, (0, 255, 255), 1)
            tiles.append(cv2.copyMakeBorder(im, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(40, 40, 40)))
        tiles += [np.zeros((130, 130, 3), np.uint8)] * (per - len(tiles))
        label = np.zeros((130, 150, 3), np.uint8)
        cv2.putText(label, f"{t}", (5, 55), 0, 0.5, (0, 255, 0), 1)
        cv2.putText(label, f"-> {pr}", (5, 80), 0, 0.5, (0, 0, 255), 1)
        rows.append(np.hstack([label] + tiles))
    cv2.imwrite(out, np.vstack(rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("weights")
    ap.add_argument("--data", default="data/crops/halmstad_v0")
    ap.add_argument("--split", default="test")
    ap.add_argument("--imgsz", type=int, default=96)
    ap.add_argument("--device", default="0")
    ap.add_argument("--batch", type=int, default=512)
    ap.add_argument("--out", default=None, help="varsayılan: ağırlık klasörünün bir üstü")
    a = ap.parse_args()
    out = a.out or os.path.dirname(os.path.dirname(os.path.abspath(a.weights)))
    os.makedirs(out, exist_ok=True)

    meta = pd.read_csv(os.path.join(a.data, "crops.csv"))
    meta = meta[meta.split == a.split].reset_index(drop=True)
    files = [os.path.join(a.data, f) for f in meta.file]
    p = predict(a.weights, files, a.imgsz, a.device, a.batch)
    df = pd.concat([meta, p], axis=1)
    df["pred"] = p.idxmax(axis=1)
    df["conf"] = p.max(axis=1)
    df["p_hedef"] = 1.0 - df["arka_plan"]
    df["bin"] = pd.cut(df.obj_px, BINS, labels=BIN_NAMES, right=False).astype(str)
    df["is_t"] = df.cls.isin(TARGETS)
    df.to_csv(os.path.join(out, f"preds_{a.split}.csv"), index=False)

    L = [f"Değerlendirme: {a.weights}", f"Bölme: {a.split}  ({len(df)} kırpıntı, imgsz={a.imgsz})", ""]

    # 1) hedef algılama, varsayılan karar (argmax)
    t = df[df.is_t]; b = df[~df.is_t]
    L.append("1) HEDEF ALGILAMA (argmax kararı; hedef = dron/kus/hava_araci)")
    L.append(f"   genel hedef recall: {np.mean(t.pred != 'arka_plan'):.3f}   "
             f"arka plan yanlış alarm: {np.mean(b.pred != 'arka_plan'):.3f}")
    L.append("   boyut dilimine göre hedef recall (n):")
    for c in TARGETS + ["HEPSİ"]:
        d = t if c == "HEPSİ" else t[t.cls == c]
        parts = []
        for bn in BIN_NAMES:
            x = d[d.bin == bn]
            parts.append(f"{bn}: {np.mean(x.pred != 'arka_plan'):.2f} ({len(x)})" if len(x) else f"{bn}: -")
        L.append(f"     {c:10s} " + "  ".join(parts))
    L.append("   arka plan yanlış alarm, zemine göre:")
    for z, x in b.groupby("loc"):
        L.append(f"     {z:5s} {np.mean(x.pred != 'arka_plan'):.3f}  (n={len(x)})")
    L.append("")
    L.append("   Eşik tablosu (1 - p(arka_plan) >= t ise hedef):")
    L.append("     t     hedef_recall  <8px   8-16px  yanlış_alarm  gök_YA")
    for th in (0.1, 0.3, 0.5, 0.7, 0.9):
        r_all = np.mean(t.p_hedef >= th)
        r8 = np.mean(t[t.bin == "<8"].p_hedef >= th) if (t.bin == "<8").any() else float("nan")
        r16 = np.mean(t[t.bin == "8-16"].p_hedef >= th) if (t.bin == "8-16").any() else float("nan")
        fa = np.mean(b.p_hedef >= th)
        fa_sky = np.mean(b[b["loc"] == "gok"].p_hedef >= th) if (b["loc"] == "gok").any() else float("nan")
        L.append(f"     {th:.1f}   {r_all:.3f}         {r8:.3f}  {r16:.3f}   {fa:.3f}         {fa_sky:.3f}")
    L.append("")

    # 2) karışıklık matrisi
    cm = pd.crosstab(pd.Categorical(df.cls, ORDER), pd.Categorical(df.pred, ORDER), dropna=False)
    cm.index.name, cm.columns.name = "gerçek", "tahmin"
    L += ["2) KARIŞIKLIK MATRİSİ (sayı)", cm.to_string(), ""]
    cmn = (cm.T / cm.sum(axis=1)).T
    L += ["   satır yüzdesi (her satır = gerçek sınıf, toplam 1)", cmn.round(3).to_string(), ""]
    L.append("   sınıf bazında:")
    for c in ORDER:
        tp = cm.loc[c, c]; prec = tp / max(cm[c].sum(), 1); rec = tp / max(cm.loc[c].sum(), 1)
        L.append(f"     {c:10s} precision={prec:.3f}  recall={rec:.3f}  (n={int(cm.loc[c].sum())})")
    L.append("")

    # 3) Gözcü'ye özel oranlar
    L.append("3) GÖZCÜ ORANLARI")
    for tr, pr in (("kus", "dron"), ("kus", "hava_araci"), ("dron", "kus"), ("dron", "hava_araci")):
        L.append(f"   {tr} -> {pr}: {cmn.loc[tr, pr]:.3f}")
    txt = "\n".join(L)
    print(txt)
    with open(os.path.join(out, f"eval_{a.split}.txt"), "w") as f:
        f.write(txt + "\n")

    # görseller
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5.5, 4.6))
        ax.imshow(cmn.values, cmap="Blues", vmin=0, vmax=1)
        ax.set_xticks(range(4), ORDER, rotation=30); ax.set_yticks(range(4), ORDER)
        ax.set_xlabel("tahmin"); ax.set_ylabel("gerçek"); ax.set_title(f"Karışıklık matrisi ({a.split})")
        for i in range(4):
            for j in range(4):
                v = cmn.values[i, j]
                ax.text(j, i, f"{v:.2f}\n({cm.values[i, j]})", ha="center", va="center", fontsize=8,
                        color="white" if v > 0.5 else "black")
        fig.tight_layout(); fig.savefig(os.path.join(out, f"confusion_{a.split}.png"), dpi=150); plt.close(fig)
    except Exception as e:  # görsel üretilemese de rapor geçerlidir
        print("uyarı: karışıklık grafiği çizilemedi:", e)
    error_mosaic(df, a.data, os.path.join(out, f"errors_{a.split}.jpg"),
                 [("kus", "dron"), ("dron", "kus"), ("kus", "arka_plan"), ("dron", "arka_plan"),
                  ("arka_plan", "kus"), ("arka_plan", "dron"), ("hava_araci", "dron")])
    print(f"\nçıktılar: {out}/eval_{a.split}.txt, confusion_{a.split}.png, errors_{a.split}.jpg, preds_{a.split}.csv")


if __name__ == "__main__":
    main()
