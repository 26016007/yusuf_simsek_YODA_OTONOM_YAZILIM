# Veri seti bağlantısı

Ödev 5 şartı gereği veri seti **repoya yüklenmez**, yalnızca bağlantısı verilir.
Bu klasörde yalnızca küçük yardımcı betikler ve belgeler tutulur; `images/` ve
`labels/` klasörleri `.gitignore` içindedir.

| Alan | Değer |
|---|---|
| Görüntü sayısı | 207 (640×480 JPEG) |
| Etiket sayısı | 221 sınır kutusu (YOLO formatı) |
| Sınıflar | `dur` 38, `saga_donulmez` 65, `sola_donulmez` 20, `saga_mecburi` 63, `sola_mecburi` 35 |
| Toplam boyut | ≈6,5 MB (sıkıştırılmış arşiv) |
| Ayıklama | Yakın kopya kareler çıkarıldı: 64×48 gri küçültme üzerinde ortalama mutlak fark ≤ 0,8 olan kareler aynı küme sayıldı, her kümeden en fazla 2 temsilci tutuldu (277 → 207 görüntü, 291 → 221 kutu). |

## Bağlantı

**<https://drive.google.com/…>**  ⬅️ *yüklenecek: Google Drive / Kaggle / HuggingFace paylaşım linki*

> Not: Arşiv yüklendikten sonra bu satır ve `26016007_proje.md` içindeki §5 / §9
> bağlantıları aynı adresle güncellenmelidir.

## Yeniden eğitim için kullanımı

1. Arşivi indirip `Proje/veri/images/` ve `Proje/veri/labels/` olarak açın
   (dosya adları birebir eşleşmelidir: `kare_00012.35.jpg` ↔ `kare_00012.35.txt`).
2. `python Proje/model/egit.py` komutunu çalıştırın; betik veriyi %80/%20 olarak
   böler, `Proje/veri/dataset/` altında ultralytics düzenini kurar ve eğitir.
3. Çıkan `best.pt` dosyasını `Proje/model/best.pt` üzerine kopyalayın.

Veri setinin nasıl toplandığı `26016007_proje.md` §5.1'de, toplayıcı controller
`Proje/controllers/veri_toplayici/` altında anlatılmıştır.
