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
| 10.12.2026 | Veri toplama koşusu | "Aracı otonom dolaştır, kameradan YOLO eğitim seti topla" | İlk koşu `VERI_HEDEF=170` hedefine ~130 m'de ulaşıp durdu; `sola_donulmez` ve `saga_mecburi` hiç toplanmadı, `saga_donulmez` %68 baskın |
| 10.12.2026 | Veri toplama ayarı ve 2. koşu | "Hedefi 300'e çıkar, süre 520 s yap; dosya adlarına 20000 sıra ofseti ekle, tekrar aralığını 1,2 yap" | ✅ 277 görüntü, 291 etiket; 5 sınıf dengeli (dur 55, saga_donulmez 75, sola_donulmez 28, saga_mecburi 80, sola_mecburi 53) |
| 10.12.2026 | YOLOv8n ağırlığı | "yolov8n.pt GitHub'dan ~100 KB/s ile iniyor; daha önce indirilen yerel kopyayı kullan" | ✅ Ağırlık (6,2 MB) depo köküne kopyalandı, ultralytics yerel dosyayı kullandı |
| 10.12.2026 | torchvision CUDA hatası | "Could not run 'torchvision::nms' with arguments from the 'CUDA' backend hatasını teşhis et ve çöz" | ✅ `torch 2.14.1+cu130` kuruluyken `torchvision 0.29.2+cpu` kalmış; `0.29.1+cu130` tekerleği `--no-deps --force-reinstall` ile kuruldu, `nms` CUDA'da test edildi |
| 10.12.2026 | YOLOv8n eğitimi ve değerlendirmesi | "60 epoch, fliplr=0.0, imgsz=416 ile GPU'da eğit" | ✅ RTX 5060 (CUDA 13.0); Val (55 görüntü): Precision 0,985, Recall 0,872, mAP50 0,869, mAP50-95 0,787; en zayıf `dur` (Recall 0,733), en güçlü `sola_donulmez` (mAP50 1,000). Not: küçük val kümesi nedeniyle sınıf bazında dalgalanma beklenir |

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

| 09.12.2026 | Zemin çakışması | "Araba yerin altında kalıyor ve kuş bakışında asfalt delikli görünüyor; yolu yükseltip arabayı da yükselt" | ✅ Yol 1 cm → 3 cm; araç z 0,40 → 0,43; tabela/varil/ışık yola oturtuldu, varil çarpışma gövdesi de yarı yeraltından kurtarıldı |

7. **Yol–zemin z-fighting hatası gözden kaçtı:** Yol yüzeyi zeminden yalnızca 1 cm yukarıdaydı.
   Bu kadar küçük ayrım derinlik tamponu için yetersiz kaldı; çimen rengi yer yer asfaltın içinden
   göründü (kuş bakışında "delikli asfalt"). Şerit maskesi de bu deliklerden etkilendi.
   **Düzeltme:** `YOL_Z = 0.03` yapıldı, araç `ARAC_TABAN_Z + YOL_Z` ile yükseltildi (z = 0,43);
   böylece tekerlekler asfalta gömülmüyor. Tabela, varil ve trafik ışığı da yol yüzeyine taşındı.
8. **Varilin çarpışma gövdesi yarı yeraltındaydı:** Görsel silindir z=0,45'te dururken
   `boundingObject` merkezi z=0'da bırakılmıştı; engelin yalnızca üst yarısı fiziksel olarak vardı.
   **Düzeltme:** `boundingObject` bir `Transform { translation 0 0 0.45 }` içine alındı.
9. **Kaçınma offsetinin ani uygulanması:** Engel algılanınca hedef yanal kayma bir anda -2,0
   (tam iki yarım şerit) oluyordu; direksiyon doyuma girip araç savruluyordu.
   **Düzeltme:** Hedef kayma kademeli uygulanıyor (`KACINMA_DEGISIM_HIZI`) ve kaçınma başlamadan
   önce engelin üst üste birkaç kare görülmesi şartı (`KACINMA_ONAY_ADIM`) eklendi.


