# ADIM 1 — Kamerayı aç, kareleri göster. Kapatmak için pencerede q'ya bas.
import cv2

KAYNAK = 0                     # kameran yoksa: "ornek/oda.mp4"

kamera = cv2.VideoCapture(KAYNAK)

if not kamera.isOpened():
    print("Kamera veya video acilamadi!")
    exit()

while True:
    basarili, kare = kamera.read()

    if not basarili:
        print("Goruntu alinamadi veya video sona erdi.")
        break

    cv2.imshow("Canli Kamera", kare)

    tus = cv2.waitKey(1) & 0xFF

    if tus == ord("q"):
        break

kamera.release()
cv2.destroyAllWindows()
print("Kamera kapatildi.")
