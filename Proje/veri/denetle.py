#!/usr/bin/env python
"""YOLO veri seti denetleyici.

Proje/veri altindaki images/ ve labels/ klasorlerini tarar; her goruntu
icin karsilik gelen etiket dosyasini YOLO bicimine gore dogrular ve ozet
istatistik uretir. Sonucu konsola ve ayni klasordeki denetim.md dosyasina
Markdown olarak yazar.

Kullanim:
    python denetle.py
    python denetle.py --klasor "D:/veri_kosu2" --siniflar 5

Cikis kodlari:
    0 : denetim tamamlandi, sorun yok
    1 : denetim tamamlandi, hatali kayit var (bozuk goruntu, hatali satir)
    2 : veri yok / klasor okunamadi / kullanim hatasi

Bu arac veri toplamaz, Webots calistirmaz ve projedeki baska dosyalara
yazmaz; yalnizca denetim.md uretir.
"""
import argparse
import datetime
import importlib.util
import math
import os
import sys

try:
    from PIL import Image
except ImportError:  # Pillow yoksa denetim yapilamaz, main bunu bildirir
    Image = None

_BURASI = os.path.dirname(os.path.abspath(__file__))

# Goruntu uzantilari (kucuk harfle karsilastirilir)
GORUNTU_UZANTILARI = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

# Kutu goruntu sinirinda bu kadar tasarsa kabul edilir (yuvarlama payi)
TOLERANS = 1e-3

# README'deki hedef araligi
HEDEF_EN_AZ = 200
HEDEF_EN_FAZLA = 400

# Bir sinif toplam kutularin bu oranindan fazlasini alirsa dengesiz sayilir
BASKIN_ORAN = 0.50

# Onerilen negatif oran araligi (README: %15-25)
NEGATIF_EN_AZ = 0.15
NEGATIF_EN_FAZLA = 0.25

# Konsolda cok uzun hata listesi basmasin; dosyaya tamami yazilir
KONSOL_HATA_SINIRI = 100


def _konsol_hazirla():
    """Windows konsolunda kodlama hatasi olursa cokmesin."""
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError, OSError):
        pass


def _md(metin):
    """Markdown tablo hucresine guvenli metin cevirir."""
    return str(metin).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _yol(klasor, ad):
    """Rapor icin klasore goreli, egik cizgili yol."""
    return f"{klasor}/{ad}"


def _dosya_listesi(klasor):
    """Klasordeki dosya adlarini sirali dondurur: (adlar, hata_metni)."""
    try:
        girisler = os.listdir(klasor)
    except OSError as hata:
        return None, f"klasor okunamadi: {hata}"
    adlar = []
    for ad in sorted(girisler, key=str.lower):
        try:
            if os.path.isfile(os.path.join(klasor, ad)):
                adlar.append(ad)
        except OSError:
            # bozuk dosya adi: atla, listeleme hatasi sayilmasin
            continue
    return adlar, None


def _sinif_adlari_oku(sinif_sayisi):
    """ayarlar.py icindeki SINIF_ADLARI listesini guvenle okumayi dener.

    Okunamazsa sinif_0, sinif_1 ... seklinde yer tutucu adlar doner.
    """
    yer_tutucu = [f"sinif_{i}" for i in range(sinif_sayisi)]
    yol = os.path.normpath(
        os.path.join(_BURASI, "..", "controllers", "robotaksi", "ayarlar.py")
    )
    try:
        spec = importlib.util.spec_from_file_location("_denetim_ayarlar", yol)
        if spec is None or spec.loader is None:
            return yer_tutucu
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        adlar = getattr(modul, "SINIF_ADLARI", None)
        if not isinstance(adlar, (list, tuple)):
            return yer_tutucu
        adlar = [str(a) for a in adlar]
        if len(adlar) < sinif_sayisi:
            return yer_tutucu
        return adlar[:sinif_sayisi]
    except Exception:  # noqa: BLE001 - ayarlar.py okunamazsa yer tutucu yeter
        return yer_tutucu


