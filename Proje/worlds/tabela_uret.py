"""Trafik tabelasi dokularini uretir (Proje/worlds/textures/*.png).

Kullanim:
    python tabela_uret.py

Bes tabela cizilir: dur, saga/sola donulmez, saga/sola mecburi.
Dokular 256x256 RGBA'dir; daire seklindeki tabelalarda kose pikseleri
saydamdir, boylece tabela kare plaka gibi gorunmez.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

BOYUT = 256
KENAR = 6  # kenar yumusatma payi (piksel)

KIRMIZI = (200, 16, 46, 255)
BEYAZ = (245, 245, 245, 255)
SIYAH = (20, 20, 20, 255)
MAVI = (0, 70, 160, 255)
SEFFAF = (0, 0, 0, 0)


def yazi_tipi(boyut):
    """Isletim sistemindeki kalin bir yazi tipini bulur."""
    adaylar = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for yol in adaylar:
        if os.path.exists(yol):
            try:
                return ImageFont.truetype(yol, boyut)
            except OSError:
                continue
    return ImageFont.load_default()


def daire_maske():
    maske = Image.new("L", (BOYUT, BOYUT), 0)
    ImageDraw.Draw(maske).ellipse(
        (KENAR, KENAR, BOYUT - KENAR, BOYUT - KENAR), fill=255
    )
    return maske


def daire_tabela(zemin, kenar_rengi, kenar_kalinligi):
    """Yuvarlak tabela zemini; disi saydam."""
    resim = Image.new("RGBA", (BOYUT, BOYUT), SEFFAF)
    cizim = ImageDraw.Draw(resim)
    cizim.ellipse((KENAR, KENAR, BOYUT - KENAR, BOYUT - KENAR), fill=kenar_rengi)
    ic = KENAR + kenar_kalinligi
    cizim.ellipse((ic, ic, BOYUT - ic, BOYUT - ic), fill=zemin)
    return resim, cizim


def ok_saga(cizim, renk, kalinlik):
    """Saga bakan duz ok (govde + uc)."""
    y = BOYUT // 2
    govde_bas = 52
    govde_son = 158
    cizim.rounded_rectangle(
        (govde_bas, y - kalinlik // 2, govde_son, y + kalinlik // 2),
        radius=kalinlik // 3,
        fill=renk,
    )
    cizim.polygon(
        [
            (govde_son - 6, y - kalinlik),
            (govde_son + 46, y),
            (govde_son - 6, y + kalinlik),
        ],
        fill=renk,
    )


def ok_sola(cizim, renk, kalinlik):
    y = BOYUT // 2
    govde_bas = BOYUT - 52
    govde_son = BOYUT - 158
    cizim.rounded_rectangle(
        (govde_son, y - kalinlik // 2, govde_bas, y + kalinlik // 2),
        radius=kalinlik // 3,
        fill=renk,
    )
    cizim.polygon(
        [
            (govde_son + 6, y - kalinlik),
            (govde_son - 46, y),
            (govde_son + 6, y + kalinlik),
        ],
        fill=renk,
    )


def kivrilan_ok(cizim, yon):
    """Yukari cikip saga (yon=1) veya sola (yon=-1) donen kalin ok."""
    kalinlik = 26
    renk = SIYAH
    x0 = BOYUT // 2
    # dikey govde
    cizim.rounded_rectangle(
        (x0 - kalinlik // 2, 104, x0 + kalinlik // 2, 196),
        radius=8,
        fill=renk,
    )
    # yatay govde
    if yon > 0:
        cizim.rounded_rectangle(
            (x0 - kalinlik // 2, 104, x0 + 52, 104 + kalinlik),
            radius=8,
            fill=renk,
        )
        cizim.polygon(
            [(x0 + 40, 78), (x0 + 90, 117), (x0 + 40, 156)],
            fill=renk,
        )
    else:
        cizim.rounded_rectangle(
            (x0 - 52, 104, x0 + kalinlik // 2, 104 + kalinlik),
            radius=8,
            fill=renk,
        )
        cizim.polygon(
            [(x0 - 40, 78), (x0 - 90, 117), (x0 - 40, 156)],
            fill=renk,
        )


def yasak_cizgisi(cizim):
    """Kirmizi yasak seridi (sol alt -> sag ust)."""
    cizim.line((52, 204, 204, 52), fill=KIRMIZI, width=22)
    # seridin uclarini yuvarlat
    for (x, y) in ((52, 204), (204, 52)):
        cizim.ellipse((x - 11, y - 11, x + 11, y + 11), fill=KIRMIZI)


def dur_tabelasi():
    resim = Image.new("RGBA", (BOYUT, BOYUT), SEFFAF)
    cizim = ImageDraw.Draw(resim)
    merkez = BOYUT / 2.0
    yaricap = BOYUT / 2.0 - KENAR
    noktalar = []
    for i in range(8):
        aci = math.radians(22.5 + i * 45.0)
        noktalar.append(
            (merkez + yaricap * math.cos(aci), merkez + yaricap * math.sin(aci))
        )
    cizim.polygon(noktalar, fill=KIRMIZI)
    ic = [(((x - merkez) * 0.86) + merkez, ((y - merkez) * 0.86) + merkez) for (x, y) in noktalar]
    cizim.polygon(ic, fill=BEYAZ)
    yazi = "DUR"
    olcu = 74
    while olcu > 20:
        tip = yazi_tipi(olcu)
        kutu = cizim.textbbox((0, 0), yazi, font=tip)
        if kutu[2] - kutu[0] < 140:
            break
        olcu -= 4
    genislik = kutu[2] - kutu[0]
    yukseklik = kutu[3] - kutu[1]
    cizim.text(
        (merkez - genislik / 2 - kutu[0], merkez - yukseklik / 2 - kutu[1]),
        yazi,
        font=tip,
        fill=KIRMIZI,
    )
    return resim


def donulmez_tabelasi(yon):
    resim, cizim = daire_tabela(BEYAZ, KIRMIZI, 22)
    kivrilan_ok(cizim, yon)
    yasak_cizgisi(cizim)
    return resim


def mecburi_tabelasi(yon):
    resim, cizim = daire_tabela(MAVI, MAVI, 0)
    if yon > 0:
        ok_saga(cizim, BEYAZ, 26)
    else:
        ok_sola(cizim, BEYAZ, 26)
    return resim


def main():
    hedef = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
    os.makedirs(hedef, exist_ok=True)

    tabelalar = {
        "dur.png": dur_tabelasi(),
        "saga_donulmez.png": donulmez_tabelasi(1),
        "sola_donulmez.png": donulmez_tabelasi(-1),
        "saga_mecburi.png": mecburi_tabelasi(1),
        "sola_mecburi.png": mecburi_tabelasi(-1),
    }

    # daire seklindeki tabelalarda kose saydamligini yumusat
    maske = daire_maske()
    for ad, resim in tabelalar.items():
        if ad != "dur.png":
            alfa = resim.getchannel("A")
            alfa = Image.composite(alfa, Image.new("L", alfa.size, 0), maske)
            resim.putalpha(alfa)
        yol = os.path.join(hedef, ad)
        resim.save(yol)
        print("yazildi:", yol)


if __name__ == "__main__":
    main()
