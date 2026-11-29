"""E2 v0: Halmstad görünür-bant videolarından 128x128 gri kırpıntı veri seti üretir.

Akış
  1. Manifestten videoları al; YouTube kaynaklı klipleri ve kare/etiket hizası bozuk videoyu çıkar.
  2. Oturum grupla: aynı sınıfta ardışık numaralı videolar aynı uçuştan kesilmiş olabilir.
     Orta karelerin küçük gri özetleri benzerse (korelasyon > --sim) aynı oturum sayılır.
  3. Bölme OTURUM bazında yapılır (train/val/test ~ %70/%15/%15, sınıf başına video sayısına göre).
     Böylece aynı sahne hem eğitimde hem testte bulunmaz.
  4. Her --stride karede bir: referans aday üretici (gozcu.candidates) çalışır.
       - Etiket kutusuna düşen en güçlü aday -> pozitif kırpıntı (loc=aday, karttaki gibi konumlanır)
       - Aday yoksa kutu içindeki leke ölçülür -> pozitif (loc=kutu); leke de yoksa kare atlanır
       - Kutulardan uzak adaylar -> arka_plan (aday üreticinin gerçekte üreteceği yanlış alarmlar).
         Arka plan adayları hassas eşikle (--neg-thr) aranır ve en az --sky-frac oranında DÜZ GÖKYÜZÜ
         üzerinden seçilir. Sebep: pozitiflerin çoğu düz gökyüzünde, adayların çoğu ise ağaç/bina
         dokusunda çıkar; dengelenmezse model "doku varsa arka plan" kestirmesini öğrenir. Kartta
         gökyüzü maskesi olacağı için gerçek yanlış alarmlar da çoğunlukla gökyüzünde olacak.
  5. Kırpıntı gozcu.crop.crop_window ile alınır (kartta da aynı fonksiyon kullanılacak).

Çıktı (--out altında)
  {train,val,test}/{dron,kus,hava_araci,arka_plan}/*.png   Ultralytics sınıflandırma düzeni
  crops.csv      her kırpıntının kaynağı, nesne boyu, pencere boyu, konumlama türü
  sessions.csv   video -> oturum -> bölme
  summary.txt    sayımlar, boyut dilimleri, aday üretici recall'u

Kullanım
  python tools/build_crops_halmstad.py data/raw/halmstad --out data/crops/halmstad_v0
"""
from __future__ import annotations
import argparse, csv, os, random, sys, time
from collections import Counter, defaultdict

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from halmstad_labels import load_labels                      # noqa: E402
from gozcu.candidates import find_candidates                 # noqa: E402
from gozcu.crop import crop_window, window_side, OUT         # noqa: E402

CLASS_MAP = {"DRONE": "dron", "BIRD": "kus", "AIRPLANE": "hava_araci", "HELICOPTER": "hava_araci"}
CLASSES = ["dron", "kus", "hava_araci", "arka_plan"]
SPLITS = ("train", "val", "test")
BINS = [0, 8, 16, 32, 64, 1e9]
BIN_NAMES = ["<8", "8-16", "16-32", "32-64", ">64"]


def size_bin(px: float) -> str:
    return BIN_NAMES[int(np.digitize([px], BINS[1:-1])[0])]


# ---------------------------------------------------------------- oturumlar ve bölme
def thumb(path: str) -> np.ndarray:
    cap = cv2.VideoCapture(path)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, n // 2))
    ok, f = cap.read()
    cap.release()
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (64, 52), interpolation=cv2.INTER_AREA).astype(np.float32)
    return (g - g.mean()) / (g.std() + 1e-6)


def make_sessions(man: pd.DataFrame, vdir: str, sim_thr: float) -> dict[str, str]:
    th = {v: thumb(os.path.join(vdir, v + ".mp4")) for v in man.video}
    sess = {}
    for cls, grp in man.groupby("cls"):
        vids = sorted(grp.video, key=lambda s: int(s.split("_")[2]))
        k, cur = 0, [vids[0]]
        sess[vids[0]] = f"{cls}_s{k:02d}"
        for v in vids[1:]:
            if max(float((th[v] * th[u]).mean()) for u in cur[-3:]) > sim_thr:
                cur.append(v)
            else:
                k, cur = k + 1, [v]
            sess[v] = f"{cls}_s{k:02d}"
    return sess