def _goruntu_boyutu(yol):
    """Goruntuyu PIL ile acar: ((gen, yuk), None) ya da (None, hata)."""
    if Image is None:
        return None, "Pillow (PIL) kurulu degil"
    try:
        with Image.open(yol) as img:
            img.load()  # kod cozumlemesini de zorla
            gen, yuk = img.size
    except Exception as hata:  # noqa: BLE001 - her turlu bozuk dosya
        return None, f"{type(hata).__name__}: {hata}"
    if not isinstance(gen, int) or not isinstance(yuk, int):
        return None, "gecersiz boyut bilgisi"
    if gen <= 0 or yuk <= 0:
        return None, f"gecersiz boyut {gen}x{yuk}"
    return (gen, yuk), None


def _satir_denetle(satir, sinif_sayisi, gen=None, yuk=None):
    """Bir etiket satirini dogrular.

    Donus: (hata_metni_veya_None, uyari_metni_veya_None)
    """
    alanlar = satir.split()
    if len(alanlar) != 5:
        return f"5 alan bekleniyor, {len(alanlar)} bulundu", None

    degerler = []
    for i, alan in enumerate(alanlar, start=1):
        try:
            deger = float(alan)
        except (TypeError, ValueError):
            return f"{i}. alan sayisal degil ({alan[:40]!r})", None
        if not math.isfinite(deger):
            return f"{i}. alan sonlu degil ({alan[:40]!r})", None
        degerler.append(deger)

    sinif, cx, cy, w, h = degerler

    if not sinif.is_integer():
        return f"sinif indeksi tam sayi degil ({sinif:g})", None
    sinif = int(sinif)
    if not (0 <= sinif < sinif_sayisi):
        return (
            f"sinif indeksi aralik disi ({sinif}; 0..{sinif_sayisi - 1} olmali)",
            None,
        )

    for ad, deger in (("cx", cx), ("cy", cy)):
        if not (0.0 <= deger <= 1.0):
            return f"{ad} 0..1 araligi disinda ({deger:g})", None
    for ad, deger in (("w", w), ("h", h)):
        if deger <= 0.0:
            return f"{ad} pozitif degil ({deger:g})", None
        if deger > 1.0:
            return f"{ad} 1.0'dan buyuk ({deger:g})", None

    x1 = cx - w / 2.0
    x2 = cx + w / 2.0
    y1 = cy - h / 2.0
    y2 = cy + h / 2.0
    if x1 < -TOLERANS or x2 > 1.0 + TOLERANS:
        return (
            f"kutu yatayda goruntu disina tasiyor (x1={x1:.4f}, x2={x2:.4f})",
            None,
        )
    if y1 < -TOLERANS or y2 > 1.0 + TOLERANS:
        return (
            f"kutu dikeyde goruntu disina tasiyor (y1={y1:.4f}, y2={y2:.4f})",
            None,
        )

    uyari = None
    if gen and yuk:
        if w * gen < 1.0 or h * yuk < 1.0:
            uyari = (
                f"kutu 1 pikselden kucuk ({w * gen:.2f}x{h * yuk:.2f} px); "
                "gozden gecirin"
            )
    return None, uyari


def _etiket_denetle(yol, sinif_sayisi, gen=None, yuk=None):
    """Etiket dosyasini okur ve dogrular.

    Donus sozlugu:
        kutu     : gecerli kutu sayisi
        siniflar : sinif basina gecerli kutu sayisi listesi
        hatalar  : [(satir_no, mesaj), ...]
        uyarilar : [(satir_no, mesaj), ...]
        bos      : dosya bos/yalnizca bosluk mu
    """
    sonuc = {
        "kutu": 0,
        "siniflar": [0] * sinif_sayisi,
        "hatalar": [],
        "uyarilar": [],
        "bos": False,
    }

    try:
        with open(yol, "rb") as dosya:
            ham = dosya.read()
    except OSError as hata:
        sonuc["hatalar"].append((0, f"dosya okunamadi ({hata})"))
        return sonuc

    if not ham.strip():
        sonuc["bos"] = True
        sonuc["uyarilar"].append((0, "bos etiket dosyasi"))
        return sonuc

    try:
        metin = ham.decode("utf-8-sig")
    except UnicodeDecodeError:
        metin = ham.decode("latin-1", "replace")
        sonuc["uyarilar"].append(
            (0, "dosya UTF-8 degil; latin-1 ile okundu (yeniden kaydedin)")
        )

    satirlar = metin.splitlines()
    dolu = 0
    for no, ham_satir in enumerate(satirlar, start=1):
        satir = ham_satir.strip()
        if not satir:
            continue
        dolu += 1
        hata, uyari = _satir_denetle(satir, sinif_sayisi, gen, yuk)
        if hata is not None:
            sonuc["hatalar"].append((no, hata))
            continue
        sinif = int(float(satir.split()[0]))
        sonuc["kutu"] += 1
        sonuc["siniflar"][sinif] += 1
        if uyari is not None:
            sonuc["uyarilar"].append((no, uyari))

    if dolu == 0:
        sonuc["bos"] = True
        sonuc["uyarilar"].append((0, "bos etiket dosyasi"))
    elif dolu < len(satirlar):
        sonuc["uyarilar"].append(
            (0, f"{len(satirlar) - dolu} bos satir bulundu")
        )

    return sonuc


