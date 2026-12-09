"""Serit cizgilerini bulur ve aracin serit merkezinden sapmasini hesaplar.

Adimlar (odevde istendigi gibi):
  1. Renk esigi  : HSV ile asfalt / boyali cizgi / cirmin ayrilmasi
  2. ROI         : yalnizca ufuk altindaki, kaputun ustundeki bant
  3. Cizgi uydurma: her iki kenar icin saglam (aykirilara dayanikli) dogru
  4. Perspektif   : ayni maskeden kus bakisi goruntusu uretilir

Metrik kalibrasyona gerek kalmamasin diye sapma "yarim serit genisligi"
birimiyle verilir: olcum satirinda orta kesikli cizgi ile asfaltin sag
kenari arasinin ortasi serit merkezidir. Arac tam ortadaysa bu nokta
goruntunun yatay merkezine dusur.
"""
import cv2
import numpy as np

import ayarlar


class SeritBilgisi(object):
    """Bir kare icin serit algilama sonucu."""

    def __init__(self, gecerli=False, hata=0.0, egim=0.0,
                 cizgi_x=None, kenar_x=None, kus_bakisi=None, boyama=None):
        self.gecerli = gecerli
        self.hata = hata          # + sola, - saga gitmesi gerektigini soylar
        self.egim = egim          # seridin goruntudaki yatay degisimi (bakis)
        self.cizgi_x = cizgi_x
        self.kenar_x = kenar_x
        self.kus_bakisi = kus_bakisi
        self.boyama = boyama      # hata durumlarinda aciklama metni


def _maskeler(kare):
    """Kareden asfalt ve boyali cizgi maskelerini uretir."""
    hsv = cv2.cvtColor(kare, cv2.COLOR_BGR2HSV)
    asfalt = (
        (hsv[:, :, 2] < ayarlar.ASFALT_PARLAKLIK_MAX)
        & (hsv[:, :, 1] < ayarlar.ASFALT_DOYGUNLUK_MAX)
    ).astype(np.uint8)

    parlak = (
        (hsv[:, :, 2] > ayarlar.CIZGI_PARLAKLIK_MIN)
        & (hsv[:, :, 1] < ayarlar.CIZGI_DOYGUNLUK_MAX)
    ).astype(np.uint8)
    # yalnizca yolun uzerindeki parlak pikseller (gokyuzu/tabela elenir)
    genis = cv2.dilate(asfalt, np.ones((15, 15), np.uint8))
    cizgi = parlak & genis
    return asfalt, cizgi


def _dogru_uyarla(pikseller, en_az=15):
    """pikseller [(satir, sutun), ...] icin x = a*y + b dogrusunu uydurur."""
    if pikseller is None or len(pikseller) < en_az:
        return None
    y = np.asarray(pikseller, dtype=float)[:, 0]
    x = np.asarray(pikseller, dtype=float)[:, 1]
    katsayi = np.polyfit(y, x, 1)
    for _ in range(4):
        kalan = np.abs(np.polyval(katsayi, y) - x)
        sinir = max(2.5, float(np.percentile(kalan, 70)))
        tut = kalan < sinir
        if tut.sum() < en_az:
            break
        katsayi = np.polyfit(y[tut], x[tut], 1)
    return katsayi


def _kenar_pikselleri(asfalt, ust, alt):
    """Her satirda asfaltin sag ucunu bulur (kare kenarına degmemeli)."""
    sonuc = []
    genislik = asfalt.shape[1]
    for y in range(ust, alt):
        idx = np.where(asfalt[y] > 0)[0]
        if len(idx) < ayarlar.MIN_ASFALT_GENISLIK:
            continue
        parcalar = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
        parca = max(parcalar, key=len)
        if len(parca) < ayarlar.MIN_ASFALT_GENISLIK:
            continue
        if parca[-1] >= genislik - 3:
            continue  # kenar kareye sigmiyor, olcum guvenilir degil
        sonuc.append((y, int(parca[-1])))
    return sonuc


def _kus_bakisi(mask):
    """Maskenin perspektif donusumunu (kus bakisi) uretir."""
    kose = np.float32(ayarlar.PERSPEKTIF_KOSELER)
    hedef = np.float32([
        [0, ayarlar.KUS_BAKISI_BOYUT[1]],
        [ayarlar.KUS_BAKISI_BOYUT[0], ayarlar.KUS_BAKISI_BOYUT[1]],
        [ayarlar.KUS_BAKISI_BOYUT[0], 0],
        [0, 0],
    ])
    h = cv2.getPerspectiveTransform(kose, hedef)
    return cv2.warpPerspective(mask, h, ayarlar.KUS_BAKISI_BOYUT)