10. **Sol kenarı ölçmeye çalışmak yanlıştı:** Sapma, "yolun sol kenarı + sağ kenarı" ile
    hesaplanıyordu. Parkur 15 m yarıçaplı virajlardan oluştuğu için yolun sol kenarı görüntüde
    neredeyse her zaman ekranın dışında kalıyor; kod onu ekstrapole edip yanlış yere koyuyordu
    (aynı karede sapma 0,92 ile −0,10 arasında zıplıyordu). Ayrıca kesikli orta çizgi asfalt
    maskesini böldüğü için bazen yalnızca tek şerit ölçülüyordu.
    **Düzeltme:** Ölçüm "orta kesikli çizgi + sağ asfalt kenarı" ikilisine taşındı; ikisi de
    virajlarda görünür ve araları doğrudan şerit genişliğidir. Kesikli çizgi bazı satırlarda hiç
    görünmediği için satır-satır değil, ROI boyunca toplanan noktalara doğru uydurulup araca en
    yakın gerçek çizgi satırında değerlendiriliyor. Yeni ölçümle sapma düz yolda ±0,01'e indi.


11. **Lidar eğimini "daha güvenli" diye azaltmak varili görünmez yaptı:** Tepedeki lidar 2,0 m
    yüksekte, varil 0,9 m. Tek katmanlı lidar bir varili yalnızca
    `(2,0 − 0,9)/tan(eğim)` ile `2,0/tan(eğim)` arasındaki mesafe penceresinde görür.
    0,15 rad'da bu pencere 7,3–13,2 m'ydi ve varil ancak 6,6 m'de fark ediliyordu (çarpma).
    "Zemin yankısını uzaklaştırmak için eğimi 0,09'a düşürelim" önerisi pencereyi 12,2–22,2 m'ye
    taşıdı; koddaki 8 m eşiği bu tespitlerin hepsini eledi ve varil hiç görülmedi — araç ilk
    engele çarptı.
    **Düzeltme:** Eğim 0,10 rad, eşik 12 m yapıldı (pencere 11–20 m). Ayrıca zemin gibi geniş
    yüzeyleri ayırt etmek için "konideki ışınların yarısından fazlası aynı mesafedeyse engel
    sayma" kuralı eklendi; böylece fren sırasında zemin yankısı eşiğe girse bile sahte engel
    üretmiyor.


12. **Tek isinlik yansima sahte engel uretiyordu:** Genis yuzey filtresi eklendikten sonra
    arka planda ara ara "engel var" cikiyor ve arac durup dururken serit degistiriyordu.
    Ayni kareyi iki kosuda karsilastirinca sebep gorundu: gercek varil lidara **23 isin**
    dondururken, yol kenarindaki **tabela diregi 1 isin** donduruyordu. Tek isin, filtrelerin
    "genis yuzey" oranini yakalayamadigi icin gecerli engel sayiliyordu.
    **Duzeltme:** Bir noktanin engel sayilmasi icin cevresinde kendisiyle ayni mesafede
    (`ENGEL_KUME_TOLERANS`) en az `ENGEL_EN_AZ_ISIN` bitisik isin bulunmasi sarti eklendi.
    Direk (1 isin) eleniyor, varil (3+ isin) kaliyor.
    **Ders:** Bir esigi ayarlarken, o esigin hangi filtreden gectigini degil, *girdi verisinin
    bicimini* de olcmek gerekiyor; teshis ciktisi (koni / gecerli / ham mesafe) olmadan
    tahmin yurumek saatler kaybettiriyor.

13. **Hız birimi karışıklığı aracı engele geri çarptırdı:** Engine kaçınma manevrası "9 m geçtikten
    sonra şeride dön" kuralıyla çalışıyordu, mesafe `hiz * dt` ile biriktiriliyordu. Webots
    `Driver.getCurrentSpeed()` hızı **km/h** döndürüyor; kod ise m/s varsaydığı için mesafeyi
    **3,6 kat fazla** sayıyordu. Sonuç: "9 m" denilen yer gerçekte 2,5 m'ydi ve araç tam varilin
    yanında direksiyonu kırıp varile tekrar çarpıyordu. Ayrıca varil ±25° ön koniden çıktığında
    hâlâ 7,5 m öndeydi (3,5 m yanal mesafe / tan 25°), yani 9 m'lik serbest mesafe geometrik olarak
    da yetersizdi.
    **Düzeltme:** `KMH_MPS = 3.6` ile m/s'ye çevrildi, `KACINMA_SERBEST_MESAFE` 18 m'ye çıkarıldı
    (7,5 m koni çıkışı + 4,8 m araç boyu + ~2 m dönüş kayması + pay). **Not:** Bu düzeltme tek
    başına yetmedi; asıl kök neden ve kalıcı çözüm 20. maddede anlatılıyor.
    **Ders:** Bir sensör API'sinin birimini varsaymak, sessizce 3,6 kat hata üretir; birim dönüşümü
    tek bir sabit üzerinden ve yorumla yapılmalı.

