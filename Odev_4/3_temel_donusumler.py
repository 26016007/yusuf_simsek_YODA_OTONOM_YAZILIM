import cv2

img = cv2.imread("ornek_resim.jpg")

gri = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
print("gri", gri.shape)

kucuk = cv2.resize(img, (256, 240))
print("küçük", kucuk.shape)

kirp = img[100:300, 200:400]
print("kırmpılmış", kirp.shape)

yatay = cv2.flip(img,1)
dikey = cv2.flip(img,0)
print("yatay", yatay.shape)
print("dikey", dikey.shape)

cv2.imwrite("cikti_gri.jpg", gri)
cv2.imwrite("cikti_kucuk.jpg", kucuk)
cv2.imwrite("cikti_kirp.jpg", kirp)
cv2.imwrite("cikti_yatay.jpg", yatay)
cv2.imwrite("cikti_dikey.jpg", dikey)