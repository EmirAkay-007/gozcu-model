"""E5: bir videoda algı hattının ilk iki aşaması (aday üretimi + sınıflandırıcı), kare kare.

Gerçek kamera görüntüsünde (ör. telefon klipleri) modelin ne kadar yanlış alarm verdiğini ve hedefleri
yakalayıp yakalamadığını görmek için. --track ile tespitler takipten (gozcu/track.py) geçer; onaylı izler
ve sözleşmedeki Tk_* alanları yazılır.

Çıktılar (--out klasörü, video adıyla):
  <ad>.csv        her aday: kare, konum, boyut, skor, sınıf olasılıkları, p_hedef = 1 - p(arka_plan)
  <ad>_ozet.txt   kare başına aday sayısı ve p_hedef >= 0.5 / 0.9 olan aday sayısı
  <ad>_kare.jpg   seçilen karelerde işaretler (kırmızı >= 0.9, sarı >= 0.5; maske dışı kırmızımsı;
                  --track ile onaylı izler yeşil, kimliği ve τ'suyla)
  <ad>_izler.csv  (--track) her karede onaylı izler, Tk_* alanlarıyla

Kullanım
  python tools/run_video.py klip.mp4 --weights runs/classify/e4_v1_full/weights/last.pt --sky --track
"""
from __future__ import annotations
import argparse, os, sys, time
import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gozcu.candidates import find_candidates  # noqa: E402
from gozcu.crop import crop_window  # noqa: E402
from gozcu.sky import sky_mask  # noqa: E402
from gozcu.track import Camera, Detection, Tracker  # noqa: E402

CLASSES = ["arka_plan", "dron", "hava_araci", "kus"]


