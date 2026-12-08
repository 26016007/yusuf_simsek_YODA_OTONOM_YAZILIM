"""Projenin tum ayarlanabilir parametreleri.

Esik degerleri, hizlar ve kontrolcu katsayilari burada toplanir.
Diger moduller sabit sayi yazmak yerine bu dosyadan okur; boylece
ayar degistirmek icin tek yere bakmak yeterli olur.
"""

# --- Zaman ---
ZAMAN_ADIMI = 32  # ms, Webots'un temel zaman adimi

# --- Kamera ---
KAMERA_GENISLIK = 320
KAMERA_YUKSEKLIK = 240

# --- Serit takibi ---
SERIT_ROI_ORANI = 0.55  # kadrajin alt %55'i incelenir
SERIT_ALT_ESIK = 60     # gri ton esigi (0-255)
SERIT_UST_ESIK = 180

# --- Kontrolcu (PID) ---
KP = 0.004
KI = 0.0
KD = 0.001
MAKS_DIREKSIYON = 0.5  # rad
TABAN_HIZ = 4.0        # m/s

# --- Lidar / engel kacma ---
LIDAR_ON_ACI = 60        # derece, aracin onundeki tarama acisi
ENGEL_MESAFE = 1.5       # m, bundan yakinsa engel kabul edilir
KACINMA_DIREKSIYONU = 0.35

# --- YOLO ---
# Yol, controller klasorune gore verilir (Webots controller'i kendi
# klasorunden calistirir): Proje/controllers/robotaksi -> Proje/model
MODEL_YOLU = "../../model/best.pt"
GUVEN_ESIGI = 0.5
SINIF_ADLARI = [
    "dur",
    "saga_donulmez",
    "sola_donulmez",
    "saga_mecburi",
    "sola_mecburi",
]
