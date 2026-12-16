"""Serit cizgilerini bulur ve aracin serit merkezinden sapmasini hesaplar.

Adimlar (odevde istendigi gibi):
  1. Renk esigi   : HSV ile asfalt / boyali cizgi / cirmin ayrilmasi
  2. ROI          : yalnizca ufuk altindaki, kaputun ustundeki bant
  3. Cizgi uydurma: aracin kullandigi (sag) seridin SOL siniri orta kesikli
                    cizgi, SAG siniri asfaltin sag kenaridir; her ikisi icin
                    ROI boyunca toplanan noktalara aykirilara dayanikli
                    dogru uydurulur
  4. Perspektif   : ayni maskeden kus bakisi goruntusu uretilir

Neden "orta cizgi + sag kenar"?
    Parkurun yarisi 15 m yaricapli virajlardan olustugu icin yolun SOL
    kenari kamera goruntusunde neredeyse her zaman ekranin disinda kalir.
    Iki kenari birlikte arayan yaklasim bu yuzden virajlarda olcumu
    kaybediyordu. Orta kesikli cizgi ile sag kenar ise virajlarda da
    gorunur; ikisi arasindaki uzaklik dogrudan serit genisligidir.

Neden satir satir degil dogru uydurma?
    Kesikli cizgi bazi satirlarda hic gorunmez (cizgi bosluklari). Tek bir
    satira bakmak bu yuzden kirilgan. Tum ROI'deki noktalara dogru uydurup
    bunu olcum satirinda degerlendirmek bosluklara karsi dayaniklidir.
    Cizgi ekranin disina ciksa bile dogru negatif/buyuk x verebilir; bu
    geometrik olarak dogrudur, bu yuzden kirpilmaz.

Sapma:
    serit merkezi = (orta_x + sag_x) / 2
    yarim serit   = (sag_x - orta_x) / 2
    hata = (serit merkezi - goruntu merkezi) / yarim serit
Hata +1 ise arac sag kenara degmis, -1 ise orta cizgiye degmis demektir.

Isaret kurali (Webots + dogrulanmis): goruntude sag = u buyuk = aracin
sagi; pozitif direksiyon acisi araci saga dondurur. Bu yuzden hata
pozitifse saga donulur.
"""
import cv2
import numpy as np

import ayarlar

class SeritBilgisi(object):
    """Bir kare icin serit algilama sonucu."""

    def __init__(self, gecerli=False, hata=0.0, egim=0.0,
                 orta_x=None, sag_x=None, kus_bakisi=None, boyama=None,
                 satir=None):
        self.gecerli = gecerli
        self.hata = hata          # + ise serit merkezi sagda, saga donulmeli
        self.egim = egim          # + ise yol ileride saga kivriliyor
        self.orta_x = orta_x      # orta kesikli cizginin olcum satirindaki x'i
        self.sag_x = sag_x        # sag asfalt kenarinin olcum satirindaki x'i
        self.kus_bakisi = kus_bakisi
        self.boyama = boyama      # hata durumlarinda aciklama metni
        self.satir = satir        # sapmanin olculdugu satir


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
    genis = cv2.dilate(asfalt, np.ones((ayarlar.CIZGI_GENISLETME, ayarlar.CIZGI_GENISLETME), np.uint8))
    cizgi = parlak & genis
    return asfalt, cizgi


def _sag_kenar(asfalt_satir):
    """Satirdaki asfaltin sag ucunu dondurur; yoksa None."""
    idx = np.where(asfalt_satir > 0)[0]
    if len(idx) < ayarlar.MIN_ASFALT_GENISLIK:
        return None
    kopukluk = np.where(np.diff(idx) > ayarlar.ASFALT_BOSLUK_PIKSEL)[0] + 1
    parca = max(np.split(idx, kopukluk), key=len)
    if len(parca) < ayarlar.MIN_ASFALT_GENISLIK:
        return None
    return float(parca[-1])


def _cizgi_noktalari(cizgi_satir, sag_x):
    """Satirdaki orta cizgi kumelerinin merkezlerini dondurur.

    Sag sinirdan `SAG_KENAR_PAYI` kadar iceride kalan kumeler orta cizgi
    adayidir; en sagdaki alinir (kameranin saginda tek orta cizgi vardir).
    """
    idx = np.where(cizgi_satir > 0)[0]
    if len(idx) < ayarlar.MIN_CIZGI_NOKTA:
        return None
    kopukluk = np.where(np.diff(idx) > ayarlar.CIZGI_BOSLUK_PIKSEL)[0] + 1
    aday = None
    for parca in np.split(idx, kopukluk):
        if len(parca) < ayarlar.MIN_CIZGI_NOKTA:
            continue
        merkez = 0.5 * (parca[0] + parca[-1])
        if merkez < sag_x - ayarlar.SAG_KENAR_PAYI:
            aday = float(merkez) if aday is None else max(aday, float(merkez))
    return aday


