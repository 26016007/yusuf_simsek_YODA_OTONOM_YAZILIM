"""Egitilmis YOLO modelini val bolumunde degerlendirir.

Proje/model/best.pt modelini Proje/veri/dataset/data.yaml icindeki val
bolumunde calistirir; precision, recall, mAP50 ve mAP50-95 degerlerini
yazdirir. Confusion matrix ve PR egrisi gorsellerini Proje/model/sonuc/
altina, sayisal ozeti Proje/model/sonuclar.md dosyasina kaydeder.

Kullanim:
    python Proje/model/degerlendir.py
    python Proje/model/degerlendir.py --model Proje/model/best.pt --imgsz 416

Not: data.yaml egit.py tarafindan uretilir; once egitim calistirilmalidir.
"""
import argparse
import math
import shutil
import sys
from datetime import datetime
from pathlib import Path

# --- Sabitler ---------------------------------------------------------------
# Proje/model/degerlendir.py -> parents[1] = Proje
PROJE_KLASORU = Path(__file__).resolve().parents[1]
MODEL_KLASORU = PROJE_KLASORU / "model"

VARSAYILAN_MODEL = MODEL_KLASORU / "best.pt"
VARSAYILAN_VERI = PROJE_KLASORU / "veri"
SONUC_KLASORU = MODEL_KLASORU / "sonuc"
SONUCLAR_MD = MODEL_KLASORU / "sonuclar.md"

VARSAYILAN_IMGSZ = 416
GUVEN_ESIGI = 0.001          # val icin dusuk esik: tum egriyi olcmek gerekir
IOU_ESIGI = 0.7
SONUC_ISMI = "val"
DATASET_YAML_ADI = "data.yaml"
GORUNTU_UZANTILARI = {".jpg", ".jpeg", ".png"}

# Kopyalanacak ultralytics cizimleri (varsa)
GORSEL_ADLARI = [
    "confusion_matrix.png",
    "confusion_matrix_normalized.png",
    "PR_curve.png",
    "P_curve.png",
    "R_curve.png",
    "F1_curve.png",
]

# ayarlar.SINIF_ADLARI ile ayni sira (controllers/robotaksi/ayarlar.py)
SINIF_ADLARI = [
    "dur",
    "saga_donulmez",
    "sola_donulmez",
    "saga_mecburi",
    "sola_mecburi",
]


def arg_ayristir():
    ayristirici = argparse.ArgumentParser(
        description="Robotaksi YOLO modelini val bolumunde degerlendirir.")
    ayristirici.add_argument("--model", type=Path, default=VARSAYILAN_MODEL,
                             help="agirlik dosyasi (varsayilan: "
                                  "Proje/model/best.pt)")
    ayristirici.add_argument("--veri", type=Path, default=VARSAYILAN_VERI,
                             help="images/ ve labels/ kok klasoru "
                                  "(varsayilan: Proje/veri)")
    ayristirici.add_argument("--imgsz", type=int, default=VARSAYILAN_IMGSZ)
    return ayristirici.parse_args()


def _goruntu_say(klasor):
    if not klasor.is_dir():
        return 0
    return sum(1 for yol in klasor.rglob("*")
               if yol.is_file() and yol.suffix.lower() in GORUNTU_UZANTILARI)


def _liste(deger):
    """numpy dizisini/tek degeri guvenli bicimde float listesine cevirir."""
    try:
        return [float(v) for v in deger]
    except TypeError:
        try:
            return [float(deger)]
        except (TypeError, ValueError):
            return []


def _sayi(liste, indeks):
    if indeks < len(liste):
        return liste[indeks]
    return None


def _yuzde(deger, basamak=4):
    if deger is None:
        return "-"
    try:
        sayi = float(deger)
    except (TypeError, ValueError):
        return "-"
    if not math.isfinite(sayi):
        return "-"          # val kumesinde ornek yoksa nan/inf gelir
    return ("%." + str(basamak) + "f") % sayi


def _isim_sozlugu(model):
    adlar = getattr(model, "names", None)
    if isinstance(adlar, dict):
        return {int(k): str(v) for k, v in adlar.items()}
    if isinstance(adlar, (list, tuple)):
        return {i: str(v) for i, v in enumerate(adlar)}
    return {i: ad for i, ad in enumerate(SINIF_ADLARI)}


