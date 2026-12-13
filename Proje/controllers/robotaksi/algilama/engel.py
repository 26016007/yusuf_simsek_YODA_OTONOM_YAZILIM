"""Lidar verisinden ondeki engelleri bulur.

Lidar tavanda, hafif asagi egik durur. Bu yuzden zemine carpan isinlar
sabit bir mesafede (yaklasik 9-13 m) yankilanir. Engel esigi bu yankidan
kucuk secildigi surece zemin yanlislikla engel sayilmaz.

Lidar indeksleri soldan saga artar: 0 en sol, n/2 tam on, n-1 en sag.
"""
import math

import ayarlar


class EngelBilgisi(object):
    """Lidar taramasinin on koni icindeki ozeti."""

    def __init__(self, mesafe=float("inf"), aci=0.0, var=False,
                 sol_serbest=True, sag_serbest=True,
                 ham_mesafe=float("inf"), konide_sayi=0, gecerli_sayi=0,
                 yanda_mesafe=float("inf"), onumuzde_mesafe=float("inf")):
        self.mesafe = mesafe        # en yakin engelin uzakligi (m)
        self.aci = aci              # engelin yonu (+ sol, - sag), rad
        self.var = var              # on konide esikten yakin engel var mi
        self.sol_serbest = sol_serbest
        self.sag_serbest = sag_serbest
        # Genis yanal toleransla olculen "hala onumuzde mi" mesafesi. Kacinma
        # sirasinda arac sol seride kacinca engel dar filtreden cikar; bu
        # olcum engel gercekten gecilene kadar seride donusu engeller.
        self.onumuzde_mesafe = onumuzde_mesafe
        # Tum lidar fov'unda (yanlar dâhil) en yakin nesne. Kacinma
        # manevrasinda "engel hala yanimda mi" sorusunu yanitlar; on koni
        # yanal filtresi engeli erken eleyip zamansiz seride donuse yol
        # actigi icin gerekli.
        self.yanda_mesafe = yanda_mesafe
        # teshis icin ham lidar ozeti (filtrelerden once)
        self.ham_mesafe = ham_mesafe
        self.konide_sayi = konide_sayi
        self.gecerli_sayi = gecerli_sayi


