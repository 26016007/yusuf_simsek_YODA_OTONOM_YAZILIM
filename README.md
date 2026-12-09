# yusuf_simsek_YODA_OTONOM_YAZILIM
ödev
repostory: benim projemin olduğu bulutta saklamamı sağlayan depomdur
commit: kodum veya projemde aldım anlık kayıtlardır oyunlardaki save dosyası gibi kodumda hata olursa oradan geri dönebilirm
stage: dosyaları commmit etmeden önce bir ara kontrol yapmak için kullanıan kod
push: commitlediğim kodumu buluta göndermek için yaptığım işlem
pull: push un tam ters git hub daki kodları bilgisayarıma indirmek için yaptığım işlem
merge: ana brench den dallar çıkarak yani ana kodu bozmadan kodu değiştirerek yaptığım değişimleri yine başka bir dal ile birleştirmem

takımların github kullanmasının sebebi: sorunlarına çözüm olacak bir çok açık kod barındırması, takım çalışmasına elverişli olması, kodda hata yapıldığında geri dönüşün kolay olması, kodlara farklı cihalardan da erişilebilmei olarak sayyılabilir. Versiyon kontrolüne ihtiyaç duyulmasını sebebi kodda yapılan değişiklikleri zaman içinde kaydetmek, yönetmek ve farklı kişilerin aynı proje üzerinde sorunsuzca birlikte çalışmasını sağlamaktır. çalışan sürüme ana branch üzerinden ve bilgisayardaki commit üzerinden dönülebilir.
Ana branch üzerinden farklı dallar oluşturularak birliktte aynı kod üzerinde çalışıkabilir
birikimin kaybolmaması için her takımın çalışmalarını github a yüklemesi gelecekteki takımlar için bir bilgi havuzu oluşturur.
github da merge işlemi yaparken kodlar çakışabilir bunuda merge sırasında hangi kodun kullanılıcağı seçilerek veya hatalı kısım düzeltilerek giderebiliriz.
Bir takımda ana kod üzerinden yeni brancler açılarak kod üzerinde birlikte çalışılabilir.
örneğin github actions kodların yukarıda saydığımız işlemleri otomatik olarak yapmasını sağlar. Bir sürü hazır şaablon bulunur ve bunlar ihtiyaca göre kullanılabilir
GitHub Pages: Kulübünüzün web sitesini, etkinlik sayfalarını veya projelerinizin tanıtım dökümanlarını hiçbir sunucu ücreti ödemeden doğrudan GitHub üzerinden ücretsiz yayınlayabilirsiniz.
GitHub Education & Student Developer Pack: Kulübünüz bir üniversite/okul topluluğuysa, GitHub Education aracılığıyla pro sürüm özelliklerine ve binlerce dolarlık popüler yazılım araçlarına ücretsiz erişim sağlayabilirsiniz.
alternatif olarak gitea ve gitlab vardır
git bir kodlama arcıyken ve bilgisayarda çalışıyorken github kodların olduğu bulut sistemidir

---

## Ödev 5 — Simülasyonda Otonom Araç (Webots R2025a)

- **Öğrenci:** Yusuf Şimşek
- **Öğrenci No:** 26016007
- **Branch:** `proje`

Webots R2025a simülasyonunda, iki şeritli ve S virajlı kapalı bir parkurda otonom sürüş yapan binek araç:

- **Şerit takibi:** Kameradan alınan görüntü OpenCV ile işlenir (HSV renk eşikleme, ROI, doğru uydurma, perspektif/kuş bakışı); sapma PID kontrolcüye verilir.
- **Tabela tanıma:** Parkur kenarındaki 5 trafik tabelası (dur, sağa/sola dönülmez, sağa/sola mecburi) YOLO ile tanınır; sınıf adı ve güven skoru ekranda gösterilir, "dur" tabelasında araç durur.
- **Engelden kaçınma:** Lidar ile şeritteki engel (varil) algılanır; araç yan şeride geçerek kaçınır ve engel geçildikten sonra kendi şeridine döner.

### Klasör yapısı

```
Proje/
├── worlds/                     # Webots dünyası ve üretici scriptler
│   ├── parkur.wbt              # ana dünya dosyası
│   ├── parkur_uret.py          # parkuru matematiksel olarak üretir
│   ├── tabela_uret.py          # 5 tabela dokusunu (PNG) üretir
│   └── textures/               # üretilen tabela dokuları
├── controllers/
│   └── robotaksi/
│       ├── robotaksi.py        # ana controller / sürüş döngüsü
│       ├── ayarlar.py          # tüm eşik, hız ve katsayılar
│       ├── algilama/           # serit.py, tabela.py, engel.py
│       └── kontrol/            # direksiyon.py, hiz.py
├── veri/                       # veri seti (images/, labels/ — repoda tutulmaz)
├── model/
│   └── best.pt                 # YOLO ağırlıkları (varsa)
├── 26016007_proje.md           # proje raporu
└── yz_gunlugu.md               # yapay zekâ kullanım günlüğü
```

### Nasıl çalıştırılır

1. Webots R2025a'yı açın ve `Proje/worlds/parkur.wbt` dosyasını yükleyin.
2. Araç düğümünde controller olarak `robotaksi` seçili olmalıdır (dünya dosyasında tanımlı).
3. Simülasyonu başlatın (Run). Controller kendi klasöründen çalışır; ek modül yolu ayarı gerekmez.

Ortam değişkenleri (isteğe bağlı):

| Değişken | Anlamı | Varsayılan |
|---|---|---|
| `ROBOTAKSI_PENCERE` | `1` = kamera ve kuş bakışı penceresini göster, `0` = gösterme (batch) | `1` |
| `ROBOTAKSI_SURE` | Simülasyonun çalışacağı süre (saniye), `0` = sınırsız | `0` |
| `ROBOTAKSI_KAYIT` | Dolu ise hata ayıklama karelerinin kaydedileceği klasör | boş (kapalı) |

Örnek (PowerShell):

```powershell
$env:ROBOTAKSI_PENCERE="0"; $env:ROBOTAKSI_SURE="120"; $env:ROBOTAKSI_KAYIT="C:\gecici\kareler"
```

### Parkuru ve tabelaları yeniden üretmek

```powershell
python Proje/worlds/parkur_uret.py    # Proje/worlds/parkur.wbt dosyasını yeniden üretir
python Proje/worlds/tabela_uret.py    # Proje/worlds/textures/ altındaki 5 tabela PNG'sini üretir
```

### Veri seti ve model notu

- Veri seti (görüntüler + etiketler) ve tanıtım videosu **repoya konmaz**; ilgili bulut bağlantısı raporda (`Proje/26016007_proje.md`) verilir. `Proje/veri/` altındaki `images/` ve `labels/` klasörleri bu nedenle sürüm kontrolünde tutulmaz.
- Eğitilmiş YOLO ağırlığı `Proje/model/best.pt` (varsa) repoya eklenebilir; yoksa klasör `.gitkeep` ile korunur ve controller model bulunamazsa uyarı verip tabela tanımayı atlar.
- Derleme çıktıları (`__pycache__/`, `*.pyc`) ve eğitim çıktıları (`runs/`) `.gitignore` ile hariç tutulur.
