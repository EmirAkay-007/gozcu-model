"""Demo için yaklaşan hedef videosu arar: her videoyu kartın ayarlarıyla (8 aday, yarım çözünürlük)
algı hattından geçirir ve MCU'nun öneri yapacağı anı, yani yaklaşan bir izin τ'sunun AVOID_TAU_S'nin
(10 s) altına indiği ilk kareyi bulur.

Demo düzeninde video telefonda oynatılır ve laptop kamerası onu çeker. τ hedefin büyüme ORANINDAN
geldiği için ekran ve kamera onu değiştirmez; ama piksel boyu küçülebilir. Bu yüzden τ anında
hedefin --min-px (varsayılan 20 px) üstünde olduğu klipler önce gelir: kameradan geçince de τ'nun
şartı olan 10 px'in üstünde kalsın.

Kartta işlenen kare hızı ~6-10 Hz; --fps (varsayılan 10) videoyu o hızda örnekler.

Aynı tarama yanlış öneriyi de ölçer: yaklaşan hedef olmayan kliplerde (ör. İstanbul telefon
klipleri) çıkan her öneri yanlıştır. --min-growth ile τ'nun büyüme şartı denenebilir.

Kullanım (laptopta, .venv-board içinde; LiteRT gerekir):
  python tools/find_demo_clips.py data/raw/halmstad/Data/Video_V --model models/v1/gozcu_v1_cls96_fp32_b8.tflite
  python tools/find_demo_clips.py ~/Downloads/drone_yaklasma.mp4 --model ...     # internetten bir video
Çıktı (--out, varsayılan results/demo_clips): klipler.csv (hepsi), ozet.txt, uygun her klip için
<klip>_tau.jpg (τ anındaki kare, iz işaretli).
"""
from __future__ import annotations
import argparse, csv, os, sys, time
import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gozcu.classify import LiteRTClassifier  # noqa: E402
from gozcu.pipeline import Perception  # noqa: E402

VIDEO_EXT = (".mp4", ".avi", ".mkv", ".mov", ".webm")
CLS_AD = {0: "bilinmeyen", 1: "hava_araci", 2: "dron", 3: "kus"}


def videos(paths: list[str]) -> list[str]:
    out = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                out += [os.path.join(root, f) for f in files if f.lower().endswith(VIDEO_EXT)]
        else:
            out.append(p)
    return sorted(out)


def scan(path: str, clf, a) -> tuple[dict, object | None]:
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return {"klip": os.path.basename(path), "hata": "açılamadı"}, None
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    stride = max(1, round(fps / a.fps))
    per = Perception(clf, W, H, a.hfov, max_cands=a.max_cands, cand_scale=a.cand_scale)
    if a.min_growth is not None:  # deneme: τ'nun büyüme şartı (Tracker varsayılanı 1.2)
        per.tracker.min_growth = a.min_growth
    row = {"klip": os.path.basename(path), "yol": path, "sure_s": 0.0, "en_buyuk_px": 0.0,
           "kapanan_sure_s": 0.0, "oneri_s": "", "oneri_tau": "", "oneri_px": "", "sinif": "",
           "az": "", "el": "", "sonrasi_s": "", "uygun": False}
    shot, i, closing_frames = None, -1, 0
    while True:
        ok, fr = cap.read()
        i += 1
        if not ok:
            break
        if i % stride:
            continue
        t = i / fps
        r = per.step(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), t)
        for tr in r["tracks"]:
            row["en_buyuk_px"] = max(row["en_buyuk_px"], tr["Tk_PX"])
        closing = [tr for tr in r["tracks"] if tr["Tk_TAU"] > 0]
        closing_frames += bool(closing)
        if closing and closing[0]["Tk_TAU"] <= a.tau and row["oneri_s"] == "":
            tr = closing[0]
            row.update(oneri_s=round(t, 2), oneri_tau=tr["Tk_TAU"], oneri_px=tr["Tk_PX"],
                       sinif=CLS_AD.get(tr["Tk_CLS"], tr["Tk_CLS"]), az=tr["Tk_AZ"], el=tr["Tk_EL"])
            shot = (fr.copy(), per.cam.to_pixels(tr["Tk_AZ"], tr["Tk_EL"]), tr)
    cap.release()
    row["sure_s"] = round(i / fps, 2)
    row["kapanan_sure_s"] = round(closing_frames * stride / fps, 2)
    if row["oneri_s"] != "":
        row["sonrasi_s"] = round(row["sure_s"] - row["oneri_s"], 2)
        row["uygun"] = (row["oneri_s"] >= a.min_before and row["sonrasi_s"] >= 1.0
                        and row["oneri_px"] >= a.min_px)
    return row, shot


