"""Webots veri toplama controller'i.

Arac, robotaksi ile ayni serit/engel algilama ve kontrol modullerini kullanir;
boylece veri setindeki kareler gercek surus kosullarindan gelir. Her N adimda
kamera karesi incelenir; varsayilan olarak yalnizca tabela gorunen kareler
JPEG olarak kaydedilir ve Webots Recognition nesneleri YOLO etiketine cevrilir.
Ayni tabela kumesinin cok yakin tekrarlari ve hedefe ulasildiginda kayit
durur; boylece 200-400 kaliteli goruntu hedeflenir.

Moduller ../robotaksi altinda oldugu icin o klasor sys.path'e eklenir.
Webots controller'i kendi klasorunden calistirdigi icin yollar __file__
uzerinden hesaplanir; calisma dizinine bagimlilik yoktur.

Ortam degiskenleri:
    VERI_SURE             : toplam simulasyon suresi, sn (varsayilan 120,
                            0 = sinirsiz)
    VERI_ARALIGI          : kac adimda bir kare incelensin (varsayilan 5)
    VERI_KLASORU          : cikti kok klasoru (varsayilan Proje/veri)
    VERI_SADECE_ETIKETLI  : 1 = yalnizca tabela gorunen kareleri kaydet
                            (varsayilan 1); 0 = negatif ornekleri de kaydet
    VERI_HEDEF            : kaydedilecek goruntu hedefi (varsayilan 320,
                            0 = sinirsiz)
    VERI_TEKRAR_ARALIGI   : ayni tabela kumesi icin en kisa kayit araligi,
                            sn (varsayilan 0.4; 0 = tekrar filtresi kapali)
    VERI_SIRA_BASLANGIC   : dosya adindaki sira numarasinin baslangici
                            (varsayilan 0; coklu kosuda cakismayi onler)

Cikti:
    <VERI_KLASORU>/images/kare_<sira>_<zaman>.jpg
    <VERI_KLASORU>/labels/kare_<sira>_<zaman>.txt  (YOLO: sinif cx cy w h)
"""
import math
import os
import sys

import cv2
import numpy as np
from vehicle import Driver

_BURASI = os.path.dirname(os.path.abspath(__file__))
_PROJE_KLASORU = os.path.normpath(os.path.join(_BURASI, "..", ".."))
_ROBOTAKSI_KLASORU = os.path.normpath(os.path.join(_BURASI, "..", "robotaksi"))

if _ROBOTAKSI_KLASORU not in sys.path:
    sys.path.insert(0, _ROBOTAKSI_KLASORU)

import ayarlar  # noqa: E402
from algilama import engel, serit  # noqa: E402
from kontrol import direksiyon, hiz  # noqa: E402


def _env_sayi(ad, varsayilan):
    """Ortam degiskenini float olarak okur; bozuksa varsayilana doner."""
    ham = os.environ.get(ad)
    if ham is None or not str(ham).strip():
        return float(varsayilan)
    try:
        return float(str(ham).replace(",", "."))
    except (TypeError, ValueError):
        print("UYARI: %s gecersiz (%r), varsayilan %s kullaniliyor"
              % (ad, ham, varsayilan), flush=True)
        return float(varsayilan)


def _env_bayrak(ad, varsayilan):
    """Ortam degiskenini 0/1, true/false gibi degerlerden bayraga cevirir."""
    ham = os.environ.get(ad)
    if ham is None or not str(ham).strip():
        return bool(varsayilan)
    deger = str(ham).strip().lower()
    if deger in ("1", "true", "evet", "yes", "on"):
        return True
    if deger in ("0", "false", "hayir", "no", "off"):
        return False
    print("UYARI: %s gecersiz (%r), varsayilan %s kullaniliyor"
          % (ad, ham, "1" if varsayilan else "0"), flush=True)
    return bool(varsayilan)


VERI_SURE = max(0.0, _env_sayi("VERI_SURE", 120.0))
VERI_ARALIGI = max(1, int(round(_env_sayi("VERI_ARALIGI", 5.0))))
VERI_SADECE_ETIKETLI = _env_bayrak("VERI_SADECE_ETIKETLI", True)
VERI_HEDEF = max(0, int(round(_env_sayi("VERI_HEDEF", 320.0))))
VERI_TEKRAR_ARALIGI = max(0.0, _env_sayi("VERI_TEKRAR_ARALIGI", 0.4))
# Coklu kosuda dosya adlari cakismasin diye sira numarasi buradan baslar
VERI_SIRA_BASLANGIC = max(0, int(round(_env_sayi("VERI_SIRA_BASLANGIC", 0.0))))