def sinif_tablosu(metrikler, isimler):
    """Sinif bazinda P/R/mAP50/mAP50-95 satirlarini uretir."""
    kutu = metrikler.box
    p = _liste(getattr(kutu, "p", []))
    r = _liste(getattr(kutu, "r", []))
    ap50 = _liste(getattr(kutu, "ap50", []))
    # per-class mAP50-95 ultralytics'te "ap" alanidir
    maps = _liste(getattr(kutu, "ap", []))
    indeksler = getattr(kutu, "ap_class_index", None)
    if indeksler is None:
        indeksler = range(max(len(p), len(r), len(ap50), len(maps)))

    satirlar = []
    for sira, sinif_indeksi in enumerate(indeksler):
        sinif = int(sinif_indeksi)
        satirlar.append({
            "sinif": isimler.get(sinif, SINIF_ADLARI[sinif]
                                 if sinif < len(SINIF_ADLARI) else str(sinif)),
            "p": _sayi(p, sira),
            "r": _sayi(r, sira),
            "map50": _sayi(ap50, sira),
            "map5095": _sayi(maps, sira),
        })
    return satirlar


def gorselleri_kopyala(metrikler, isimler):
    """val ciktisindaki grafikleri sonuc/ kokune kopyalar; eksikse uretir."""
    SONUC_KLASORU.mkdir(parents=True, exist_ok=True)
    kopyalanan = []
    kaynak = Path(str(getattr(metrikler, "save_dir", "")))
    if kaynak.is_dir():
        for ad in GORSEL_ADLARI:
            dosya = kaynak / ad
            if dosya.is_file():
                hedef = SONUC_KLASORU / ad
                shutil.copy2(dosya, hedef)
                kopyalanan.append(hedef)

    if not any(yol.name.startswith("confusion_matrix") for yol in kopyalanan):
        try:
            matris = metrikler.confusion_matrix
            matris.plot(save_dir=str(SONUC_KLASORU), normalize=True,
                        names=isimler)
            for ad in ("confusion_matrix_normalized.png", "confusion_matrix.png"):
                dosya = SONUC_KLASORU / ad
                if dosya.is_file() and dosya not in kopyalanan:
                    kopyalanan.append(dosya)
        except Exception as hata:  # noqa: BLE001 - gorsel zorunlu degil
            print("UYARI: confusion matrix cizilemedi: %s" % hata, flush=True)
    return kopyalanan


def rapor_yaz(metrikler, isimler, model_yolu, veri_klasoru, imgsz, gorseller):
    satirlar = sinif_tablosu(metrikler, isimler)
    genel = {
        "p": getattr(metrikler.box, "mp", None),
        "r": getattr(metrikler.box, "mr", None),
        "map50": getattr(metrikler.box, "map50", None),
        # ultralytics'te mAP50-95 "map" alanidir
        "map5095": getattr(metrikler.box, "map", None),
    }
    train_sayi = _goruntu_say(veri_klasoru / "dataset" / "images" / "train")
    val_sayi = _goruntu_say(veri_klasoru / "dataset" / "images" / "val")
    kaynak_sayi = _goruntu_say(veri_klasoru / "images")
    komut = "python Proje/model/degerlendir.py " + " ".join(sys.argv[1:])

    mdill = []
    mdill.append("# YOLO Degerlendirme Sonuclari")
    mdill.append("")
    mdill.append("- Tarih: %s" % datetime.now().strftime("%Y-%m-%d %H:%M"))
    mdill.append("- Model: `%s`" % model_yolu)
    mdill.append("- Veri seti: `%s`" % veri_klasoru)
    mdill.append("- Veri seti boyutu: train %d, val %d goruntu "
                 "(kaynak images/ toplam %d)" % (train_sayi, val_sayi,
                                                 kaynak_sayi))
    mdill.append("- Gorsel boyutu: %d, guven esigi: %.3f, IoU esigi: %.2f"
                 % (imgsz, GUVEN_ESIGI, IOU_ESIGI))
    mdill.append("")
    mdill.append("## Komut")
    mdill.append("")
    mdill.append("```")
    mdill.append(komut)
    mdill.append("```")
    mdill.append("")
    mdill.append("## Genel degerler (val)")
    mdill.append("")
    mdill.append("| Metrik | Deger |")
    mdill.append("|---|---|")
    mdill.append("| Precision | %s |" % _yuzde(genel["p"]))
    mdill.append("| Recall | %s |" % _yuzde(genel["r"]))
    mdill.append("| mAP50 | %s |" % _yuzde(genel["map50"]))
    mdill.append("| mAP50-95 | %s |" % _yuzde(genel["map5095"]))
    mdill.append("")
    mdill.append("## Sinif bazinda")
    mdill.append("")
    mdill.append("| Sinif | Precision | Recall | mAP50 | mAP50-95 |")
    mdill.append("|---|---|---|---|---|")
    for satir in satirlar:
        mdill.append("| %s | %s | %s | %s | %s |"
                     % (satir["sinif"], _yuzde(satir["p"]),
                        _yuzde(satir["r"]), _yuzde(satir["map50"]),
                        _yuzde(satir["map5095"])))
    mdill.append("")
    mdill.append("Not: val bolumunde hic bulunmayan siniflar tabloda yer "
                 "almaz; mAP degeri tek basina kucuk val kumesinde dalgalanir.")
    mdill.append("")
    mdill.append("## Gorseller")
    mdill.append("")
    if gorseller:
        for yol in gorseller:
            mdill.append("- `%s`" % yol.relative_to(MODEL_KLASORU).as_posix())
    else:
        mdill.append("Gorsel uretilemedi.")
    mdill.append("")

    SONUCLAR_MD.write_text("\n".join(mdill), encoding="utf-8")
    return satirlar, genel