def split_sessions(man: pd.DataFrame, seed: int, frac=(0.70, 0.15, 0.15), tries: int = 4000) -> dict[str, str]:
    """Sınıf başına, oturumları video sayısı hedeflerine en yakın düşecek şekilde dağıtır."""
    rng = random.Random(seed)
    out = {}
    for cls, grp in man.groupby("cls"):
        sizes = grp.groupby("session").size().to_dict()
        groups, n = list(sizes), sum(sizes.values())
        t_test, t_val = frac[2] * n, frac[1] * n
        best = None
        for _ in range(tries):
            rng.shuffle(groups)
            asg, c_test, c_val = {}, 0, 0
            for g in groups:
                if c_test < t_test:
                    asg[g] = "test"; c_test += sizes[g]
                elif c_val < t_val:
                    asg[g] = "val"; c_val += sizes[g]
                else:
                    asg[g] = "train"
            if "train" not in asg.values():
                continue
            err = abs(c_test - t_test) + abs(c_val - t_val)
            if best is None or err < best[0]:
                best = (err, dict(asg))
        out.update(best[1])
    return out


# ---------------------------------------------------------------- konumlama
def blob_in_box(gray: np.ndarray, box) -> tuple[float, float, float] | None:
    """Gevşek etiket kutusunun içindeki asıl nesneyi kontrastla bulur: (cx, cy, max(w,h))."""
    x, y, w, h = [int(round(v)) for v in box]
    x -= 1; y -= 1                                   # MATLAB 1-tabanlı -> 0-tabanlı
    m = max(4, int(0.5 * max(w, h)))
    H, W = gray.shape
    X0, Y0, X1, Y1 = max(0, x - m), max(0, y - m), min(W, x + w + m), min(H, y + h + m)
    reg = gray[Y0:Y1, X0:X1].astype(np.float32)
    inner = np.zeros(reg.shape, bool)
    inner[max(0, y - Y0):max(0, y - Y0 + h), max(0, x - X0):max(0, x - X0 + w)] = True
    ring = ~inner
    if ring.sum() < 10 or inner.sum() < 1:
        return None
    bg = np.median(reg[ring])
    mad = np.median(np.abs(reg[ring] - bg)) + 1e-3
    mask = ((np.abs(reg - bg) > max(10.0, 4 * 1.4826 * mad)) & inner).astype(np.uint8)
    n, _, st, cen = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n < 2:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return float(cen[k, 0] + X0), float(cen[k, 1] + Y0), float(max(st[k, 2], st[k, 3]))


def ring_std(crop: np.ndarray) -> float:
    """Kırpıntının merkezi dışındaki halkanın standart sapması: düşük = düz gökyüzü."""
    n = crop.shape[0]; a, b = int(n * 0.31), int(n * 0.69)
    m = np.ones(crop.shape, bool); m[a:b, a:b] = False
    return float(crop[m].astype(np.float32).std())


def inside(cx, cy, box, pad) -> bool:
    x, y, w, h = box
    x -= 1; y -= 1
    return (x - pad) <= cx <= (x + w + pad) and (y - pad) <= cy <= (y + h + pad)