def _ilk_eslesen(grup):
    """Ayni ada sahip dosyalardan ilkini secer."""
    return grup[0] if grup else None


def tara(klasor, sinif_sayisi, sinif_adlari):
    """Veri setini tarar ve sonuc sozlugunu dondurur."""
    images_klasoru = os.path.join(klasor, "images")
    labels_klasoru = os.path.join(klasor, "labels")

    sonuc = {
        "klasor": klasor,
        "tarih": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sinif_sayisi": sinif_sayisi,
        "sinif_adlari": sinif_adlari,
        "images_var": os.path.isdir(images_klasoru),
        "labels_var": os.path.isdir(labels_klasoru),
        "klasor_hatalari": [],
        "goruntu_sayisi": 0,
        "okunabilir": 0,
        "bozuk": [],
        "etiketli": 0,
        "negatif": 0,
        "bos_etiket": 0,
        "sinif_sayilari": [0] * sinif_sayisi,
        "toplam_kutu": 0,
        "cozunurluk": {},
        "hatalar": [],
        "uyarilar": [],
        "genel_uyarilar": [],
        "yetim_etiketler": [],
        "rapor_yolu": None,
    }

    if not sonuc["images_var"]:
        sonuc["klasor_hatalari"].append("images/ klasoru yok")
    if not sonuc["labels_var"]:
        sonuc["klasor_hatalari"].append("labels/ klasoru yok")

    goruntu_adlari, hata = (None, None)
    if sonuc["images_var"]:
        goruntu_adlari, hata = _dosya_listesi(images_klasoru)
        if hata is not None:
            sonuc["klasor_hatalari"].append(f"images/: {hata}")
            goruntu_adlari = None
    if goruntu_adlari is None:
        goruntu_adlari = []

    etiket_adlari = []
    if sonuc["labels_var"]:
        etiket_adlari_ham, hata = _dosya_listesi(labels_klasoru)
        if hata is not None:
            sonuc["klasor_hatalari"].append(f"labels/: {hata}")
        else:
            etiket_adlari = [
                ad for ad in etiket_adlari_ham
                if os.path.splitext(ad)[1].lower() == ".txt"
            ]

    # Uzantiya gore goruntuleri suz
    goruntular = [
        ad for ad in goruntu_adlari
        if os.path.splitext(ad)[1].lower() in GORUNTU_UZANTILARI
    ]
    sonuc["goruntu_sayisi"] = len(goruntular)

    # Ayni govde adi (uzantisiz, kucuk harf) -> dosya listesi
    goruntu_gruplari = {}
    for ad in goruntular:
        anahtar = os.path.splitext(ad)[0].lower()
        goruntu_gruplari.setdefault(anahtar, []).append(ad)

    etiket_haritasi = {}
    for ad in etiket_adlari:
        anahtar = os.path.splitext(ad)[0].lower()
        etiket_haritasi.setdefault(anahtar, []).append(ad)

    islenen = set()
    hatalar = sonuc["hatalar"]
    uyarilar = sonuc["uyarilar"]

    for ad in goruntular:
        anahtar = os.path.splitext(ad)[0].lower()
        if anahtar in islenen:
            continue
        islenen.add(anahtar)

        grup = goruntu_gruplari.get(anahtar, [ad])
        if len(grup) > 1:
            hatalar.append(
                (
                    "images",
                    0,
                    "ayni ad birden fazla goruntu: " + ", ".join(grup),
                )
            )
        ad = _ilk_eslesen(grup) or ad
        govde = os.path.splitext(ad)[0]
        goruntu_yolu = os.path.join(images_klasoru, ad)
        goruntu_rel = _yol("images", ad)

        boyut, acma_hatasi = _goruntu_boyutu(goruntu_yolu)
        if acma_hatasi is not None:
            sonuc["bozuk"].append((goruntu_rel, acma_hatasi))
            hatalar.append((goruntu_rel, 0, f"goruntu acilamadi ({acma_hatasi})"))
        else:
            sonuc["okunabilir"] += 1
            anahtar_boyut = f"{boyut[0]}x{boyut[1]}"
            sonuc["cozunurluk"][anahtar_boyut] = (
                sonuc["cozunurluk"].get(anahtar_boyut, 0) + 1
            )

        etiket_grubu = etiket_haritasi.get(anahtar)
        if not etiket_grubu:
            sonuc["negatif"] += 1
            continue

        if len(etiket_grubu) > 1:
            hatalar.append(
                (
                    "labels",
                    0,
                    "ayni ad birden fazla etiket: " + ", ".join(etiket_grubu),
                )
            )
        etiket_adi = etiket_grubu[0]
        etiket_rel = _yol("labels", etiket_adi)
        if os.path.splitext(etiket_adi)[0] != govde:
            uyarilar.append(
                (
                    etiket_rel,
                    0,
                    f"dosya adi goruntu ile yalnizca harf buyuklugu farkiyla "
                    f"eslesiyor ({govde}.jpg)",
                )
            )

        etiket_yolu = os.path.join(labels_klasoru, etiket_adi)
        gen = boyut[0] if boyut else None
        yuk = boyut[1] if boyut else None
        denetim = _etiket_denetle(etiket_yolu, sinif_sayisi, gen, yuk)
        sonuc["toplam_kutu"] += denetim["kutu"]
        for i, adet in enumerate(denetim["siniflar"]):
            if 0 <= i < sinif_sayisi:
                sonuc["sinif_sayilari"][i] += adet
        for no, mesaj in denetim["hatalar"]:
            hatalar.append((etiket_rel, no, mesaj))
        for no, mesaj in denetim["uyarilar"]:
            uyarilar.append((etiket_rel, no, mesaj))

        if denetim["bos"]:
            sonuc["bos_etiket"] += 1
        elif denetim["kutu"] > 0:
            sonuc["etiketli"] += 1

    # Goruntusu olmayan etiketler
    for ad in etiket_adlari:
        anahtar = os.path.splitext(ad)[0].lower()
        if anahtar not in goruntu_gruplari:
            sonuc["yetim_etiketler"].append(_yol("labels", ad))
            uyarilar.append(
                (
                    _yol("labels", ad),
                    0,
                    "goruntusu olmayan etiket dosyasi",
                )
            )

    _genel_uyarilari_hesapla(sonuc)
    return sonuc


