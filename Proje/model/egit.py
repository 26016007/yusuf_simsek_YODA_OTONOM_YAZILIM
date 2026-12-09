"""YOLO tabela tanima modelini egitir.

Veri seti Proje/veri/images ve Proje/veri/labels altindadir (veri_toplayici
ciktisi). Betik goruntuleri tohumla kararli bicimde %80 train / %20 val
olarak boler, ultralytics'in bekledigi klasor yapisini Proje/veri/dataset
altinda yeniden kurar (kopyalayarak) ve data.yaml dosyasini yazar.

Kullanim:
    python Proje/model/egit.py
    python Proje/model/egit.py --epochs 100 --imgsz 480 --cihaz cpu

Notlar:
    - Yatay cevirme (fliplr) kapalidir: tabelalar yon bildirir, aynalama
      "saga_donulmez" ile "sola_donulmez" siniflarini birbirine karistirir.
    - Sinif sirasi controllers/robotaksi/ayarlar.py icindeki SINIF_ADLARI
      ile birebir ayni olmak zorundadir.
"""
import argparse
import random
import shutil
import sys
from pathlib import Path

# --- Sabitler ---------------------------------------------------------------
# Proje/model/egit.py -> parents[1] = Proje
PROJE_KLASORU = Path(__file__).resolve().parents[1]
MODEL_KLASORU = PROJE_KLASORU / "model"
RUNS_KLASORU = MODEL_KLASORU / "runs"
BEST_AGIRLIK = MODEL_KLASORU / "best.pt"

VARSAYILAN_VERI = PROJE_KLASORU / "veri"
GORUNTU_UZANTILARI = {".jpg", ".jpeg", ".png"}

TRAIN_ORANI = 0.8            # %80 train, %20 val
MIN_GORUNTU = 20             # bundan az goruntude egitim anlamsiz
MIN_TRAIN_GORUNTU = 5        # bolme sonrasi en az egitim goruntusu

VARSAYILAN_EPOCHS = 60
VARSAYILAN_IMGSZ = 416
VARSAYILAN_MODEL = "yolov8n.pt"
VARSAYILAN_ISIM = "robotaksi"
VARSAYILAN_TOHUM = 0
SABIR = 20                   # iyilesme olmayinca erken durma
YATAY_CEVIRME = 0.0          # zorunlu: tabelalar yonlu, aynalama yasak
DATASET_YAML_ADI = "data.yaml"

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
        description="Robotaksi tabela modelini egitir.")
    ayristirici.add_argument("--veri", type=Path, default=VARSAYILAN_VERI,
                             help="images/ ve labels/ klasorlerini iceren kok "
                                  "(varsayilan: Proje/veri)")
    ayristirici.add_argument("--epochs", type=int, default=VARSAYILAN_EPOCHS)
    ayristirici.add_argument("--imgsz", type=int, default=VARSAYILAN_IMGSZ)
    ayristirici.add_argument("--model", default=VARSAYILAN_MODEL,
                             help="baslangic agirligi (varsayilan: yolov8n.pt)")
    ayristirici.add_argument("--cihaz", default="auto",
                             help="auto | cpu | 0 (varsayilan: auto)")
    ayristirici.add_argument("--isim", default=VARSAYILAN_ISIM,
                             help="runs/ altindaki deneme klasoru adi")
    ayristirici.add_argument("--tohum", type=int, default=VARSAYILAN_TOHUM,
                             help="bolme ve egitim tohumu")
    return ayristirici.parse_args()


def goruntuleri_bul(veri_klasoru):
    """images/ altindaki goruntu dosyalarini sirali olarak dondurur."""
    kok = veri_klasoru / "images"
    if not kok.is_dir():
        return []
    dosyalar = [yol for yol in kok.rglob("*")
                if yol.is_file() and yol.suffix.lower() in GORUNTU_UZANTILARI]
    return sorted(dosyalar)


def bol(goruntuler, tohum):
    """Goruntuleri tohumla kararli bicimde train/val listelerine boler."""
    liste = list(goruntuler)
    random.Random(tohum).shuffle(liste)
    train_sayi = int(round(len(liste) * TRAIN_ORANI))
    train_sayi = max(1, min(len(liste) - 1, train_sayi))
    return liste[:train_sayi], liste[train_sayi:]


