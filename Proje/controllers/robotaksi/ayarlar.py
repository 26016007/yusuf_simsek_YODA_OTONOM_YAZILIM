"""Projenin tum ayarlanabilir parametreleri.

Esik degerleri, hizlar ve kontrolcu katsayilari burada toplanir.
Diger moduller sabit sayi yazmak yerine bu dosyadan okur; boylece
ayar degistirmek icin tek yere bakmak yeterli olur.
"""
import os

# --- Zaman ---
ZAMAN_ADIMI = 32  # ms, Webots'un temel zaman adimi

# --- Kamera ---
KAMERA_AD = "kamera"
KAMERA_GENISLIK = 640
KAMERA_YUKSEKLIK = 480
KAMERA_YENILEME = 32  # ms

# --- Lidar ---
LIDAR_AD = "lidar"
LIDAR_YENILEME = 32
LIDAR_MAKS_MESAFE = 20.0

# --- Serit algilama (goruntu duzlemi) ---
# Araclar asfaltin koyu, boyali cizgilerin parlak, cirmin ise doygun
# yesil olmasini kullanir. Degerler HSV (OpenCV: H 0-179, S/V 0-255).
SERIT_ROI_UPS = 235          # inceleme bolgesinin ust satiri (ufuk altindan)
SERIT_ROI_ALT = 355          # alt satir (kaputun ustunden)
SERIT_OLCUM_SATIRI = 330     # sapmanin olculdugu satir
ASFALT_PARLAKLIK_MAX = 130   # bundan parlak pikseller asfalt degil
ASFALT_DOYGUNLUK_MAX = 60    # asfalt renksiz/gri olur
CIZGI_PARLAKLIK_MIN = 190    # boyali beyaz cizgiler
CIZGI_DOYGUNLUK_MAX = 80
MIN_CIZGI_NOKTA = 6          # satirda orta cizgi sayilmasi icin en az piksel
MIN_KENAR_SATIR = 15
MIN_ASFALT_GENISLIK = 80     # piksel, gercek kenar sayilmasi icin
YOL_GENISLIK_MIN_PIKSEL = 120  # bundan dar yol olcumu guvenilmez
SERIT_GENISLIK_MIN_PIKSEL = 45   # orta cizgi - asfalt kenari arasi en az piksel
SERIT_GENISLIK_MAX_PIKSEL = 560  # ... en fazla piksel (virajda ~450)
MIN_ORTA_SATIR = 6           # orta cizgi dogrusu icin gereken en az nokta
SAG_KENAR_PAYI = 8           # orta cizgi, sag kenardan bu kadar iceride olmali
ASFALT_BOSLUK_PIKSEL = 45    # kesikli orta cizginin actigi bosluk bu kadar birlesir
OLCUM_BANT_GENISLIGI = 4     # sapma olcumu bu satir bandinda ortalanir
EGIM_SATIR_MESAFESI = 70     # olcum satirinin bu kadar ustunden egim cikarilir

# Kus bakisi (perspektif) penceresi icin goruntuden alinan dort kose.
# Sira: sol-alt, sag-alt, sag-ust, sol-ust (x, y) piksel.
PERSPEKTIF_KOSELER = [(60, 350), (600, 350), (370, 236), (250, 236)]
KUS_BAKISI_BOYUT = (320, 400)

# --- Serit kontrolcusu (PID) ---
# Sapma "yarim serit genisligi" birimiyle olculur; 1.0 degeri aracin
# serit kenarina ciktigini, 0.0 tam ortada oldugunu anlatir. Isaret:
# + ise serit merkezi sagda -> saga donulur (Webots'ta + aci saga).
KP = 0.55
KI = 0.02
KD = 0.35
INTEGRAL_SINIRI = 0.6
EGIM_KAZANCI = 0.25          # ilerideki viraji onceden gorup direksiyona ekle
MAKS_DIREKSIYON = 0.45       # rad

