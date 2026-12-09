"""Serit sapmasindan direksiyon acisi uretir.

Kontrol iki katmanlidir:
  * PID: anlik sapmayi (hata) ve ilerideki viraji (egim) direksiyona cevirir.
  * Durum makinesi: on konide engel varsa hedef yanal konum sol seride
    kaydirilir (KACINMA_OFFSETI), engel gecildikten sonra geri donulur.

Isaret kurali: Webots'ta pozitif direksiyon acisi araci saga dondurur.
Serit hatasi da pozitifken "merkez sagda" demektir; bu yuzden isaretler
dogrudan toplanabilir.
"""
import ayarlar


class DireksiyonKontrolcusu(object):
    def __init__(self):
        self.integral = 0.0
        self.onceki_hata = 0.0
        self.son_acilar = 0.0

        self.kacma_modu = False
        self.kacma_suresi = 0.0
        self.gecilen_mesafe = 0.0
        self.hedef_offset = 0.0
        self.aktif_offset = 0.0
        self.kacma_onay = 0       # ust uste kac kare engel goruldu

    # --- yardimci ---
    @staticmethod
    def _sinirla(deger, alt, ust):
        return max(alt, min(ust, deger))

    def _engel_karari(self, engel_bilgisi, dt, hiz):
        """Engelden kacinma durum makinesi; hedef yanal kaymayi dondurur.

        Yanlis alarmlara karsi engel bir kac kare ust uste gorulmeden
        kacinma baslamaz. Hedef kayma aniden degil, KACINMA_DEGISIM_HIZI
        kadar kademeli uygulanir; aksi halde direksiyon doyuma girip
        araci savuruyor.
        """
        engel_onde = engel_bilgisi is not None and engel_bilgisi.var

        if not self.kacma_modu:
            self.kacma_onay = self.kacma_onay + 1 if engel_onde else 0
            if self.kacma_onay >= ayarlar.KACINMA_ONAY_ADIM:
                self.kacma_modu = True
                self.kacma_suresi = 0.0
                self.gecilen_mesafe = 0.0
                self.hedef_offset = ayarlar.KACINMA_OFFSETI
                self.kacma_onay = 0
        else:
            self.kacma_suresi += dt
            if engel_onde:
                # engel hala onumuzde: yan seritte kal
                self.gecilen_mesafe = 0.0
            else:
                # engel gorus alanindan cikti; guvenli mesafe kadar ilerle
                # NOT: arac hizi km/h gelir, metre icin m/s'ye cevrilir
                self.gecilen_mesafe += max(0.0, hiz) / ayarlar.KMH_MPS * dt
            if (not engel_onde and self.gecilen_mesafe >= ayarlar.KACINMA_SERBEST_MESAFE) \
                    or self.kacma_suresi >= ayarlar.KACINMA_SURESI:
                self.kacma_modu = False
                self.hedef_offset = 0.0
                self.kacma_onay = 0

        # hedefe kademeli yaklas (ani offset direksiyonu doyuruyordu)
        adim = ayarlar.KACINMA_DEGISIM_HIZI * dt
        if self.aktif_offset < self.hedef_offset:
            self.aktif_offset = min(self.hedef_offset, self.aktif_offset + adim)
        elif self.aktif_offset > self.hedef_offset:
            self.aktif_offset = max(self.hedef_offset, self.aktif_offset - adim)
        return self.aktif_offset

    def hesapla(self, serit_bilgisi, engel_bilgisi, dt, hiz):
        """Direksiyon acisini (rad) dondurur; ayni zamanda hedefi gunceller."""
        offset = self._engel_karari(engel_bilgisi, dt, hiz)

        if serit_bilgisi is not None and serit_bilgisi.gecerli:
            # kacinma kaydirmasi eklenir; kirpma en sonda yapilir ki kaydirma
            # olcumu doyuma soktugunda kaybolmasin (sol seritte hata ~2 olur)
            hata = self._sinirla(
                serit_bilgisi.hata + offset, -ayarlar.HATA_SINIRI, ayarlar.HATA_SINIRI)
            egim = serit_bilgisi.egim
        else:
            # serit kayboldu: integrali sisirmemek icin sifirla, son aciyi koru
            self.integral *= ayarlar.INTEGRAL_SONUM
            return self.son_acilar

        self.integral += hata * dt
        self.integral = self._sinirla(
            self.integral, -ayarlar.INTEGRAL_SINIRI, ayarlar.INTEGRAL_SINIRI)
        turev = (hata - self.onceki_hata) / dt if dt > 0.0 else 0.0
        self.onceki_hata = hata

        aci = (
            ayarlar.KP * hata
            + ayarlar.KI * self.integral
            + ayarlar.KD * turev
            + ayarlar.EGIM_KAZANCI * egim
        )
        aci = self._sinirla(aci, -ayarlar.MAKS_DIREKSIYON, ayarlar.MAKS_DIREKSIYON)
        self.son_acilar = aci
        return aci