14. **Sol şeritte hata 2,0'a kırpılınca kaçınma kaydırması işe yaramadı:** Kaçınma, ölçülen şerit
    hatasına `KACINMA_OFFSETI = -2,0` ekleyerek sol şeridi hedefliyor. Ancak `serit.py` hatayı
    ±2,0'da kırpıyordu; araç sol şeride geçtiğinde gerçek hata tam 2,0 (bir şerit = iki yarım şerit)
    olduğu için kaydırma kırpılmış değerden düşülemiyor, PID sürekli sağa doyuma giriyordu
    (loglarda 7 s boyunca `direksiyon=+0.450 sapma=+2.00`). Ayrıca dönüş hedefi 1,2 birim/s ile
    kayıyordu; 3,5 m'lik şerit değişimi 1,7 saniyede bitiyor ve araç savruluyordu.
    **Düzeltme:** Ölçüm artık `HATA_HAM_SINIRI = 4,0` ile kırpılıyor, ±2,0 sınırı kontrolcüde offset
    eklendikten SONRA uygulanıyor; dönüş kaydırma hızı `KACINMA_DEGISIM_HIZI = 0,35` birim/s'ye
    düşürüldü.
    **Ders:** Bir doyum (clip) değeri, sonradan eklenecek düzeltmeleri de yutuyorsa yanlış yerde
    kırpılıyordur; kırpma, tüm düzeltmeler toplandıktan sonra yapılmalı.

15. **Veri toplama koşusu hedefe erken ulaştı, set dengesiz kaldı:** İlk koşu `VERI_HEDEF = 170`
    hedefine ~130 m'de ulaşıp durdu; araç parkurun yalnızca ilk kısmını gördü. Sonuç: 2 sınıf
    (`sola_donulmez`, `saga_mecburi`) hiç toplanmadı, `saga_donulmez` aşırı baskın çıktı (%68).
    **Düzeltme:** Veri hedefi 300'e çıkarıldı, süre 520 s yapıldı; yeni dosya adları
    `VERI_SIRA_BASLANGIC = 20000` sıra ofsetiyle üretildi, `VERI_TEKRAR_ARALIGI = 1.2` ile
    tekrarlar azaltıldı. İkinci koşu: 277 görüntü, 291 etiket, 5 sınıf dengeli
    (dur 55, saga_donulmez 75, sola_donulmez 28, saga_mecburi 80, sola_mecburi 53).
    **Ders:** "Hedefe ulaşınca dur" filtresi sınıf dengesini garanti etmez; kapsama (parkurun kaç
    metresi) hedef sayıdan önemlidir.

16. **YOLOv8n ağırlığı çok yavaş indiriliyordu:** Eğitim betiği `yolov8n.pt`'yi (6,2 MB)
    GitHub'dan ~100 KB/s ile indirmeye çalıştı; bu hızda eğitim uzun süre bekleyecekti.
    **Düzeltme:** Daha önce indirilmiş yerel kopya depo köküne kopyalandı ve ultralytics'in onu
    kullanması sağlandı.
    **Ders:** Tekrarlayan indirmeleri yerel önbellekten karşılamak, ağa bağımlılığı azaltır.

17. **torchvision, CUDA torch ile sessizce uyumsuzdu:** Eğitim ilk denemede
    `Could not run 'torchvision::nms' with arguments from the 'CUDA' backend` hatasıyla durdu.
    Kök neden: `torch` CUDA sürümü (`2.14.1+cu130`) kuruluyken `torchvision` CPU sürümüydü
    (`0.29.2+cpu`); NMS operatörü CUDA'da derlenmemişti.
    **Düzeltme:** Eşleşen `torchvision 0.29.1+cu130` tekerleği indirilip
    `--no-deps --force-reinstall` ile kuruldu; `nms` CUDA'da test edildi (başarılı).
    **Ders:** `torch` ve `torchvision` sürüm/derleme (cpu vs cuXXX) çiftleri birlikte kontrol
    edilmeli; yalnızca `torch.cuda.is_available()` yeterli değil.

