import cv2
img = cv2.imread("ornek_resim.jpg")

cv2.line(img, (0, 0), (511, 579), (255, 0, 0), 5)
cv2.rectangle(img, (50, 50), (200, 200), (0, 255, 0), 3)
cv2.circle(img, (400, 240), 80, (0, 0, 255), -1)
cv2.putText(img, "DENEME", (20, 460), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)
cv2.imshow("cizim", img)
cv2.waitKey(0)
cv2.destroyAllWindows()
cv2.imwrite("cikti_cizim.jpg", img)