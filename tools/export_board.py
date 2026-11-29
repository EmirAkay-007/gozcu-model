"""E6a: eğitilmiş sınıflandırıcıyı karta götürülecek biçimlere çevirir ve kart test paketini hazırlar.

Laptopta, eğitim ortamından AYRI bir sanal ortamda (.venv-export) çalışır: LiteRT dönüştürücüsü
(litert-torch) PyTorch'u 2.14.1'e sabitlediği için eğitim ortamına kurulmaz.

Üretilenler (--out altında):
  {name}_{imgsz}_b{batch}_int8.tflite   statik INT8 (int8 ağırlık + int8 aktivasyon, giriş/çıkış float32)
  {name}_96_b{1,8}_fp32.tflite           FP32 referans: INT8'in doğruluk kaybı ve kartta INT8/FP32 hız farkı
  {name}_96_fp32.onnx                    ONNX Runtime ile ikinci yol (dinamik batch)
  samples_96.npz                         test bölmesinden sınıf başına eşit örnek: kartta çıktıların
                                         laptoptakiyle birebir aynı olup olmadığını (parity) ölçmek için
  manifest.json                          sınıf sırası, ön işleme, dosya özetleri (sha256), sürümler

64 ve 128 px modeller 96 px'te eğitilmiş ağırlıklardan üretilir: DOĞRULUKLARI ANLAMSIZDIR, yalnızca
kartta giriş boyutunun gecikmeye etkisini ölçmek içindir.

Kullanım
  python tools/export_board.py runs/classify/runs/cls/e3_v0_y11n_96/weights/best.pt --out exports/v0
"""
from __future__ import annotations
import argparse, hashlib, json, os, platform, shutil, time
from datetime import datetime, timezone

import cv2
import numpy as np
import pandas as pd


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def export_one(weights, out_path, seed=0, **kw):
    """Tek bir dönüşüm. Tohum her dönüşümden önce sabitlenir: Ultralytics kalibrasyon görüntülerini
    torch.initial_seed()'den türeyen bir sırayla karıştırır ve nicemleyici aralıkları kayan ortalamayla
    günceller; tohum sabit değilse aynı komut her çalıştırmada farklı bir INT8 model üretir."""
    import random
    import torch
    from ultralytics import YOLO
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    p = YOLO(weights).export(**kw)
    shutil.move(str(p), out_path)
    print(f"  -> {out_path} ({os.path.getsize(out_path) / 1e6:.2f} MB)")
    return out_path


def make_samples(weights, data, n_per_class, seed=0):
    """Test kırpıntılarını Ultralytics'in sınıflandırma ön işlemesinden geçirip uint8 (N,96,96) saklar."""
    from PIL import Image
    from ultralytics import YOLO
    from ultralytics.data.augment import classify_transforms
    names = YOLO(weights).names                    # {0: 'arka_plan', 1: 'dron', ...} alfabetik
    idx = {v: k for k, v in names.items()}
    meta = pd.read_csv(os.path.join(data, "crops.csv"))
    meta = meta[meta.split == "test"]
    pick = pd.concat([g.sample(min(len(g), n_per_class), random_state=seed) for _, g in meta.groupby("cls")])
    tf = classify_transforms(size=96)
    xs = []
    for f in pick.file:
        bgr = cv2.imread(os.path.join(data, f), cv2.IMREAD_COLOR)
        t = tf(Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))).numpy()   # (3,96,96) float 0..1
        assert np.allclose(t[0], t[1]) and np.allclose(t[0], t[2]), "gri kırpıntıda kanallar eşit olmalı"
        xs.append(np.round(t[0] * 255).astype(np.uint8))
    return (np.stack(xs), pick.cls.map(idx).to_numpy().astype(np.int64),
            pick.file.to_numpy(), pick.obj_px.to_numpy().astype(np.float32), names)


def to_input(x_u8: np.ndarray) -> np.ndarray:
    """(N,96,96) uint8 -> (N,3,96,96) float32 0..1. Kartta da birebir bu dönüşüm kullanılır."""
    x = x_u8.astype(np.float32) / 255.0
    return np.repeat(x[:, None], 3, axis=1)