def draw(frame, sky, rows, tracks=(), cam=None):
    vis = frame.copy()
    if sky is not None:
        ov = vis.copy(); ov[~sky] = (0, 0, 160)
        vis = cv2.addWeighted(vis, 0.7, ov, 0.3, 0)
    for r in rows:
        if r["p_hedef"] < 0.5:
            continue
        col = (0, 0, 255) if r["p_hedef"] >= 0.9 else (0, 220, 255)
        s = max(int(r["size"] * 2), 14)
        p1, p2 = (int(r["cx"] - s), int(r["cy"] - s)), (int(r["cx"] + s), int(r["cy"] + s))
        cv2.rectangle(vis, p1, p2, col, 2)
        cv2.putText(vis, f'{r["pred"][:2]} {r["p_hedef"]:.2f}', (p1[0], p1[1] - 4), 0, 0.5, col, 1)
    for tr in tracks:
        u, v = cam.to_pixels(tr["Tk_AZ"], tr["Tk_EL"])
        s = max(int(tr["Tk_PX"] * 2), 16) + 6
        cv2.rectangle(vis, (int(u - s), int(v - s)), (int(u + s), int(v + s)), (0, 230, 0), 2)
        cv2.putText(vis, f'#{tr["Tk_ID"]} tau {tr["Tk_TAU"]}', (int(u - s), int(v + s) + 16), 0, 0.55, (0, 230, 0), 2)
    return vis


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--weights", required=True)
    ap.add_argument("--sky", action="store_true", help="adayları gökyüzü maskesiyle sınırla (gozcu/sky.py)")
    ap.add_argument("--stride", type=int, default=3, help="kaç karede bir işlensin")
    ap.add_argument("--imgsz", type=int, default=96)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--shots", type=int, default=4, help="işaretli kare sayısı (eşit aralıklı)")
    ap.add_argument("--track", action="store_true", help="tespitleri takipten geçir (gozcu/track.py)")
    ap.add_argument("--hfov", type=float, default=70.0, help="kameranın yatay görüş açısı, derece")
    ap.add_argument("--out", default="runs/video")
    a = ap.parse_args()

    from ultralytics import YOLO
    model = YOLO(a.weights)
    os.makedirs(a.out, exist_ok=True)
    name = os.path.splitext(os.path.basename(a.video))[0]
    cap = cv2.VideoCapture(a.video)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cam = Camera(W, H, a.hfov)
    tracker = Tracker(cam) if a.track else None
    trows = []
    shot_at = set(int(x) // a.stride * a.stride for x in np.linspace(0, max(n - 1, 0), a.shots + 2)[1:-1])
    rows, shots, t_sky = [], [], []
    i, n_done = -1, 0
    while True:
        ok, fr = cap.read()
        i += 1
        if not ok:
            break
        if i % a.stride:
            continue
        n_done += 1
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        sky = None
        if a.sky:
            t0 = time.perf_counter()
            sky = sky_mask(g)
            t_sky.append((time.perf_counter() - t0) * 1000)
        cands = find_candidates(g, sky=sky)
        fr_rows = []
        if cands:
            crops = [cv2.cvtColor(crop_window(g, c.cx, c.cy, max(c.size, 1)), cv2.COLOR_GRAY2BGR) for c in cands]
            res = model.predict(crops, imgsz=a.imgsz, device=a.device, verbose=False)
            for k, (c, r) in enumerate(zip(cands, res)):
                p = r.probs.data.cpu().numpy()
                row = dict(frame=i, k=k, cx=c.cx, cy=c.cy, size=c.size, score=c.score, area=c.area,
                           pred=CLASSES[int(p.argmax())], **{f"p_{cl}": float(v) for cl, v in zip(CLASSES, p)})
                row["p_hedef"] = 1.0 - row["p_arka_plan"]
                fr_rows.append(row)
        rows += fr_rows
        reps = []
        if tracker is not None:
            dets = [Detection(r["cx"], r["cy"], r["size"], np.array([r[f"p_{c}"] for c in CLASSES]), r["area"])
                    for r in fr_rows]
            reps = [tracker.report(tr) for tr in tracker.update(dets, i / fps)]
            trows += [dict(frame=i, rank=k, **r) for k, r in enumerate(reps)]
        if i in shot_at:
            shots.append(cv2.putText(draw(fr, sky, fr_rows, reps, cam), f"{name} f{i}", (8, 28), 0, 0.8,
                                     (255, 255, 0), 2))
    cap.release()

    d = pd.DataFrame(rows, columns=["frame", "k", "cx", "cy", "size", "score", "area", "pred"]
                     + [f"p_{c}" for c in CLASSES] + ["p_hedef"])
    d.to_csv(os.path.join(a.out, f"{name}.csv"), index=False)
    L = [f"{name}: {n_done} kare işlendi (her {a.stride}. kare), gökyüzü maskesi: {'açık' if a.sky else 'kapalı'}",
         f"  aday/kare:          {len(d) / max(n_done, 1):.2f}",
         f"  p_hedef>=0.5 /kare: {(d.p_hedef >= 0.5).sum() / max(n_done, 1):.2f}",
         f"  p_hedef>=0.9 /kare: {(d.p_hedef >= 0.9).sum() / max(n_done, 1):.2f}"]
    if tracker is not None:
        tdf = pd.DataFrame(trows, columns=["frame", "rank", "Tk_ID", "Tk_CLS", "Tk_CONF", "Tk_AZ", "Tk_EL",
                                           "Tk_RATE", "Tk_PX", "Tk_TAU"])
        tdf.to_csv(os.path.join(a.out, f"{name}_izler.csv"), index=False)
        L.append(f"  onaylı iz/kare:     {len(tdf) / max(n_done, 1):.2f}   (farklı onaylı iz: {tdf.Tk_ID.nunique()},"
                 f" HFOV {a.hfov:.0f} derece)")
    if t_sky:
        L.append(f"  maske süresi: medyan {np.median(t_sky):.2f} ms, p95 {np.percentile(t_sky, 95):.2f} ms")
    txt = "\n".join(L)
    open(os.path.join(a.out, f"{name}_ozet.txt"), "w").write(txt + "\n")
    print(txt)
    if shots:
        w = 960
        shots = [cv2.resize(s, (w, int(w * s.shape[0] / s.shape[1]))) for s in shots]
        while len(shots) % 2:
            shots.append(np.zeros_like(shots[0]))
        cv2.imwrite(os.path.join(a.out, f"{name}_kare.jpg"),
                    np.vstack([np.hstack(shots[k:k + 2]) for k in range(0, len(shots), 2)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    main()
