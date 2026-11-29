"""UNO Q: sınıflandırıcı gecikmesi ve doğruluk eşliği (parity) ölçümü.

Her model dosyası için (LiteRT .tflite ve ONNX .onnx), 1, 2 ve 4 iş parçacığıyla:
  - ısınma çağrılarından sonra --iters kez çağırır; çağrı başına p50 / p95 / ortalama ms,
    kırpıntı başına ms (batch'e bölünmüş) raporlar
  - ölçüm öncesi ve sonrası en yüksek SoC sıcaklığını yazar (ısıl kısma var mı?)
Eşlik: 96 px b1 modelleri samples_96.npz üzerindeki bütün örneklerde çalıştırır; laptopta aynı
dosyadan alınmış referans olasılıklarla karşılaştırır (aynı sınıfı seçme oranı, en büyük fark) ve
doğruluğu raporlar. Kart ile laptop farklı sonuç veriyorsa sorun çalışma zamanındadır, modelde değil.

Kullanım (repo kökünden, .venv-board aktifken)
  python board/bench_cls.py --models models/v0 --out results/deneme
"""
from __future__ import annotations
import argparse, glob, json, os, re, time
import numpy as np


def soc_temp_c() -> float | None:
    temps = []
    for z in glob.glob("/sys/class/thermal/thermal_zone*/temp"):
        try:
            temps.append(int(open(z).read().strip()) / 1000.0)
        except Exception:
            pass
    return max(temps) if temps else None


def to_input(x_u8: np.ndarray) -> np.ndarray:
    """(N,S,S) uint8 -> (N,3,S,S) float32 0..1 (laptoptaki export_board.py ile birebir aynı)."""
    x = x_u8.astype(np.float32) / 255.0
    return np.repeat(x[:, None], 3, axis=1)


class LiteRTModel:
    def __init__(self, path, threads):
        from ai_edge_litert.interpreter import Interpreter
        self.it = Interpreter(model_path=path, num_threads=threads)   # varsayılan: XNNPACK (CPU)
        self.it.allocate_tensors()
        self.i = self.it.get_input_details()[0]
        self.o = self.it.get_output_details()[0]
        self.shape = tuple(int(v) for v in self.i["shape"])

    def __call__(self, x):
        self.it.set_tensor(self.i["index"], x)
        self.it.invoke()
        return self.it.get_tensor(self.o["index"])


class OnnxModel:
    def __init__(self, path, threads, batch, size):
        import onnxruntime as ort
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        so.inter_op_num_threads = 1
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.s = ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])
        self.name = self.s.get_inputs()[0].name
        self.shape = (batch, 3, size, size)

    def __call__(self, x):
        return self.s.run(None, {self.name: x})[0]


def make_batch(shape, samples):
    b, _, s, _ = shape
    if samples is not None and s == 96:
        x = to_input(samples["x_u8"][:b])
    else:  # gecikme içeriğe bağlı değildir; 64/128 için gerçekçi gri doku yeterli
        rng = np.random.default_rng(0)
        x = np.clip(rng.normal(0.55, 0.05, (b, 1, s, s)), 0, 1).astype(np.float32).repeat(3, axis=1)
    return np.ascontiguousarray(x, dtype=np.float32)


def time_model(m, x, warmup, iters):
    for _ in range(warmup):
        m(x)
    ts = []
    for _ in range(iters):
        t = time.perf_counter()
        m(x)
        ts.append((time.perf_counter() - t) * 1000.0)
    ts = np.array(ts)
    return float(np.percentile(ts, 50)), float(np.percentile(ts, 95)), float(ts.mean())


def parity(m, samples, ref):
    x = to_input(samples["x_u8"])
    p = np.concatenate([m(x[k:k + 1]) for k in range(len(x))])
    y = samples["y"]
    return {"n": int(len(x)), "accuracy": float(np.mean(p.argmax(1) == y)),
            "same_class_as_laptop": float(np.mean(p.argmax(1) == ref.argmax(1))),
            "max_abs_prob_diff": float(np.abs(p - ref).max())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="models/v0")
    ap.add_argument("--out", default="results/bench")
    ap.add_argument("--threads", type=int, nargs="+", default=[1, 2, 4])
    ap.add_argument("--warmup", type=int, default=20)
    ap.add_argument("--iters", type=int, default=200)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sp = os.path.join(a.models, "samples_96.npz")
    samples = dict(np.load(sp, allow_pickle=True)) if os.path.exists(sp) else None
    files = sorted(glob.glob(os.path.join(a.models, "*.tflite")) + glob.glob(os.path.join(a.models, "*.onnx")))
    if not files:
        raise SystemExit(f"{a.models} içinde model yok. 'gh release download' adımını kontrol et.")

    rows, par = [], {}
    print(f"{'model':34s} {'thr':>3s} {'batch':>5s} {'p50 ms':>8s} {'p95 ms':>8s} {'ms/kırpıntı':>11s} {'°C önce→sonra':>14s}")
    for f in files:
        name = os.path.basename(f)
        if f.endswith(".onnx"):
            size = int(re.search(r"_(\d+)_fp32\.onnx$", name).group(1))
            variants = [(t, b) for t in a.threads for b in (1, 8)]
        else:
            variants = [(t, None) for t in a.threads]
        for t, b in variants:
            m = OnnxModel(f, t, b, size) if f.endswith(".onnx") else LiteRTModel(f, t)
            x = make_batch(m.shape, samples)
            t0 = soc_temp_c()
            p50, p95, mean = time_model(m, x, a.warmup, a.iters)
            t1 = soc_temp_c()
            bsz = m.shape[0]
            rows.append(dict(model=name, threads=t, batch=bsz, imgsz=m.shape[2], p50_ms=round(p50, 3),
                             p95_ms=round(p95, 3), mean_ms=round(mean, 3), ms_per_crop=round(p50 / bsz, 3),
                             temp_before_c=t0, temp_after_c=t1))
            tt = f"{t0:.0f}→{t1:.0f}" if t0 is not None and t1 is not None else "-"
            print(f"{name:34s} {t:3d} {bsz:5d} {p50:8.2f} {p95:8.2f} {p50 / bsz:11.2f} {tt:>14s}", flush=True)
            if samples is not None and name.endswith("_96_b1_int8.tflite") and t == max(a.threads):
                par["int8"] = parity(m, samples, samples["ref_int8"])
            if samples is not None and name.endswith("_96_b1_fp32.tflite") and t == max(a.threads):
                par["fp32"] = parity(m, samples, samples["ref_fp32"])

    print("\nEşlik (kart çıktısı laptop çıktısıyla aynı mı?):")
    for k, v in par.items():
        print(f"  {k}: doğruluk={v['accuracy']:.3f}  laptopla aynı sınıf={v['same_class_as_laptop']:.3f}  "
              f"en büyük olasılık farkı={v['max_abs_prob_diff']:.4f}  (n={v['n']})")
    with open(os.path.join(a.out, "bench_cls.json"), "w") as fh:
        json.dump({"rows": rows, "parity": par}, fh, indent=2)
    print(f"\nyazıldı: {a.out}/bench_cls.json")


if __name__ == "__main__":
    main()