# ---------------------------------------------------------------- ana akış
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", help="drone-detection-dataset klonunun kökü")
    ap.add_argument("--manifest", default="data/manifests/halmstad_v.csv")
    ap.add_argument("--out", default="data/crops/halmstad_v0")
    ap.add_argument("--stride", type=int, default=5, help="kaç karede bir örnek (30 fps'te 5 -> 6 kare/s)")
    ap.add_argument("--sim", type=float, default=0.8, help="oturum gruplama benzerlik eşiği")
    ap.add_argument("--max-pos-video", type=int, default=80)
    ap.add_argument("--max-neg-frame", type=int, default=3)
    ap.add_argument("--max-neg-video", type=int, default=60)
    ap.add_argument("--pos-thr", type=float, default=12.0, help="pozitif eşleştirmede aday skoru alt sınırı (kart eşiği)")
    ap.add_argument("--neg-thr", type=float, default=6.0, help="arka plan aday araması için hassas eşik")
    ap.add_argument("--sky-std", type=float, default=4.0, help="halka std bunun altındaysa düz gökyüzü sayılır")
    ap.add_argument("--sky-frac", type=float, default=0.5, help="arka plan kırpıntılarında hedef gökyüzü oranı")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    t0 = time.time()
    rng = random.Random(a.seed)
    vdir = os.path.join(a.root, "Data/Video_V")

    man = pd.read_csv(a.manifest)
    excl = man[man.youtube | ~man.ok]
    man = man[~man.youtube & man.ok].copy()
    print(f"video: {len(man)} kullanılacak, {len(excl)} hariç (YouTube: {int(excl.youtube.sum())}, hizasız: {int((~excl.ok).sum())})")

    sess = make_sessions(man, vdir, a.sim)
    man["session"] = man.video.map(sess)
    ssplit = split_sessions(man, a.seed)
    man["split"] = man.session.map(ssplit)

    os.makedirs(a.out, exist_ok=True)
    for s in SPLITS:
        for c in CLASSES:
            os.makedirs(os.path.join(a.out, s, c), exist_ok=True)
    man[["video", "cls", "dist", "session", "split"]].to_csv(os.path.join(a.out, "sessions.csv"), index=False)

    rows = []
    rec = defaultdict(lambda: [0, 0])           # (sınıf, dilim) -> [yakalanan, toplam]
    skipped = Counter()
    for _, v in man.iterrows():
        cls = v.cls
        lab = load_labels(os.path.join(vdir, v.video + "_LABELS.mat"))[cls]
        cap = cv2.VideoCapture(os.path.join(vdir, v.video + ".mp4"))
        pos, neg = [], []
        fi = -1
        while True:
            ok = cap.grab()
            if not ok:
                break
            fi += 1
            if fi % a.stride or fi >= len(lab) or len(lab[fi]) == 0:
                continue
            ok, frame = cap.retrieve()
            if not ok:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            cands_all = find_candidates(gray, thr_min=a.neg_thr, thr_k=4.0)
            cands = [c for c in cands_all if c.score > a.pos_thr]     # karttaki eşikle eşdeğer
            boxes = lab[fi]
            used = set()
            for bi, box in enumerate(boxes):
                bw, bh = box[2], box[3]
                pad = 0.5 * max(bw, bh) + 4
                hits = [j for j, c in enumerate(cands) if inside(c.cx, c.cy, box, pad)]
                blob = blob_in_box(gray, box)
                if hits:
                    j = max(hits, key=lambda j: cands[j].score)
                    c = cands[j]
                    obj = max(c.size, blob[2] if blob else 0.0)
                    pos.append((fi, bi, c.cx, c.cy, obj, max(bw, bh), "aday", c.score, gray))
                elif blob:
                    obj = blob[2]
                    pos.append((fi, bi, blob[0], blob[1], obj, max(bw, bh), "kutu", 0.0, gray))
                else:
                    skipped["pozitif_leke_yok"] += 1
                    continue
                key = (CLASS_MAP[cls], size_bin(obj))
                rec[key][1] += 1
                rec[key][0] += int(bool(hits))
            far = [c for c in cands_all
                   if not any(inside(c.cx, c.cy, b, max(1.0 * max(b[2], b[3]), 16)) for b in boxes)]
            sky, tex = [], []
            for c in far:
                (sky if ring_std(crop_window(gray, c.cx, c.cy, c.size)) < a.sky_std else tex).append(c)
            n_sky = min(len(sky), int(round(a.max_neg_frame * a.sky_frac)))
            pick = sky[:n_sky] + tex[:a.max_neg_frame - n_sky]
            pick += sky[n_sky:n_sky + a.max_neg_frame - len(pick)]
            for c in pick:
                neg.append((fi, -1, c.cx, c.cy, c.size, 0.0, "gok" if c in sky else "doku", c.score, gray))
        cap.release()

        if len(pos) > a.max_pos_video:
            pos = rng.sample(pos, a.max_pos_video)
        if len(neg) > a.max_neg_video:
            ns = [n for n in neg if n[6] == "gok"]; nt = [n for n in neg if n[6] != "gok"]
            k = min(len(ns), int(round(a.max_neg_video * a.sky_frac)))
            neg = rng.sample(ns, k) + rng.sample(nt, min(len(nt), a.max_neg_video - k))
            if len(neg) < a.max_neg_video:
                rest = [n for n in ns if n not in neg]
                neg += rng.sample(rest, min(len(rest), a.max_neg_video - len(neg)))
        for kind, items in (("pos", pos), ("neg", neg)):
            for fi, bi, cx, cy, obj, boxpx, loc, score, gray in items:
                lab_name = CLASS_MAP[cls] if kind == "pos" else "arka_plan"
                name = f"{v.video}_f{fi:04d}_{'b' + str(bi) if kind == 'pos' else 'n' + str(int(cx)) + 'x' + str(int(cy))}.png"
                rel = os.path.join(v.split, lab_name, name)
                cv2.imwrite(os.path.join(a.out, rel), crop_window(gray, cx, cy, obj))
                rows.append(dict(file=rel, split=v.split, cls=lab_name, video=v.video, session=v.session,
                                 dist=v.dist, frame=fi, cx=round(cx, 1), cy=round(cy, 1), obj_px=round(obj, 1),
                                 box_px=round(boxpx, 1), win_px=window_side(obj), loc=loc, score=round(score, 1)))

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(a.out, "crops.csv"), index=False)

    lines = [f"Halmstad v0 kırpıntı seti  ({OUT}x{OUT} gri, stride={a.stride}, seed={a.seed})", ""]
    lines.append("Oturum sayısı (sınıf -> train/val/test):")
    for cls, g in man.groupby("cls"):
        ss = g.drop_duplicates("session")
        lines.append(f"  {cls:11s} oturum={len(ss):3d}  video train/val/test = "
                     + "/".join(str(int((g.split == s).sum())) for s in SPLITS))
    lines += ["", "Kırpıntı sayısı:", pd.crosstab(df.cls, df.split).reindex(CLASSES).fillna(0).astype(int).to_string(), ""]
    pos_df = df[df.cls != "arka_plan"].copy()
    pos_df["bin"] = pos_df.obj_px.map(size_bin)
    lines += ["Pozitiflerde nesne boyu dilimi (kutu değil, ölçülen nesne):",
              pd.crosstab(pos_df.cls, pos_df.bin).reindex(columns=BIN_NAMES).fillna(0).astype(int).to_string(), ""]
    lines.append("Aday üretici v0 recall'u (etiketli hedefin bir adayla yakalanma oranı):")
    for c in CLASSES[:3]:
        parts = []
        for b in BIN_NAMES:
            hit, tot = rec[(c, b)]
            parts.append(f"{b}: {hit / tot:.2f} ({tot})" if tot else f"{b}: -")
        lines.append(f"  {c:11s} " + "   ".join(parts))
    neg_df = df[df.cls == "arka_plan"]
    lines += ["", "Arka plan kırpıntılarında zemin: " + ", ".join(f"{k}={v}" for k, v in Counter(neg_df['loc']).items())
              + f"  (gökyüzü oranı {np.mean(neg_df['loc'] == 'gok'):.2f})"]
    lines += [f"Pozitif konumlama: {dict(Counter(pos_df['loc']))}   atlanan: {dict(skipped)}",
              f"Süre: {time.time() - t0:.0f} s"]
    txt = "\n".join(lines)
    print(txt)
    with open(os.path.join(a.out, "summary.txt"), "w") as f:
        f.write(txt + "\n")


if __name__ == "__main__":
    main()