# --- Hiz kontrolu ---
TABAN_HIZ = 11.0             # km/s
VIRAJ_HIZI = 5.0             # km/s, virajda
ENGEL_YAVAS_HIZ = 3.0        # km/s, engel yaklasirken
DUR_HIZI = 0.0
MAKS_HIZ = 14.0
HIZ_IVMESI = 4.0             # km/s^2, hizin hedefe yaklasma hizi
FREN_GUCU = 0.6              # 0-1, DUR sirasinda fren siddeti

# --- Engel kacma (lidar) ---
LIDAR_ON_ACI = 25            # derece, yalnizca aracin kendi seridi
ENGEL_MESAFESI = 12.0        # m, bundan yakinda engel (varil ~11 m'de gorunur)
ENGEL_YARI_SERIT_GENISLIGI = 1.6  # m, bu yanal sapmadan uzak nesneler engel sayilmaz
# Zemin yankisi genis bir yay boyunca ayni mesafede doner; varil ise birkac
# isina dusen dar bir nesnedir. Bu oranla zemin/duvar gibi genis yuzeyler
# engel sayilmaz (fren yapip arac one yatinca zemin yankisi esige girse bile).
ENGEL_YAYGIN_ORANI = 0.5     # konideki isinlarin bu kadari ayni mesafedeyse yuzey
ENGEL_YAYGIN_TOLERANS = 1.0  # m, "ayni mesafe" sayilan fark
ENGEL_EN_AZ_ISIN = 2        # engel sayilmasi icin gereken bitisik isin sayisi
ENGEL_KUME_TOLERANS = 0.40  # m, ayni nesneye ait sayilan isin mesafe farki
YAN_SERIT_BOS_MESAFE = 4.0   # m, yan serit bos sayilmasi icin gereken aciklik
KACINMA_OFFSETI = -2.0       # serit birimi, engel varken hedef (sol serit merkezi)
KACINMA_ONAY_ADIM = 3        # kare, kacinma baslamadan once ust uste engel gorulmesi
KACINMA_DEGISIM_HIZI = 1.2   # serit birimi/s, hedef kaymanin kademeli uygulanma hizi
KACINMA_SURESI = 6.0         # s, en uzun manevra suresi
KACINMA_SERBEST_MESAFE = 9.0 # m, engel gecildikten sonra seride donmeden once
GUVENLI_MESAFE = 2.5         # m, bundan yakinsa dur (son care)

# --- YOLO / tabela tanima ---
# Yol, controller klasorune gore verilir (Webots controller'i kendi
# klasorunden calistirir): Proje/controllers/robotaksi -> Proje/model
MODEL_YOLU = "../../model/best.pt"
GUVEN_ESIGI = 0.45
SINIF_ADLARI = [
    "dur",
    "saga_donulmez",
    "sola_donulmez",
    "saga_mecburi",
    "sola_mecburi",
]
TABELA_ARALIGI = 4          # kac adimda bir YOLO calistirilsin
DUR_SURESI = 2.5            # s, DUR tabelasinda bekleme
DUR_TEKRAR_ARALIGI = 30.0   # s, ayni tabelayi tekrar saymamak icin
GORUNTULEME_ARALIGI = 2     # kac adimda bir pencere gosterilsin
PENCERE_GOSTER = os.environ.get("ROBOTAKSI_PENCERE", "1") == "1"
# Test icin: bu saniyeden sonra simulasyonu bitirir (0 = sinirsiz)
SURE_SINIRI = float(os.environ.get("ROBOTAKSI_SURE", "0"))
# Dolu ise hata ayiklama kareleri bu klasore yazilir
KAYIT_KLASORU = os.environ.get("ROBOTAKSI_KAYIT", "")
KAYIT_ARALIGI = 2.0  # s, kac saniyede bir kare kaydedilsin
# Test icin: lidar ham ozetini loga yazdirir (filtrelerden once)
ENGEL_TESHIS = os.environ.get("ROBOTAKSI_ENGEL_DEBUG", "0") == "1"

# --- Arac ---
ARAC_HIZ_BIRIMI = "km/s"