def _dogru_uyarla(noktalar, en_az):
    """[(y, x), ...] noktalarina x = a*y + b dogrusunu uydurur (aykiri kirpma)."""
    if noktalar is None or len(noktalar) < en_az:
        return None
    y = np.asarray(noktalar, dtype=float)[:, 0]
    x = np.asarray(noktalar, dtype=float)[:, 1]
    if float(np.ptp(y)) < ayarlar.DOGRU_MIN_YAYILIM:
        return None
    katsayi = np.polyfit(y, x, 1)
    for _ in range(ayarlar.AYKIRI_TUR):
        kalan = np.abs(np.polyval(katsayi, y) - x)
        sinir = max(ayarlar.AYKIRI_ESIK,
                    float(np.percentile(kalan, ayarlar.AYKIRI_YUZDELIK)))
        tut = kalan < sinir
        if tut.sum() < en_az:
            break
        katsayi = np.polyfit(y[tut], x[tut], 1)
    return katsayi


def _noktalari_topa(asfalt, cizgi, upt, alt):
    """ROI boyunca sag kenar ve orta cizgi noktalarini toplar."""
    sag_nokta, orta_nokta = [], []
    for y in range(upt, alt):
        sag_x = _sag_kenar(asfalt[y])
        if sag_x is None:
            continue
        sag_nokta.append((float(y), sag_x))
        orta_x = _cizgi_noktalari(cizgi[y], sag_x)
        if orta_x is not None:
            orta_nokta.append((float(y), orta_x))
    return sag_nokta, orta_nokta


