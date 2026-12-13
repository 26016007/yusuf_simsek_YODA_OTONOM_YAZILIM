"""Webots ana controller'i: otonom surus dongusu.

Sirasiyla:
  1. Kameradan kare al, serit sapmasini olc (algilama/serit.py).
  2. Lidar ile ondeki engeli kontrol et (algilama/engel.py).
  3. YOLO ile tabelalari tanir, DUR'da durur (algilama/tabela.py).
  4. Sapma + engel kararindan direksiyon acisini uret (kontrol/direksiyon.py).
  5. Hizi ayarla (kontrol/hiz.py).

Ayiklamak icin iki pencere acilir: tespit edilen cizgilerin cizildigi
kamera goruntusu ve kus bakisi (perspektif) goruntusu. Batch modunda
pencere acilmaz.
"""
import math
import os
import sys

import cv2
import numpy as np
from vehicle import Driver

# moduller controller klasorunden yuklenir
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ayarlar  # noqa: E402
from algilama import engel, serit, tabela, trafik  # noqa: E402
from kontrol import direksiyon, hiz  # noqa: E402


def kare_oku(kamera):
    """Kamera cihazindan BGR numpy karesi uretir."""
    ham = kamera.getImage()
    if not ham:
        return None
    gen = kamera.getWidth()
    yuk = kamera.getHeight()
    if len(ham) == gen * yuk * 4:
        dizi = np.frombuffer(ham, np.uint8).reshape((yuk, gen, 4))
        return cv2.cvtColor(dizi, cv2.COLOR_BGRA2BGR)
    dizi = np.frombuffer(ham, np.uint8)
    return cv2.imdecode(dizi, cv2.IMREAD_COLOR)


