"""Hedef hizi belirler ve araca uygular.

Hiz uc etkene gore dusurulur:
  * viraj (serit egimi buyukse),
  * onunde engel varsa,
  * "DUR" tabelasi gorulduyse (belirli sure tam durus).
Gecisler ani olmasin diye hedef hiza dogru sinirli bir ivmeyle yaklasilir.
"""
import ayarlar


class HizKontrolcusu(object):
    def __init__(self):
        self.hiz = ayarlar.TABAN_HIZ

    @staticmethod
    def _sinirla(deger, alt, ust):
        return max(alt, min(ust, deger))

    def hedef_hiz(self, egim, engel_bilgisi, duruyor=False, kacinma=False):
        """Durum bilgisinden istenen hizi (km/s) hesaplar."""
        if duruyor:
            return ayarlar.DUR_HIZI

        hedef = ayarlar.TABAN_HIZ
        # viraj ne kadar keskinse o kadar yavas
        viraj_orani = min(1.0, abs(egim) / ayarlar.VIRAJ_EGIM_OLCEGI)
        hedef = hedef - (hedef - ayarlar.VIRAJ_HIZI) * viraj_orani

        # Manevra boyunca yavas kal: engel koniden cikinca hiz hemen
        # yukselmesin, arac sol seritte engelin yanindan sakin gecsin.
        if kacinma or (engel_bilgisi is not None and engel_bilgisi.var):
            hedef = min(hedef, ayarlar.ENGEL_YAVAS_HIZ)
            if engel_bilgisi is not None and engel_bilgisi.var \
                    and engel_bilgisi.mesafe < ayarlar.GUVENLI_MESAFE:
                hedef = ayarlar.DUR_HIZI
        return self._sinirla(hedef, 0.0, ayarlar.MAKS_HIZ)

    def uygula(self, surucu, hedef, dt):
        """Hizi yumusakca hedefe yaklastirip araca yazar."""
        fark = hedef - self.hiz
        adim = ayarlar.HIZ_IVMESI * dt
        if abs(fark) <= adim:
            self.hiz = hedef
        else:
            self.hiz += adim if fark > 0 else -adim
        surucu.setCruisingSpeed(self.hiz)
        return self.hiz
