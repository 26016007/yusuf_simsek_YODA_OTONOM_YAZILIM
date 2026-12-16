# Kontrol Raporu — Klasör Yapısı ve Kod Hijyeni

- **Proje:** Ödev 5 — Simülasyonda Otonom Araç (Webots R2025a)
- **Öğrenci:** Yusuf Şimşek, 26016007
- **Branch:** `proje`
- **Kapsam:** Bu raporda yalnızca denetim yapılmıştır. **Hiçbir kod dosyası değiştirilmemiştir.**
  Rapordaki satır numaraları, raporun üretildiği andaki çalışma kopyasına aittir.

---

## 1. Klasör yapısı kontrol listesi

| Beklenen yol | Durum | İçerik / not |
|---|---|---|
| `Proje/` | ✅ var | Kök klasör |
| `Proje/worlds/` | ✅ var | `parkur.wbt`, `parkur_uret.py`, `tabela_uret.py`, `.gitkeep` |
| `Proje/worlds/textures/` | ✅ var | 5 tabela dokusu: `dur.png`, `saga_donulmez.png`, `sola_donulmez.png`, `saga_mecburi.png`, `sola_mecburi.png` |
| `Proje/controllers/` | ✅ var | — |
| `Proje/controllers/robotaksi/` | ✅ var | `robotaksi.py`, `ayarlar.py`, `algilama/`, `kontrol/` |
| `Proje/controllers/robotaksi/algilama/` | ✅ var | `serit.py`, `tabela.py`, `engel.py`, `trafik.py`, `__init__.py` |
| `Proje/controllers/robotaksi/kontrol/` | ✅ var | `direksiyon.py`, `hiz.py`, `__init__.py` |
| `Proje/veri/` | ✅ var | `denetle.py`, `README.md`, `LINK.md`, `denetim.md`, `_eski/` (yerel) |
| `Proje/veri/images/` | ✅ var (yerel) | 207 görüntü (≈6,5 MB, yakın kopyalar ayıklandı); ödev şartı gereği repoda değil |
| `Proje/veri/labels/` | ✅ var (yerel) | 207 etiket dosyası, 221 kutu, YOLO formatı; repoda değil |
| `Proje/model/` | ✅ var | `egit.py`, `degerlendir.py`, `best.pt`, `sonuc/`, `sonuclar.md` |
| `Proje/model/best.pt` | ✅ var | 60 epoch eğitilmiş YOLOv8n (6,2 MB); mAP50 = 0,837 |
| `Proje/video/robotaksi.mp4` | ✅ var (yerel) | 146,9 s sürüş videosu (17,3 MB, 1280×960, 10 fps); ödev şartı gereği repoda değil, [`video/LINK.md`](video/LINK.md) bağlantısı verilir |
| `Proje/26016007_proje.md` | ✅ var | Proje raporu |
| `Proje/yz_gunlugu.md` | ✅ var | Yapay zekâ günlüğü |
| `README.md` (depo kökü) | ✅ var | Ödev 5 bölümü eklendi, eski Git/GitHub notları korundu |

**Sonuç:** Ödev 5'in istediği klasör iskeleti (worlds, controllers/robotaksi/{algilama,kontrol}, veri, model) eksiksizdir.
Eğitilmiş model (`best.pt`) repoda tutulur; veri seti (207 görüntü + 221 etiket) ve sürüş videosu ödev şartı gereği repoya **konmaz**, bağlantıları `veri/LINK.md` ve `video/LINK.md` dosyalarında verilir.

---

## 2. `ayarlar.py` dışında kalmış sabit sayılar

Aşağıdaki değerler `ayarlar.` üzerinden okunmuyor; doğrudan modül içine yazılmış **eşik benzeri** sabitlerdir.
Tabloda "etkisi" sütunu, değerin davranışı gerçekten değiştirip değiştirmediğini belirtir.

### 2.1 Davranışı etkileyen (öncelikli) sabitler

