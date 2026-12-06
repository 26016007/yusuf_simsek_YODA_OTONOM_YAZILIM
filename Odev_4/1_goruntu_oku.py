import cv2
img = cv2.imread("ornek_resim.jpg")
cv2.imshow("pencere" , img)
cv2.waitKey(1000)
cv2.destroyAllWindows()
cv2.imwrite("kaydedilen.jpg" , img)