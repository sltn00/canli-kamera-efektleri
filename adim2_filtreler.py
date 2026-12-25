# ADIM 2 — Geçen haftanın filtreleri canlı görüntüde. 0-5 filtre seçer, q çıkar.
import time

from src.core import islemler as F
from src.core.efektler import FpsSayaci, yaz
from src.gui.kaynak import goster, kareler

KAYNAK = 0                     # kameran yoksa: "ornek/oda.mp4"

FILTRELER = {
    "0": ("Gri Tonlama", F.gri),
    "1": ("Negatif", F.negatif),
    "2": ("Sepya", F.sepya),
    "3": ("Bulanik", F.bulanik),
    "4": ("Kenar Algilama", F.kenar),
    "5": ("Aynalama", F.aynala),
}

secili = "0"

for kare in kareler(KAYNAK):
    ad, fonksiyon = FILTRELER[secili]

    sonuc = fonksiyon(kare.copy())

    ekran = yaz(
        sonuc,
        f"{ad} | 0-5: Filtre sec | q: Cikis"
    )

    tus = goster("Canli Filtreler", ekran)

    if tus in FILTRELER:
        secili = tus
    elif tus == "q":
        break
