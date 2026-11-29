"""Aday etrafından kırpıntı alma: eğitim veri seti üretimi ve kart üzerindeki çıkarım için TEK tanım."""
from __future__ import annotations
import cv2
import numpy as np

# Varsayılanlar (E2 v0). Değişirse veri seti yeniden üretilmeli ve kart kodu güncellenmeli.
K_CONTEXT = 4.0   # pencere kenarı = K_CONTEXT x nesne boyu (bağlam payı)
W_MIN = 32        # en küçük pencere (yerel piksel): 5 px'lik kuşa da bağlam kalsın
W_MAX = 256       # en büyük pencere: yakın helikopterlerde gereksiz büyümesin
OUT = 128         # diske yazılan kırpıntı boyu; eğitimde imgsz 64/96/128 buradan küçültülür


def window_side(obj_px: float, k: float = K_CONTEXT, wmin: int = W_MIN, wmax: int = W_MAX) -> int:
    return int(round(min(max(k * float(obj_px), wmin), wmax)))


def crop_window(gray: np.ndarray, cx: float, cy: float, obj_px: float, out: int = OUT, **kw) -> np.ndarray:
    """Gri karede (cx, cy) merkezli kare pencereyi kesip out x out yapar.

    Pencere kare dışına taşarsa DOLGU YAPILMAZ; pencere kare içine kaydırılır ve hedef
    merkezden kayar. Sebep: kenar pikselini çoğaltmak ya da sabit renkle doldurmak yalnızca
    kenardaki adaylarda görülen yapay bir desen üretir; model bunu sınıf ipucu sanabilir.
    """
    H, W = gray.shape[:2]
    w = min(window_side(obj_px, **kw), H, W)
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - w / 2))
    x0 = min(max(x0, 0), W - w); y0 = min(max(y0, 0), H - w)
    patch = gray[y0:y0 + w, x0:x0 + w]
    interp = cv2.INTER_AREA if w > out else cv2.INTER_LINEAR
    return cv2.resize(patch, (out, out), interpolation=interp)
