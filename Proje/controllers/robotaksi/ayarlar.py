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
LIDAR_ADIM_ILK = 1.0         # rad/indeks, ilk taramadan onceki tahmin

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
YOL_GENISLIK_MIN_PIKSEL = 120  # bilgi: bundan dar yol olcumu guvenilmez (kullanilmiyor)
SERIT_GENISLIK_MIN_PIKSEL = 45   # orta cizgi - asfalt kenari arasi en az piksel
SERIT_GENISLIK_MAX_PIKSEL = 560  # ... en fazla piksel (virajda ~450)
MIN_ORTA_SATIR = 6           # orta cizgi dogrusu icin gereken en az nokta
SAG_KENAR_PAYI = 8           # orta cizgi, sag kenardan bu kadar iceride olmali
ASFALT_BOSLUK_PIKSEL = 45    # kesikli orta cizginin actigi bosluk bu kadar birlesir
OLCUM_BANT_GENISLIGI = 4     # bilgi: sapma tek satirda olculur (kullanilmiyor)
EGIM_SATIR_MESAFESI = 70     # olcum satirinin bu kadar ustunden egim cikarilir
MIN_KARE_BOYUT = 60          # bundan kucuk goruntuler bozuk sayilir
TUREV_SINIRI = 3.0           # 1/s, hata turevinin kirpildigi sinir
CIZGI_GENISLETME = 15        # asfalt maskesini yol cevresine genisletme cekirdegi
CIZGI_BOSLUK_PIKSEL = 6      # orta cizgi piksel kumelerini ayiran bosluk
DOGRU_MIN_YAYILIM = 20.0     # dogru uydurmak icin gereken en az dikey yayilim (piksel)
AYKIRI_TUR = 4               # aykiri nokta ayiklama turu
AYKIRI_ESIK = 3.0            # aykiri nokta icin en az sapma (piksel)
AYKIRI_YUZDELIK = 70         # aykiri esigi bu yuzdelikten buyuk olmali
HATA_SINIRI = 2.0            # kontrolcuya giden toplam hatanin kirpildigi sinir
HATA_HAM_SINIRI = 4.0        # olcumun kirpildigi sinir (sol seritte hata ~2 olur,
                             # 2.0'da kirpinca kacinma kaydirmasi duzeltemiyordu)
EGIM_SINIRI = 3.0            # egim degerinin kirpildigi sinir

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
DIREKSIYON_HIZ_SINIRI = 2.5  # rad/s, direksiyonun bir karede en fazla degisimi
                             # (tek karelik olcum hatasi +0.45'e sicratmasin)
INTEGRAL_SONUM = 0.9         # serit kaybolunca integral teriminin sonum katsayisi

# --- Hiz kontrolu ---
TABAN_HIZ = 11.0             # km/h
VIRAJ_HIZI = 5.0             # km/h, virajda
VIRAJ_EGIM_OLCEGI = 1.2      # egim bu degere bolunerek 0-1 viraj siddeti olur
ENGEL_YAVAS_HIZ = 8.0        # km/h, engel yaklasirken / kacinma manevrasi boyunca
DUR_HIZI = 0.0
MAKS_HIZ = 14.0
HIZ_IVMESI = 4.0             # km/h/s, hizin hedefe yaklasma hizi
FREN_GUCU = 0.6              # 0-1, DUR sirasinda fren siddeti

# --- Engel kacma (lidar) ---
LIDAR_ON_ACI = 25            # derece, yalnizca aracin kendi seridi
ENGEL_MESAFESI = 12.0        # m, bundan yakinda engel (varil ~11 m'de gorunur)
ENGEL_YARI_SERIT_GENISLIGI = 2.3  # m, bu yanal sapmadan uzak nesneler engel sayilmaz
                                  # (serit merkezi ~1,75 m; arac orta cizgiye kaydiginda
                                  #  engel ~1,75 m yanda kalir. 1,6 olunca varil filtreden
                                  #  eleniyor ve arac ona carpiyordu. 2,3 m hem varili
                                  #  yakalar hem yol kenarindaki tabelalari (~5 m) eler.)
ENGEL_CORE_ACI = 20          # derece, engel yalnizca koninin bu cekirdek
                             # kisminda sayilir; koni kenarindaki yola paralel
                             # yuzeyler (kaldirim/bordur) sahte engel uretmesin
ENGEL_GENIS_ACI = 45         # derece, "engel hala onumuzde mi" olcumu bu
                             # GENIS konide yapilir. Kacinma sirasinda arac
                             # yana kacinca engel cekirdek koniden cikar; genis
                             # koni sayesinde arac engeli gecmeden donmez.
ENGEL_GENIS_YANAL_GENISLIGI = 3.2  # m, kacinma sirasinda "engel hala onumuzde mi"
                                   # sorusu bu genis yanal pencereden sorulur; arac
                                   # sol seride kacinca bile varil 3,2 m icinde kalir