def etiket_satirlari(yol):
    """Etiket dosyasini okur; gecersiz satir sayisini da dondurur."""
    try:
        metin = yol.read_text(encoding="utf-8")
    except OSError:
        return [], 1
    gecerli = []
    gecersiz = 0
    for satir in metin.splitlines():
        alanlar = satir.split()
        if not alanlar:
            continue
        if len(alanlar) != 5:
            gecersiz += 1
            continue
        try:
            sinif = int(alanlar[0])
            degerler = [float(a) for a in alanlar[1:]]
        except ValueError:
            gecersiz += 1
            continue
        if not 0 <= sinif < len(SINIF_ADLARI):
            gecersiz += 1
            continue
        if any(not 0.0 <= d <= 1.0 for d in degerler):
            gecersiz += 1
            continue
        gecerli.append(satir)
    return gecerli, gecersiz


def _temizle(klasor):
    if klasor.is_dir():
        shutil.rmtree(klasor)


def dataset_kur(veri_klasoru, train, val):
    """Kopyalayarak Proje/veri/dataset yapisini ve data.yaml'i kurar."""
    dataset = veri_klasoru / "dataset"
    _temizle(dataset / "images")
    _temizle(dataset / "labels")

    hedefler = {
        "train": dataset / "images" / "train",
        "val": dataset / "images" / "val",
    }
    etiket_hedefleri = {
        "train": dataset / "labels" / "train",
        "val": dataset / "labels" / "val",
    }
    for klasor in list(hedefler.values()) + list(etiket_hedefleri.values()):
        klasor.mkdir(parents=True, exist_ok=True)

    etiket_klasoru = veri_klasoru / "labels"
    etiketli = 0
    negatif = 0
    gecersiz_satir = 0
    kullanilan_adlar = {"train": set(), "val": set()}

    for bolum, dosyalar, hedef, etiket_hedef in (
            ("train", train, hedefler["train"], etiket_hedefleri["train"]),
            ("val", val, hedefler["val"], etiket_hedefleri["val"])):
        for kaynak in dosyalar:
            ad = kaynak.name
            # Ayni ad farkli alt klasorlerde varsa adi benzersizlestir.
            sayac = 1
            kok_ad = kaynak.stem
            while ad in kullanilan_adlar[bolum]:
                ad = "%s_%d%s" % (kok_ad, sayac, kaynak.suffix.lower())
                sayac += 1
            kullanilan_adlar[bolum].add(ad)
            shutil.copy2(kaynak, hedef / ad)

            etiket_kaynak = etiket_klasoru / (kaynak.stem + ".txt")
            if not etiket_kaynak.is_file():
                negatif += 1
                continue
            satirlar, gecersiz = etiket_satirlari(etiket_kaynak)
            gecersiz_satir += gecersiz
            if not satirlar:
                # Etiket dosyasi bos/bozuksa goruntuyu negatif say.
                negatif += 1
                continue
            (etiket_hedef / (Path(ad).stem + ".txt")).write_text(
                "\n".join(satirlar) + "\n", encoding="utf-8")
            etiketli += 1

    yaml_yolu = dataset / DATASET_YAML_ADI
    satirlar = [
        "# egit.py tarafindan uretildi; elle duzenlemeyin.",
        "path: %s" % dataset.as_posix(),
        "train: images/train",
        "val: images/val",
        "names:",
    ]
    for indeks, ad in enumerate(SINIF_ADLARI):
        satirlar.append("  %d: %s" % (indeks, ad))
    yaml_yolu.write_text("\n".join(satirlar) + "\n", encoding="utf-8")

    print("veri seti kuruldu: %s" % dataset)
    print("  train: %d goruntu, val: %d goruntu" % (len(train), len(val)))
    print("  etiketli kare: %d, negatif kare: %d" % (etiketli, negatif))
    if gecersiz_satir:
        print("  UYARI: %d gecersiz etiket satiri atlandi" % gecersiz_satir,
              flush=True)
    return yaml_yolu, etiketli