18. **pip tekerlek dosya adı geçersizdi:** İndirilen tekerlek `torchvision_cu130.whl` adıyla
    kaydedilince pip "Invalid wheel filename" hatası verip kurulumu reddetti.
    **Düzeltme:** Dosya, PEP 427 uyumlu tam ada
    (`torchvision-0.29.1+cu130-cp313-cp313-win_amd64.whl`) çevrilerek kuruldu.
    **Ders:** pip tekerlek dosya adından sürüm/etiket okur; adlandırma bozulursa kurulum reddedilir.

19. **Model eğitildikten sonra simülasyonda hiç denenmemişti; DUR yanlış yerde çalışıyordu:**
    Eğitim bitince yapılan ilk denemede açılış satırı "YOLO yuklenmedi" yazdı ve DUR
    tabelasında hiç duruş görülmedi. Önce panikle "model yüklenmiyor" sanıldı; oysa
    `__init__` içinde yükleme yapılmadığı için mesaj ilk `isle()` çağrısından önce
    yazılıyordu ve gerçek durumu değil, "henüz denenmedi" durumunu gösteriyordu. Geçici
    tanı çıktıları eklendiğinde modelin gerçekten yüklendiği ve `dur 0.72-0.97` güvenle
    tespit ettiği görüldü. Asıl hata başkaydı: araç DUR tabelasını **35 m uzaktan**
    gördüğü ilk karede (parkurun başında, t≈0,1 s) duruyor, 30 s'lik tekrar filtresi
    yüzünden tabelanın yanına vardığında (t≈12 s) bir daha durmuyordu.
    **Düzeltme:** Duruş, tespit kutusunun görüntü yüksekliğine oranı
    `DUR_EN_KUCUK_BOYUT = 0.16` eşiğini geçtiğinde tetikleniyor (uzakta ≈0,05,
    yanında 0,15-0,22); model artık `__init__` içinde yükleniyor, böylece açılış
    mesajı doğru. Doğrulama: duruş t≈11 s'de, hız 0,5 km/h'e düşerek gerçekleşti.
    **Ders:** "Kod çalışıyor" ile "davranış doğru" aynı şey değil; eğitilmiş model
    simülasyona takılıp *gözle* doğrulanmadan ödev tamamlanmış sayılmamalı. Ayrıca
    uzaklık bilgisi olmayan 2B tespitte "ne zaman" kararı için kutu boyutu tek
    kullanılabilir yakınlık ölçüsüdür.

20. **İkinci engelde araç varile çarpıp 60 s boyunca yerinde kaldı:** 120 s'lik koşuda ilk varil
    sorunsuz geçildi, ikincisinde araç t≈132'de (32,4; 58,5) noktasında durdu; teker hızı 6-7 km/h
    görünmesine karşın konum değişmiyordu. Lidar kaydı nedeni buldu: kaçınma t≈120'de 11,2 m'de
    başlıyor, araç sola kaçarken varil t≈124'te **hâlâ 9,4 m ilerideyken** ±25° koniden çıkıyor ve
    `var=False` oluyordu. Durum makinesi bunu "engel geçildi" sayıp 5 m sonra şeride dönüyor, araç
    tam varilin önünde sağ şeride girip ona çarpıyordu. Ayrıca serbest mesafe `getCurrentSpeed()`
    (km/h) komutundan hesaplanıyordu; gerçek yer değiştirme daha az olduğu için mesafe şişiyordu.
    **Düzeltme:** (a) Her adımda Supervisor konumunun farkı (`math.dist`) alınarak **gerçek** kat
    edilen mesafe ölçülüyor; (b) `KACINMA_MIN_MESAFE = 18 m` — manevra başladıktan sonra en az bu
    kadar yol gidilmeden şeride dönülmüyor; (c) engel önde/yanda görünürken de dönüş yok;
    (d) hedef kayma -1,6'ya, manevra hızı 8 km/h'ye çekildi ve üst sınır 22 s yapıldı.
    Doğrulama: 260 s'lik koşuda iki engel de çarpmadan geçildi, araç takılmadı.
    **Ders:** "Sensör görmüyor" ≠ "nesne yok"; algılama penceresinden çıkan nesne, geçilmiş
    sayılmamalı. Konum/mesafe kararları komut edilen hıza değil, ölçülen gerçek harekete
    dayanmalı.

