# Yapay Zekâ Günlüğü — Ödev 5

Bu dosyada proje boyunca hangi yapay zekâ aracını hangi işte kullandığımı,
işe yarayan istemleri ve aracın hatalı yönlendirdiği durumları yazıyorum.

- **Kullanılan araç:** OpenCode (terminal tabanlı yapay zekâ kodlama ajanı)
- **Model:** DeepSeek V4.1 Flash
- **Tarih aralığı:** 08.12.2026 – ...

## Kayıtlar

| Tarih | İş | İstem (özet) | Sonuç |
|---|---|---|---|
| 08.12.2026 | Ödev 5'i okuma ve planlama | "Ödev 5 PDF'ini oku, gerekli uygulamaları ve boyutlarını çıkar" | Webots + ultralytics + labelImg listesi çıktı; Webots 250 MB, GPU'lu torch 1.3 GB olduğu için CPU sürümü seçildi |
| 08.12.2026 | Webots kurulumu | "Webots R2025a'yı indir ve kur" | ✅ Kuruldu (kullanıcı klasörüne, R2025a, 974 MB) |
| 08.12.2026 | Python ortamı | "ultralytics ve labelImg kur" | ✅ ultralytics 8.4.230, torch 2.15.0+cpu, labelImg 1.8.6 |
| 08.12.2026 | Proje iskeleti | "PDF'teki klasör yapısına göre proje iskeletini kur" | ✅ `proje` branch'i + `Proje/` klasör ağacı + `ayarlar.py` |
| 08.12.2026 | Parkur tasarımı | "S virajlı, iki şeritli, kendi kendine kapanan bir parkur üret; elle yazmak yerine matematikle üret" | ✅ `parkur_uret.py`: 281 m, 2 şerit, en küçük yarıçap 15 m, kendine en yakın nokta 22,5 m |
| 09.12.2026 | Tabela görselleri | "5 Türk trafik tabelasının (dur, dönülmez x2, mecburi x2) görselini kodla çiz, hazır resim indirme" | ✅ `tabela_uret.py` ile 5 PNG; render edilip tek tek doğrulandı |
| 09.12.2026 | Tabela + engel yerleşimi | "Tabelaları yolun sağına, engelleri şerit ortasına koy" | ✅ 5 tabela, 1 trafik ışığı, 2 varil engel yerleştirildi |
| 09.12.2026 | Otomatik etiketleme | "YOLO veri setini elle etiketlemek yerine Webots Recognition ile sınır kutusu üret" | ✅ Kameraya `Recognition` eklendi; tabela `model` + `recognitionColors` ile tam sınır kutusu veriyor |
| 09.12.2026 | Lidar montajı | "Lidarı arabanın tepesine koy" | ✅ Tavan üstüne taşındı; 4,5 m'deki varili 4,47 m olarak ölçtü |

## İşe yarayan istemler

- **Boyut kontrolü:** "İndirmeden önce dosya boyutunu GitHub API'sinden kontrol et; 1 GB'ı geçiyorsa sormadan indirme."
  → Gereksiz büyük indirmeleri önledi (GPU'lu torch 1.3 GB çıktı, atlandı).
- **Kurulum türü teşhisi:** "Installer NSIS mi, Inno Setup mı? Sessiz kurulum parametresi ne?"
  → Yanlış `/S` yerine `/VERYSILENT` gerektiği anlaşıldı.
- **Yapıyı önce kur:** "Önce klasör iskeletini ve ayarlar dosyasını oluştur, sonra modülleri tek tek dolduralım."
  → Kod dağınıklığını önledi; her modülün yeri baştan belli oldu.

## Yapay zekânın hatalı yönlendirdiği durumlar

1. **`/S` sessiz kurulum hatası:** İlk denemede Webots installer'ı NSIS sanılıp `/S` ile çalıştırıldı.
   Installer Inno Setup olduğu için bu parametre işe yaramadı; kurulum 15 dakika boyunca yanıt bekledi.
   **Düzeltme:** Binary içinde "Inno Setup" metni arandı, `/VERYSILENT /SUPPRESSMSGBOXES /NORESTART` kullanıldı.
2. **Yönetici izni gözden kaçtı:** Kurulum `Program Files`'a yazmaya çalıştı ama kabuk yönetici değildi.
   **Düzeltme:** `RunAs` ile yükseltilmiş kurulum denendi; sonuçta Inno Setup kullanıcı klasörüne kurdu ve sorun kalmadı.
3. **"Zaten kurulu" uyarısı:** İkinci kurulum denemesi, mevcut sürümü kaldırma onayında takıldı.
   **Düzeltme:** Kurulumun zaten tamamlanmış olduğu `resources/version.txt` ve `unins000.exe` ile doğrulandı; gereksiz kurulum iptal edildi.
4. **Lidar `tiltAngle` yanılgısı:** Lidar'ı aşağı eğmek için `tiltAngle` alanının kullanılacağı söylendi.
   Bu alan fanı kendi ekseni etrafında döndürüyor, aşağı eğmiyor; üç farklı değerde de hiçbir engel görülmedi.
   **Düzeltme:** Lidar düğümü `rotation 0 1 0 θ` ile eğildi (kamerada da aynı yöntem çalışmıştı).
5. **Lidar montaj yuvası yanılgısı:** Lidar önce `sensorsSlotFront` yuvasına kondu; bu yuva aracın gövdesinin içinde kalıyor.
   Işınlar kaportaya çarpıp 0,6 m döndü ya da hiçbir şey görmedi (4 farklı montaj noktası denendi).
   **Düzeltme:** Lidar tavan üstüne (`sensorsSlotTop`) alındı; 1,58 m yükseklikten hafif aşağı eğik çalışıyor.
6. **Perspektif (kuş bakışı) kalibrasyonu yanılgısı:** Kamera geometrisinden metrik kuş bakışı dönüşümü kurulmaya çalışıldı.
   Aynı düz yolda her karede şerit genişliği 1,6 / 1,7 / 1,9 m gibi tutarsız çıktı; ölçüm güvenilmezdi.
   **Düzeltme:** Sapma, görüntü düzleminde ölçülüyor (orta kesikli çizgi ile asfaltın sağ kenarının ortası).
   Kuş bakışı görüntü yalnızca ödevde istendiği için ayrı pencerede gösteriliyor, ölçümde kullanılmıyor.

> Not: Bu dosya proje ilerledikçe güncellenecek; her önemli adımda (şerit takibi, veri toplama,
> etiketleme, YOLO eğitimi, engel kaçınma) yeni satır eklenecek.
