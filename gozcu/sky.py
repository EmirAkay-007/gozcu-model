"""Gökyüzü maskesi: aday üretimini ufkun üstüyle sınırlar.

Neden: Telefon kliplerinde (İstanbul, 11 Aralık) aday üretecinin en kontrastlı 64 noktası çoğunlukla
binalardan, ağaçlardan ve ufuk çizgisinden geliyordu. Hem yanlış alarm üretiyorlardı hem de tavanı
doldurup gerçek bir martıyı (141551, 78. sıra) sınıflandırıcıya hiç ulaştırmıyorlardı.

Yöntem (gri tonlu kare, renk kullanılmaz; kapalı havada gök mavi değil griydi):
  1. Kare ~160 px genişliğe küçültülür. Bu ölçekte nokta hedefler kaybolur, maskeyi bozamazlar.
  2. Yer = (Otsu eşiğinin altında koyu VE dokulu) YA DA (çok dokulu). İkinci koşul parlak bina
     cephelerini yakalar; bulut kenarları da bu koşula takılabilir ama 4. adımda geri kazanılır.
  3. Gökyüzü = yer olmayan ve görüntünün ÜST kenarına bağlı bölge. Yerdeki parlak bir duvar, üst
     kenara yer bölgesinin içinden bağlanamadığı için gökyüzü sayılmaz.
  4. Gökyüzünün içinde kalan, alt/sol/sağ kenara değmeyen delikler (bulut kenarı, koyu bulut
     lekesi) gökyüzüne katılır.
  5. Maske birkaç piksel genişletilir: ufkun hemen üstündeki hedef kesilmesin.

Bilinen sınırlar (v1 kapsamı):
  - Ufkun altındaki, yer arka planındaki hedefler aranmaz. Sınıflandırıcı da ağırlıkla gökyüzü
    arka planında eğitildi.
  - Çok sık ağaç sırası küçük ölçekte pürüzsüz görünebilir ve gökyüzü sayılabilir; bu hedef kaçırmaz,
    yalnız aday sayısını artırır.
  - Gökyüzünün üst kenara değdiği varsayılır (düz uçuş, ileri bakan kamera). Büyük yatışta ufuk
    döner; o durum için maske yatış açısıyla döndürülmelidir (yapılmadı).
"""
from __future__ import annotations
import cv2
import numpy as np


def sky_mask(gray: np.ndarray, width: int = 160, tex_thr: float = 12.0, tex_hi: float = 24.0,
             grow: int = 2) -> np.ndarray:
    """gray: tek kanallı uint8 kare. Dönüş: kareyle aynı boyutta bool maske (True = gökyüzü).

    tex_thr, tex_hi: küçültülmüş karede 5x5 yerel standart sapma eşikleri (gri seviye).
    grow: küçük ölçekte genişletme, piksel (160 px genişlikte 2 px = 1280 px karede 16 px).
    """
    H, W = gray.shape[:2]
    h = max(1, int(round(H * width / W)))
    s = cv2.resize(gray, (width, h), interpolation=cv2.INTER_AREA)
    f = s.astype(np.float32)
    mu = cv2.blur(f, (5, 5))
    sd = np.sqrt(np.maximum(cv2.blur(f * f, (5, 5)) - mu * mu, 0.0))
    b = cv2.GaussianBlur(s, (5, 5), 0)
    t, _ = cv2.threshold(b, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    ground = ((b < t) & (sd >= tex_thr)) | (sd >= tex_hi)
    cand = (~ground).astype(np.uint8)
    _, lab = cv2.connectedComponents(cand, connectivity=4)
    top = np.unique(lab[0][cand[0] > 0])
    sky = np.isin(lab, top[top > 0])

    inv = (~sky).astype(np.uint8)
    _, lab2 = cv2.connectedComponents(inv, connectivity=4)
    edge = np.unique(np.concatenate([lab2[-1], lab2[:, 0], lab2[:, -1]]))
    sky |= (inv > 0) & ~np.isin(lab2, edge)

    if grow:
        k = np.ones((2 * grow + 1, 2 * grow + 1), np.uint8)
        sky = cv2.dilate(sky.astype(np.uint8), k) > 0
    return cv2.resize(sky.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
