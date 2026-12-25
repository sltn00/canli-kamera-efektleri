
# Çekirdek katman — kamera efektleri.
# NumPy dizisi alır, NumPy dizisi veya sayı döndürür.

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from src.core import islemler as F


# ====================================================================
# ADIM 2 — yazı ve hız ölçer
# ====================================================================

def yaz(kare: np.ndarray, metin: str, x: int = 10, y: int = 10) -> np.ndarray:
    """Karenin üstüne yazı yazar."""
    im = Image.fromarray(kare)
    ciz = ImageDraw.Draw(im)

    try:
        font = ImageFont.truetype("arialbd.ttf", 20)
    except OSError:
        font = ImageFont.load_default(20)

    ciz.text(
        (x, y),
        metin,
        font=font,
        fill=(255, 212, 59),
        stroke_width=2,
        stroke_fill=(27, 36, 48)
    )

    return np.array(im)


class FpsSayaci:
    """Son 30 karenin zamanına bakarak FPS hesaplar."""

    def __init__(self) -> None:
        self.anlar: deque[float] = deque(maxlen=30)

    def tik(self, an: float) -> float:
        self.anlar.append(an)
        gecen = self.anlar[-1] - self.anlar[0]

        return (len(self.anlar) - 1) / gecen if gecen > 0 else 0.0


# ====================================================================
# ADIM 3 — hareket dedektörü
# ====================================================================

def hazirla(kare: np.ndarray) -> np.ndarray:
    """Görüntüyü gri yapar ve hafif bulanıklaştırır."""
    return F.bulanik(F.gri(kare)[:, :, 0], 3)


def hareket_maskesi(once: np.ndarray, simdi: np.ndarray, esik: int = 15) -> np.ndarray:
    """İki gri kare arasındaki değişen pikselleri bulur."""
    once = once.astype(np.int16)
    simdi = simdi.astype(np.int16)

    fark = np.abs(simdi - once)

    return fark > esik


def hareket_orani(maske: np.ndarray) -> float:
    """Hareket eden piksellerin yüzde oranını hesaplar."""
    return float(maske.mean() * 100)


def hareket_kutusu(maske: np.ndarray, en_az: int = 3):
    """Hareketi çevreleyen dikdörtgeni döndürür."""

    satirlar = np.where(maske.sum(axis=1) >= en_az)[0]
    sutunlar = np.where(maske.sum(axis=0) >= en_az)[0]

    if len(satirlar) == 0 or len(sutunlar) == 0:
        return None

    ust = int(satirlar[0])
    alt = int(satirlar[-1]) 

    sol = int(sutunlar[0])
    sag = int(sutunlar[-1]) 

    return (sol, ust, sag, alt)


def cerceve_ciz(kare: np.ndarray, kutu, renk=(230, 60, 50), k: int = 4) -> np.ndarray:
    """Hareket alanının çevresine dikdörtgen çizer."""
    if kutu is None:
        return kare

    sol, ust, sag, alt = kutu
    sonuc = kare.copy()

    sonuc[ust:ust + k, sol:sag] = renk
    sonuc[max(0, alt - k):alt, sol:sag] = renk
    sonuc[ust:alt, sol:sol + k] = renk
    sonuc[ust:alt, max(0, sag - k):sag] = renk

    return sonuc


@dataclass
class Alarm:
    """Hareket eşiği geçince alarm verir ve bekleme süresine uyar."""

    esik_orani: float = 1.0
    bekleme: float = 2.0
    son: float | None = None

    def guncelle(self, oran: float, an: float) -> bool:

        if oran < self.esik_orani:
            return False

        if self.son is not None and an - self.son < self.bekleme:
            return False

        self.son = an
        return True


# ====================================================================
# ADIM 4 — görünmezlik pelerini
# ====================================================================

def hsv(kare: np.ndarray) -> np.ndarray:
    """RGB görüntüyü HSV renk uzayına dönüştürür."""
    return cv2.cvtColor(kare, cv2.COLOR_RGB2HSV)


def ton_sec(kare: np.ndarray, yari: int = 20) -> int:
    """Görüntünün ortasındaki alanda en sık görülen renk tonunu bulur."""
    y, x = kare.shape[0] // 2, kare.shape[1] // 2

    bolge = hsv(kare[y - yari:y + yari, x - yari:x + yari])

    return int(np.bincount(bolge[:, :, 0].ravel()).argmax())


def renk_maskesi(kare: np.ndarray, ton: int, tolerans: int = 10,
                 en_az_s: int = 90, en_az_v: int = 40) -> np.ndarray:
    """Belirlenen renge uyan pikselleri maskeler."""

    h, s, v = cv2.split(hsv(kare))

    h = h.astype(np.int16)
    fark = np.abs(h - ton)

    fark = np.minimum(fark, 180 - fark)

    maske = (
        (fark <= tolerans) &
        (s >= en_az_s) &
        (v >= en_az_v)
    )

    return maske


def temizle(maske: np.ndarray, boy: int = 5) -> np.ndarray:
    """Maskede oluşan küçük noktaları temizler."""
    m = maske.astype(np.uint8)

    firca = np.ones((boy, boy), np.uint8)

    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, firca)

    return cv2.dilate(m, firca).astype(bool)


def pelerin(kare: np.ndarray, arka_plan: np.ndarray, maske: np.ndarray) -> np.ndarray:
    """Maskelenen bölgeyi arka plan görüntüsüyle değiştirir."""

    sonuc = np.where(
        maske[:, :, None],
        arka_plan,
        kare
    )

    return sonuc.astype(np.uint8)