def _genel_uyarilari_hesapla(sonuc):
    """Veri seti duzeyindeki uyarilari (denge, hedef, negatif oran) ekler."""
    uyarilar = sonuc["genel_uyarilar"]
    toplam = sonuc["goruntu_sayisi"]
    kutular = sonuc["toplam_kutu"]

    if toplam == 0:
        uyarilar.append("Denetlenecek goruntu bulunamadi.")
        return

    if toplam < HEDEF_EN_AZ:
        uyarilar.append(
            f"AZ VERI: {toplam} goruntu var; hedef {HEDEF_EN_AZ}-"
            f"{HEDEF_EN_FAZLA} goruntunun altinda."
        )
    elif toplam > HEDEF_EN_FAZLA:
        uyarilar.append(
            f"GORUNTU SAYISI: {toplam}, onerilen {HEDEF_EN_AZ}-"
            f"{HEDEF_EN_FAZLA} araliginin uzerinde."
        )

    if kutular > 0:
        for i, adet in enumerate(sonuc["sinif_sayilari"]):
            oran = adet / kutular
            if oran > BASKIN_ORAN:
                ad = sonuc["sinif_adlari"][i]
                uyarilar.append(
                    f"DENGESIZ VERI SETI: '{ad}' sinifi toplam kutularin "
                    f"%{oran * 100.0:.1f}'ini olusturuyor (esik %50)."
                )

    if toplam >= 30:
        oran = sonuc["negatif"] / toplam
        if oran < NEGATIF_EN_AZ:
            uyarilar.append(
                f"NEGATIF ORAN: %{oran * 100.0:.1f}; onerilen %15-25 "
                "araliginin altinda."
            )
        elif oran > NEGATIF_EN_FAZLA:
            uyarilar.append(
                f"NEGATIF ORAN: %{oran * 100.0:.1f}; onerilen %15-25 "
                "araliginin uzerinde."
            )


