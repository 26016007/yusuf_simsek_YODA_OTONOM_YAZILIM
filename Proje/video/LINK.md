# Video bağlantısı

Ödev 5 şartı gereği video **repoya yüklenmez** (`.gitignore`: `Proje/video/*.mp4`),
YouTube veya Google Drive bağlantısı olarak raporda verilir.

| Alan | Değer |
|---|---|
| Süre | 146,9 s (≈2 dk 27 sn) — istenen 2–5 dk aralığında |
| Çözünürlük | 1280×960, 10 fps (kamera 640×480, 10 fps; `video_uret.py --olcek 2` ile büyütüldü) |
| İçerik | Şerit takibi (hata/şerit çizgileri), 5 tabelanın YOLO ile tanınması, iki varilden lidar ile kaçınma, kuş bakışı pencere (koyu gri asfalt + yeşil şerit çizgileri + kırmızı araç ekseni) |
| Boyut | 17,3 MB |

## Bağlantı

**<https://youtu.be/…>**  ⬅️ *yüklenecek: YouTube (tercih) veya Google Drive paylaşım linki*

> Not: Video yüklendikten sonra bu satır ve `26016007_proje.md` §9 bağlantısı
> aynı adresle güncellenmelidir.

## Yeniden üretimi

`Proje/video_uret.py`, `Proje/veri/ham/` altındaki kayıt karelerinden videoyu
üretir (sol: controller'ın işlediği kamera görüntüsü, sağ alt: kuş bakışı
perspektif). Kareler `.gitignore` içindedir; video yalnızca yayınlanan
bağlantıdan izlenir.