def _kus_bakisi(asfalt, cizgi):
    """Asfalt ve serit cizgisi maskelerinden kus bakisi goruntusu uretir.

    Onceden yalnizca asfalt maskesi donduruluyordu; yolun tamami asfalt
    cikinca pencere bembeyaz kaliyor ve hicbir bilgi vermiyordu. Artik
    asfalt koyu gri zemine, serit cizgileri yesile boyanir; merkezde arac
    ekseni kirmizi cizgiyle isaretlenir.
    """
    kose = np.float32(ayarlar.PERSPEKTIF_KOSELER)
    boyut = ayarlar.KUS_BAKISI_BOYUT
    hedef = np.float32([
        [0, boyut[1]],
        [boyut[0], boyut[1]],
        [boyut[0], 0],
        [0, 0],
    ])
    h = cv2.getPerspectiveTransform(kose, hedef)
    zemin = cv2.warpPerspective(asfalt * 70, h, boyut)
    cizgiler = cv2.warpPerspective(cizgi * 255, h, boyut)
    goruntu = cv2.cvtColor(zemin, cv2.COLOR_GRAY2BGR)
    goruntu[cizgiler > 100] = (0, 255, 0)
    cv2.line(goruntu, (boyut[0] // 2, 0), (boyut[0] // 2, boyut[1]),
             (0, 0, 255), 1)
    return goruntu


def _hedef(sag_k, orta_k, satir):
    """Uydurulan iki dogrudan verilen satirdaki serit sinirlarini verir."""
    if sag_k is None or orta_k is None:
        return None
    sag_x = float(np.polyval(sag_k, satir))
    orta_x = float(np.polyval(orta_k, satir))
    genislik = sag_x - orta_x
    if genislik < ayarlar.SERIT_GENISLIK_MIN_PIKSEL \
            or genislik > ayarlar.SERIT_GENISLIK_MAX_PIKSEL:
        return None
    return orta_x, sag_x


def algila(kare, son_serit=None):
    """BGR kareden SeritBilgisi dondurur; goruntu bozuksa gecerli=False."""
    if kare is None or not isinstance(kare, np.ndarray) or kare.ndim != 3 \
            or kare.shape[0] < ayarlar.MIN_KARE_BOYUT \
            or kare.shape[1] < ayarlar.MIN_KARE_BOYUT:
        return SeritBilgisi(boyama="gecersiz kare")

    genislik = kare.shape[1]
    upt = max(1, min(ayarlar.SERIT_ROI_UPS, kare.shape[0] - 10))
    alt = max(upt + 10, min(ayarlar.SERIT_ROI_ALT, kare.shape[0] - 1))

    asfalt, cizgi = _maskeler(kare)
    kus = _kus_bakisi(asfalt, cizgi)
    sag_nokta, orta_nokta = _noktalari_topa(asfalt, cizgi, upt, alt)

    sag_k = _dogru_uyarla(sag_nokta, ayarlar.MIN_KENAR_SATIR)
    orta_k = _dogru_uyarla(orta_nokta, ayarlar.MIN_ORTA_SATIR)

    if sag_k is None and orta_k is None:
        return SeritBilgisi(kus_bakisi=kus, boyama="cizgi/kenar yok")

    # tek dogru varsa digerini onceki kareden gelen genislikle kur
    if orta_k is None and son_serit is not None and son_serit.gecerli \
            and son_serit.orta_x is not None and son_serit.sag_x is not None:
        eski_gen = son_serit.sag_x - son_serit.orta_x
        # sag dogrusunu eski genislik kadar sola kaydir
        orta_k = [sag_k[0], sag_k[1] - eski_gen]
    if sag_k is None and son_serit is not None and son_serit.gecerli \
            and son_serit.orta_x is not None and son_serit.sag_x is not None:
        eski_gen = son_serit.sag_x - son_serit.orta_x
        sag_k = [orta_k[0], orta_k[1] + eski_gen]

    # Olcum satiri SABITTIR. Daha once "cizginin gorunen en alt noktasi"
    # kullaniliyordu; ancak kesikli cizginin boslugu ROI'nin altina denk
    # geldiginde satir bir karede 354'ten 300'e zip liyordu. Bu ziplama
    # hatayi ve egimi (dolayisiyla turev terimini) bozup direksiyonu doyuma
    # sokuyordu. Sabit satir, kesikli cizgi bosluklarina karsi dayaniklidir:
    # dogrular tum ROI noktalarindan uyduruldugu icin satir 330'da deger
    # her zaman tanimlidir.
    olcum_satiri = int(max(upt + 1, min(ayarlar.SERIT_OLCUM_SATIRI, alt - 1)))

    olcu = _hedef(sag_k, orta_k, olcum_satiri)
    if olcu is None:
        return SeritBilgisi(kus_bakisi=kus, boyama="serit genisligi bozuk")
    orta_x, sag_x = olcu

    yarim = 0.5 * (sag_x - orta_x)
    merkez = 0.5 * (orta_x + sag_x)
    if yarim <= 1e-6:
        # iki sinir cakisti (bozuk olcum): bolme yapmadan gecersiz say
        return SeritBilgisi(kus_bakisi=kus, boyama="serit genisligi sifir")
    hata = (merkez - genislik / 2.0) / yarim

    # egim: ayni olcum satirinin yukarisindaki serit merkezinin yeri
    egim = 0.0
    olcu_ust = _hedef(sag_k, orta_k, olcum_satiri - ayarlar.EGIM_SATIR_MESAFESI)
    if olcu_ust is not None:
        o_usta, s_usta = olcu_ust
        yarim_ust = 0.5 * (s_usta - o_usta)
        if yarim_ust > 1e-6:
            merkez_ust = 0.5 * (o_usta + s_usta)
            hata_ust = (merkez_ust - genislik / 2.0) / yarim_ust
            egim = hata_ust - hata

    return SeritBilgisi(
        gecerli=True,
        hata=float(np.clip(hata, -ayarlar.HATA_HAM_SINIRI, ayarlar.HATA_HAM_SINIRI)),
        egim=float(np.clip(egim, -ayarlar.EGIM_SINIRI, ayarlar.EGIM_SINIRI)),
        orta_x=orta_x,
        sag_x=sag_x,
        kus_bakisi=kus,
        satir=olcum_satiri,
    )


class SeritAlgilayici(object):
    """Ardisik kareler arasinda hafiza tasiyan sarmalayici."""

    def __init__(self):
        self.son_bilgi = SeritBilgisi(boyama="baslangic")

    def isle(self, kare):
        bilgi = algila(kare, self.son_bilgi)
        if bilgi.gecerli:
            self.son_bilgi = bilgi
        return bilgi


def ciz(bilgi, kare):
    """Algilamayi gorunur kilan hata ayiklama goruntusu."""
    kopya = kare.copy()
    cv2.rectangle(
        kopya, (0, ayarlar.SERIT_ROI_UPS), (kopya.shape[1], ayarlar.SERIT_ROI_ALT),
        (60, 60, 60), 1,
    )
    satir = bilgi.satir if (bilgi is not None and bilgi.satir is not None) \
        else ayarlar.SERIT_OLCUM_SATIRI
    cv2.line(kopya, (0, satir), (kopya.shape[1], satir), (0, 255, 255), 1)
    cv2.line(
        kopya, (kopya.shape[1] // 2, satir - 25), (kopya.shape[1] // 2, satir + 25),
        (255, 0, 0), 2,
    )
    if bilgi is not None and bilgi.orta_x is not None:
        cv2.circle(kopya, (int(bilgi.orta_x), satir), 6, (0, 0, 255), 2)
    if bilgi is not None and bilgi.sag_x is not None:
        cv2.circle(kopya, (int(bilgi.sag_x), satir), 6, (0, 255, 0), 2)
    if bilgi is not None and bilgi.gecerli \
            and bilgi.orta_x is not None and bilgi.sag_x is not None:
        merkez = 0.5 * (bilgi.orta_x + bilgi.sag_x)
        cv2.circle(kopya, (int(merkez), satir), 8, (255, 255, 0), 2)
        metin = "sapma %.2f  egim %.2f" % (bilgi.hata, bilgi.egim)
    else:
        metin = "SERIT YOK: " + ((bilgi.boyama if bilgi is not None else "") or "")
    cv2.putText(kopya, metin, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2)
    return kopya
