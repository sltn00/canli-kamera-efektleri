# ADIM 5 — kendi efektin. Tek kural: kare alır, AYNI BOYUTTA kare döndürür (uint8).
# t = program başlayalı geçen saniye; zamanla değişen efektler için.
from __future__ import annotations

import numpy as np


def popart(kare: np.ndarray, t: float) -> np.ndarray:
    """Örnek: kareyi küçült, dört köşeye farklı renk sırasıyla koy."""
    k = kare[::2, ::2]
    ust = np.hstack([k, 255 - k])
    alt = np.hstack([k[:, :, [1, 2, 0]], k[:, :, [2, 0, 1]]])
    return np.vstack([ust, alt])


def dalga(kare: np.ndarray, t: float) -> np.ndarray:
    """Goruntuyu zamanla degisen dalga efektiyle bozar."""
    sonuc = kare.copy()
    yukseklik, genislik = kare.shape[:2]

    genlik = 12
    dalga_boyu = 40
    hiz = 3

    for y in range(yukseklik):
        kayma = int(
            genlik * np.sin(2 * np.pi * y / dalga_boyu + t * hiz)
        )
        sonuc[y] = np.roll(kare[y], kayma, axis=0)

    return sonuc.astype(np.uint8)


# Yeni efektini yazınca buraya ekle: "isim": fonksiyon
EFEKTLER = {
    "Pop-art": popart,
    "Dalga": dalga
}
