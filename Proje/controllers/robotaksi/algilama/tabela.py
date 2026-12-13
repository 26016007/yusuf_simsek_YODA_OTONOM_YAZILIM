"""YOLO ile trafik tabelalarini tanir.

Model dosyasi henuz egitilmemis olabilir; bu durumda modul cokmez,
yalnizca bir kez uyari yazip bos sonuc dondurur. Tabela davranisi
(DUR'da durma) bu sinifin icinde tutulur.
"""
import os

import ayarlar


class TabelaAlgilayici(object):
    def __init__(self):
        self.model = None
        self.yukleme_denendi = False
        self.yukleme_hatasi = None
        self.sayac = 0
        self.son_sonuc = []
        self.dur_baslangic = None
        self.dur_durdu_zaman = None
        self.son_dur_zamani = -1e9
        self.gorulen = {}
        # Modeli basta yukle: acilis mesaji ("YOLO hazir") gercegi yansitsin
        self._model_yukle()

    # --- model ---
    def _model_yukle(self):
        if self.yukleme_denendi:
            return
        self.yukleme_denendi = True
        yol = os.path.abspath(ayarlar.MODEL_YOLU)
        if not os.path.exists(yol):
            self.yukleme_hatasi = "model yok: %s" % yol
            return
        try:
            from ultralytics import YOLO
            self.model = YOLO(yol)
        except Exception as hata:  # noqa: BLE001 - her turlu yukleme hatasi
            self.yukleme_hatasi = "model yuklenemedi: %s" % hata

    # --- algilama ---
    def _tabela_mesafeleri(self, kamera):
        """Recognition sensorunden {model: mesafe(m)} haritasi uretir.

        YOLO kutusu bir tabelanin ne kadar uzakta oldugunu dolayli soyler
        (kutu boyutu). Kamera ise `Recognition` ile tabelalarin 3B konumunu
        verir; bu, "ne zaman durayim" kararini kutu boyutundan cok daha
        guvenilir kilar. Sensor yoksa/hataliysa bos sozluk doner ve karar
        kutu boyutuna duser.
        """
        if kamera is None:
            return {}
        try:
            nesneler = kamera.getRecognitionObjects()
        except Exception:  # noqa: BLE001 - recognition yoksa sorun degil
            return {}
        mesafeler = {}
        for nesne in nesneler or []:
            try:
                model = nesne.getModel()
                if isinstance(model, bytes):
                    model = model.decode("utf-8", "ignore")
                if not model:
                    continue
                x, y, z = nesne.getPosition()
                dist = (x * x + y * y + z * z) ** 0.5
                if model not in mesafeler or dist < mesafeler[model]:
                    mesafeler[model] = dist
            except Exception:  # noqa: BLE001 - tek nesne hatasi tumunu bozmasin
                continue
        return mesafeler

    def isle(self, kare, zaman, kamera=None):
        """Her cagrida sayar; yalnizca TABELA_ARALIGI'nda bir model calisir."""
        self.sayac += 1
        if self.model is None and not self.yukleme_denendi:
            self._model_yukle()
        if self.model is None:
            return self.son_sonuc
        if self.sayac % ayarlar.TABELA_ARALIGI != 0:
            return self.son_sonuc

        try:
            sonuclar = self.model.predict(kare, conf=ayarlar.GUVEN_ESIGI, verbose=False)
        except Exception:  # noqa: BLE001 - tahmin hatasi simulasyonu durdurmasin
            return self.son_sonuc
        if not sonuclar:
            return self.son_sonuc

        kutular = []
        for kutu in sonuclar[0].boxes:
            sinif = int(kutu.cls[0])
            guven = float(kutu.conf[0])
            x1, y1, x2, y2 = [float(v) for v in kutu.xyxy[0]]
            if 0 <= sinif < len(ayarlar.SINIF_ADLARI):
                ad = ayarlar.SINIF_ADLARI[sinif]
            else:
                ad = str(sinif)
            kutular.append({"sinif": ad, "guven": guven,
                            "kutu": (x1, y1, x2, y2),
                            "boyut": (y2 - y1) / float(kare.shape[0])})
        self.son_sonuc = kutular

        if ayarlar.TABELA_TESHIS and kutular:
            print("  yolo: " + ", ".join(
                "%s %.2f boyut=%.3f" % (k["sinif"], k["guven"], k["boyut"])
                for k in kutular), flush=True)

        # DUR tabelasi: yalnizca tabela yakinken dur (uzaktan goren ilk karede degil).
        # Once gercek mesafe (Recognition) denenir; yoksa kutu boyutu kullanilir.
        mesafeler = self._tabela_mesafeleri(kamera)
        dur_mesafe = mesafeler.get("dur")
        for k in kutular:
            if k["sinif"] != "dur" or k["guven"] < ayarlar.GUVEN_ESIGI:
                continue
            if dur_mesafe is not None:
                yakinda = dur_mesafe <= ayarlar.DUR_DURMA_MESAFESI
            else:
                yakinda = k.get("boyut", 0.0) >= ayarlar.DUR_EN_KUCUK_BOYUT
            if not yakinda:
                continue
            if zaman - self.son_dur_zamani > ayarlar.DUR_TEKRAR_ARALIGI:
                if self.dur_baslangic is None:
                    self.dur_baslangic = zaman
                    self.son_dur_zamani = zaman
                    if ayarlar.TABELA_TESHIS:
                        print("  DUR tetiklendi t=%.1f recognition=%s"
                              % (zaman, dur_mesafe), flush=True)
            break
        return kutular

    # --- DUR davranisi ---
    def duruyor_mu(self, zaman, hiz=None):
        """DUR'da durma karari.

        Bekleme, tespit anindan degil aracin GERCEKTEN durdugu andan sayilir;
        aksi halde 2,5 s'lik sure fren yaparken tukeniyor ve arac tabelanin
        onunde tam durmadan yeniden gaz veriyordu. `hiz` verilmezse eski
        davranis (tespitten itibaren DUR_SURESI) korunur.
        """
        if self.dur_baslangic is None:
            return False
        if hiz is None:
            if zaman - self.dur_baslangic < ayarlar.DUR_SURESI:
                return True
            self.dur_baslangic = None
            return False
        # durduysa durus anini kaydet
        if abs(hiz) <= ayarlar.DUR_DURMA_HIZI and self.dur_durdu_zaman is None:
            self.dur_durdu_zaman = zaman
        # durus anindan itibaren DUR_SURESI kadar bekle
        if self.dur_durdu_zaman is not None \
                and zaman - self.dur_durdu_zaman >= ayarlar.DUR_SURESI:
            self.dur_baslangic = None
            self.dur_durdu_zaman = None
            return False
        # guvenlik: fren tutmazsa bile en gec DUR_AZAMI_BEKLEME'de birak
        if zaman - self.dur_baslangic >= ayarlar.DUR_AZAMI_BEKLEME:
            self.dur_baslangic = None
            self.dur_durdu_zaman = None
            return False
        return True

    # --- cizim ---
    def ciz(self, kare, kutular):
        import cv2
        for k in kutular:
            x1, y1, x2, y2 = [int(v) for v in k["kutu"]]
            renk = (0, 255, 255)
            cv2.rectangle(kare, (x1, y1), (x2, y2), renk, 2)
            etiket = "%s %.2f" % (k["sinif"], k["guven"])
            cv2.putText(kare, etiket, (x1, max(15, y1 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, renk, 2)
        return kare

    def durum_metni(self):
        if self.model is not None:
            return "YOLO hazir"
        if self.yukleme_hatasi:
            return "YOLO yok: " + self.yukleme_hatasi
        return "YOLO yuklenmedi"