def _istatistik(sonuc):
    """Goruntuleme icin turetilmis degerleri hesaplar."""
    toplam = sonuc["goruntu_sayisi"]
    kutular = sonuc["toplam_kutu"]
    oranlar = [
        (adet / kutular * 100.0) if kutular else 0.0
        for adet in sonuc["sinif_sayilari"]
    ]
    etiketli = sonuc["etiketli"]
    return {
        "ortalama": (kutular / toplam) if toplam else 0.0,
        "ortalama_etiketli": (kutular / etiketli) if etiketli else 0.0,
        "oranlar": oranlar,
        "negatif_oran": (sonuc["negatif"] / toplam * 100.0) if toplam else 0.0,
        "bos_oran": (sonuc["bos_etiket"] / toplam * 100.0) if toplam else 0.0,
    }


def _sinif_uc_deger(sonuc):
    """(en cok, en az) sinif indekslerini dondurur; veri yoksa (None, None)."""
    if sonuc["toplam_kutu"] <= 0:
        return None, None
    sayilar = sonuc["sinif_sayilari"]
    return sayilar.index(max(sayilar)), sayilar.index(min(sayilar))


def konsola_yaz(sonuc):
    """Denetim sonucunu konsola yazar."""
    ist = _istatistik(sonuc)
    print()
    print("YOLO veri seti denetimi")
    print(f"Klasor : {sonuc['klasor']}")
    print(f"Tarih  : {sonuc['tarih']}")
    adlar = ", ".join(sonuc["sinif_adlari"])
    print(f"Sinif  : {sonuc['sinif_sayisi']} ({adlar})")
    if not sonuc["images_var"]:
        print("NOT    : images/ klasoru yok; tum etiketler yetim sayildi.")
    if not sonuc["labels_var"]:
        print("NOT    : labels/ klasoru yok; tum goruntuler negatif sayildi.")
    for mesaj in sonuc["klasor_hatalari"]:
        print(f"UYARI  : {mesaj}")

    print()
    print(
        f"Goruntu: {sonuc['goruntu_sayisi']} (okunabilir {sonuc['okunabilir']})"
        f"  Etiketli: {sonuc['etiketli']}"
        f"  Negatif: {sonuc['negatif']}"
        f"  Bos etiket: {sonuc['bos_etiket']}"
        f"  Bozuk: {len(sonuc['bozuk'])}"
    )
    print(
        f"Kutu   : {sonuc['toplam_kutu']}"
        f"  Goruntu basina ortalama: {ist['ortalama']:.2f}"
        f"  Etiketli goruntu basina: {ist['ortalama_etiketli']:.2f}"
    )
    print(
        f"Oranlar: negatif %{ist['negatif_oran']:.1f}"
        f"  bos etiket %{ist['bos_oran']:.1f}"
    )

    print()
    print("Sinif dagilimi:")
    genislik = max([len(ad) for ad in sonuc["sinif_adlari"]] + [8])
    for i, ad in enumerate(sonuc["sinif_adlari"]):
        adet = sonuc["sinif_sayilari"][i]
        print(f"  [{i}] {ad:<{genislik}} {adet:>6}  %{ist['oranlar'][i]:5.1f}")

    en_cok, en_az = _sinif_uc_deger(sonuc)
    if en_cok is not None:
        print(
            f"  En cok: {sonuc['sinif_adlari'][en_cok]}"
            f" ({sonuc['sinif_sayilari'][en_cok]})"
            f"  En az: {sonuc['sinif_adlari'][en_az]}"
            f" ({sonuc['sinif_sayilari'][en_az]})"
        )

    if sonuc["cozunurluk"]:
        print()
        print("Cozunurluk dagilimi:")
        for boyut, adet in sorted(
            sonuc["cozunurluk"].items(), key=lambda x: (-x[1], x[0])
        ):
            print(f"  {boyut:<12} {adet}")

    print()
    if sonuc["genel_uyarilar"]:
        print("Uyarilar:")
        for mesaj in sonuc["genel_uyarilar"]:
            print(f"  - {mesaj}")
    else:
        print("Uyarilar: yok")

    if sonuc["yetim_etiketler"]:
        print()
        print(f"Yetim etiketler: {len(sonuc['yetim_etiketler'])}")
        for yol in sonuc["yetim_etiketler"][:20]:
            print(f"  - {yol}")
        if len(sonuc["yetim_etiketler"]) > 20:
            print(f"  ... ({len(sonuc['yetim_etiketler']) - 20} tane daha)")

    toplam_hata = len(sonuc["hatalar"])
    toplam_uyari = len(sonuc["uyarilar"])
    print()
    if toplam_hata == 0 and toplam_uyari == 0:
        print("Hatalar: yok")
    else:
        if sonuc["hatalar"]:
            print(f"Hatalar ({toplam_hata}):")
            for dosya, satir, mesaj in sonuc["hatalar"][:KONSOL_HATA_SINIRI]:
                yer = f"{dosya}:{satir}" if satir else dosya
                print(f"  - {yer}: {mesaj}")
            if toplam_hata > KONSOL_HATA_SINIRI:
                print(
                    f"  ... ({toplam_hata - KONSOL_HATA_SINIRI} hata daha; "
                    "tamami rapor dosyasinda)"
                )
        if toplam_uyari:
            print(f"Uyarilar (dosya duzeyi, {toplam_uyari}):")
            for dosya, satir, mesaj in sonuc["uyarilar"][:KONSOL_HATA_SINIRI]:
                yer = f"{dosya}:{satir}" if satir else dosya
                print(f"  - {yer}: {mesaj}")
            if toplam_uyari > KONSOL_HATA_SINIRI:
                print(
                    f"  ... ({toplam_uyari - KONSOL_HATA_SINIRI} uyari daha; "
                    "tamami rapor dosyasinda)"
                )

    if sonuc["rapor_yolu"]:
        print()
        print(f"Rapor  : {sonuc['rapor_yolu']}")


