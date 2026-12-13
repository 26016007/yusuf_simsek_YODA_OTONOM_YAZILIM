# Video bağlantısı

Ödev 5 şartı gereği video **repoya yüklenmez** (`.gitignore`: `Proje/video/*.mp4`),
YouTube veya Google Drive bağlantısı olarak raporda verilir.

| Alan | Değer |
|---|---|
| Süre | 178,6 s (≈3 dk) — istenen 2–5 dk aralığında |
| Çözünürlük | 1280×720, 30 fps |
| İçerik | Şerit takibi (hata/şerit çizgileri), 5 tabelanın YOLO ile tanınması, iki varilden lidar ile kaçınma, kuş bakışı pencere |

## Bağlantı

**<https://youtu.be/…>**  ⬅️ *yüklenecek: YouTube (tercih) veya Google Drive paylaşım linki*

> Not: Video yüklendikten sonra bu satır ve `26016007_proje.md` §9 bağlantısı
> aynı adresle güncellenmelidir.

## Yeniden üretimi

`Proje/video_uret.py`, `Proje/veri/ham/` altındaki kayıt karelerinden videoyu
üretir (sol: controller'ın işlediği kamera görüntüsü, sağ alt: kuş bakışı
perspektif). Kareler `.gitignore` içindedir; video yalnızca yayınlanan
bağlantıdan izlenir.
