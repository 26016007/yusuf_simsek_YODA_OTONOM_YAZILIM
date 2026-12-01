import cv2

video = cv2.VideoCapture("test_video.mp4")

if not video.isOpened():
    print("Hata: Video acilamadi.")
    exit()
tanimlayici = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
if tanimlayici.empty():
    print("Hata: Yuz tanima dosyasi yuklenemedi.")
    exit()
print("video acildi. cikmak icin q ya bas")
while True:
    okundu, kare = video.read()
    if not okundu:
        print("Video bitti.")
        break

    gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
    yuzler = tanimlayici.detectMultiScale(gri, scaleFactor=1.1, minNeighbors=5, minSize=(60,60))

    for (x, y, w, h) in yuzler:
        cv2.rectangle(kare, (x,y), (x + w, y + h), (0, 255, 0), 2)
    cv2.putText(kare, f"Yuz sayisi: {len(yuzler)}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("yuz tespiti", kare)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
video.release()
cv2.destroyAllWindows()