def ana():
    args = arg_ayristir()
    model_yolu = args.model.expanduser().resolve()
    veri_klasoru = args.veri.expanduser().resolve()

    if not model_yolu.is_file():
        print("HATA: model dosyasi bulunamadi: %s" % model_yolu, flush=True)
        print("Once egitimi calistirin: python Proje/model/egit.py",
              flush=True)
        return 1

    yaml_yolu = veri_klasoru / "dataset" / DATASET_YAML_ADI
    if not yaml_yolu.is_file():
        print("HATA: veri tanimi bulunamadi: %s" % yaml_yolu, flush=True)
        print("data.yaml egit.py tarafindan uretilir; once egitimi "
              "calistirin: python Proje/model/egit.py", flush=True)
        return 1

    try:
        from ultralytics import YOLO
    except ImportError:
        print("HATA: ultralytics kurulu degil. 'pip install ultralytics' "
              "ile kurun.", flush=True)
        return 1

    print("degerlendirme basliyor: model=%s veri=%s imgsz=%d"
          % (model_yolu, yaml_yolu, args.imgsz), flush=True)
    model = YOLO(str(model_yolu))

    try:
        metrikler = model.val(
            data=str(yaml_yolu),
            imgsz=args.imgsz,
            conf=GUVEN_ESIGI,
            iou=IOU_ESIGI,
            plots=True,
            split="val",
            project=str(SONUC_KLASORU),
            name=SONUC_ISMI,
            exist_ok=True,
            verbose=False,
        )
    except KeyboardInterrupt:
        print("Degerlendirme kullanici tarafindan durduruldu.", flush=True)
        return 130
    except Exception as hata:  # noqa: BLE001 - kullaniciya anlasilir mesaj
        print("HATA: degerlendirme basarisiz: %s" % hata, flush=True)
        return 2

    isimler = _isim_sozlugu(model)
    try:
        gorseller = gorselleri_kopyala(metrikler, isimler)
        satirlar, genel = rapor_yaz(metrikler, isimler, model_yolu,
                                    veri_klasoru, args.imgsz, gorseller)
    except Exception as hata:  # noqa: BLE001 - olcumler yine yazdirilir
        print("UYARI: rapor yazilamadi: %s" % hata, flush=True)
        satirlar, genel = [], {}

    print()
    print("=== Degerlendirme ===")
    print("  precision : %s" % _yuzde(genel.get("p")))
    print("  recall    : %s" % _yuzde(genel.get("r")))
    print("  mAP50     : %s" % _yuzde(genel.get("map50")))
    print("  mAP50-95  : %s" % _yuzde(genel.get("map5095")))
    if satirlar:
        print("  sinif bazinda:")
        for satir in satirlar:
            print("    %-15s P=%s R=%s mAP50=%s mAP50-95=%s"
                  % (satir["sinif"], _yuzde(satir["p"], 3),
                     _yuzde(satir["r"], 3), _yuzde(satir["map50"], 3),
                     _yuzde(satir["map5095"], 3)))
    print("  gorseller : %s" % SONUC_KLASORU)
    print("  rapor     : %s" % SONUCLAR_MD)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(ana())
    except KeyboardInterrupt:
        print("\nIptal edildi.", flush=True)
        sys.exit(130)
