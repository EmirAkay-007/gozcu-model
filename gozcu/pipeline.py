"""Algı hattı, tek kare: gökyüzü maskesi -> adaylar -> kırpıntı -> sınıflandırıcı -> takip.

Kartta (board/perception.py) ve laptopta aynı kod çalışır; değişen yalnız sınıflandırıcıdır
(kartta gozcu.classify.LiteRTClassifier). Çıktı, mesaj sözleşmesinin alan adlarını kullanır
(Tk_* izler, G_NTRK), böylece MCU onları olduğu gibi MAVLink'e aktarabilir.
"""
from __future__ import annotations
import time
from typing import Callable
import cv2
import numpy as np

from gozcu.candidates import Candidate, find_candidates
from gozcu.crop import crop_window
from gozcu.sky import sky_mask
from gozcu.track import Camera, Detection, Tracker

MAX_TRACKS_OUT = 3  # sözleşme 3.4: en tehlikeli 3 iz


def find_candidates_half(gray: np.ndarray, sky: np.ndarray | None, max_cands: int) -> list[Candidate]:
    """Adayları yarım çözünürlükte üretir, koordinatları tam kareye geri çevirir.

    Çekirdekler ve max_size da yarıya iner (7, 15 / 32), böylece tam karede (15, 31 / 64) ile aynı
    piksel boyutundaki hedefler yakalanır. Kırpıntılar yine tam kareden alınır; sınıflandırıcının
    girdisi değişmez. Kartta aday üretimini ~3 kat hızlandırır (kart hız raporu, 12 Aralık)."""
    g2 = cv2.resize(gray, (gray.shape[1] // 2, gray.shape[0] // 2), interpolation=cv2.INTER_AREA)
    s2 = None
    if sky is not None:
        s2 = cv2.resize(sky.astype(np.uint8), (g2.shape[1], g2.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    cs = find_candidates(g2, kernels=(7, 15), min_area=1, max_size=32, max_cands=max_cands, sky=s2)
    return [Candidate(c.cx * 2 + 0.5, c.cy * 2 + 0.5, c.size * 2, c.score, c.area * 4) for c in cs]


class Perception:
    def __init__(self, classify: Callable[[list[np.ndarray]], np.ndarray], width: int, height: int,
                 hfov_deg: float = 70.0, use_sky: bool = True, max_cands: int = 64, cand_scale: int = 1):
        """cand_scale: 1 = adaylar tam karede, 2 = yarım çözünürlükte (find_candidates_half)."""
        if cand_scale not in (1, 2):
            raise ValueError("cand_scale 1 ya da 2 olmalı")
        self.classify = classify
        self.cam = Camera(width, height, hfov_deg)
        self.tracker = Tracker(self.cam)
        self.use_sky = use_sky
        self.max_cands = max_cands
        self.cand_scale = cand_scale

    def reset_tracking(self):
        """Tüm izleri sil (ör. kaynak koptuktan sonra; eski izlerin tahmini artık geçersiz)."""
        self.tracker = Tracker(self.cam)

    def step(self, gray: np.ndarray, t: float) -> dict:
        """gray: uint8 tek kanal kare; t: karenin zamanı (s). Dönüş: izler ve aşama süreleri (ms)."""
        ms = {}
        t0 = time.perf_counter()
        sky = sky_mask(gray) if self.use_sky else None
        t1 = time.perf_counter()
        if self.cand_scale == 2:
            cands = find_candidates_half(gray, sky, self.max_cands)
        else:
            cands = find_candidates(gray, sky=sky, max_cands=self.max_cands)
        crops = [crop_window(gray, c.cx, c.cy, max(c.size, 1)) for c in cands]
        t2 = time.perf_counter()
        probs = self.classify(crops)
        t3 = time.perf_counter()
        dets = [Detection(c.cx, c.cy, c.size, p, c.area) for c, p in zip(cands, probs)]
        tracks = self.tracker.update(dets, t)
        reps = [self.tracker.report(tr) for tr in tracks[:MAX_TRACKS_OUT]]
        t4 = time.perf_counter()
        ms["sky"], ms["cand"], ms["cls"], ms["track"] = [(b - a) * 1000 for a, b in ((t0, t1), (t1, t2), (t2, t3), (t3, t4))]
        ms["total"] = (t4 - t0) * 1000
        n_hi = int(sum(1.0 - p[0] >= 0.9 for p in probs))
        return {"tracks": reps, "G_NTRK": len(reps), "n_cand": len(cands), "n_det90": n_hi,
                "n_confirmed": len(tracks), "ms": ms}