def save_shot(shot, row, out_dir: str) -> None:
    fr, (u, v), tr = shot
    r = max(12, int(tr["Tk_PX"] * 1.5))
    cv2.circle(fr, (int(u), int(v)), r, (0, 255, 255), 2, cv2.LINE_AA)
    text = f"{row['klip']}  t {row['oneri_s']} s  tau {tr['Tk_TAU']:.1f} s  {row['sinif']}  {tr['Tk_PX']:.0f} px"
    cv2.putText(fr, text, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
    cv2.imwrite(os.path.join(out_dir, os.path.splitext(row["klip"])[0] + "_tau.jpg"), fr)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+", help="video dosyaları ya da klasörler (alt klasörler dahil)")
    ap.add_argument("--model", required=True)
    ap.add_argument("--fps", type=float, default=10.0, help="kartta işlenen kare hızı")
    ap.add_argument("--tau", type=float, default=10.0, help="önerinin yapıldığı τ, s (MCU'daki AVOID_TAU_S)")
    ap.add_argument("--min-px", type=float, default=20.0, help="uygun sayılması için τ anında en az boyut")
    ap.add_argument("--min-before", type=float, default=2.0, help="öneriden önce en az bu kadar video, s")
    ap.add_argument("--max-cands", type=int, default=8)
    ap.add_argument("--cand-scale", type=int, choices=(1, 2), default=2)
    ap.add_argument("--hfov", type=float, default=70.0)
    ap.add_argument("--min-growth", type=float, default=None,
                    help="deneme: τ için pencerede gereken büyüme (Tracker'da 1.2; 1.10 ≈ τ 10 s'den itibaren)")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default="results/demo_clips")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = videos(a.paths)
    if not files:
        raise SystemExit("video bulunamadı")
    clf = LiteRTClassifier(a.model, a.threads)
    rows, t0 = [], time.time()
    for k, path in enumerate(files, 1):
        row, shot = scan(path, clf, a)
        rows.append(row)
        if shot is not None:
            save_shot(shot, row, a.out)
        mark = "UYGUN" if row.get("uygun") else ("öneri" if row.get("oneri_s") != "" else "-")
        print(f"[{k}/{len(files)}] {row['klip']}: {mark}"
              + (f" t {row['oneri_s']} s, τ {row['oneri_tau']}, {row['sinif']}, {row['oneri_px']} px"
                 if row.get("oneri_s") not in ("", None) else ""), flush=True)
    rows.sort(key=lambda r: (not r.get("uygun"), r.get("oneri_s") == "", -float(r.get("oneri_px") or 0)))
    keys = ["klip", "uygun", "oneri_s", "oneri_tau", "oneri_px", "sinif", "az", "el", "sonrasi_s",
            "kapanan_sure_s", "en_buyuk_px", "sure_s", "yol", "hata"]
    with open(os.path.join(a.out, "klipler.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    good = [r for r in rows if r.get("uygun")]
    any_ = [r for r in rows if r.get("oneri_s") not in ("", None)]
    lines = [f"{len(files)} video, {time.time() - t0:.0f} s | öneri üreten {len(any_)}, demo için uygun {len(good)}"
             f" (öneri >= {a.min_before} s'de, sonrasında >= 1 s video, τ anında >= {a.min_px} px)"]
    lines += [f"  {r['klip']}: öneri t {r['oneri_s']} s (τ {r['oneri_tau']}), {r['sinif']}, {r['oneri_px']} px,"
              f" AZ {r['az']} EL {r['el']}, sonrasında {r['sonrasi_s']} s" for r in good[:15]]
    print("\n".join(lines))
    with open(os.path.join(a.out, "ozet.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