def ana():
    surucu = Driver()
    surucu.setSteeringAngle(0.0)
    surucu.setCruisingSpeed(0.0)

    kamera = surucu.getDevice(ayarlar.KAMERA_AD)
    kamera.enable(ayarlar.KAMERA_YENILEME)
    # DUR tabelasina olan mesafe icin Recognition ayri bir akis; yalnizca
    # enable() goruntuyu acar. Yoksa Webots "disabled device" hatasi verir.
    try:
        kamera.recognitionEnable(ayarlar.KAMERA_YENILEME)
    except Exception:  # noqa: BLE001 - recognition yoksa kutu boyutuna duseriz
        pass
    lidar = surucu.getDevice(ayarlar.LIDAR_AD)
    lidar.enable(ayarlar.LIDAR_YENILEME)

    serit_algila = serit.SeritAlgilayici()
    engel_algila = engel.EngelAlgilayici(lidar)
    tabela_algila = tabela.TabelaAlgilayici()
    direksiyon_k = direksiyon.DireksiyonKontrolcusu()
    hiz_k = hiz.HizKontrolcusu()
    trafik_isigi = trafik.TrafikIsigi(surucu)
    arac_dugum = surucu.getFromDef(ayarlar.ARAC_DEF_ADI)

    dt = ayarlar.ZAMAN_ADIMI / 1000.0
    zaman = 0.0
    adim = 0
    son_rapor = 0.0
    son_kayit = -1e9
    pencere = ayarlar.PENCERE_GOSTER
    onceki_konum = None

    if ayarlar.KAYIT_KLASORU:
        os.makedirs(ayarlar.KAYIT_KLASORU, exist_ok=True)

    print("robotaksi basladi:", tabela_algila.durum_metni(), flush=True)

    while surucu.step() != -1:
        zaman += dt
        adim += 1

        if ayarlar.SURE_SINIRI > 0.0 and zaman >= ayarlar.SURE_SINIRI:
            print("sure siniri doldu (%.1f s), bitiriliyor" % zaman, flush=True)
            break

        kare = kare_oku(kamera)
        serit_b = serit_algila.isle(kare) if kare is not None else None
        engel_b = engel_algila.isle()
        # Tabela tespiti once calisir; DUR karari ayni karede degerlendirilsin
        tablolar = tabela_algila.isle(kare, zaman, kamera) \
            if kare is not None else []
        dur = tabela_algila.duruyor_mu(zaman, surucu.getCurrentSpeed())
        # Trafik isigi: kirmizida ve isik onumuzdeyken dur
        arac_konum = arac_dugum.getPosition() if arac_dugum is not None else None
        # Gercekten kat edilen mesafe (m): engelden kacinma karari verilen hiz
        # komutuna degil, Supervisor'dan okunan konum farkina dayanir.
        yol_mesafesi = 0.0
        if arac_konum is not None and onceki_konum is not None:
            yol_mesafesi = math.dist(arac_konum, onceki_konum)
            if yol_mesafesi > 1.0:   # isinlanma / sahne sifirlama korumasi
                yol_mesafesi = 0.0
        onceki_konum = arac_konum
        arac_yon = None
        if arac_dugum is not None:
            try:
                m = arac_dugum.getOrientation()
                arac_yon = (m[0], m[3])  # yerel x ekseni = aracin ilerleme yonu
            except Exception:  # noqa: BLE001 - yon yoksa oklit mesafesine duser
                arac_yon = None
        trafik_dur = trafik_isigi.durmali_mi(zaman, arac_konum, arac_yon)
        if trafik_dur:
            dur = True

        if serit_b is not None and serit_b.gecerli:
            egim = serit_b.egim
        else:
            egim = 0.0

        aci = direksiyon_k.hesapla(serit_b, engel_b, dt, yol_mesafesi)
        surucu.setSteeringAngle(aci)

        hedef = hiz_k.hedef_hiz(egim, engel_b, duruyor=dur,
                                kacinma=direksiyon_k.kacma_modu)
        hiz_k.uygula(surucu, hedef, dt)
        surucu.setBrakeIntensity(ayarlar.FREN_GUCU if dur else 0.0)

        # pencere ve rapor
        if zaman - son_kayit >= ayarlar.KAYIT_ARALIGI and kare is not None \
                and ayarlar.KAYIT_KLASORU:
            son_kayit = zaman
            goruntu = serit.ciz(serit_b, kare)
            tabela_algila.ciz(goruntu, tablolar)
            engel_algila.ciz(goruntu, engel_b)
            ad_yol = "%s/kare_%05.1f.png" % (ayarlar.KAYIT_KLASORU, zaman)
            cv2.imwrite(ad_yol, goruntu)
            if serit_b is not None and serit_b.kus_bakisi is not None:
                cv2.imwrite("%s/kus_%05.1f.png" % (ayarlar.KAYIT_KLASORU, zaman),
                            serit_b.kus_bakisi)

        if kare is not None and pencere and adim % ayarlar.GORUNTULEME_ARALIGI == 0:
            goruntu = serit.ciz(serit_b, kare)
            tabela_algila.ciz(goruntu, tablolar)
            engel_algila.ciz(goruntu, engel_b)
            try:
                cv2.imshow("robotaksi - serit", goruntu)
                if serit_b is not None and serit_b.kus_bakisi is not None:
                    cv2.imshow("robotaksi - kus bakisi", serit_b.kus_bakisi)
                cv2.waitKey(1)
            except cv2.error:
                pencere = False  # ekran yoksa bir daha denemeyip devam et

        if zaman - son_rapor >= ayarlar.RAPOR_ARALIGI:
            son_rapor = zaman
            print(
                "t=%6.1f hiz=%5.1f direksiyon=%+.3f sapma=%s engel=%s %s"
                % (
                    zaman,
                    surucu.getCurrentSpeed(),
                    aci,
                    ("%+.2f" % serit_b.hata) if serit_b and serit_b.gecerli else "--",
                    ("%.1f m" % engel_b.mesafe) if engel_b.var else "yok",
                    "KACINMA" if direksiyon_k.kacma_modu else "",
                ),
                flush=True,
            )
            if ayarlar.ENGEL_TESHIS:
                print(
                    "  lidar koni=%d gecerli=%d ham=%.2f kabul=%.2f"
                    % (
                        engel_b.konide_sayi,
                        engel_b.gecerli_sayi,
                        engel_b.ham_mesafe,
                        engel_b.mesafe,
                    ),
                    flush=True,
                )
            if ayarlar.TABELA_TESHIS and arac_konum is not None:
                print("  konum=(%.1f, %.1f) isik=%s"
                      % (arac_konum[0], arac_konum[1],
                         trafik_isigi.durum_metni(zaman)), flush=True)
            if ayarlar.SERIT_TESHIS:
                if serit_b is not None and serit_b.gecerli:
                    print("  serit hata=%+.2f egim=%+.2f satir=%s orta=%.0f sag=%.0f"
                          % (serit_b.hata, serit_b.egim, serit_b.satir,
                             serit_b.orta_x, serit_b.sag_x), flush=True)
                else:
                    print("  serit yok: %s" % (
                        serit_b.boyama if serit_b is not None else "-"), flush=True)

    cv2.destroyAllWindows()
    print("simulasyon kapandi", flush=True)
    # Batch modunda Webots controller bitince kendiliginden kapanmiyor;
    # simulasyonu acikca sonlandir ki kosular arkada asili kalmasin.
    try:
        surucu.simulationQuit(0)
    except Exception:  # noqa: BLE001 - eski surumlerde/no supervisor olsa da devam
        pass


if __name__ == "__main__":
    try:
        ana()
    except Exception as hata:  # noqa: BLE001
        # hata olsa bile simulasyon kilitlenmesin
        print("HATA:", hata, flush=True)
        try:
            from vehicle import Driver
            Driver().simulationQuit(1)
        except Exception:  # noqa: BLE001
            pass
        raise
