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
                 ham_mesafe=float("inf"), konide_sayi=0, gecerli_sayi=0):
        self.mesafe = mesafe        # en yakin engelin uzakligi (m)
        self.aci = aci              # engelin yonu (+ sol, - sag), rad
        self.var = var              # on konide esikten yakin engel var mi
        self.sol_serbest = sol_serbest
        self.sag_serbest = sag_serbest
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
        gecerli = []
        for i in aralik:
            v = olcum[i]
            if v == float("inf") or v < 0.0:
                continue
            gecerli.append((i, v))

        en_yakin = float("inf")
        en_yakin_i = n // 2
        merkez_i = n // 2
        for i, v in gecerli:
            # zeminden gelen uzak yankilari yok say
            if v > ayarlar.ENGEL_MESAFESI:
                continue
            # yanal konum filtresi: yalnizca kendi seridimizdeki nesneler.
            # Tabela direkleri gibi yol kenarindaki nesneler boylece elenir.
            aci_i = (merkez_i - i) * self.adim
            yanal = v * math.sin(aci_i)
            if abs(yanal) > ayarlar.ENGEL_YARI_SERIT_GENISLIGI:
                continue
            # genis yuzey filtresi: zemin/duvar bircok isinda ayni mesafede
            ayni = sum(1 for (_j, v2) in gecerli
                       if abs(v2 - v) <= ayarlar.ENGEL_YAYGIN_TOLERANS)
            # Oran TUM koniye bolunur: zemin yankisi menzil sonunda kalip
            # cogu isin "inf" dondugunde bile yuzey ayrimi dogru calisir.
            if aralik and ayni / float(len(aralik)) > ayarlar.ENGEL_YAYGIN_ORANI:
                continue
            # ince nesne filtresi: tabela diregi gibi tek isinlik yansimalar
            # sahte engel uretmesin; gercek engeller birden cok isin dondurur.
            if self._kume_boyu(olcum, i, v, bas, son) < ayarlar.ENGEL_EN_AZ_ISIN:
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
        if not var:
            return EngelBilgisi(
                sol_serbest=sol_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
                sag_serbest=sag_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
                ham_mesafe=ham_mesafe,
                konide_sayi=len(aralik),
                gecerli_sayi=len(gecerli),
            )

        aci = (n / 2.0 - en_yakin_i) * self.adim
        return EngelBilgisi(
            mesafe=en_yakin,
            aci=aci,
            var=True,
            sol_serbest=sol_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
            sag_serbest=sag_mesafe > ayarlar.YAN_SERIT_BOS_MESAFE,
            ham_mesafe=ham_mesafe,
            konide_sayi=len(aralik),
            gecerli_sayi=len(gecerli),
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
