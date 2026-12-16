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

**<https://drive.google.com/file/d/1fQUu4rz6HYUZ19GJCaGRRUqA6Mtc5keX/view?usp=drive_link>**

Google Drive arşivi: `robotaksi_veriseti.zip` (207 görüntü + 207 etiket, 5,9 MB).
Paylaşım "bağlantıya sahip olan herkes" olarak açıktır; arşiv doğrudan indirme
bağlantısıyla da indirilebilir:
`https://drive.google.com/uc?export=download&id=1fQUu4rz6HYUZ19GJCaGRRUqA6Mtc5keX`.
`26016007_proje.md` içindeki §5 / §9 bağlantıları aynı adrestir.

## Yeniden eğitim için kullanımı

1. Arşivi `Proje/veri/` klasörünün içine çıkarın; zip kökünde `images/` ve `labels/`
   klasörleri vardır (`Proje/veri/images/`, `Proje/veri/labels/`).
   Dosya adları birebir eşleşmelidir: `kare_20000_00000.06.jpg` ↔ `kare_20000_00000.06.txt`.
2. `python Proje/model/egit.py` komutunu çalıştırın; betik veriyi %80/%20 olarak
   böler, `Proje/veri/dataset/` altında ultralytics düzenini kurar ve eğitir.
3. Çıkan `best.pt` dosyasını `Proje/model/best.pt` üzerine kopyalayın.

Veri setinin nasıl toplandığı `26016007_proje.md` §5.1'de, toplayıcı controller
`Proje/controllers/veri_toplayici/` altında anlatılmıştır.