def algila(kare, son_yarim=None):
    """BGR kareden SeritBilgisi dondurur; goruntu bozuksa gecerli=False.

    son_yarim: onceki gecerli karede olculen yarim serit genisligi (piksel).
    Orta kesikli cizgi tam o anda gorunmuyorsa (kesik araligi) serit
    merkezi sag kenardan bu degerle tahmin edilir.
    """
    if kare is None or kare.ndim != 3 or kare.shape[0] < 60:
        return SeritBilgisi(boyama="gecersiz kare")

    ust = max(1, min(ayarlar.SERIT_ROI_UPS, kare.shape[0] - 10))
    alt = max(ust + 10, min(ayarlar.SERIT_ROI_ALT, kare.shape[0] - 1))
    olcum = int(max(ust + 1, min(ayarlar.SERIT_OLCUM_SATIRI, alt - 1)))

    asfalt, cizgi = _maskeler(kare)
    satir_mask = np.zeros_like(cizgi)
    satir_mask[ust:alt, :] = 1
    cizgi = cizgi & satir_mask

    cy, cx = np.where(cizgi > 0)
    cizgi_p = np.column_stack([cy, cx]) if len(cx) else None
    kenar_p = _kenar_pikselleri(asfalt, ust, alt)

    k_cizgi = _dogru_uyarla(cizgi_p, ayarlar.MIN_CIZGI_NOKTA)
    k_kenar = _dogru_uyarla(kenar_p, ayarlar.MIN_KENAR_SATIR)

    kus = _kus_bakisi(cv2.cvtColor(asfalt * 255, cv2.COLOR_GRAY2BGR))

    if k_kenar is None and k_cizgi is None:
        return SeritBilgisi(kus_bakisi=kus, boyama="serit bulunamadi")

    if k_kenar is not None and k_cizgi is not None:
        x_cizgi = float(np.polyval(k_cizgi, olcum))
        x_kenar = float(np.polyval(k_kenar, olcum))
        merkez = 0.5 * (x_cizgi + x_kenar)
        yarim = x_kenar - merkez
        tahmin = False
    elif son_yarim and k_kenar is not None:
        # orta cizgi bu karede yok: sag kenardan tahmin et
        x_cizgi = None
        x_kenar = float(np.polyval(k_kenar, olcum))
        merkez = x_kenar - son_yarim
        yarim = son_yarim
        tahmin = True
    elif son_yarim and k_cizgi is not None:
        x_cizgi = float(np.polyval(k_cizgi, olcum))
        x_kenar = None
        merkez = x_cizgi + son_yarim
        yarim = son_yarim
        tahmin = True
    else:
        return SeritBilgisi(kus_bakisi=kus, boyama="tek cizgi, hafiza yok")

    if yarim < 25.0:  # serit cok kucuk gorunuyor, olcum guvenilir degil
        return SeritBilgisi(kus_bakisi=kus, boyama="serit cok dar")

    hata = (kare.shape[1] / 2.0 - merkez) / yarim
    ust_satir = ust + 5
    if k_kenar is not None and k_cizgi is not None:
        merkez_ust = 0.5 * (
            float(np.polyval(k_cizgi, ust_satir))
            + float(np.polyval(k_kenar, ust_satir))
        )
    elif k_kenar is not None:
        merkez_ust = float(np.polyval(k_kenar, ust_satir)) - yarim
    else:
        merkez_ust = float(np.polyval(k_cizgi, ust_satir)) + yarim
    egim = (merkez_ust - merkez) / yarim

    return SeritBilgisi(
        gecerli=True,
        hata=float(np.clip(hata, -2.0, 2.0)),
        egim=float(np.clip(egim, -3.0, 3.0)),
        cizgi_x=x_cizgi,
        kenar_x=x_kenar,
        kus_bakisi=kus,
        boyama=("tahmin" if tahmin else None),
    )


class SeritAlgilayici(object):
    """ardisik kareler arasinda kucuk bir hafiza tasiyici sarmalayici."""

    def __init__(self):
        self.son_yarim = None
        self.son_bilgi = SeritBilgisi(boyama="baslangic")

    def isle(self, kare):
        bilgi = algila(kare, self.son_yarim)
        if bilgi.gecerli:
            if bilgi.cizgi_x is not None and bilgi.kenar_x is not None:
                self.son_yarim = 0.5 * (bilgi.kenar_x - bilgi.cizgi_x)
            self.son_bilgi = bilgi
        return bilgi


def ciz(bilgi, kare):
    """Algilamayi gorunur kilan hata ayiklama goruntusu."""
    kopya = kare.copy()
    cv2.rectangle(
        kopya, (0, ayarlar.SERIT_ROI_UPS), (kopya.shape[1], ayarlar.SERIT_ROI_ALT),
        (60, 60, 60), 1,
    )
    satir = ayarlar.SERIT_OLCUM_SATIRI
    cv2.line(kopya, (0, satir), (kopya.shape[1], satir), (0, 255, 255), 1)
    cv2.line(
        kopya, (kopya.shape[1] // 2, satir - 25), (kopya.shape[1] // 2, satir + 25),
        (255, 0, 0), 2,
    )
    if bilgi.cizgi_x is not None:
        cv2.circle(kopya, (int(bilgi.cizgi_x), satir), 6, (0, 0, 255), 2)
    if bilgi.kenar_x is not None:
        cv2.circle(kopya, (int(bilgi.kenar_x), satir), 6, (0, 255, 0), 2)
    if bilgi.gecerli:
        merkez = 0.5 * ((bilgi.cizgi_x or bilgi.kenar_x) + bilgi.kenar_x)
        cv2.circle(kopya, (int(merkez), satir), 8, (255, 255, 0), 2)
        metin = "sapma %.2f  egim %.2f" % (bilgi.hata, bilgi.egim)
    else:
        metin = "SERIT YOK: " + (bilgi.boyama or "")
    cv2.putText(kopya, metin, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2)
    return kopya
