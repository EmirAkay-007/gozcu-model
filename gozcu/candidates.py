"""Referans aday üretici v0: tek kare, morfolojik top-hat / black-hat.

Gökyüzüne karşı küçük ve kontrastlı lekeleri (koyu kuş, açık renkli dron) işaretler.
Bu sürüm E2'de (a) arka plan kırpıntılarını üretmek ve (b) aday üreticinin hangi boyuttaki
hedefleri yakaladığını (recall tavanı) ölçmek için kullanılır. Kart üzerindeki üretici
gökyüzü maskesi eklenmiş hali olacak; parametreler çözünürlüğe göre ölçeklenmelidir
(burada 640x512 Halmstad kareleri için).
"""
from __future__ import annotations
from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class Candidate:
    cx: float
    cy: float
    size: float    # bileşenin max(w, h) değeri, piksel
    score: float   # bileşendeki en yüksek morfolojik yanıt (0-255)


def response_map(gray: np.ndarray, kernels=(15, 31)) -> np.ndarray:
    resp = np.zeros_like(gray)
    for k in kernels:
        se = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
        th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, se)    # gökyüzünden açık
        bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, se)  # gökyüzünden koyu
        resp = np.maximum(resp, np.maximum(th, bh))
    return resp


def find_candidates(gray: np.ndarray, kernels=(15, 31), thr_min: float = 12.0, thr_k: float = 6.0,
                    min_area: int = 2, max_size: int = 64, max_cands: int = 64) -> list[Candidate]:
    """max_size: bundan büyük bileşenler (ufuk çizgisi, ağaç sırası, direk) nokta hedef değildir, atılır.
    640 px genişlikte 64 px; 1080p için çözünürlükle orantılı ölçeklenmeli."""
    resp = response_map(gray, kernels)
    med = float(np.median(resp))
    mad = float(np.median(np.abs(resp.astype(np.float32) - med)))
    thr = max(thr_min, med + thr_k * 1.4826 * mad)
    mask = (resp > thr).astype(np.uint8)
    n, lbl, st, cen = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < min_area or max(w, h) > max_size:
            continue
        sub = resp[y:y + h, x:x + w][lbl[y:y + h, x:x + w] == i]
        out.append(Candidate(float(cen[i, 0]), float(cen[i, 1]), float(max(w, h)), float(sub.max())))
    out.sort(key=lambda c: -c.score)
    return out[:max_cands]
