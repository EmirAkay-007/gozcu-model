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
    area: int = 0  # bileşenin piksel sayısı; takipte τ için daha pürüzsüz boy ölçüsü (sqrt(area))


def response_map(gray: np.ndarray, kernels=(15, 31)) -> np.ndarray:
    resp = np.zeros_like(gray)
    for k in kernels:
        se = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
        th = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, se)    # gökyüzünden açık
        bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, se)  # gökyüzünden koyu
        resp = np.maximum(resp, np.maximum(th, bh))
    return resp


def _hist_median(values: np.ndarray, counts: np.ndarray) -> float:
    """Değerleri artan sırada verilmiş bir histogramın medyanı; np.median ile birebir aynı sonuç
    (çift sayıda elemanda ortadaki iki değerin ortalaması)."""
    n = int(counts.sum())
    cum = np.cumsum(counts)
    lo = values[np.searchsorted(cum, (n + 1) // 2)]          # 1-tabanlı (n+1)//2. eleman
    if n % 2:
        return float(lo)
    hi = values[np.searchsorted(cum, n // 2 + 1)]
    return (float(lo) + float(hi)) / 2.0


def robust_threshold(resp: np.ndarray, thr_min: float, thr_k: float) -> float:
    """max(thr_min, medyan + k * 1.4826 * MAD). 8 bitlik yanıt haritasında 256 kutulu histogramla
    hesaplanır: 1080p'de np.median'a göre ~20 kat hızlı, sonuç birebir aynı."""
    counts = np.bincount(resp.ravel(), minlength=256)
    vals = np.arange(256, dtype=np.float64)
    med = _hist_median(vals, counts)
    dist = np.abs(vals.astype(np.float32) - np.float32(med)).astype(np.float64)
    order = np.argsort(dist, kind="stable")
    mad = _hist_median(dist[order], counts[order])
    return max(thr_min, med + thr_k * 1.4826 * mad)


def find_candidates(gray: np.ndarray, kernels=(15, 31), thr_min: float = 12.0, thr_k: float = 6.0,
                    min_area: int = 2, max_size: int = 64, max_cands: int = 64,
                    sky: np.ndarray | None = None) -> list[Candidate]:
    """max_size: bundan büyük bileşenler (ufuk çizgisi, ağaç sırası, direk) nokta hedef değildir, atılır.
    640 px genişlikte 64 px; 1080p için çözünürlükle orantılı ölçeklenmeli.

    sky: gozcu.sky.sky_mask çıktısı (True = gökyüzü) ya da None. Verilirse adaylar yalnız gökyüzünden
    seçilir ve eşik yalnız gökyüzü piksellerinin istatistiğinden hesaplanır; yerdeki dokunun yüksek
    yanıtı eşiği yukarı itip gökteki küçük hedefleri bastırmasın diye. None: eski davranış, birebir."""
    resp = response_map(gray, kernels)
    if sky is None:
        thr = robust_threshold(resp, thr_min, thr_k)
        mask = (resp > thr).astype(np.uint8)
    else:
        if not sky.any():
            return []
        thr = robust_threshold(resp[sky], thr_min, thr_k)
        mask = ((resp > thr) & sky).astype(np.uint8)
    n, lbl, st, cen = cv2.connectedComponentsWithStats(mask, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < min_area or max(w, h) > max_size:
            continue
        sub = resp[y:y + h, x:x + w][lbl[y:y + h, x:x + w] == i]
        out.append(Candidate(float(cen[i, 0]), float(cen[i, 1]), float(max(w, h)), float(sub.max()), int(area)))
    out.sort(key=lambda c: -c.score)
    return out[:max_cands]