def rapor_olustur(sonuc):
    """Markdown rapor metnini uretir."""
    ist = _istatistik(sonuc)
    toplam_hata = len(sonuc["hatalar"])
    toplam_uyari = len(sonuc["uyarilar"])
    if sonuc["goruntu_sayisi"] == 0:
        durum = "VERI YOK"
    elif toplam_hata or sonuc["bozuk"]:
        durum = f"HATA VAR ({toplam_hata} hata kaydi)"
    else:
        durum = "TAMAM"

    s = []
    s.append("# YOLO Veri Seti Denetimi")
    s.append("")
    s.append(f"- Tarih: {sonuc['tarih']}")
    s.append(f"- Klasor: `{sonuc['klasor']}`")
    s.append(
        f"- Sinif sayisi: {sonuc['sinif_sayisi']} "
        f"({', '.join(sonuc['sinif_adlari'])})"
    )
    s.append(f"- Durum: **{durum}**")
    s.append("")

    s.append("## Ozet")
    s.append("")
    s.append("| Olcu | Deger |")
    s.append("|---|---:|")
    s.append(f"| Toplam goruntu | {sonuc['goruntu_sayisi']} |")
    s.append(f"| Okunabilir goruntu | {sonuc['okunabilir']} |")
    s.append(f"| Bozuk / okunamayan | {len(sonuc['bozuk'])} |")
    s.append(f"| Etiketli goruntu | {sonuc['etiketli']} |")
    s.append(f"| Negatif ornek (etiket yok) | {sonuc['negatif']} |")
    s.append(f"| Bos etiket dosyasi | {sonuc['bos_etiket']} |")
    s.append(f"| Toplam gecerli kutu | {sonuc['toplam_kutu']} |")
    s.append(f"| Goruntu basina ortalama kutu | {ist['ortalama']:.2f} |")
    s.append(
        f"| Etiketli goruntu basina ortalama kutu | "
        f"{ist['ortalama_etiketli']:.2f} |"
    )
    s.append(f"| Negatif oran | %{ist['negatif_oran']:.1f} |")
    s.append(f"| Bos etiket oran | %{ist['bos_oran']:.1f} |")
    s.append(f"| Yetim etiket dosyasi | {len(sonuc['yetim_etiketler'])} |")
    s.append("")

    s.append("## Sinif Dagilimi")
    s.append("")
    s.append("| Indeks | Sinif | Kutu | Yuzde |")
    s.append("|---:|---|---:|---:|")
    for i, ad in enumerate(sonuc["sinif_adlari"]):
        s.append(
            f"| {i} | {_md(ad)} | {sonuc['sinif_sayilari'][i]} | "
            f"%{ist['oranlar'][i]:.1f} |"
        )
    en_cok, en_az = _sinif_uc_deger(sonuc)
    if en_cok is not None:
        s.append("")
        s.append(
            f"- En cok orneklenen: `{sonuc['sinif_adlari'][en_cok]}` "
            f"({sonuc['sinif_sayilari'][en_cok]} kutu)"
        )
        s.append(
            f"- En az orneklenen: `{sonuc['sinif_adlari'][en_az]}` "
            f"({sonuc['sinif_sayilari'][en_az]} kutu)"
        )
    else:
        s.append("")
        s.append("- Kutu bulunmadigi icin en cok/en az sinif yok.")
    s.append("")

    s.append("## Cozunurluk Dagilimi")
    s.append("")
    if sonuc["cozunurluk"]:
        s.append("| Cozunurluk | Goruntu |")
        s.append("|---|---:|")
        for boyut, adet in sorted(
            sonuc["cozunurluk"].items(), key=lambda x: (-x[1], x[0])
        ):
            s.append(f"| {_md(boyut)} | {adet} |")
    else:
        s.append("- Okunabilir goruntu yok.")
    s.append("")

    s.append("## Uyarilar")
    s.append("")
    tum_uyarilar = list(sonuc["klasor_hatalari"]) + list(
        sonuc["genel_uyarilar"]
    )
    if not tum_uyarilar and not sonuc["uyarilar"]:
        s.append("- Yok.")
    else:
        for mesaj in sonuc["klasor_hatalari"]:
            s.append(f"- {_md(mesaj)}")
        for mesaj in sonuc["genel_uyarilar"]:
            s.append(f"- {_md(mesaj)}")
        for dosya, satir, mesaj in sonuc["uyarilar"]:
            yer = f"`{dosya}:{satir}`" if satir else f"`{dosya}`"
            s.append(f"- {yer}: {_md(mesaj)}")
    s.append("")

    s.append("## Hatalar")
    s.append("")
    if not sonuc["hatalar"]:
        s.append("- Yok.")
    else:
        s.append("| Dosya:Satir | Aciklama |")
        s.append("|---|---|")
        for dosya, satir, mesaj in sonuc["hatalar"]:
            yer = f"{dosya}:{satir}" if satir else dosya
            s.append(f"| {_md(yer)} | {_md(mesaj)} |")
    s.append("")

    if sonuc["bozuk"]:
        s.append("## Bozuk / Okunamayan Goruntuler")
        s.append("")
        s.append("| Goruntu | Hata |")
        s.append("|---|---|")
        for dosya, mesaj in sonuc["bozuk"]:
            s.append(f"| {_md(dosya)} | {_md(mesaj)} |")
        s.append("")

    if sonuc["yetim_etiketler"]:
        s.append("## Goruntusu Olmayan Etiketler")
        s.append("")
        for yol in sonuc["yetim_etiketler"]:
            s.append(f"- `{yol}`")
        s.append("")

    s.append("---")
    s.append("")
    s.append(
        "Bu rapor `denetle.py` tarafindan otomatik olusturuldu; "
        "veri seti dosyalari degistirilmedi."
    )
    s.append("")
    return "\n".join(s)


