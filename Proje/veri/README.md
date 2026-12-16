# Proje/veri — YOLO veri seti

Bu klasör, Webots parkurunda toplanan kamera görüntülerini ve otomatik
üretilen YOLO etiketlerini tutar. Veri toplama controller'ı
`Proje/controllers/veri_toplayici/` altındadır; kullanımı oradaki
`README.md` dosyasında anlatılır.

> **Ödev 5 notu:** Veri seti repoya yüklenmez (`.gitignore` → `Proje/veri/images/`,
> `Proje/veri/labels/`). Arşivin bağlantısı ve yeniden eğitim adımları
> [`LINK.md`](LINK.md) dosyasındadır.

## Klasör yapısı

```
Proje/veri/
  images/
    kare_00012.35.jpg
    kare_00012.67.jpg
    ...
  labels/
    kare_00012.35.txt     # yalnızca nesne varsa
    kare_00012.67.txt
    ...
```

- `images/` ve `labels/` çalışma sırasında otomatik oluşturulur.
- Dosya adları birebir eşleşir: `kare_<zaman>.jpg` ↔ `kare_<zaman>.txt`.
- Her etiket satırı YOLO biçimindedir:

  ```
  <sinif_indeksi> <cx/W> <cy/H> <w/W> <h/H>
  ```

  Değerler 0–1 aralığındadır; `cx, cy` kutunun merkezi, `w, h` boyutudur.
- Nesne bulunmayan karelerde `.txt` **yazılmaz**. Bu kareler YOLO için
  negatif örnektir; boş `.txt` oluşturmak yerine dosyayı hiç yazmamak
  tercih edilir.

## Sınıf sırası

Sınıf indeksleri `Proje/controllers/robotaksi/ayarlar.py` içindeki
`SINIF_ADLARI` listesinin sırasıdır. Eğitimde de aynı sıra kullanılmalıdır:

| İndeks | Sınıf |
|---|---|
| 0 | `dur` |
| 1 | `saga_donulmez` |
| 2 | `sola_donulmez` |
| 3 | `saga_mecburi` |
| 4 | `sola_mecburi` |

## Repoda tutulmaz

Bu veri seti (207 görüntü + 221 etiket; yakın kopya kareler ayıklandı, ayrıntı
[`LINK.md`](LINK.md)) **ödev şartı gereği depoya yüklenmez**
(toplam ≈6,5 MB). `Proje/.gitignore` ve depo kökündeki `.gitignore` içindeki
`veri/images/` ve `veri/labels/` desenleri bu klasörleri takip dışında tutar.
Arşiv, [`LINK.md`](LINK.md) dosyasındaki bağlantıdan indirilip aynı klasör
yapısına açılarak eğitim yeniden üretilebilir; dosyalar yerel diskte durmaya
devam eder.

## Hedef: 200–400 görüntü

Tek bir 120 saniyelik koşu yaklaşık 750 kare üretebilir; bu yüzden
`VERI_SURE` ve `VERI_ARALIGI` ile hedefe göre örnekleme yapın. Önerilen
dağılım (görüntü başına birden fazla nesne olabileceğini unutmayın):

| Sınıf | Önerilen nesne sayısı |
|---|---|
| `dur` | 60–80 |
| `saga_donulmez` | 50–70 |
| `sola_donulmez` | 50–70 |
| `saga_mecburi` | 50–70 |
| `sola_mecburi` | 50–70 |

Ek olarak toplam görüntülerin **%15–25'i negatif** (hiç tabela görünmeyen
yol/boş şerit kareleri) olsun. Sınıflar arasında belirgin dengesizlik
olmamalı; bir sınıf 2 katından fazla baskın olmamalı. Tabelaların farklı
açı, mesafe ve ışık koşullarında görünmesi için koşuları farklı turlarda
tekrarlayın.

## Kalite kontrolü

- Rastgele 20–30 kareyi açıp kutuların tabelayı gerçekten sardığını
  doğrulayın. Recognition, `Solid` düğümünün tamamını (tabela + varsa
  çocukları) kutuya alır.
- Çok küçük (birkaç piksel) veya ekran kenarında kesilmiş kutuları gözden
  geçirin; gerekirse bu kareleri veri setinden çıkarın.
- Aynı klasöre yeniden toplama yapmak aynı zaman adlı dosyaların üzerine
  yazar. Yeni koşuyu farklı bir `VERI_KLASORU` ile toplayın veya eski
  veriyi başka klasöre taşıyın.

## Eğitim için örnek `veri.yaml`

`veri.yaml` dosyası bu klasörün yanında (ör. `Proje/model/veri.yaml`)
tutulabilir; sınıf sırası yukarıdaki tabloyla aynı olmalıdır:

```yaml
path: ../veri
train: images
val: images
names:
  0: dur
  1: saga_donulmez
  2: sola_donulmez
  3: saga_mecburi
  4: sola_mecburi
```

Gerçek eğitimde `train` ve `val` için ayrı görüntü listeleri/klasörleri
kullanmak daha doğrudur; buradaki örnek yalnızca sınıf sırasını gösterir.