21. **Direksiyon tek karede tam kirisa gidiyordu (t=97.3: -0.15 → +0.45 → -0.19):** Ölçüm
    satırı "orta çizginin göründüğü en alt satır" olarak seçiliyordu. Kesikli çizginin boşluğu
    ROI'nin altına denk geldiğinde satır bir karede 354'ten 300'e zıplıyor; sapma ve eğim aynı
    anda bozulup türev terimini doyuma sokuyordu. Kalıcı çare olarak ölçüm **330. satıra
    sabitlendi** (doğrular tüm ROI'den uydurulduğu için satırda değer her zaman tanımlı) ve
    PID çıkışına `DIREKSIYON_HIZ_SINIRI = 2.5 rad/s` hız sınırı eklendi. 200 s'lik koşuda
    tam kilitlenme yalnızca kaçınma girişinde (gereken yer) görüldü; tek karelik sıçrama yok.
    **Ders:** Kamera tabanlı ölçümde "en iyi" satırı her karede yeniden seçmek, ölçümün
    sürekliliğini bozar; zaman içinde kararlı bir referans seçilmeli.

22. **Araç parkurun ortasında, ışık 74 m uzaktayken kırmızıda durdu (t=95, 3 s):** 260 s'lik
    koşuda araç (71,3; 47,8) noktasında üç saniye durdu ve ışık yeşile dönünce hareket etti.
    Işık `(20,7; −6,7)`'de, yani 74 m uzakta; bu yüzden ilk bakışta "ışık değildir" diye
    düşünüldü. Duruş koşulu `0 ≤ ileri = d·yön ≤ 6 m` idi: araç virajı dönerken ışık
    neredeyse tam yana düştüğü için ileri izdüşüm 5,2 m çıkıyor ve koşul sağlanıyordu.
    **Düzeltme:** `TRAFIK_YANAL_SINIRI = 5 m` eklendi; `|d × yön|` (yanal bileşen) da sınırın
    altında olmalı. Gerçek duruşta yanal uzaklık ~3,15 m (ışık yol kenarında), yani pay var.
    **Ders:** "Önümde mi?" sorusu tek bir izdüşümle yanıtlanmaz; mesafe vektörünün **hem**
    ileri hem yanal bileşenine bakılmalı. Ayrıca iki sensörü (YOLO ve ışık) aynı karede
    karşılaştırmadan "hangi modül durdurdu?" diye tahmin etmek yanıltıcı oldu; log'a duruş
    nedenini yazdırmak gerekliydi.

23. **Veri seti ve video yanlışlıkla repoya konmuştu:** Ödev 5 "veri seti repoya eklenmez,
    yalnızca bağlantısı verilir" dediği hâlde 277 görüntü + 291 etiket (≈8,7 MB) ve 178,6 s'lik
    video (8,5 MB) Git takibindeydi. `git rm --cached` ile takipten çıkarıldı, dosyalar diskte
    bırakıldı; `.gitignore`'a `Proje/veri/images/`, `Proje/veri/labels/`, `Proje/video/*.mp4`
    eklendi. Bağlantı yerleri `Proje/veri/LINK.md` ve `Proje/video/LINK.md` dosyalarında
    açıldı, rapor §5/§9 bu dosyalara yönlendirildi. **Ders:** Teslim şartları (neyin repoda,
    neyin link olarak verileceği) iş bitmeden **kontrol listesine** dönüştürülmeli; yoksa
    "dosya burada" alışkanlığı şartı ihlal ediyor.

24. **"Araç yere gömülüyor mu?" şüphesi ve hız birimi hatası:** Supervisor'dan okunan gövde
    konumu z≈0,012'de dengeleniyor, yol üst yüzeyi ise 0,03; aradaki ≈1,8 cm süspansiyon
    sıkışması + temas yumuşaklığından geliyor. Aracı yandan dört farklı açıdan render edip
    doğruladım: tekerlekler asfalta basıyor, gövde/teker clip yok, araç 2 m'den bırakılınca
    aynı dengeye oturuyor. Ayrıca `ayarlar.py` ve `hiz.py` yorumlarında hız birimi `km/s`
    yazıyordu; `setCruisingSpeed` km/h aldığı için yorumlar `km/h` (ivme `km/h/s`) olarak
    düzeltildi. **Ders:** Görsel şüpheyi ölçümle (z, temas) doğrulamak gerekiyor; birim
    etiketi yanlışsa sayı doğru olsa da parametre yorumu yanlış olur.

25. **Veri setinde aynı tabelaya ait art arda kareler çok fazlaydı:** 277 görüntünün çoğu, tabelaya yavaşça yaklaşırken alınan neredeyse aynı karelerdi; bu da eğitimi yavaşlatıp val kümesini yanıltıcı biçimde "kolay" yapıyordu. **Düzeltme:** Her görüntü 64×48 gri küçültmeye indirildi, iki kare arasındaki ortalama mutlak fark ≤ 0,8 ise aynı küme sayıldı ve her kümeden en fazla 2 temsilci (küme ortalamasına en uzak olanlar) tutuldu. 70 kare silinmedi, `ayiklanan_kareler/` yedeğine taşındı. Veri seti 277 → **207 görüntü**, 291 → **221 kutu** oldu (`dur` 38, `saga_donulmez` 65, `sola_donulmez` 20, `saga_mecburi` 63, `sola_mecburi` 35); `denetim.md` güncellendi. **Ders:** Yakın kopya ayıklamada "sil" yerine "ayır" yapmak, kararı geri alınabilir kılıyor.

26. **Model ayıklanmış veriyle yeniden eğitildi:** `python Proje/model/egit.py --isim robotaksi_ayiklanmis` (60 epoch, 166 train / 41 val, GPU) → yeni `best.pt`; **Precision 0,980, Recall 0,818, mAP50 0,837, mAP50-95 0,742**. Recall düşüşü (0,872 → 0,818) kopyaların çıkmasıyla val kümesinin küçülüp zorlaşmasından kaynaklanıyor; yön tabelaları arasında çapraz karışma yok. `degerlendir.py` çalıştırılıp `sonuclar.md` ve `sonuc/` güncellendi.

27. **Tabela yönleri bulundukları noktadan sonraki virajla uyuşmuyordu:** Yol viraj segmentleri ölçüldü (sağ: 13–27, 153–168; sol: 28–42, 61–91, 115–144, 168–183, 202–231, 255–278). Eski yerleşimde `saga_mecburi@190` (sağa yön) 202–231 sola virajının önündeydi; `sola_donulmez@240` ile `sola_donulmez@278` de sonraki virajlarla çelişiyordu. **Düzeltme:** `TABELALAR` yeniden yazıldı: `dur@35`, `saga_donulmez@75`, `sola_mecburi@120`, `saga_mecburi@148`, `sola_mecburi@190` (2. engelden hemen sonra), `saga_donulmez@240`, `sola_donulmez@278`. Aynı sınıftan birden fazla tabela olabildiği için DEF adları sıra numaralı yapıldı (`tabela_%02d_%s`). `parkur_uret.py` çalıştırılıp `parkur.wbt` yeniden üretildi; 265 s koşuda hata yok, 395,3 m yol, iki varil çarpışmasız geçildi, DUR tabelası t≈24,3 ve t≈200,2'de tetiklendi.

28. **Kuş bakışı penceresi çoğu karede bembeyazdı:** `serit.py::_kus_bakisi` yalnızca asfalt maskesini döndürdüğü için yolun tamamı asfalt olan virajlarda pencere tamamen beyaz çıkıyordu (1469 karenin yaklaşık yarısı). **Düzeltme:** `_kus_bakisi(asfalt, cizgi)` artık koyu gri asfalt + yeşil şerit çizgileri + kırmızı araç ekseni çiziyor; 6 s testte hata yok. Yeni tabela düzeni ve düzeltilmiş kuş bakışıyla 188 s / 0,1 s aralıklı 1469 kare kaydedildi (1280×960, 10 fps, **146,9 s**) ve `robotaksi.mp4` yeniden üretildi; `video_uret.py`'ye `--olcek` parametresi eklendi. **Ders:** Görselleştirme çıktısı da test edilmeli; "pencere açılıyor" ile "pencere anlamlı bir şey gösteriyor" farklı şeyler.

> Not: Bu dosya proje ilerledikçe güncellenecek; her önemli adımda (şerit takibi, veri toplama,
> etiketleme, YOLO eğitimi, engel kaçınma) yeni satır eklenecek.
