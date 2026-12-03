import cv2

VIDEO_YOLU = "test_video.mp4"


def kaynak_ac(yol):
    kaynak = cv2.VideoCapture(yol)

    if not kaynak.isOpened():
        print("Hata: Kaynak açılmadı ->", yol)
        return None
    print("Kaynak açıldı",yol)
    return kaynak
def tanimlayici_yukle():
    tanimlayici = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    if tanimlayici.empty():
        print("Hata: yüz tanımlayıcı yüklenemedi")
        return None
    return tanimlayici
def en_buyuk_yuz(yuzler):
    if len(yuzler) == 0:
        return None

    en_buyuk = yuzler[0]

    for (x, y, w, h) in yuzler:
        if w * h > en_buyuk[2] * en_buyuk[3]:
            en_buyuk = (x, y, w, h)

    return en_buyuk    
def merkez_hesapla(x, y, w, h):
    cx = x + w // 2
    cy = y + h // 2
    return cx, cy
def main():
    kaynak = kaynak_ac(VIDEO_YOLU)

    if kaynak is None:
        return
    
    print("genişlik", int(kaynak.get(cv2.CAP_PROP_FRAME_WIDTH)))
    print("Yükseklik", int(kaynak.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    print("fps", int(kaynak.get(cv2.CAP_PROP_FPS)))
    print("kare sayısı", int(kaynak.get(cv2.CAP_PROP_FRAME_COUNT)))
    tanimlayici = tanimlayici_yukle()
    if tanimlayici is None:
        kaynak.release()
        return
    while True:
        okundu, kare = kaynak.read()
        if not okundu:
            print("video bitti")
            break
        gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
        yuzler = tanimlayici.detectMultiScale(gri, 1.1, 5, minSize=(60,60))
        yuz = en_buyuk_yuz(yuzler)
        if yuz is not None:
            (x, y, w, h) = yuz
            cv2.rectangle(kare, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cx, cy = merkez_hesapla(x, y, w, h)
            cv2.circle(kare, (cx,cy), 5, (0,0,255), 2)
            cv2.putText(kare, f"Merkez: ({cx}, {cy})", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.imshow("Yuz Takibi", kare)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    kaynak.release()
    cv2.destroyAllWindows()
    
if __name__ == "__main__":
    main()