def cihaz_sec(cihaz):
    """auto ise CUDA varsa 0, yoksa cpu dondurur."""
    if cihaz != "auto":
        return cihaz
    try:
        import torch
    except ImportError:
        print("UYARI: torch bulunamadi, CPU kullanilacak", flush=True)
        return "cpu"
    if torch.cuda.is_available():
        print("CUDA hazir: %s" % torch.cuda.get_device_name(0), flush=True)
        return 0
    print("UYARI: CUDA yok, CPU kullanilacak (egitim yavas olur)", flush=True)
    return "cpu"


def egit(args, yaml_yolu, cihaz):
    try:
        from ultralytics import YOLO
    except ImportError:
        print("HATA: ultralytics kurulu degil. 'pip install ultralytics' "
              "ile kurun.", flush=True)
        return None

    print("egitim basliyor: model=%s epochs=%d imgsz=%d cihaz=%s tohum=%d"
          % (args.model, args.epochs, args.imgsz, cihaz, args.tohum),
          flush=True)
    model = YOLO(args.model)
    model.train(
        data=str(yaml_yolu),
        epochs=args.epochs,
        imgsz=args.imgsz,
        fliplr=YATAY_CEVIRME,
        device=cihaz,
        project=str(RUNS_KLASORU),
        name=args.isim,
        seed=args.tohum,
        exist_ok=True,
        patience=SABIR,
    )

    adaylar = []
    egitici = getattr(model, "trainer", None)
    if egitici is not None and getattr(egitici, "best", None):
        adaylar.append(Path(egitici.best))
    adaylar.append(RUNS_KLASORU / args.isim / "weights" / "best.pt")
    for aday in adaylar:
        if aday.is_file():
            return aday
    return None


def ana():
    args = arg_ayristir()
    veri_klasoru = args.veri.expanduser().resolve()
    if not veri_klasoru.is_dir():
        print("HATA: veri klasoru bulunamadi: %s" % veri_klasoru, flush=True)
        print("Once veri_toplayici ile goruntu toplayin "
              "(Proje/veri/README.md).", flush=True)
        return 1

    goruntuler = goruntuleri_bul(veri_klasoru)
    if len(goruntuler) < MIN_GORUNTU:
        print("HATA: yeterli goruntu yok: %d (en az %d gerekli)."
              % (len(goruntuler), MIN_GORUNTU), flush=True)
        print("Veri toplama icin: Proje/controllers/veri_toplayici/README.md",
              flush=True)
        return 1

    train, val = bol(goruntuler, args.tohum)
    if len(train) < MIN_TRAIN_GORUNTU or not val:
        print("HATA: bolme sonrasi veri yetersiz (train=%d, val=%d)."
              % (len(train), len(val)), flush=True)
        return 1

    yaml_yolu, _ = dataset_kur(veri_klasoru, train, val)
    cihaz = cihaz_sec(args.cihaz)

    try:
        best = egit(args, yaml_yolu, cihaz)
    except KeyboardInterrupt:
        print("Egitim kullanici tarafindan durduruldu.", flush=True)
        return 130
    except Exception as hata:  # noqa: BLE001 - kullaniciya anlasilir mesaj
        print("HATA: egitim basarisiz: %s" % hata, flush=True)
        print("Ayrinti icin runs klasorune bakin: %s"
              % (RUNS_KLASORU / args.isim), flush=True)
        return 2

    if best is None:
        print("HATA: egitim bitti ama best.pt bulunamadi. Kontrol: %s"
              % (RUNS_KLASORU / args.isim / "weights"), flush=True)
        return 2

    MODEL_KLASORU.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best, BEST_AGIRLIK)

    print()
    print("=== Egitim ozeti ===")
    print("  veri        : %s" % veri_klasoru)
    print("  train / val : %d / %d goruntu" % (len(train), len(val)))
    print("  epochs      : %d (sabir %d, imgsz %d)"
          % (args.epochs, SABIR, args.imgsz))
    print("  cihaz       : %s" % cihaz)
    print("  fliplr      : %.1f (tabelalar yonlu, cevirme kapali)"
          % YATAY_CEVIRME)
    print("  en iyi agirlik: %s" % best)
    print("  kopya       : %s" % BEST_AGIRLIK)
    print("  tum ciktilar: %s" % (RUNS_KLASORU / args.isim))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(ana())
    except KeyboardInterrupt:
        print("\nIptal edildi.", flush=True)
        sys.exit(130)