# Zemin yankisi genis bir yay boyunca ayni mesafede doner; varil ise birkac
# isina dusen dar bir nesnedir. Bu oranla zemin/duvar gibi genis yuzeyler
# engel sayilmaz (fren yapip arac one yatinca zemin yankisi esige girse bile).
ENGEL_YAYGIN_ORANI = 0.5     # konideki isinlarin bu kadari ayni mesafedeyse yuzey
ENGEL_YAYGIN_TOLERANS = 1.0  # m, "ayni mesafe" sayilan fark
ENGEL_EN_AZ_ISIN = 2        # engel sayilmasi icin gereken bitisik isin sayisi
ENGEL_KUME_TOLERANS = 0.40  # m, ayni nesneye ait sayilan isin mesafe farki
YAN_SEKTOR_DIS = 45           # derece, yan serit kontrol sektorunun dis siniri
YAN_SEKTOR_IC = 10            # derece, ... ic siniri
YAN_SERIT_BOS_MESAFE = 4.0   # m, yan serit bos sayilmasi icin gereken aciklik
KACINMA_OFFSETI = -1.6       # serit birimi, engel varken hedef (sol serit)
KACINMA_ONAY_ADIM = 3        # kare, kacinma baslamadan once ust uste engel gorulmesi
KACINMA_DEGISIM_HIZI = 0.40  # serit birimi/s, hedef kaymanin KADEMELI GIRIS hizi
                             # 1.2 cok hizliydi: giris 1,7 s'de bitiyor, arac savruluyordu
KACINMA_DONUS_HIZI = 0.90    # serit birimi/s, engel gecildikten sonra SERIDE DONUS hizi
                             # Donus kaza riski tasimadigi icin daha hizli olabilir; eski
                             # tek-hiz (0,35) yuzunden arac engeli gectikten cok sonra,
                             # 4 s boyunca sol seritte surukleniyordu.
KACINMA_SURESI = 22.0        # s, en uzun manevra suresi (guvenlik ust siniri)
KACINMA_MIN_MESAFE = 18.0    # m, kacinma basladiktan sonra EN AZ bu kadar yol
                             # gidilmeden seride donulmez. Lidar engeli ~11-12 m'de
                             # goruyor; aracin onu engeli gecip arkasini temizlemesi
                             # icin ~11 m + arac boyu (4,9 m) + pay gerekir.
                             # Eskiden engel koniden cikinca "gecildi" sayiliyordu;
                             # arac engelin 9 m gerisinde seride donup ona carpiyordu.
KACINMA_SERBEST_MESAFE = 2.0   # m, engel artik gorunmedikten sonra seride donmeden
                               # once gidilecek ek mesafe (min mesafe zaten garantili)
YAN_GECIS_MESAFE = 5.5       # m, yan sektorde (40-90 derece) bu kadar yakinsa
                             # engel hala yanimizda sayilir; seride donus beklenir
                             # (zemin ~7,2 m, tabela direkleri ~6,9 m dondurur)
GUVENLI_MESAFE = 2.5         # m, bundan yakinsa dur (son care)
KMH_MPS = 3.6                # km/h -> m/s boleni (Webots hizi km/h dondurur)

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
DUR_EN_KUCUK_BOYUT = 0.16   # DUR icin en kucuk kutu yuksekligi / goruntu yuksekligi
# (tabela uzaktayken ~0.05, yanindayken ~0.15-0.22)
# NOT: Recognition sensoru varsa once DUR_DURMA_MESAFESI kullanilir; bu
# deger yalnizca sensor yoksa devreye giren yedek esiktir.
DUR_DURMA_MESAFESI = 7.0    # m, DUR tabelasina bu kadar kalinca dur (Recognition)
DUR_DURMA_HIZI = 0.5        # km/h, bu hizin altinda arac "durdu" sayilir
DUR_AZAMI_BEKLEME = 9.0     # s, guvenlik: fren ise yaramazsa bile en gec birak

# --- Trafik isigi (Supervisor ile yakit/sondurulur) ---
TRAFIK_ISIGI_ADI = "TRAFIK_ISIGI"      # dunya dosyasindaki DEF etiketi
ARAC_DEF_ADI = "ARAC"                  # arac dugumunun DEF etiketi
TRAFIK_KIRMIZI_SURESI = 10.0           # s, kirmizi yanma suresi
TRAFIK_YESIL_SURESI = 12.0             # s, yesil yanma suresi
TRAFIK_DURMA_MESAFESI = 6.0            # m, isik ARACIN ONUNDE ve bu kadar ilerideyken dur
                                       # (ileri dogrultuda olculur; isik geride kalinca
                                       #  artik arac tutulmaz)
TRAFIK_YANAL_SINIRI = 5.0              # m, isigin yanal uzakligi bundan buyukse
                                       # "onumuzde" sayilmaz (virajlarda yanlis durusu onler)

GORUNTULEME_ARALIGI = 2     # kac adimda bir pencere gosterilsin
PENCERE_GOSTER = os.environ.get("ROBOTAKSI_PENCERE", "1") == "1"
# Test icin: bu saniyeden sonra simulasyonu bitirir (0 = sinirsiz)
SURE_SINIRI = float(os.environ.get("ROBOTAKSI_SURE", "0"))
# Dolu ise hata ayiklama kareleri bu klasore yazilir
KAYIT_KLASORU = os.environ.get("ROBOTAKSI_KAYIT", "")
KAYIT_ARALIGI = float(os.environ.get("ROBOTAKSI_KAYIT_ARALIGI", "2.0"))  # s, kare kayit araligi
# Test icin: lidar ham ozetini loga yazdirir (filtrelerden once)
ENGEL_TESHIS = os.environ.get("ROBOTAKSI_ENGEL_DEBUG", "0") == "1"
# Test icin: YOLO tespitlerini, DUR tetiklenmesini ve arac konumunu loglar
TABELA_TESHIS = os.environ.get("ROBOTAKSI_TABELA_DEBUG", "0") == "1"
# Test icin: serit olcumunu (hata, egim, olcum satiri) loglar
SERIT_TESHIS = os.environ.get("ROBOTAKSI_SERIT_DEBUG", "0") == "1"
RAPOR_ARALIGI = 1.0  # s, konsola durum satiri yazma araligi

# --- Arac ---
ARAC_HIZ_BIRIMI = "km/h"

