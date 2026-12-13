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
        self.girilen_mesafe = 0.0   # kacinma basladigindan beri gidilen yol (m)
        self.gecilen_mesafe = 0.0   # engel gorunmez olduktan sonra gidilen yol (m)
        self.hedef_offset = 0.0
        self.aktif_offset = 0.0
        self.kacma_onay = 0       # ust uste kac kare engel goruldu

    # --- yardimci ---
    @staticmethod
    def _sinirla(deger, alt, ust):
        return max(alt, min(ust, deger))

    def _engel_karari(self, engel_bilgisi, dt, yol_mesafesi):
        """Engelden kacinma durum makinesi; hedef yanal kaymayi dondurur.

        Yanlis alarmlara karsi engel bir kac kare ust uste gorulmeden
        kacinma baslamaz. Hedef kayma aniden degil, KACINMA_DEGISIM_HIZI
        kadar kademeli uygulanir; aksi halde direksiyon doyuma girip
        araci savuruyor.

        ONEMLI: Mesafe, araca verilen hizdan degil Supervisor'dan okunan
        GERCEK konum farkindan gelir. Aracin tekerlegi patinaj yaptiginda
        ya da hiz komutu ile gercek hiz farkli oldugunda "engeli gectim"
        karari yanlis veriliyordu.
        """
        engel_onde = engel_bilgisi is not None and engel_bilgisi.var
        # Engel on koniden erken cikabiliyor: arac sola kayarken varil "yanal
        # filtre" disinda kalir ve `var` False olur, oysa varil hala yanimizda.
        # Bu yuzden seride donus icin engelin GERCEKTEN gecmis olmasi beklenir.
        yaninda = False
        if engel_bilgisi is not None:
            yaninda = engel_bilgisi.yanda_mesafe <= ayarlar.YAN_GECIS_MESAFE
            # Genis yanal pencereden "hala onumuzde mi": kacinma sirasinda
            # arac sol seritteyken de varil onumuzde sayilir; boylece arac
            # varili gecmeden seridine donup ona carpmaz.
            if engel_bilgisi.onumuzde_mesafe <= ayarlar.ENGEL_MESAFESI:
                yaninda = True

        if not self.kacma_modu:
            self.kacma_onay = self.kacma_onay + 1 if engel_onde else 0
            if self.kacma_onay >= ayarlar.KACINMA_ONAY_ADIM:
                self.kacma_modu = True
                self.kacma_suresi = 0.0
                self.girilen_mesafe = 0.0
                self.gecilen_mesafe = 0.0
                self.hedef_offset = ayarlar.KACINMA_OFFSETI
                self.kacma_onay = 0
        else:
            self.kacma_suresi += dt
            self.girilen_mesafe += max(0.0, yol_mesafesi)
            if engel_onde or yaninda:
                # engel hala onumuzde veya yanimizda: yan seritte kal
                self.gecilen_mesafe = 0.0
            else:
                self.gecilen_mesafe += max(0.0, yol_mesafesi)
            # Seride donus icin UC sart birden: (1) manevrada en az
            # KACINMA_MIN_MESAFE yol gidilmis olmali (aracin arka ucu engeli
            # temizlemis olur), (2) engel ne onde ne yanda gorunmeli,
            # (3) uzerine KACINMA_SERBEST_MESAFE kadar daha gidilmeli.
            if (self.girilen_mesafe >= ayarlar.KACINMA_MIN_MESAFE
                    and not engel_onde and not yaninda
                    and self.gecilen_mesafe >= ayarlar.KACINMA_SERBEST_MESAFE) \
                    or self.kacma_suresi >= ayarlar.KACINMA_SURESI:
                self.kacma_modu = False
                self.hedef_offset = 0.0
                self.kacma_onay = 0

        # hedefe kademeli yaklas. Giris (offset buyurken) yumusak olmali ki
        # arac savrulmasin; donus (offset sifira inerken) daha hizli olabilir,
        # aksi halde arac engeli gectikten cok sonra seridine donuyor.
        if self.aktif_offset < self.hedef_offset:
            hiz_param = ayarlar.KACINMA_DEGISIM_HIZI
        else:
            hiz_param = ayarlar.KACINMA_DONUS_HIZI
        adim = hiz_param * dt
        if self.aktif_offset < self.hedef_offset:
            self.aktif_offset = min(self.hedef_offset, self.aktif_offset + adim)
        elif self.aktif_offset > self.hedef_offset:
            self.aktif_offset = max(self.hedef_offset, self.aktif_offset - adim)
        return self.aktif_offset

    def hesapla(self, serit_bilgisi, engel_bilgisi, dt, yol_mesafesi):
        """Direksiyon acisini (rad) dondurur; ayni zamanda hedefi gunceller.

        yol_mesafesi: son karede gercekten kat edilen mesafe (m).
        """
        offset = self._engel_karari(engel_bilgisi, dt, yol_mesafesi)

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
        # Olcum satiri kaydiginda hata bir karede buyuk sicrayabilir; ham
        # turev direksiyonu doyuma sokmasin diye kirpilir.
        turev = self._sinirla(turev, -ayarlar.TUREV_SINIRI, ayarlar.TUREV_SINIRI)
        self.onceki_hata = hata

        aci = (
            ayarlar.KP * hata
            + ayarlar.KI * self.integral
            + ayarlar.KD * turev
            + ayarlar.EGIM_KAZANCI * egim
        )
        aci = self._sinirla(aci, -ayarlar.MAKS_DIREKSIYON, ayarlar.MAKS_DIREKSIYON)
        # Tek karelik olcum sicramasi direksiyonu tam kirisa goturmesin:
        # cikis hizi saniyede DIREKSIYON_HIZ_SINIRI kadar degisebilir.
        adim = ayarlar.DIREKSIYON_HIZ_SINIRI * dt
        aci = self._sinirla(aci, self.son_acilar - adim, self.son_acilar + adim)
        self.son_acilar = aci
        return aci
