# Proje/model — YOLO tabela modeli

Bu klasör, parkur tabelalarını tanıyan YOLO modelinin eğitim ve
değerlendirme betiklerini ve eğitim çıktılarını tutar.

```
Proje/model/
  egit.py           # veri setini böler, eğitir, best.pt'yi buraya kopyalar
  degerlendir.py    # best.pt'yi val bölümünde ölçer, rapor üretir
  best.pt           # eğitim sonunda kullanılan model (egit.py üretir)
  sonuclar.md       # değerlendirme raporu (degerlendir.py üretir)
  sonuc/            # confusion matrix, PR eğrisi vb. görseller
  runs/             # ultralytics çalışma çıktıları (git'e girmez)
```

`best.pt`, `Proje/controllers/robotaksi/ayarlar.py` içindeki
`MODEL_YOLU = "../../model/best.pt"` ile okunur; bu yüzden eğitim sonunda
en iyi ağırlık **mutlaka `Proje/model/best.pt`** konumuna kopyalanır.

## 1. Veri toplama

Veri, Webots içinde `Proje/controllers/veri_toplayici/veri_toplayici.py`
ile toplanır (ayrıntı: `Proje/veri/README.md`). Çıktı:

```
Proje/veri/images/kare_<zaman>.jpg
Proje/veri/labels/kare_<zaman>.txt    # yalnızca tabela görünen karelerde
```

Etiket formatı YOLO'dur: `<sınıf> <cx/W> <cy/H> <w/W> <h/H>`, 0–1 normalize.
Tabela görünmeyen karelerde `.txt` yoktur; bunlar negatif örnektir.

## 2. Eğitim

```powershell
python Proje/model/egit.py
# isteğe bağlı:
python Proje/model/egit.py --epochs 100 --imgsz 480 --model yolov8s.pt
```

Betik şunları yapar:

1. `Proje/veri/images/` altındaki `.jpg`/`.png` dosyalarını
   `random.Random(--tohum)` ile **kararlı** biçimde %80 train / %20 val
   olarak böler (aynı tohum → aynı bölme).
2. Dosyaları `Proje/veri/dataset/` altına kopyalar:
   `images/{train,val}`, `labels/{train,val}` ve `data.yaml`.
   Klasör her çalıştırmada yeniden kurulur; elle düzenlemeyin.
3. `YOLO(--model).train(...)` ile eğitir
   (`epochs`, `imgsz`, `device`, `seed`, `patience=20`, `fliplr=0.0`).
4. En iyi ağırlığı `Proje/model/best.pt` olarak kopyalar ve özet yazar.

Cihaz seçimi: `--cihaz auto` (varsayılan) CUDA varsa `0`, yoksa `cpu`
kullanır. CUDA kurulumu bittikten sonra `torch.cuda.is_available()`
`True` olduğunda otomatik olarak GPU'ya geçer.

Veri azsa (`< 20` görüntü) betik traceback yerine anlaşılır bir hata verip
çıkar.

### Neden `fliplr = 0.0`?

Tabelalar **yönlüdür**: sola dönülmez ile sağa dönülmez, sağa mecburi ile
sola mecburi birbirinin aynasıdır. Yatay çevirme (mirror) uygulandığında
model aynı görüntüyü ters yönde etiketlenmiş olarak öğrenir ve sınıflar
birbirine karışır. Bu nedenle eğitimde yatay çevirme **kapalıdır**; ödev
şartıdır. Dönüş/ölçek/parlaklık gibi diğer artırımlar ultralytics
varsayılanında açık kalır.

## 3. Değerlendirme

```powershell
python Proje/model/degerlendir.py
# isteğe bağlı:
python Proje/model/degerlendir.py --model Proje/model/best.pt --imgsz 416
```

`best.pt`, `Proje/veri/dataset/data.yaml` içindeki **val** bölümünde
çalıştırılır ve şunlar üretilir:

- Konsola precision, recall, mAP50, mAP50-95 (genel ve sınıf bazında).
- `Proje/model/sonuc/` altına confusion matrix (normalize + ham) ve
  PR/P/R/F1 eğrileri.
- `Proje/model/sonuclar.md`: sınıf bazında tablo, hangi komutla üretildiği,
  tarih ve veri seti boyutu.

`data.yaml` yoksa betik önce `egit.py` çalıştırılması gerektiğini söyleyip
çıkar. Val kümesi küçükse (`%20`) sınıf başına metrikler dalgalanabilir;
asıl ölçüt genel mAP50 ve sahada tanıma başarısıdır.

## Sınıf sırası

Sınıf indeksleri `Proje/controllers/robotaksi/ayarlar.py` içindeki
`SINIF_ADLARI` ile **birebir aynı** olmalıdır; her iki betikte de bu sıra
sabit olarak yazılıdır:

| İndeks | Sınıf |
|---|---|
| 0 | `dur` |
| 1 | `saga_donulmez` |
| 2 | `sola_donulmez` |
| 3 | `saga_mecburi` |
| 4 | `sola_mecburi` |

Sıra değişirse hem veri etiketleri hem `data.yaml` hem de controller'daki
`SINIF_ADLARI` birlikte güncellenmelidir; aksi hâlde model yanlış tabelayı
yanlış sınıfla tanır.

## Notlar

- `Proje/veri/dataset/` eğitim için üretilen **kopyadır**; git'e eklemeyin
  (asıl veri `images/`, `labels/` altındadır ve repoya girmez).
- `runs/` `.gitignore` ile hariç tutulur; deneysel çıktılar orada birikir.
- Eğitimi başlatmak için (depo kökünden):

  ```powershell
  python Proje/model/egit.py
  ```