def rapor_yaz(sonuc):
    """denetim.md dosyasini yazar; basarisizsa uyari basar."""
    yol = os.path.join(sonuc["klasor"], "denetim.md")
    try:
        with open(yol, "w", encoding="utf-8", newline="\n") as dosya:
            dosya.write(rapor_olustur(sonuc))
        sonuc["rapor_yolu"] = yol
        return True
    except OSError as hata:
        print(f"UYARI: rapor yazilamadi ({yol}): {hata}")
        return False


def _argumanlari_oku(argv):
    ayristirici = argparse.ArgumentParser(
        description="YOLO images/ + labels/ veri setini denetler.",
        epilog=(
            "Cikis kodlari: 0 sorun yok, 1 hatali kayit var, 2 veri yok "
            "veya kullanim hatasi."
        ),
    )
    ayristirici.add_argument(
        "--klasor",
        default=_BURASI,
        help="denetlenecek veri klasoru (varsayilan: bu betigin klasoru)",
    )
    ayristirici.add_argument(
        "--siniflar",
        type=int,
        default=5,
        help="sinif sayisi (varsayilan: 5)",
    )
    ayristirici.add_argument(
        "--sinif-adlari",
        nargs="+",
        default=None,
        help=(
            "istege bagli sinif adlari; verilmezse robotaksi/ayarlar.py "
            "icindeki SINIF_ADLARI okunur"
        ),
    )
    return ayristirici.parse_args(argv)


