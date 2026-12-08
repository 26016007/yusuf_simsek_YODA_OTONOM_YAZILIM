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

> Not: Bu dosya proje ilerledikçe güncellenecek; her önemli adımda (şerit takibi, veri toplama,
> etiketleme, YOLO eğitimi, engel kaçınma) yeni satır eklenecek.
