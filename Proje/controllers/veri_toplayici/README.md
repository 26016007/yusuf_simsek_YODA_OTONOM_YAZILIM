# veri_toplayici — Webots veri toplama controller'ı

Bu controller, `robotaksi` ile **aynı** şerit/engel algılama ve kontrol
modüllerini (`algilama/serit.py`, `algilama/engel.py`, `kontrol/direksiyon.py`,
`kontrol/hiz.py`, `ayarlar.py`) kullanarak aracı sürer. Amaç, gerçek sürüş
koşullarından YOLO eğitim verisi toplamaktır.

`robotaksi` controller'ı değiştirilmez; bu ayrı bir controller klasörüdür.

## Hangi world?

`Proje/worlds/parkur.wbt`

World'de aracın (`BmwX5`, adı `robotaksi`) `controller` alanını **geçici
olarak** `veri_toplayici` yapın:

- Webots arayüzünde: Scene Tree → `BmwX5` → `controller` = `veri_toplayici`
- veya world dosyasının bir kopyasında bu alanı değiştirip kopyayı açın.

İşiniz bitince alanı tekrar `robotaksi` yapın. Veri toplarken `robotaksi`
controller'ı çalışmaz; ikisi aynı anda çalıştırılmamalıdır.

## Ortam değişkenleri

Webots'u başlatmadan önce ayarlanır (PowerShell):

```powershell
$env:VERI_SURE    = "120"    # toplam simülasyon süresi, sn (0 = sınırsız)
$env:VERI_ARALIGI = "5"      # kaç adımda bir kare kaydedilsin
$env:VERI_KLASORU = ""       # boş = Proje/veri
```

| Değişken | Varsayılan | Anlamı |
|---|---|---|
| `VERI_SURE` | `120` | Simülasyon süresi (sn). `0` sınırsız demektir. |
| `VERI_ARALIGI` | `5` | Her N adımda bir kare. Zaman adımı 32 ms olduğundan `5` ≈ saniyede 6,25 kare. |
| `VERI_KLASORU` | `Proje/veri` | Çıktı kök klasörü. Göreli verilirse `Proje/` altına göre çözülür. |

> Not: `VERI_ARALIGI=5` ve `VERI_SURE=120` yaklaşık **750 kare** üretir.
> 200–400 görüntü hedefi için süreyi kısaltın (ör. 40–65 sn) veya aralığı
> büyütün (ör. `VERI_ARALIGI=10`).

## Çıktılar

```
Proje/veri/
  images/kare_<zaman>.jpg    # BGR kamera karesi, JPEG kalite 95
  labels/kare_<zaman>.txt    # varsa YOLO etiketleri
```

- Dosya adları aynıdır; `.jpg` ve `.txt` eşleşir.
- Etiket satırı: `<sinif_indeksi> <cx/W> <cy/H> <w/W> <h/H>` (0–1 aralığı).
- O karede tanınan sınıf yoksa **`.txt` yazılmaz**; kare YOLO negatif
  örneği olarak kalır.
- Sınıf indeksleri `ayarlar.SINIF_ADLARI` sırasıdır ve eğitimde de aynı
  sıra kullanılmalıdır:

  | İndeks | Sınıf |
  |---|---|
  | 0 | `dur` |
  | 1 | `saga_donulmez` |
  | 2 | `sola_donulmez` |
  | 3 | `saga_mecburi` |
  | 4 | `sola_mecburi` |

## Recognition nasıl kullanılıyor?

`parkur.wbt` içindeki kamerada `Recognition` düğümü vardır. Controller
`camera.recognitionEnable(...)` çağırır (kamerayı açmak Recognition'ı
otomatik açmaz) ve her kaydedilen karede:

1. `camera.getRecognitionObjects()` ile nesneleri alır,
2. `obj.getModel()` değeri `SINIF_ADLARI` içinde olanları seçer,
3. `obj.getPositionOnImage()` (kutu merkezi) ve `obj.getSizeOnImage()`
   (genişlik/yükseklik) ile kutuyu 0–1 aralığına normalize eder.

World'deki tabela `Solid` düğümlerinin `model` ve `recognitionColors`
alanları dolu olduğu sürece etiketler otomatik üretilir. Recognition yoksa
program çökmez; yalnızca görüntüler etiketsiz kaydedilir.

## Dayanıklılık

- Kamera cihazı yoksa veya açılamazsa hata yazıp simülasyonu kapatır.
- Lidar yoksa engel algılama devre dışı kalır, sürüş devam eder.
- Recognition nesnesi/API hatası etiketleri boş bırakır, kare kaydı sürer.
- Çıktı klasörleri yoksa oluşturulur; oluşturulamazsa simülasyon kapatılır.

Toplanan veri seti (277 görüntü + 291 etiket) repoda tutulur; ayrıntı için `Proje/veri/README.md`.
