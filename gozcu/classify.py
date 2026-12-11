"""Kırpıntı sınıflandırıcısı: ön işleme ve LiteRT çalıştırıcı (kartta kullanılan yol).

Ön işleme eğitimle birebir aynıdır. Eğitimde kırpıntılar 128x128 gri saklandı (gozcu.crop), Ultralytics
de onları 96 px'e küçülttü (classify_transforms: PIL bilinear + merkez kırpma). Pillow'un BILINEAR
küçültmesi bunu piksel piksel aynı üretir (en büyük fark 0; 11 Aralık ölçümü). OpenCV ile küçültmek
küçük farklar doğuruyordu ve test kırpıntılarında tahminlerin %1.4'ünü değiştiriyordu.

Model girişi: float32 (N, 3, 96, 96), 0..1, gri kanal üç kez kopyalanır, normalizasyon yok.
Model çıkışı: 4 sınıf softmax, sıra: arka_plan, dron, hava_araci, kus.
"""
from __future__ import annotations
import numpy as np
from PIL import Image

CLASSES = ["arka_plan", "dron", "hava_araci", "kus"]
IMGSZ = 96


def to_model_input(crops128: list[np.ndarray], imgsz: int = IMGSZ) -> np.ndarray:
    """128x128 uint8 gri kırpıntılar -> (N, 3, imgsz, imgsz) float32."""
    x = np.empty((len(crops128), 3, imgsz, imgsz), np.float32)
    for k, c in enumerate(crops128):
        g = np.asarray(Image.fromarray(c).resize((imgsz, imgsz), Image.BILINEAR), dtype=np.float32) / 255.0
        x[k] = g
    return x


class LiteRTClassifier:
    """Sabit batch'li .tflite modeli (ör. b8) parçalar hâlinde çalıştırır; eksik son parçayı sıfırla doldurur."""

    def __init__(self, model_path: str, threads: int = 4):
        from ai_edge_litert.interpreter import Interpreter
        self.it = Interpreter(model_path=model_path, num_threads=threads)
        self.it.allocate_tensors()
        self.inp = self.it.get_input_details()[0]
        self.out = self.it.get_output_details()[0]
        self.batch = int(self.inp["shape"][0])
        self.imgsz = int(self.inp["shape"][2])

    def __call__(self, crops128: list[np.ndarray]) -> np.ndarray:
        if not crops128:
            return np.zeros((0, len(CLASSES)), np.float32)
        x = to_model_input(crops128, self.imgsz)
        res = []
        for k in range(0, len(x), self.batch):
            b = x[k:k + self.batch]
            n = len(b)
            if n < self.batch:
                b = np.concatenate([b, np.zeros((self.batch - n,) + b.shape[1:], np.float32)])
            self.it.set_tensor(self.inp["index"], b)
            self.it.invoke()
            res.append(self.it.get_tensor(self.out["index"])[:n].copy())
        return np.concatenate(res)