class EngelAlgilayici(object):
    """Lidar cihazini saran ince bir katman."""

    def __init__(self, lidar):
        self.lidar = lidar
        self.adim = ayarlar.LIDAR_ADIM_ILK  # rad/indeks (ilk taramada guncellenir)

    def _indeks_araligi(self, n, yarim_aci_derece):
        if self.adim <= 0.0 or n <= 0:
            return 0, max(0, n - 1)
        adim = self.adim
        kac = int(round(math.radians(yarim_aci_derece) / adim))
        merkez = n // 2
        return max(0, merkez - kac), min(n - 1, merkez + kac)

    def _sektor_mesafe(self, olcum, bas, son):
        """[bas, son] indeksleri arasindaki en kisa gecerli mesafe."""
        en_az = float("inf")
        for i in range(bas, son + 1):
            v = olcum[i]
            if v == float("inf"):
                continue
            if v < en_az:
                en_az = v
        return en_az

    def _kume_araligi(self, olcum, i, v, bas, son):
        """i isiniyle ayni mesafedeki bitisik isinlerin [bas, son] araligi.

        Yanal konum hesaplanirken tek bir isinin (koni kenarina denk gelen)
        acisi yerine kumenin ORTA isini kullanilir. Aksi halde koni kenarindaki
        bir direk "1,5 m yanda" gibi gorunup kendi seridimizdeki engel
        saniliyordu; oysa gercek yanal uzakligi ~3 m'dir.
        """
        ilk = i
        son_i = i
        for yon in (-1, 1):
            j = i + yon
            while bas <= j <= son:
                v2 = olcum[j]
                if v2 == float("inf") or v2 < 0.0:
                    break
                if abs(v2 - v) > ayarlar.ENGEL_KUME_TOLERANS:
                    break
                if yon < 0:
                    ilk = j
                else:
                    son_i = j
                j += yon
        return ilk, son_i

    def _kume_boyu(self, olcum, i, v, bas, son):
        """i isiniyle ayni mesafede kac bitisik isin var, sayar.

        Ince nesneler (tabela diregi ~1 isin) ile gercek engelleri (varil
        ~3+ isin) ayirir; tek isinlik yansimalar sahte engel uretmesin.
        """
        sayi = 1
        for yon in (-1, 1):
            j = i + yon
            while bas <= j <= son:
                v2 = olcum[j]
                if v2 == float("inf") or v2 < 0.0:
                    break
                if abs(v2 - v) > ayarlar.ENGEL_KUME_TOLERANS:
                    break
                sayi += 1
                j += yon
        return sayi

    @staticmethod
    def _topla(olcum, aralik):
        """Gecerli (sonlu, pozitif) olcumleri (indeks, mesafe) olarak toplar."""
        gecerli = []
        for i in aralik:
            v = olcum[i]
            if v == float("inf") or v < 0.0:
                continue
            gecerli.append((i, v))
        return gecerli

    @staticmethod
    def _yuzey_mi(gecerli, v, koni_uzunlugu):
        """Ayni mesafede cok sayida isin varsa zemin/duvar yuzeyidir."""
        ayni = sum(1 for (_j, v2) in gecerli
                   if abs(v2 - v) <= ayarlar.ENGEL_YAYGIN_TOLERANS)
        if koni_uzunlugu <= 0:
            return False
        return ayni / float(koni_uzunlugu) > ayarlar.ENGEL_YAYGIN_ORANI

    def isle(self):
        olcum = self.lidar.getRangeImage()
        if not olcum:
            return EngelBilgisi()
        n = len(olcum)
        fov = self.lidar.getFov()
        if n > 0 and fov > 0:
            self.adim = fov / float(n)

        bas, son = self._indeks_araligi(n, ayarlar.LIDAR_ON_ACI)
        aralik = list(range(bas, son + 1))
        gecerli = self._topla(olcum, aralik)

        # "Hala onumuzde mi" olcumu cekirdek koniden DAHA GENIS bir konide
        # yapilir. Kacinma sirasinda arac yana kacinca engel 20 derecenin
        # disina cikar; yalnizca cekirdek koni kullanilsaydi engel "yok"
        # sanilir, arac engeli daha gecmeden seridine doner ve ona carpar.
        genis_bas, genis_son = self._indeks_araligi(n, ayarlar.ENGEL_GENIS_ACI)
        genis_aralik = list(range(genis_bas, genis_son + 1))
        gecerli_genis = self._topla(olcum, genis_aralik)

        en_yakin = float("inf")
        en_yakin_i = n // 2
        merkez_i = n // 2

        onumuzde = float("inf")   # genis koni + genis yanal tolerans
        for i, v in gecerli_genis:
            if v > ayarlar.ENGEL_MESAFESI:
                continue
            if self._yuzey_mi(gecerli_genis, v, len(genis_aralik)):
                continue
            if self._kume_boyu(olcum, i, v, genis_bas, genis_son) \
                    < ayarlar.ENGEL_EN_AZ_ISIN:
                continue
            aci_i = (merkez_i - i) * self.adim
            if abs(v * math.sin(aci_i)) > ayarlar.ENGEL_GENIS_YANAL_GENISLIGI:
                continue
            if v < onumuzde:
                onumuzde = v

        for i, v in gecerli:
            # zeminden gelen uzak yankilari yok say
            if v > ayarlar.ENGEL_MESAFESI:
                continue
            # yanal konum filtresi: yalnizca kendi seridimizdeki nesneler.
            # Tabela direkleri gibi yol kenarindaki nesneler boylece elenir.
            # Konum, kumenin ORTA isinindan olculur (bkz. _kume_araligi).
            ilk_i, son_i = self._kume_araligi(olcum, i, v, bas, son)
            aci_i = (merkez_i - (ilk_i + son_i) / 2.0) * self.adim
            # Cekirdek koni: koni KENARINA denk gelen yola paralel yuzeyler
            # (kaldirim/bordur) "engel" sanilmasin. Gercek varil serit
            # merkezinde oldugundan ~0-10 derecede gorunur.
            if abs(aci_i) > math.radians(ayarlar.ENGEL_CORE_ACI):
                continue
            yanal = v * math.sin(aci_i)
            # genis yuzey filtresi: zemin/duvar bircok isinda ayni mesafede
            # Oran TUM koniye bolunur: zemin yankisi menzil sonunda kalip
            # cogu isin "inf" dondugunde bile yuzey ayrimi dogru calisir.
            if self._yuzey_mi(gecerli, v, len(aralik)):
                continue
            # ince nesne filtresi: tabela diregi gibi tek isinlik yansimalar
            # sahte engel uretmesin; gercek engeller birden cok isin dondurur.
            if self._kume_boyu(olcum, i, v, bas, son) < ayarlar.ENGEL_EN_AZ_ISIN:
                continue
            if abs(yanal) > ayarlar.ENGEL_YARI_SERIT_GENISLIGI:
                continue
            if v < en_yakin:
                en_yakin = v
                en_yakin_i = i

        # yan seritler bos mu? (10-45 derece arasi)
        sol_bas, sol_son = (self._indeks_araligi(n, ayarlar.YAN_SEKTOR_DIS)[0],
                            self._indeks_araligi(n, ayarlar.YAN_SEKTOR_IC)[0])
        sag_bas, sag_son = (self._indeks_araligi(n, ayarlar.YAN_SEKTOR_IC)[1],
                            self._indeks_araligi(n, ayarlar.YAN_SEKTOR_DIS)[1])
        sol_mesafe = self._sektor_mesafe(olcum, sol_bas, sol_son)
        sag_mesafe = self._sektor_mesafe(olcum, sag_bas, sag_son)

        var = en_yakin <= ayarlar.ENGEL_MESAFESI
        ham_mesafe = min((v for (_i, v) in gecerli), default=float("inf"))

        # YALNIZCA YAN SEKTORLER (40-90 derece) taranir. Burada lidar isinlari
        # neredeyse yataydir; zemin en yakin ~7,2 m'de yankilanir. Varil
        # yanimizdan gecerken ~3,5 m dondurur, yaklasirken ~4-5 m'de sektore
        # girer. Boylece "engel hala yanimda mi" sorusu zeminden ve yol
        # kenarindaki tabela direklerinden (yan sektorde ~6,9 m) etkilenmeden
        # yanitlanir. Tum fov kullanilsaydi zemin yankisi (6-9 m) esigi
        # surekli asar ve donus hic baslamazdi.
        yan_bas_l, yan_son_l = (self._indeks_araligi(n, 90)[0],
                                self._indeks_araligi(n, 40)[0])
        yan_bas_r, yan_son_r = (self._indeks_araligi(n, 40)[1],
                                self._indeks_araligi(n, 90)[1])
        yanda_mesafe = min(self._sektor_mesafe(olcum, yan_bas_l, yan_son_l),
                           self._sektor_mesafe(olcum, yan_bas_r, yan_son_r))

        if not var:
            return EngelBilgisi(
                sol_serbest=sol_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
                sag_serbest=sag_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
                ham_mesafe=ham_mesafe,
                konide_sayi=len(aralik),
                gecerli_sayi=len(gecerli),
                yanda_mesafe=yanda_mesafe,
                onumuzde_mesafe=onumuzde,
            )

        aci = (n / 2.0 - en_yakin_i) * self.adim
        return EngelBilgisi(
            mesafe=en_yakin,
            aci=aci,
            var=True,
            sol_serbest=sol_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
            sag_serbest=sag_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
            ham_mesafe=ham_mesafe,
            onumuzde_mesafe=onumuzde,
            konide_sayi=len(aralik),
            gecerli_sayi=len(gecerli),
            yanda_mesafe=yanda_mesafe,
        )

    def ciz(self, kare, bilgi):
        """Kamera goruntusune lidar uyarisini yazar."""
        import cv2
        if bilgi.var:
            metin = "ENGEL %.1f m (%.0f derece)" % (
                bilgi.mesafe, math.degrees(bilgi.aci))
            renk = (0, 0, 255)
        else:
            metin = "yol acik"
            renk = (0, 200, 0)
        cv2.putText(kare, metin, (10, kare.shape[0] - 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)
        return kare