def main(argv=None):
    _konsol_hazirla()
    args = _argumanlari_oku(argv)

    if args.siniflar < 1:
        print("HATA: --siniflar en az 1 olmali.")
        return 2
    if Image is None:
        print("HATA: Pillow (PIL) kurulu degil; goruntuler acilamaz.")
        print("       Kurulum: python -m pip install Pillow")
        return 2

    klasor = os.path.abspath(os.path.expanduser(args.klasor))
    if not os.path.isdir(klasor):
        print(f"HATA: klasor bulunamadi: {klasor}")
        return 2

    if args.sinif_adlari is not None:
        if len(args.sinif_adlari) != args.siniflar:
            print(
                f"UYARI: --sinif-adlari {len(args.sinif_adlari)} ad iceriyor, "
                f"--siniflar {args.siniflar}; ayarlar.py'deki adlar kullanilacak."
            )
            sinif_adlari = _sinif_adlari_oku(args.siniflar)
        else:
            sinif_adlari = [str(a) for a in args.sinif_adlari]
    else:
        sinif_adlari = _sinif_adlari_oku(args.siniflar)

    images_klasoru = os.path.join(klasor, "images")
    labels_klasoru = os.path.join(klasor, "labels")

    sonuc = tara(klasor, args.siniflar, sinif_adlari)
    rapor_yaz(sonuc)

    if sonuc["goruntu_sayisi"] == 0:
        if not sonuc["images_var"] and not sonuc["labels_var"]:
            print("VERI YOK: denetlenecek goruntu ve etiket klasoru bulunamadi.")
            print(f"  Beklenen goruntuler : {images_klasoru}")
            print(f"  Beklenen etiketler  : {labels_klasoru}")
            print("  Bu klasorler veri toplama sirasinda otomatik olusur.")
            print(
                "  Veri toplamak icin Proje/controllers/veri_toplayici/ "
                "README.md dosyasina bakin."
            )
        else:
            print("VERI YOK: images/ klasorunde denetlenecek goruntu bulunamadi.")
            print(f"  Goruntu klasoru : {images_klasoru}")
            print(f"  Etiket klasoru  : {labels_klasoru}")
        if sonuc["yetim_etiketler"]:
            print(
                f"  NOT: {len(sonuc['yetim_etiketler'])} etiket dosyasi var "
                "ama goruntusu yok."
            )
        if sonuc["rapor_yolu"]:
            print(f"  Rapor           : {sonuc['rapor_yolu']}")
        print("Cikis kodu: 2 (veri yok)")
        return 2

    konsola_yaz(sonuc)

    if sonuc["hatalar"] or sonuc["bozuk"]:
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nIptal edildi.")
        sys.exit(130)
    except Exception as hata:  # noqa: BLE001 - hicbir durumda cokme
        print(f"HATA: beklenmeyen sorun: {type(hata).__name__}: {hata}")
        sys.exit(1)
