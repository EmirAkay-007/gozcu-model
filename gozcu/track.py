"""Çoklu hedef takibi: sınıflandırıcının kare başına tespitlerini kimlikli izlere çevirir.

Neden: Tek karelik işaretlerin çoğu bulut boşluğu ve silüet; gerçek hedef ardışık karelerde görünür.
Takip, birkaç karede tutarlı görülen işareti "onaylı iz" yapar ve mesaj sözleşmesinin iz alanlarını
(Tk_*) üretir: kimlik, sınıf, güven, açılar, açısal hız, piksel boyu ve çarpışmaya kalan süre τ.

Yöntem
  - Koordinat: piksel -> açı (derece). az = atan((u - cx) / fx), el = atan((cy - v) / fy);
    sağ ve yukarı artı (sözleşme 3.4). fx, kameranın yatay görüş açısından (HFOV) gelir.
  - Hareket: sabit hızlı Kalman, durum [az, el, az_hızı, el_hızı].
  - Eşleştirme: Mahalanobis uzaklığına göre açgözlü en yakın komşu, 2 serbestlik %99 kapısı;
    boyutu iki kattan fazla değişen tespit aynı ize bağlanmaz.
  - Doğum/sürme: yeni iz yalnız p_hedef >= 0.9 tespitten doğar, var olan iz p_hedef >= 0.5 ile sürer.
    Yeni izin hızı bilinmediğinden kapısı geniştir; düşük güvenli işaretlerden iz doğsaydı, kapıya
    tesadüfen düşen ikinci bir işaret onu 2/3 kuralıyla onaylatırdı (sentetik testte görüldü).
  - Yaşam: son 3 karenin 2'sinde görülen iz onaylanır; arka arkaya 3 kare görülmezse silinir.
  - Yeni izin hız belirsizliği 5 derece/s (1280 px, 70 derecede kapı ~28 px). Gerekçe: çarpışma rotasındaki
    hedefin görüş hattı açısal hızı ~0'dır; görüntüde hızla geçen hedef tehdit değildir. Kapı dar
    tutulmazsa rastgele işaretler 2/3 kuralını tesadüfen tutturur. İz oturunca Kalman kapıyı açar.
  - Sınıf: iz boyunca sınıf olasılıklarının ortalaması.
  - τ: hedefin görüntüde büyüme hızından. Son 1.5 s'deki ölçek s = sqrt(leke alanı) (tam sayı max(w, h)'den
    daha pürüzsüz); k = d ln(s)/dt, Theil-Sen eğimiyle (tüm nokta çiftlerinin eğimlerinin medyanı; lekelerin
    birleşmesinden doğan sıçramalara dayanıklı). τ = 1/k, ancak pencerenin son üçte birindeki ölçek ilk
    üçte birdekinden en az %10 büyükse (aksi halde gürültü).
      -1 = yaklaşmıyor, -2 = bilinmiyor (iz 1.5 s'den genç, ölçüm az ya da hedef < 10 px; tek kameralı τ bu
      boyutta güvenilir değil). -2 sözleşme v2 önerisidir (11 Aralık kararı).
    Neden bu kadar sıkı: telefon kliplerinde ilk sürüm (tam sayı boy, düz doğru, 1 s, 6 px) yaklaşan hiçbir
    hedef yokken karelerin %25-84'ünde τ < 15 s üretti; 7 <-> 8 px'lik tek piksel oynaması %14 "büyüme"ydi.
    Büyüme şartı 12 Aralık'ta %20'den %10'a indi: üçte birlerin ortaları ~1 s arayla olduğundan sabit hızla
    yaklaşan hedef o sürede ~1/τ büyür; %20 şartı τ'yu ancak gerçek τ ~5 s'ye inince raporluyordu (MCU'nun
    τ <= 10 s'de öneri kuralı fiilen ~5 s'ydi). %10 ile ~10,7 s'de başlar. Halmstad + telefon klipleri
    taramasında (tools/find_demo_clips.py, 291 video) öneri üreten klip 123 -> 148; telefon kliplerindeki
    çatı/bina kaynaklı yanlış öneriler iki eşikte de vardı (sebep gökyüzü maskesi, eşik değil).
  - Tk_RATE: görüş hattının açısal hızı (|az_hızı, el_hızı|), derece/s. v1'de uçağın kendi dönüşü
    ÇIKARILMAZ (HITL masasında kamera sabit); v2'de otopilotun ATTITUDE verisiyle çıkarılacak.

Saf numpy; kartta da aynı kodla çalışır.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
import numpy as np

# sınıflandırıcı sırası -> sözleşme kodu (0 bilinmeyen, 1 uçak, 2 dron, 3 kuş)
CLS_ORDER = ["arka_plan", "dron", "hava_araci", "kus"]
CLS_TO_CONTRACT = {"hava_araci": 1, "dron": 2, "kus": 3}
TAU_NOT_CLOSING = -1.0
TAU_UNKNOWN = -2.0


@dataclass
class Camera:
    width: int
    height: int
    hfov_deg: float = 70.0  # laptop kamerası ölçülene kadar varsayılan (doğrulanmalı)

    @property
    def fx(self) -> float:
        return (self.width / 2) / math.tan(math.radians(self.hfov_deg) / 2)

    def to_angles(self, u: float, v: float) -> tuple[float, float]:
        f = self.fx  # kare piksel varsayımı: fy = fx
        az = math.degrees(math.atan((u - self.width / 2) / f))
        el = math.degrees(math.atan((self.height / 2 - v) / f))
        return az, el

    def to_pixels(self, az: float, el: float) -> tuple[float, float]:
        f = self.fx
        return self.width / 2 + f * math.tan(math.radians(az)), self.height / 2 - f * math.tan(math.radians(el))


@dataclass
class Detection:
    cx: float
    cy: float
    size: float              # piksel, aday bileşeninin max(w, h)
    probs: np.ndarray        # CLS_ORDER sırasında 4 olasılık
    area: int = 0            # leke alanı, piksel; 0 ise ölçek olarak size kullanılır

    @property
    def scale(self) -> float:
        return math.sqrt(self.area) if self.area > 0 else self.size

    @property
    def p_target(self) -> float:
        return 1.0 - float(self.probs[0])


@dataclass
class Track:
    id: int
    x: np.ndarray            # [az, el, vaz, vel]
    P: np.ndarray
    t_last: float
    t_first: float
    hits: list = field(default_factory=list)     # son karelerde görüldü mü (True/False)
    misses: int = 0
    confirmed: bool = False
    sizes: list = field(default_factory=list)    # (t, boyut)
    prob_sum: np.ndarray = field(default_factory=lambda: np.zeros(4))
    n_det: int = 0
    last_det: Detection | None = None


class Tracker:
    def __init__(self, cam: Camera, confirm_m: int = 2, confirm_n: int = 3, max_miss: int = 3,
                 meas_px: float = 2.0, accel_dps2: float = 20.0, init_vel_dps: float = 5.0,
                 gate_chi2: float = 9.21, tau_window_s: float = 1.5, tau_min_px: float = 10.0,
                 tau_min_pts: int = 6, min_growth: float = 1.10, birth_p: float = 0.9, keep_p: float = 0.5,
                 size_ratio: float = 2.0):
        self.cam = cam
        self.m, self.n, self.max_miss = confirm_m, confirm_n, max_miss
        deg_per_px = cam.hfov_deg / cam.width
        self.R = np.eye(2) * (meas_px * deg_per_px) ** 2
        self.q = accel_dps2 ** 2
        self.v0 = init_vel_dps ** 2
        self.gate = gate_chi2
        self.tau_window, self.tau_min_px, self.tau_min_pts = tau_window_s, tau_min_px, tau_min_pts
        self.min_growth = min_growth
        self.birth_p, self.keep_p, self.size_ratio = birth_p, keep_p, size_ratio
        self.tracks: list[Track] = []
        self._next_id = 1

    # --- Kalman -----------------------------------------------------------------------------
    def _predict(self, tr: Track, t: float):
        dt = max(t - tr.t_last, 1e-3)
        F = np.eye(4); F[0, 2] = F[1, 3] = dt
        G = np.array([[dt * dt / 2, 0], [0, dt * dt / 2], [dt, 0], [0, dt]])
        x = F @ tr.x
        P = F @ tr.P @ F.T + G @ G.T * self.q
        return x, P

    @staticmethod
    def _innov(x, P, R, z):
        H = np.zeros((2, 4)); H[0, 0] = H[1, 1] = 1
        y = z - H @ x
        S = H @ P @ H.T + R
        return y, S, H

    # --- ana adım ---------------------------------------------------------------------------
    def update(self, dets: list[Detection], t: float) -> list[Track]:
        """t: karenin zamanı, saniye (kamera zaman damgası). Dönüş: onaylı izler, tehlikeye göre sıralı."""
        dets = [d for d in dets if d.p_target >= self.keep_p]
        preds = [self._predict(tr, t) for tr in self.tracks]
        zs = [np.array(self.cam.to_angles(d.cx, d.cy)) for d in dets]

        pairs = []
        for i, (x, P) in enumerate(preds):
            prev = self.tracks[i].last_det.size if self.tracks[i].last_det else None
            for j, z in enumerate(zs):
                if prev and not (1 / self.size_ratio <= max(dets[j].size, 1) / max(prev, 1) <= self.size_ratio):
                    continue
                y, S, _ = self._innov(x, P, self.R, z)
                d2 = float(y @ np.linalg.solve(S, y))
                if d2 <= self.gate:
                    pairs.append((d2, i, j))
        pairs.sort()
        used_t, used_d = set(), set()
        for d2, i, j in pairs:
            if i in used_t or j in used_d:
                continue
            used_t.add(i); used_d.add(j)
            tr = self.tracks[i]; x, P = preds[i]
            y, S, H = self._innov(x, P, self.R, zs[j])
            K = P @ H.T @ np.linalg.inv(S)
            tr.x = x + K @ y
            tr.P = (np.eye(4) - K @ H) @ P
            tr.t_last = t
            self._hit(tr, dets[j], t)

        for i, tr in enumerate(self.tracks):
            if i not in used_t:
                tr.x, tr.P = preds[i]          # kayıp karede tahminle sürer
                tr.t_last = t
                tr.hits.append(False); tr.hits = tr.hits[-self.n:]
                tr.misses += 1
        self.tracks = [tr for tr in self.tracks if tr.misses < self.max_miss]

        for j, d in enumerate(dets):
            if j in used_d or d.p_target < self.birth_p:
                continue
            az, el = zs[j]
            P = np.diag([self.R[0, 0], self.R[1, 1], self.v0, self.v0])
            tr = Track(self._next_id, np.array([az, el, 0.0, 0.0]), P, t, t)
            self._next_id += 1
            self._hit(tr, d, t)
            self.tracks.append(tr)

        out = [tr for tr in self.tracks if tr.confirmed]
        out.sort(key=self._danger_key)
        return out

    def _hit(self, tr: Track, d: Detection, t: float):
        tr.hits.append(True); tr.hits = tr.hits[-self.n:]
        tr.misses = 0
        tr.sizes.append((t, d.size, d.scale))
        tr.sizes = [e for e in tr.sizes if t - e[0] <= self.tau_window + 1e-6]
        tr.prob_sum += d.probs; tr.n_det += 1
        tr.last_det = d
        if not tr.confirmed and sum(tr.hits) >= self.m:
            tr.confirmed = True

    # --- çıktılar ---------------------------------------------------------------------------
    def tau(self, tr: Track) -> float:
        if len(tr.sizes) < self.tau_min_pts or tr.t_last - tr.t_first < self.tau_window * 0.8:
            return TAU_UNKNOWN
        ts = np.array([e[0] for e in tr.sizes])
        px = np.array([e[1] for e in tr.sizes], dtype=float)
        sc = np.array([e[2] for e in tr.sizes], dtype=float)
        if np.median(px) < self.tau_min_px:
            return TAU_UNKNOWN
        ls = np.log(np.maximum(sc, 1e-3))
        i, j = np.triu_indices(len(ts), 1)
        dt = ts[j] - ts[i]
        ok = dt > 1e-6
        k = float(np.median((ls[j] - ls[i])[ok] / dt[ok]))      # Theil-Sen: d ln(s) / dt
        third = max(len(sc) // 3, 1)
        grew = np.median(sc[-third:]) >= self.min_growth * np.median(sc[:third])
        return float(min(1.0 / k, 99.0)) if (k > 0 and grew) else TAU_NOT_CLOSING

    def rate(self, tr: Track) -> float:
        return float(math.hypot(tr.x[2], tr.x[3]))

    def cls(self, tr: Track) -> tuple[int, float]:
        p = tr.prob_sum / max(tr.n_det, 1)
        k = int(np.argmax(p[1:])) + 1        # arka_plan hariç en olası hedef sınıfı
        return CLS_TO_CONTRACT[CLS_ORDER[k]], float(p[k])

    def _danger_key(self, tr: Track):
        tau = self.tau(tr)
        closing = tau > 0
        size = tr.last_det.size if tr.last_det else 0.0
        # önce yaklaşanlar (τ küçükten büyüğe), sonra açısal hızı küçük olanlar (sabit kerteriz), sonra büyükler
        return (0 if closing else 1, tau if closing else 0.0, self.rate(tr), -size)

    def report(self, tr: Track) -> dict:
        """Sözleşmedeki Tk_* alanları."""
        c, conf = self.cls(tr)
        return {"Tk_ID": tr.id, "Tk_CLS": c, "Tk_CONF": round(conf, 3),
                "Tk_AZ": round(float(tr.x[0]), 2), "Tk_EL": round(float(tr.x[1]), 2),
                "Tk_RATE": round(self.rate(tr), 2),
                "Tk_PX": round(float(tr.last_det.size if tr.last_det else 0.0), 1),
                "Tk_TAU": round(self.tau(tr), 2)}
