"""Algı hattı, tek kare: gökyüzü maskesi -> adaylar -> kırpıntı -> sınıflandırıcı -> takip.

Kartta (board/perception.py) ve laptopta aynı kod çalışır; değişen yalnız sınıflandırıcıdır
(kartta gozcu.classify.LiteRTClassifier). Çıktı, mesaj sözleşmesinin alan adlarını kullanır
(Tk_* izler, G_NTRK), böylece MCU onları olduğu gibi MAVLink'e aktarabilir.
"""
from __future__ import annotations
import time
from typing import Callable
import numpy as np

from gozcu.candidates import find_candidates
from gozcu.crop import crop_window
from gozcu.sky import sky_mask
from gozcu.track import Camera, Detection, Tracker

MAX_TRACKS_OUT = 3  # sözleşme 3.4: en tehlikeli 3 iz


class Perception:
    def __init__(self, classify: Callable[[list[np.ndarray]], np.ndarray], width: int, height: int,
                 hfov_deg: float = 70.0, use_sky: bool = True, max_cands: int = 64):
        self.classify = classify
        self.cam = Camera(width, height, hfov_deg)
        self.tracker = Tracker(self.cam)
        self.use_sky = use_sky
        self.max_cands = max_cands

    def step(self, gray: np.ndarray, t: float) -> dict:
        """gray: uint8 tek kanal kare; t: karenin zamanı (s). Dönüş: izler ve aşama süreleri (ms)."""
        ms = {}
        t0 = time.perf_counter()
        sky = sky_mask(gray) if self.use_sky else None
        t1 = time.perf_counter()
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
