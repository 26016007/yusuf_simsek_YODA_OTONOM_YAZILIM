import cv2

kamera = cv2.VideoCapture(0)
kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

if not kamera.isOpened():
    print("Hata. Kamera açılmadı")
    exit()
print("Kamera acildi. Cikmak icin q tusuna bas.")
while True:
    okundu, kare = kamera.read()
    if not okundu:
        print("Hata:kamera okunmadı")
        break
    cv2.imshow("kamera", kare)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
kamera.release()
cv2.destroyAllWindows()