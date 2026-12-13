"""Trafik isigi yonetimi: kirmizi/yesil dongusu ve durma karari.

Isik dunya dosyasinda iki ayri lamba `Solid`'i olarak modellenir
(`isik_kirmizi`, `isik_yesil`) ve gorunumleri `DEF` ile adlandirilir
(`ISIK_KIRMIZI_GORUNUM`, `ISIK_YESIL_GORUNUM`). Bu modul Supervisor
API'siyle lambalarin `emissiveColor` alanini degistirerek isigi
yakar/sondurur.

Isik iki durum arasinda doner: kirmizi (TRAFIK_KIRMIZI_SURESI) ve yesil
(TRAFIK_YESIL_SURESI). Durdurma karari iki bilgiye dayanir:
  * isigin lojik durumu (kirmizi mi?), ve
  * araca olan mesafe (isiga yaklasinca durmali).

Mesafe/kaynak bulunamazsa (Supervisor hatasi vb.) modul cokmez; `False`
doner ve controller isigi yok sayarak normal suruse devam eder.
"""

import math

import ayarlar


class TrafikIsigi(object):
    def __init__(self, supervisor):
        self.supervisor = supervisor
        self._kirmizi = None
        self._yesil = None
        self.isik_konum = None
        self.hazir = False
        self._hazirla()

    def _dugum_al(self, ad):
        try:
            return self.supervisor.getFromDef(ad)
        except Exception:  # noqa: BLE001 - isik yoksa surus devam etmeli
            return None

    def _hazirla(self):
        try:
            isik = self._dugum_al(ayarlar.TRAFIK_ISIGI_ADI)
            if isik is None:
                return
            self.isik_konum = isik.getPosition()
            self._kirmizi = self._dugum_al("ISIK_KIRMIZI_GORUNUM")
            self._yesil = self._dugum_al("ISIK_YESIL_GORUNUM")
            self.hazir = (
                self._kirmizi is not None
                and self._yesil is not None
                and self.isik_konum is not None
            )
        except Exception:  # noqa: BLE001
            self.hazir = False

    # --- yardimci ---
    @staticmethod
    def _emissive(dugum, renk):
        try:
            dugum.getField("emissiveColor").setSFColor(list(renk))
        except Exception:  # noqa: BLE001 - tek lamba hatasi surusu durdurmasin
            pass

    def _renk_ayarla(self, kirmizi_yanik):
        if not self.hazir:
            return
        if kirmizi_yanik:
            self._emissive(self._kirmizi, (0.9, 0.05, 0.05))
            self._emissive(self._yesil, (0.0, 0.0, 0.0))
        else:
            self._emissive(self._kirmizi, (0.08, 0.0, 0.0))
            self._emissive(self._yesil, (0.05, 0.9, 0.10))

    def _kirmizi_mi(self, zaman):
        cevrim = ayarlar.TRAFIK_KIRMIZI_SURESI + ayarlar.TRAFIK_YESIL_SURESI
        if cevrim <= 0:
            return False
        return (zaman % cevrim) < ayarlar.TRAFIK_KIRMIZI_SURESI

    # --- disaridan cagrilanlar ---
    def durum(self, zaman):
        """Isigin o anda kirmizi mi oldugunu dondurur; lambalari da gunceller."""
        if not self.hazir:
            return False
        kirmizi = self._kirmizi_mi(zaman)
        self._renk_ayarla(kirmizi)
        return kirmizi

    def mesafe(self, arac_konumu):
        """Aracin isiga olan yatay mesafesi; hesaplanamazsa None."""
        if not self.hazir or arac_konumu is None:
            return None
        try:
            dx = arac_konumu[0] - self.isik_konum[0]
            dy = arac_konumu[1] - self.isik_konum[1]
            return math.hypot(dx, dy)
        except Exception:  # noqa: BLE001
            return None

    def durmali_mi(self, zaman, arac_konumu, arac_yonu=None):
        """Isik kirmiziyken ve isik ARACIN ONUNDEYKEN yakin ise True doner.

        `arac_yonu` verilirse mesafe ileri dogrultuda olculur. Boylece arac
        isigi gectikten sonra (isik arkada kalsa bile) oklit mesafesi kucuk
        oldugu icin yanlislikla durmaz. Bu, DUR tabelasinin isiga yakin bir
        noktada durmasi durumunda ortaya cikan hatayi onler.
        """
        if not self.durum(zaman):
            return False
        if arac_konumu is None:
            return False
        try:
            dx = self.isik_konum[0] - arac_konumu[0]
            dy = self.isik_konum[1] - arac_konumu[1]
            if arac_yonu is not None:
                ileri = dx * arac_yonu[0] + dy * arac_yonu[1]
                # Yanal bilesen (carpi carpim): isik cok yanda kalirsa "onumuzde"
                # sayilmaz. Bu kontrol olmadan, arac parkurun baska bir virajinda
                # donerken isik 70+ m yanda oldugu halde ileri izdusumu 6 m'nin
                # altina dusuyor ve arac ortada kirmizida duruyordu (t=95).
                yanal = abs(dx * arac_yonu[1] - dy * arac_yonu[0])
                return (0.0 <= ileri <= ayarlar.TRAFIK_DURMA_MESAFESI
                        and yanal <= ayarlar.TRAFIK_YANAL_SINIRI)
            return (dx * dx + dy * dy) ** 0.5 <= ayarlar.TRAFIK_DURMA_MESAFESI
        except Exception:  # noqa: BLE001
            return False

    def durum_metni(self, zaman):
        if not self.hazir:
            return "isik yok"
        return "KIRMIZI" if self._kirmizi_mi(zaman) else "YESIL"

