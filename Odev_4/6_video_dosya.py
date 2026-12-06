import cv2

video = cv2.VideoCapture("test_video.mp4")

if not video.isOpened():
    print("Hata: Video açılmadı")
    exit()

fps = video.get(cv2.CAP_PROP_FPS)
gecikme = int(1000 / fps)

print("Video: test_video.mp4")

while True:
    okundu, kare = video.read()
    if not okundu:
        print("video bitti")
        break
    cv2.imshow("video", kare)
    if cv2.waitKey(gecikme) & 0xFF == ord("q"):
        break
video.release()
cv2.destroyAllWindows()
