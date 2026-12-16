# Proje/video — Surus Videosu Uretimi

Bu klasor, odev teslimi icin surus videosunun uretimini ve paylasimini
belgeler. Video, Webots simülasyonu sirasinda kaydedilen karelerden
`Proje/video_uret.py` betigi ile tek bir mp4 dosyasina donusturulur.

Videoya konmaz: kayit sirasinda olusan gecici `kare_*.png` / `kus_*.png`
dosyalari ve yeni uretilen mp4 ciktisi `Proje/.gitignore` icindeki
`*.mp4` deseni ile korunur. Teslim edilen `robotaksi.mp4` ise bilinçli
olarak `git add -f` ile eklenmistir (bkz. asagida "Video repoda tutulur").

## Video ne icerir?

- Ust kamera (surucu bakisi) goruntusu: serit algilama cizimleriyle
  birlikte `kare_*.png` kareleri.
- Sag alt kosede "kus bakisi" penceresi: ayni anda kaydedilen
  `kus_*.png` (kus bakisi / perspektif) goruntusu, beyaz cerceve ve
  "kus bakisi" etiketiyle videonun sag alt kosesine yerlestirilir.
  Boylece tek videoda hem serit takibi hem kus bakisi gorunur.

## 1. Kayit toplama (Webots)

Kayit, `Proje/controllers/robotaksi` denetleyicisi tarafindan yapilir;
asagidaki ortam degiskenleriyle (PowerShell ornegi) acilir:

```powershell
$env:ROBOTAKSI_KAYIT="C:\gecici\robotaksi_kayit"   # bos = kayit kapali
$env:ROBOTAKSI_KAYIT_ARALIGI="0.2"                 # s, kare kayit araligi
$env:ROBOTAKSI_SURE="150"                          # s, 0 = sinirsiz
$env:ROBOTAKSI_PENCERE="0"                         # pencere gosterme (opsiyonel)
```

| Ortam degiskeni          | Anlami                                    | Varsayilan |
|--------------------------|-------------------------------------------|------------|
| `ROBOTAKSI_KAYIT`        | Karelerin kaydedilecegi klasor (bos = kapali) | bos    |
| `ROBOTAKSI_KAYIT_ARALIGI`| Iki kare arasindaki sure (saniye)         | `2.0`      |
| `ROBOTAKSI_SURE`         | Bu saniyeden sonra simulasyon biter (0 = sinirsiz) | `0` |
| `ROBOTAKSI_PENCERE`      | `0` ise canli goruntuleme pencereleri kapanir | `1`    |

Kayit klasorune her aralikta iki dosya yazilir:

```
kare_000.0.png   # ust kamera goruntusu (BGR, 640x480)
kus_000.0.png    # kus bakisi goruntusu (ayni zaman damgasi)
```

Zaman damgasi dosya adindadir (`kare_<saniye>.png`); `video_uret.py`
fps'i bu damgalardan otomatik hesapladigi icin video suresi, kaydin
toplandigi simulasyon suresine esit olur.

Not: serit algilama o karede basarisizsa `kus_*.png` yazilmayabilir;
boyle karelerde videoya kus bakisi penceresi eklenmez (hata vermez).

## 2. Karelerden video uretme

```powershell
python Proje\video_uret.py --klasor "C:\gecici\robotaksi_kayit" --cikis Proje\video\robotaksi.mp4
```

Argumanlar:

| Arguman        | Anlami                                                       | Varsayilan |
|----------------|--------------------------------------------------------------|------------|
| `--klasor`     | `kare_*.png` dosyalarinin bulundugu klasor (zorunlu)         | —          |
| `--cikis`      | Cikti mp4 yolu                                                | `Proje/video/robotaksi.mp4` |
| `--fps`        | Video fps degeri; `0` = zaman damgalarindan otomatik         | `0`        |
| `--kus`        | `1` = kus bakisi penceresini sag alta ekle, `0` = ekleme     | `1`        |
| `--kare-siniri`| Ilk N kareyi isle (`0` = hepsi)                               | `0`        |

Otomatik fps, ardisik karelerin zaman damgalari arasindaki ortanca
farkin tersidir (1-30 fps araligina kirpilir). Ornegin 0.2 s aralikla
kayit -> 5 fps; 0.5 s aralikla kayit -> 2 fps.

Betik sonunda kare sayisini, fps'i ve sureyi yazdirir; sure 120 snin
altindaysa "2-5 dakika" hedefi icin uyari basar.

## 2-5 dakika hedefi icin ayar

Odev videosu 2-5 dakika olmali. Video suresi = kayit suresi oldugundan
en pratik yol daha sik kayit + yeterince uzun surustur:

```powershell
$env:ROBOTAKSI_KAYIT="C:\gecici\robotaksi_kayit"
$env:ROBOTAKSI_KAYIT_ARALIGI="0.2"   # ONERILEN: 0.2 s -> 5 fps
$env:ROBOTAKSI_SURE="150"            # 150 s surus -> 150 s (2.5 dk) video
```

- `ROBOTAKSI_KAYIT_ARALIGI=0.2` onerilir: 0.2 s aralik 5 fps verir ve
  video akici izlenir. Varsayilan `2.0` s aralik (0.5 fps) cok kesik
  izlenir.
- Kare sayisi = surus suresi / aralik. 150 s / 0.2 s = yaklasik 750
  kare; PNG basina ~100-150 KB duserek kayit klasoru ~100 MB olabilir.
  Kayit bittikten sonra kareler silinebilir (videoya ihtiyac yoktur).
- Alternatif: fps'i elle kuculterek (orn. `--fps 0.5`) az sayida kareyi
  uzun videoya germek mumkundur ama surus yavas oynatilmis gibi
  gorunur; gercek zamanli oynatma tercih edilir.

## Video repoda tutulmaz

`robotaksi.mp4` (17,3 MB, 146,9 s; 1280×960, 10 fps — `--olcek 2` ile üretildi) **ödev şartı gereği depoya yüklenmez**;
YouTube (tercih) veya Google Drive bağlantısı olarak verilir. Bağlantı
[`LINK.md`](LINK.md) dosyasında ve rapordaki §9'da tutulur. `.gitignore`
içindeki `*.mp4` deseni hem bu dosyayı hem de yeni kayıt sırasında oluşan
geçici çıktıları takip dışında tutar. Kayıt klasöründeki `kare_*.png` /
`kus_*.png` dosyaları geçicidir ve repoya alınmaz.

## Dogrulanmis test (2026-12-09)

`ROBOTAKSI_KAYIT_ARALIGI=0.5` ile toplanmis 147 kare + 147 kus
goruntusu (74.8 s surus) ile test edildi:

```
python Proje\video_uret.py --klasor <kayit_klasoru> --cikis test_video.mp4
tamam: 147 kare, 2.0 fps, 73.5 s
```

- Cikti: 640x480, 147 kare, 2.000 fps, 73.5 s, 1.65 MB, tum kareler
  cv2 ile geri okunabiliyor.
- Otomatik fps, zaman damgalarindan dogru bulundu (0.5 s -> 2.0 fps).
- Kus bakisi penceresi sayisal olarak dogrulandi: video karesinin sag
  alt bolgesi (224x280 piksel) ayni zaman damgali `kus_*.png` ile
  piksel duzeyinde eslesti; pencere eklenmemis ham kareden belirgin
  sekilde farkli.