| Dosya:satır | Değer | Ne işe yarıyor | Öneri |
|---|---|---|---|
| `algilama/serit.py:42` | `HATA_SINIRI = 2.0` | Şerit sapmasının kırpılma sınırı (kontrolcüye giden hata) | `ayarlar.HATA_SINIRI` olarak taşınmalı |
| `algilama/serit.py:43` | `EGIM_SINIRI = 3.0` | Viraj eğimi kırpma sınırı | `ayarlar.EGIM_SINIRI` olarak taşınmalı |
| `algilama/serit.py:101` | `np.diff(idx) > 6` | Orta çizgi piksel kümelerini ayıran boşluk (piksel) | `ayarlar.CIZGI_BOSLUK_PIKSEL` benzeri isim verilmeli (satır 85'te `ASFALT_BOSLUK_PIKSEL` kullanılıyor, burada ham `6` kalmış) |
| `algilama/serit.py:118` | `np.ptp(y) < 20.0` | Doğru uydurmak için gereken en az dikey yayılım (piksel) | `ayarlar.DOGRU_MIN_YAYILIM` |
| `algilama/serit.py:123` | `max(3.0, percentile(..., 70))` | Aykırı nokta ayıklama eşiği (piksel ve yüzdelik) | `ayarlar.AYKIRI_ESIK`, `ayarlar.AYKIRI_YUZDELIK` |
| `algilama/serit.py:121` | `range(4)` | Aykırı ayıklama tur sayısı | Düşük öncelik; `ayarlar.AYKIRI_TUR` |
| `algilama/serit.py:75` | `np.ones((15, 15))` | Parlak piksel maskesini yola daraltan genişletme çekirdeği | `ayarlar.CIZGI_GENISLETME` |
| `algilama/serit.py:174` | `kare.shape[0] < 60`, `< 60` | Geçersiz kare kabulü için en küçük görüntü boyutu | `ayarlar.MIN_KARE_BOYUT` |
| `algilama/serit.py:209` | `en_alt >= upt + 5` | Ölçüm satırını kaydırmak için gereken en az pay (piksel) | `ayarlar.OLCUM_SATIR_PAYI` |
| `algilama/engel.py:98-99` | `45`, `10` (derece) | Yan şerit boşluk sektörlerinin sınır açıları | `ayarlar.YAN_SEKTOR_DIS`, `ayarlar.YAN_SEKTOR_IC` |
| `algilama/engel.py:36` | `self.adim = 1.0` | İlk taramadan önceki indeks başına radyan tahmini (sonra `fov/n` ile güncelleniyor) | Belgeleyici yorum yeterli; istenirse `ayarlar.LIDAR_ADIM_ILK` |
| `kontrol/hiz.py:27` | `abs(egim) / 1.2` | Viraj yavaşlamasını normalize eden ölçek (eğim birimi) | `ayarlar.VIRAJ_EGIM_OLCEGI` |
| `kontrol/direksiyon.py:82` | `self.integral *= 0.9` | Şerit kaybolunca integralin sönümleme katsayısı | `ayarlar.INTEGRAL_SONUM` |
| `robotaksi.py:123` | `son_rapor >= 1.0` | Konsol raporunun yazılma aralığı (saniye) | `ayarlar.RAPOR_ARALIGI` |

### 2.2 Teknik/çizim sabitleri (eşik değil, taşınması şart değil)

| Dosya:satır | Değer | Açıklama |
|---|---|---|
| `algilama/tabela.py:20`, `robotaksi.py:63` | `-1e9` | "Hiç olmadı" duyarlı başlangıç değeri |
| `algilama/tabela.py:94-97` | `2`, `0.55`, `15`, `6` | Kutu kalınlığı, yazı ölçeği ve yazı konumu (yalnızca görsel) |
| `algilama/engel.py:136-137` | `0.6`, `15` | Uyarı metninin yazı ölçeği/konumu (yalnızca görsel) |
| `algilama/serit.py:259-267` | `1`, `2`, `25` | ROI çerçevesi, orta çizgi ve artı işareti çizimi (yalnızca görsel) |
| `robotaksi.py:36-37` | `4` (BGRA kanalı) | Webots kamera ham verisinin kanal sayısı; yapılandırma değil |
| `worlds/parkur_uret.py` (tümü) | `YOL_Z`, `R1`, `L1`… | Dünya üreticisi kendi ölçülerini taşır; controller ayarlarıyla karışmaması doğrudur. Ancak `YOL_Z = 0.03` ve `ARAC_TABAN_Z = 0.40` world tarafında, `ayarlar.py` ise controller tarafındadır; ikisi ayrı süreçler olduğu için bu ayrım kabul edilebilir. |

### 2.3 Tanımlı ama kullanılmayan `ayarlar.py` sabitleri

| Sabit | Satır | Not |
|---|---|---|
| `KAMERA_GENISLIK` | 14 | Kamera çözünürlüğü `parkur.wbt` içinde tanımlı; kodda okunmuyor |
| `KAMERA_YUKSEKLIK` | 15 | Aynı şekilde world dosyasından geliyor |
| `LIDAR_MAKS_MESAFE` | 21 | Lidar menzili `parkur.wbt` içinde; kodda okunmuyor |
| `YOL_GENISLIK_MIN_PIKSEL` | 36 | Şerit ölçümünde kullanılmıyor (yerine `SERIT_GENISLIK_MIN_PIKSEL` var) |
| `OLCUM_BANT_GENISLIGI` | 42 | Sapma ölçümü tek satırda yapıldığı için kullanılmıyor |
| `ARAC_HIZ_BIRIMI` | 113 | Yalnızca belge amaçlı metin |

> Bunlar hata değildir; ileride kullanılacak ayarlar olabilir. Yalnızca "ölü ayar" birikimini önlemek için not edilmiştir.

---

## 3. Hijyen notları

### 3.1 `__pycache__` ve derleme çıktıları

Çalışma kopyasında 4 adet `__pycache__` klasörü var:

- `Proje/controllers/robotaksi/__pycache__/`
- `Proje/controllers/robotaksi/algilama/__pycache__/`
- `Proje/controllers/robotaksi/kontrol/__pycache__/`
- `Proje/worlds/__pycache__/`

`.gitignore` içinde `__pycache__/` ve `*.pyc` tanımlı olduğu için bu dosyalar **repoya girmiyor** (git takibinde değil). Yine de teslim öncesi klasörlerin silinmesi paket boyutunu ve karışıklığı azaltır.

### 3.2 Modül isimlendirmesi

- Tüm dosya ve klasör adları **ASCII** ve küçük harf: `algilama/`, `kontrol/`, `serit.py`, `tabela.py`, `engel.py`, `direksiyon.py`, `hiz.py`, `ayarlar.py`, `parkur_uret.py`, `tabela_uret.py`. ✅
- Paketlerde `__init__.py` mevcut (`algilama/`, `kontrol/`). ✅
- `controllers/robotaksi/` bir Python paketi değil, Webots controller klasörüdür; `__init__.py` bulunmaması normaldir. ✅
- Sınıf adları ve değişkenler Türkçe/ASCII (`SeritAlgilayici`, `EngelAlgilayici`, `hedef_hiz`, `kacma_modu`), tutarlı. ✅

### 3.3 ASCII uyumu

- Controller dosyalarının tamamı **saf ASCII**. ✅
- `worlds/tabela_uret.py` ASCII. ✅
- `worlds/parkur_uret.py` iki istisna içeriyor:
  - **Satır 1:** dosya UTF-8 BOM (`\xef\xbb\xbf`) ile başlıyor.
  - **Satır 66:** `"alçak"` kelimesindeki `ç` (Türkçe karakter) ASCII değil.

  Bunlar çalışmayı bozmaz (Python 3 UTF-8'i okur) ancak diğer dosyalardaki "saf ASCII" kuralıyla tutarsızdır. Kod dosyası olduğu için bu raporda yalnızca not edildi, değiştirilmedi.
- Markdown dosyaları (`README.md`, `26016007_proje.md`, `yz_gunlugu.md`, bu rapor) doğal olarak UTF-8 Türkçe karakter içerir; bu beklenen durumdur.

### 3.4 Diğer notlar

- `README.md` depo kökünde eski Git/GitHub notlarını koruyacak şekilde genişletildi; Ödev 5 başlığı, klasör ağacı, çalıştırma adımları ve ortam değişkenleri eklendi. Satır sonları CRLF olarak korundu.
- `Proje/veri/veri_toplama.py` (yalnızca docstring'den oluşan eski taslak) kaldırıldı; veri toplama akışı `Proje/controllers/veri_toplayici/` altındaki gerçek toplayıcı controller ile yürütülüyor.
- `Proje/yz_gunlugu.md` içindeki "Yapay zekânın hatalı yönlendirdiği durumlar" listesi **1–11 arası kesintisiz** numaralandırılmıştır; numara düzeltmesi gerekmedi. (Listenin 6. ve 7. maddeleri arasına bir "Kayıtlar" tablosu satırı girmiş durumda; bu bir içerik/yerleşim sorunudur ve görev kuralı gereği dokunulmadı.)
- Depoda `Proje/model/runs/`, `Proje/veri/dataset/`, `Proje/veri/ham/`, `Proje/veri/runs/` gibi eğitim çıktıları için `.gitignore` kuralları hazır; henüz bu klasörler oluşmamış.

---

## 4. Özet ve önerilen sıra

1. `serit.py:42-43` sınırlarını ve `serit.py:101` boşluk eşiğini `ayarlar.py`'ye taşı (en görünür tutarsızlık).
2. `hiz.py:27` viraj ölçeği ile `direksiyon.py:82` integral sönümünü ayarlara al.
3. Kullanılmayan ayarları ya kullan ya da yorum satırına al (`YOL_GENISLIK_MIN_PIKSEL`, `OLCUM_BANT_GENISLIGI`).
4. `parkur_uret.py` BOM'unu ve `alçak` yazımını ASCII'ye çevir (kod değişikliği olduğu için bu raporda uygulanmadı).
5. Teslim öncesi `__pycache__` klasörlerini sil.