_ham_klasor = os.environ.get("VERI_KLASORU", "").strip()
if _ham_klasor:
    _ham_klasor = os.path.expandvars(os.path.expanduser(_ham_klasor))
    if not os.path.isabs(_ham_klasor):
        # goreli yol Proje klasorune gore cozulur (Webots'un calisma
        # dizini surumden surume degisebildigi icin cwd'ye guvenilmez)
        _ham_klasor = os.path.join(_PROJE_KLASORU, _ham_klasor)
    VERI_KLASORU = os.path.normpath(os.path.abspath(_ham_klasor))
else:
    VERI_KLASORU = os.path.join(_PROJE_KLASORU, "veri")

GORUNTU_KLASORU = os.path.join(VERI_KLASORU, "images")
ETIKET_KLASORU = os.path.join(VERI_KLASORU, "labels")


def kare_oku(kamera):
    """Kamera cihazindan BGR numpy karesi uretir; hazir degilse None."""
    try:
        ham = kamera.getImage()
    except (ValueError, TypeError, AttributeError):
        # ilk ornekleme periyodu dolmadan getImage ValueError verir
        return None
    if not ham:
        return None
    gen = kamera.getWidth()
    yuk = kamera.getHeight()
    if len(ham) == gen * yuk * 4:
        dizi = np.frombuffer(ham, np.uint8).reshape((yuk, gen, 4))
        return cv2.cvtColor(dizi, cv2.COLOR_BGRA2BGR)
    dizi = np.frombuffer(ham, np.uint8)
    return cv2.imdecode(dizi, cv2.IMREAD_COLOR)


def _metin(deger):
    """Recognition model alanini guvenli bicimde metne cevirir."""
    if deger is None:
        return ""
    if isinstance(deger, bytes):
        return deger.decode("utf-8", "replace")
    return str(deger)


def _sinir_kutusu(nesne, gen, yuk):
    """Nesnenin goruntudeki kutusunu (cx, cy, w, h) 0-1 araliginda verir.

    Webots CameraRecognitionObject.getPositionOnImage() kutunun merkezini,
    getSizeOnImage() ise genislik/yuksekligi piksel olarak dondurur.
    Degerler goruntu sinirlarina kirpilir; gecersiz kutu None olur.
    """
    try:
        konum = nesne.getPositionOnImage()
        boyut = nesne.getSizeOnImage()
    except (AttributeError, TypeError, ValueError):
        return None
    if konum is None or boyut is None or len(konum) < 2 or len(boyut) < 2:
        return None
    try:
        cx, cy = float(konum[0]), float(konum[1])
        w, h = float(boyut[0]), float(boyut[1])
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (cx, cy, w, h)):
        return None
    if gen <= 0 or yuk <= 0 or w <= 0.0 or h <= 0.0:
        return None

    x1 = max(0.0, cx - w / 2.0)
    x2 = min(float(gen), cx + w / 2.0)
    y1 = max(0.0, cy - h / 2.0)
    y2 = min(float(yuk), cy + h / 2.0)
    if x2 - x1 < 1.0 or y2 - y1 < 1.0:
        return None

    return (
        (x1 + x2) / 2.0 / gen,
        (y1 + y2) / 2.0 / yuk,
        (x2 - x1) / gen,
        (y2 - y1) / yuk,
    )


def nesne_etiketleri(kamera, gen, yuk):
    """Bir kare icin YOLO satirlarini dondurur.

    Yalnizca model alani ayarlar.SINIF_ADLARI icinde olan nesneler alinir.
    Recognition yoksa veya API beklenmedik davranirsa bos liste doner.
    """
    try:
        nesneler = kamera.getRecognitionObjects()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return []
    if not nesneler:
        return []

    satirlar = []
    for nesne in nesneler:
        try:
            model = _metin(nesne.getModel()).strip()
        except (AttributeError, TypeError, ValueError):
            continue
        if model not in ayarlar.SINIF_ADLARI:
            continue
        sinif = ayarlar.SINIF_ADLARI.index(model)
        kutu = _sinir_kutusu(nesne, gen, yuk)
        if kutu is None:
            continue
        cx, cy, w, h = kutu
        satirlar.append("%d %.6f %.6f %.6f %.6f" % (sinif, cx, cy, w, h))
    return satirlar


