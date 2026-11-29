"""Eğitim ortamı doğrulaması: sürümler, GPU, ve 1 epoch'luk sentetik YOLO-cls duman testi.

Kullanım:  python tools/env_check.py            (GPU varsa GPU'da)
           python tools/env_check.py --cpu      (GPU'suz deneme)
Sentetik veri: 3 sınıf, sınıf başına 64 rastgele 128x128 görüntü (sadece boru hattını sınar,
doğruluk anlamsızdır).
"""
import argparse, os, sys, tempfile, time, platform
import numpy as np, cv2

ap = argparse.ArgumentParser(); ap.add_argument("--cpu", action="store_true")
ap.add_argument("--weights", default="yolo11n-cls.pt", help="yolo11n-cls.pt (indirir) ya da yolo11n-cls.yaml (sıfırdan)")
a = ap.parse_args()

import torch, ultralytics
print(f"python      {platform.python_version()}")
print(f"torch       {torch.__version__}  (CUDA derlemesi: {torch.version.cuda})")
print(f"ultralytics {ultralytics.__version__}")
print(f"opencv      {cv2.__version__}")
cuda = torch.cuda.is_available() and not a.cpu
print(f"CUDA kullanılabilir: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    p = torch.cuda.get_device_properties(0)
    print(f"GPU         {p.name}  {p.total_memory/2**30:.1f} GB  sm_{p.major}{p.minor}")
    x = torch.randn(4096, 4096, device="cuda"); torch.cuda.synchronize(); t = time.time()
    for _ in range(20): y = x @ x
    torch.cuda.synchronize(); print(f"GPU matmul  {20*2*4096**3/(time.time()-t)/1e12:.1f} TFLOP/s (FP32)")

root = tempfile.mkdtemp(prefix="gozcu_smoke_")
rng = np.random.default_rng(0)
for split, n in (("train", 64), ("val", 16)):
    for k, c in enumerate(("dron", "kus", "arka_plan")):
        d = os.path.join(root, split, c); os.makedirs(d)
        for i in range(n):
            img = rng.integers(0, 255, (128, 128, 3), dtype=np.uint8)
            cv2.circle(img, (64, 64), 6 + 6 * k, (255 * (k == 0), 255 * (k == 1), 255 * (k == 2)), -1)
            cv2.imwrite(os.path.join(d, f"{i}.png"), img)
from ultralytics import YOLO
m = YOLO(a.weights)
t = time.time()
r = m.train(data=root, epochs=1, imgsz=96, batch=32, workers=2, device=0 if cuda else "cpu",
            project=os.path.join(root, "runs"), name="smoke", plots=False, verbose=False, amp=cuda)
print(f"\nDUMAN TESTİ TAMAM: 1 epoch {time.time()-t:.1f} s, top1={r.top1:.3f} (anlamsız, sadece akış testi)")
print("geçici klasör:", root)
