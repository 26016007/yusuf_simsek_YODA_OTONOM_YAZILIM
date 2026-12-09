"""Projenin tum ayarlanabilir parametreleri.

Esik degerleri, hizlar ve kontrolcu katsayilari burada toplanir.
Diger moduller sabit sayi yazmak yerine bu dosyadan okur; boylece
ayar degistirmek icin tek yere bakmak yeterli olur.
"""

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
ASFALT_PARLAKLIK_MAX = 130   # bundan koyu pikseller asfalt
ASFALT_DOYGUNLUK_MAX = 60    # asfalt renksiz/gri olur
CIZGI_PARLAKLIK_MIN = 190    # boyali beyaz cizgiler
CIZGI_DOYGUNLUK_MAX = 80
MIN_CIZGI_NOKTA = 25         # egri uydurmak icin gereken en az piksel
MIN_KENAR_SATIR = 15
MIN_ASFALT_GENISLIK = 80     # piksel, gercek kenar sayilmasi icin

# Kus bakisi (perspektif) penceresi icin yeryuzunden alinan dort kose.
# Sira: sol-alt, sag-alt, sag-ust, sol-ust (x, y) piksel.
PERSPEKTIF_KOSELER = [(60, 350), (600, 350), (370, 236), (250, 236)]
KUS_BAKISI_BOYUT = (320, 400)

# --- Serit kontrolcusu (PID) ---
# Sapma "yarim serit genisligi" birimiyle olculur; 1.0 degeri aracin
# serit kenarina ciktigini, 0.0 tam ortada oldugunu anlatir.
KP = 0.55
KI = 0.02
KD = 0.35
INTEGRAL_SINIRI = 0.6
INTEGRAL_URUTME = 0.02
MAKS_DIREKSIYON = 0.45       # rad
DIREKSIYON_CIKIS_SINIRI = 1.5  # turunden okunabilen deger, kisa devir siniri
SAPMA_TASIMA = 0.9           # serit bilgisi bu kadar ardarda gelmezse sis kabul et

# --- Hiz kontrolu ---
TABAN_HIZ = 11.0             # km/s
VIRAJ_HIZI = 5.0             # km/s, serit egimi buyuyunce
DUR_HIZI = 0.0

# --- Engel kacma (lidar) ---
LIDAR_ON_ACI = 50            # derece, on koni yarim acisi
ENGEL_MESAFESI = 6.0         # m, bu mesafeden yakinda engel sayilir
YAN_SERIT_DIREKSIYON = 0.28  # rad, komser seride gecis aci hedefi
KACMA_SURESI = 3.5           # s, manevranin en uzun suresi
GUVENLI_MESAFE = 3.0         # m, durmak icin alt sinir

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
TABELA_ARALIGI = 5          # kac simülasyon adiminda bir model calistirilsin
TABELA_MESAFESI = 22.0      # m, bu yaklilikta tabela davranisi devreye girer
DUR_SURESI = 2.5            # s, dur tabelasindaki bekleme
GORUNTULEME_ARALIGI = 2     # kac adimda bir pencere gosterilsin

# --- Arac ---
ARAC_HIZ_BIRIMI = "km/s"
MINIMUM_HIZ = 4.0