def run_tflite(path, x):
    from ai_edge_litert.interpreter import Interpreter
    it = Interpreter(model_path=path, num_threads=4)
    it.allocate_tensors()
    i, o = it.get_input_details()[0], it.get_output_details()[0]
    out = []
    for k in range(len(x)):
        it.set_tensor(i["index"], x[k:k + 1])
        it.invoke()
        out.append(it.get_tensor(o["index"])[0].copy())
    return np.stack(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("weights")
    ap.add_argument("--data", default="data/crops/halmstad_v0")
    ap.add_argument("--out", default="exports/v0")
    ap.add_argument("--name", default="gozcu_v0")
    ap.add_argument("--sizes", type=int, nargs="+", default=[64, 96, 128])
    ap.add_argument("--batches", type=int, nargs="+", default=[1, 8])
    ap.add_argument("--calib-fraction", type=float, default=0.25, help="val bölmesinin kalibrasyonda kullanılan oranı")
    ap.add_argument("--n-per-class", type=int, default=128)
    ap.add_argument("--seed", type=int, default=0, help="kalibrasyon sırası tohumu (tekrarlanabilirlik)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    common = dict(data=a.data, fraction=a.calib_fraction, seed=a.seed)

    files = []
    for s in a.sizes:
        for b in a.batches:
            print(f"[INT8] imgsz={s} batch={b}")
            files.append(export_one(a.weights, os.path.join(a.out, f"{a.name}_{s}_b{b}_int8.tflite"),
                                    format="litert", quantize=8, imgsz=s, batch=b, **common))
    for b in a.batches:
        print(f"[FP32] imgsz=96 batch={b} (LiteRT)")
        files.append(export_one(a.weights, os.path.join(a.out, f"{a.name}_96_b{b}_fp32.tflite"),
                                format="litert", imgsz=96, batch=b, seed=a.seed))
    print("[FP32] imgsz=96 dinamik batch (ONNX)")
    files.append(export_one(a.weights, os.path.join(a.out, f"{a.name}_96_fp32.onnx"),
                            format="onnx", imgsz=96, dynamic=True, simplify=True, seed=a.seed))

    print("[ÖRNEKLER] test bölmesinden parity paketi")
    x_u8, y, fnames, obj_px, names = make_samples(a.weights, a.data, a.n_per_class)
    x = to_input(x_u8)
    ref = {}
    for tag in ("int8", "fp32"):
        p = run_tflite(os.path.join(a.out, f"{a.name}_96_b1_{tag}.tflite"), x)
        ref[tag] = p
        print(f"  {tag}: örnek doğruluğu {np.mean(p.argmax(1) == y):.3f}")
    agree = np.mean(ref["int8"].argmax(1) == ref["fp32"].argmax(1))
    print(f"  INT8 ile FP32 aynı sınıfı seçme oranı: {agree:.3f}   "
          f"olasılık farkı ortalama {np.abs(ref['int8'] - ref['fp32']).mean():.4f}")
    np.savez_compressed(os.path.join(a.out, "samples_96.npz"), x_u8=x_u8, y=y, files=fnames, obj_px=obj_px,
                        ref_int8=ref["int8"], ref_fp32=ref["fp32"])
    files.append(os.path.join(a.out, "samples_96.npz"))

    from importlib.metadata import version, PackageNotFoundError

    def ver(pkg):
        try:
            return version(pkg)
        except PackageNotFoundError:
            return "?"
    man = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_weights": os.path.abspath(a.weights),
        "class_names": [names[k] for k in sorted(names)],
        "input": "float32 NCHW [batch,3,S,S], 0..1; gri kırpıntı 3 kanala kopyalanır; normalizasyon yok",
        "output": "float32 [batch,4] softmax olasılıkları, sınıf sırası class_names",
        "samples": "samples_96.npz: x_u8 (N,96,96) uint8 -> /255 ve 3 kanala kopyala; y = sınıf indisi",
        "note": "64 ve 128 px modellerin doğruluğu anlamsızdır (96 px eğitim); yalnızca gecikme ölçümü içindir",
        "versions": {p: ver(p) for p in ("ultralytics", "torch", "litert-torch", "ai-edge-litert",
                                          "ai-edge-quantizer", "onnx", "onnxruntime")} | {"python": platform.python_version()},
        "files": {os.path.basename(f): {"bytes": os.path.getsize(f), "sha256": sha256(f)} for f in files},
    }
    with open(os.path.join(a.out, "manifest.json"), "w") as f:
        json.dump(man, f, indent=2, ensure_ascii=False)
    print(f"\nTamam: {len(files)} dosya + manifest.json -> {a.out}  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