def kare_kaydet(kare, kamera, zaman, sira):
    """Kareyi ve varsa etiketlerini yazar; yazilan etiket sayisini doner.

    Donus None ise kare kaydedilememistir. 0 ise kare kaydedilmis ama
    gorunen sinif yoktur (YOLO negatif ornegi); bu durumda .txt yazilmaz.
    """
    ad = "kare_%05d_%08.2f" % (sira, zaman)
    goruntu_yolu = os.path.join(GORUNTU_KLASORU, ad + ".jpg")
    try:
        basarili = cv2.imwrite(
            goruntu_yolu, kare,
            [int(cv2.IMWRITE_JPEG_QUALITY), 95],
        )
    except (cv2.error, OSError) as hata:
        print("UYARI: kare yazilamadi (%s): %s" % (goruntu_yolu, hata),
              flush=True)
        return None
    if not basarili:
        print("UYARI: kare yazilamadi: %s" % goruntu_yolu, flush=True)
        return None

    etiketler = nesne_etiketleri(kamera, kare.shape[1], kare.shape[0])
    if not etiketler:
        return 0

    etiket_yolu = os.path.join(ETIKET_KLASORU, ad + ".txt")
    try:
        with open(etiket_yolu, "w", encoding="utf-8") as dosya:
            dosya.write("\n".join(etiketler) + "\n")
    except OSError as hata:
        # goruntu kaldi, etiket yazilamadi: cift dosya bozulmasin diye
        # goruntuyu de silmeyi dene, en azindan tutarsiz cift birakma
        print("UYARI: etiket yazilamadi (%s): %s" % (etiket_yolu, hata),
              flush=True)
        try:
            os.remove(goruntu_yolu)
        except OSError:
            pass
        return None
    return len(etiketler)


def sinif_kumesi(kamera, gen, yuk):
    """Bir karede gorunen sinif adlarinin kumesini dondurur (tekrar filtresi)."""
    kume = set()
    try:
        nesneler = kamera.getRecognitionObjects()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return kume
    for nesne in nesneler or []:
        try:
            model = _metin(nesne.getModel()).strip()
        except (AttributeError, TypeError, ValueError):
            continue
        if model in ayarlar.SINIF_ADLARI:
            kume.add(model)
    return kume


def _simulasyonu_bitir(surucu, kod=0):
    """Controller bitince simulasyonu kapat; hata olsa da cokme."""
    # Webots, controller loglarini adim sinirlarinda isler; dongu kirlip
    # adimdan cikilmayinca son ozet satirlari kuyrukta kalip kayboluyor.
    # Bir adim daha atinca kuyruk isleniyor, sonra cikis yapilabilir.
    try:
        surucu.step()
    except Exception:  # noqa: BLE001 - simulasyon coktuyse sorun degil
        pass
    try:
        surucu.simulationQuit(kod)
    except Exception:  # noqa: BLE001 - eski surum / yetki sorunu
        pass


