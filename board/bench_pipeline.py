"""UNO Q: algı hattının sınıflandırıcı dışındaki aşamalarının süresi (kamerasız).

Kamera henüz bağlı olmadığı için 1920x1080 sentetik kareler üretilir: gökyüzü gradyanı + sensör
gürültüsü + küçük koyu/açık lekeler + alt bantta ağaç benzeri doku. Kare JPEG'e kodlanıp her
turda yeniden çözülür; bu, Brio'nun 1080p MJPEG akışını çözme maliyetine yaklaşık bir ölçüdür.

Ölçülen aşamalar (her biri --iters tur, p50/p95 ms):
  decode      JPEG -> BGR (MJPEG çözme yerine)
  gray        BGR -> gri
  cand_full   aday üretici, tam çözünürlük, çekirdekler (15, 31)
  cand_full3  aday üretici, tam çözünürlük, çekirdekler (15, 31, 63)  [büyük hedefler için]
  cand_half   yarım çözünürlüğe küçültme + aday üretici (15, 31)
  crops_N     N aday için kırpma (gozcu.crop.crop_window) + 96 px'e küçültme + batch hazırlama
Sonunda bench_cls.json varsa kare başına toplam süre tahmini (sıralı, tek iş parçacığı akışı).

Kullanım (repo kökünden, .venv-board aktifken)
  python board/bench_pipeline.py --out results/deneme --cls-json results/deneme/bench_cls.json
"""
from __future__ import annotations
import argparse, json, math, os, sys, time
import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gozcu.candidates import find_candidates   # noqa: E402  (kartta ve eğitimde ortak kod)
from gozcu.crop import crop_window             # noqa: E402

W, H = 1920, 1080


def synthetic_frame(seed=0):
    rng = np.random.default_rng(seed)
    yy = np.linspace(0, 1, H)[:, None]
    sky = (175 + 45 * yy) * np.ones((1, W))
    img = sky + rng.normal(0, 2.0, (H, W))
    ground = cv2.GaussianBlur(rng.normal(0, 25, (H // 4, W)).astype(np.float32), (0, 0), 3)
    img[-H // 4:] = 80 + ground
    for _ in range(25):                                  # küçük hedef benzeri lekeler
        x, y, r = rng.integers(50, W - 50), rng.integers(50, H * 3 // 4), rng.integers(1, 6)
        cv2.circle(img, (int(x), int(y)), int(r), float(rng.choice([60, 240])), -1)
    img = np.clip(img, 0, 255).astype(np.uint8)
    return cv2.merge([img, img, img])


def timeit(fn, iters, warmup=3):
    for _ in range(warmup):
        fn()
    ts = []
    for _ in range(iters):
        t = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t) * 1000.0)
    return float(np.percentile(ts, 50)), float(np.percentile(ts, 95))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/bench")
    ap.add_argument("--iters", type=int, default=40)
    ap.add_argument("--cls-json", default=None)
    ap.add_argument("--imgsz", type=int, default=96)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cv2.setNumThreads(4)

    bgr = synthetic_frame()
    ok, jpg = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 85])
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    half = cv2.resize(gray, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    cands = find_candidates(gray, kernels=(15, 31))
    print(f"sentetik kare: {W}x{H}, JPEG {len(jpg) / 1e3:.0f} kB, tam çözünürlükte aday sayısı {len(cands)}")

    res = {}
    res["decode"] = timeit(lambda: cv2.imdecode(jpg, cv2.IMREAD_COLOR), a.iters)
    res["gray"] = timeit(lambda: cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), a.iters)
    res["cand_full"] = timeit(lambda: find_candidates(gray, kernels=(15, 31)), a.iters)
    res["cand_full3"] = timeit(lambda: find_candidates(gray, kernels=(15, 31, 63), max_size=135), a.iters)
    res["cand_half"] = timeit(lambda: find_candidates(cv2.resize(gray, (W // 2, H // 2), interpolation=cv2.INTER_AREA),
                                                      kernels=(15, 31)), a.iters)
    pool = (cands * 5)[:20] if cands else []
    for n in (5, 10, 20):
        sel = pool[:n]

        def crops():
            batch = [cv2.resize(crop_window(gray, c.cx, c.cy, c.size), (a.imgsz, a.imgsz), interpolation=cv2.INTER_AREA)
                     for c in sel]
            x = np.stack(batch).astype(np.float32) / 255.0
            return np.repeat(x[:, None], 3, axis=1)
        res[f"crops_{n}"] = timeit(crops, a.iters)

    print(f"\n{'aşama':12s} {'p50 ms':>8s} {'p95 ms':>8s}")
    for k, (p50, p95) in res.items():
        print(f"{k:12s} {p50:8.2f} {p95:8.2f}")

    summary = {"stages_ms": {k: {"p50": v[0], "p95": v[1]} for k, v in res.items()}, "estimates": []}
    if a.cls_json and os.path.exists(a.cls_json):
        rows = json.load(open(a.cls_json))["rows"]

        def cls_ms(batch):
            r = [x for x in rows if x["model"].endswith(f"_{a.imgsz}_b{batch}_int8.tflite")]
            return min(x["p50_ms"] for x in r) if r else None      # en hızlı iş parçacığı ayarı
        b8, b1 = cls_ms(8), cls_ms(1)
        print(f"\nKare başına toplam tahmini (sıralı; decode+gray+cand_full+kırpma+sınıflandırma, INT8 {a.imgsz}px, en hızlı iş parçacığı):")
        base = res["decode"][0] + res["gray"][0] + res["cand_full"][0]
        for n in (5, 10, 20):
            for tag, ms, bs in (("b8", b8, 8), ("b1", b1, 1)):
                if ms is None:
                    continue
                total = base + res[f"crops_{n}"][0] + math.ceil(n / bs) * ms
                hz = 1000.0 / total
                summary["estimates"].append({"n_candidates": n, "batch": bs, "total_ms": round(total, 1), "hz": round(hz, 2)})
                print(f"  N={n:2d} aday, {tag}: {total:7.1f} ms  ->  {hz:5.2f} Hz   (hedef: >= 8 Hz = <= 125 ms)")
    with open(os.path.join(a.out, "bench_pipeline.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    print(f"\nyazıldı: {a.out}/bench_pipeline.json")


if __name__ == "__main__":
    main()