def ana():
    surucu = Driver()
    surucu.setSteeringAngle(0.0)
    surucu.setCruisingSpeed(0.0)

    try:
        os.makedirs(GORUNTU_KLASORU, exist_ok=True)
        os.makedirs(ETIKET_KLASORU, exist_ok=True)
    except OSError as hata:
        print("HATA: veri klasoru olusturulamadi (%s): %s"
              % (VERI_KLASORU, hata), flush=True)
        _simulasyonu_bitir(surucu, 1)
        return

    kamera = surucu.getDevice(ayarlar.KAMERA_AD)
    if kamera is None:
        print("HATA: '%s' kamerasi bulunamadi; veri toplanamaz."
              % ayarlar.KAMERA_AD, flush=True)
        _simulasyonu_bitir(surucu, 1)
        return
    try:
        kamera.enable(ayarlar.KAMERA_YENILEME)
    except Exception as hata:  # noqa: BLE001 - cihaz acilamazsa devam etme
        print("HATA: kamera acilamadi: %s" % hata, flush=True)
        _simulasyonu_bitir(surucu, 1)
        return

    # Recognition ayri bir akistir; kamerayi acmak onu acmaz.
    try:
        if kamera.hasRecognition():
            kamera.recognitionEnable(ayarlar.KAMERA_YENILEME)
            print("Recognition etkin (%.3f s periyot)"
                  % (ayarlar.KAMERA_YENILEME / 1000.0), flush=True)
        else:
            print("UYARI: kamerada Recognition yok; etiketler bos kalacak",
                  flush=True)
    except Exception as hata:  # noqa: BLE001 - recognition yoksa surus surer
        print("UYARI: Recognition acilamadi: %s" % hata, flush=True)

    lidar = surucu.getDevice(ayarlar.LIDAR_AD)
    if lidar is not None:
        try:
            lidar.enable(ayarlar.LIDAR_YENILEME)
        except Exception as hata:  # noqa: BLE001
            print("UYARI: lidar acilamadi: %s" % hata, flush=True)
            lidar = None
    else:
        print("UYARI: '%s' lidari yok; engel algilama devre disi"
              % ayarlar.LIDAR_AD, flush=True)

    serit_algila = serit.SeritAlgilayici()
    engel_algila = engel.EngelAlgilayici(lidar) if lidar is not None else None
    direksiyon_k = direksiyon.DireksiyonKontrolcusu()
    hiz_k = hiz.HizKontrolcusu()

    dt = ayarlar.ZAMAN_ADIMI / 1000.0
    zaman = 0.0
    adim = 0
    kaydedilen = 0
    etiketli = 0
    son_rapor = 0.0
    sinif_sayaci = dict((ad, 0) for ad in ayarlar.SINIF_ADLARI)
    son_kume = None
    son_kayit_zamani = -1e9
    bitti = False

    print("veri_toplayici basladi: sure=%s sn aralik=%d kare klasor=%s"
          % ("sinirsiz" if VERI_SURE <= 0.0 else "%.1f" % VERI_SURE,
             VERI_ARALIGI, VERI_KLASORU), flush=True)

    while surucu.step() != -1:
        zaman += dt
        adim += 1

        if VERI_SURE > 0.0 and zaman >= VERI_SURE:
            print("sure doldu (%.1f s), veri toplama bitiriliyor" % zaman,
                  flush=True)
            break

        kare = kare_oku(kamera)
        serit_b = serit_algila.isle(kare) if kare is not None else None
        engel_b = engel_algila.isle() if engel_algila is not None else None

        if serit_b is not None and serit_b.gecerli:
            egim = serit_b.egim
        else:
            egim = 0.0

        aci = direksiyon_k.hesapla(serit_b, engel_b, dt,
                                   surucu.getCurrentSpeed())
        surucu.setSteeringAngle(aci)

        hedef = hiz_k.hedef_hiz(egim, engel_b, duruyor=False)
        hiz_k.uygula(surucu, hedef, dt)
        surucu.setBrakeIntensity(0.0)

        if kare is not None and adim % VERI_ARALIGI == 0:
            kume = sinif_kumesi(kamera, kare.shape[1], kare.shape[0])
            kaydet = True
            # 1) yalnizca etiketli kareler
            if VERI_SADECE_ETIKETLI and not kume:
                kaydet = False
            # 2) ayni tabela kumesinin cok yakin tekrarlarini atla
            if kaydet and kume and kume == son_kume \
                    and (zaman - son_kayit_zamani) < VERI_TEKRAR_ARALIGI:
                kaydet = False
            if kaydet:
                yazilan = kare_kaydet(kare, kamera, zaman,
                                      VERI_SIRA_BASLANGIC + kaydedilen)
                if yazilan is not None:
                    kaydedilen += 1
                    etiketli += yazilan
                    if kume:
                        son_kume = kume
                    son_kayit_zamani = zaman
                    for ad in kume:
                        sinif_sayaci[ad] += 1
                    if kaydedilen % 20 == 0:
                        dagilim = ", ".join(
                            "%s:%d" % (ad, sinif_sayaci[ad])
                            for ad in ayarlar.SINIF_ADLARI if sinif_sayaci[ad])
                        print("kayit=%d/%s siniflar=%s"
                              % (kaydedilen,
                                 VERI_HEDEF if VERI_HEDEF > 0 else "sinirsiz",
                                 dagilim or "bos"), flush=True)
                    if VERI_HEDEF > 0 and kaydedilen >= VERI_HEDEF:
                        print("hedefe ulasildi (%d goruntu), bitiriliyor"
                              % kaydedilen, flush=True)
                        bitti = True
                        break

        if zaman - son_rapor >= 5.0:
            son_rapor = zaman
            print(
                "t=%6.1f hiz=%5.1f direksiyon=%+.3f kare=%d etiket=%d"
                % (zaman, surucu.getCurrentSpeed(), aci, kaydedilen, etiketli),
                flush=True,
            )

    toplam_kutu = etiketli
    if toplam_kutu > 0:
        for ad in ayarlar.SINIF_ADLARI:
            oran = sinif_sayaci[ad] / float(toplam_kutu)
            if oran > 0.5:
                print("UYARI: veri seti dengesiz; '%s' tum etiketlerin "
                      "%%%.0f'ini olusturuyor" % (ad, oran * 100.0),
                      flush=True)
    print("veri toplama bitti: %d kare, %d etiket, klasor=%s"
          % (kaydedilen, etiketli, VERI_KLASORU), flush=True)
    print("sinif dagilimi: %s"
          % ", ".join("%s:%d" % (ad, sinif_sayaci[ad])
                      for ad in ayarlar.SINIF_ADLARI), flush=True)
    del bitti  # dongu kirilirken kullanildi; okunurluk icin
    try:
        cv2.destroyAllWindows()
    except Exception:  # noqa: BLE001 - pencere yoksa sorun degil
        pass
    _simulasyonu_bitir(surucu, 0)


if __name__ == "__main__":
    try:
        ana()
    except Exception as hata:  # noqa: BLE001
        # hata olsa bile simulasyon kilitlenmesin
        print("HATA:", hata, flush=True)
        try:
            from vehicle import Driver as _Driver
            _Driver().simulationQuit(1)
        except Exception:  # noqa: BLE001
            pass
        raise
