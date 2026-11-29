import json

DOSYA = "hesaplar.json"


class Hesap:
    def __init__(self, sahip, numara, bakiye=0):
        self.sahip = sahip
        self.numara = numara
        self.bakiye = bakiye
        self.gecmis = []

    def para_yatir(self, tutar):
        if tutar <= 0:
            return "Hata: Tutar 0'dan büyük olmalıdır."
        self.bakiye = self.bakiye + tutar
        self.gecmis.append(f"Yatırma: +{tutar} TL | Bakiye: {self.bakiye} TL")
        return f"{tutar} TL yatırıldı. Yeni bakiye: {self.bakiye} TL"

    def para_cek(self, tutar):
        if tutar <= 0:
            return "Hata: Tutar 0'dan büyük olmalıdır."
        if tutar > self.bakiye:
            return "Hata: Yetersiz bakiye"
        self.bakiye = self.bakiye - tutar
        self.gecmis.append(f"Çekme: -{tutar} TL | Bakiye: {self.bakiye} TL")
        return f"{tutar} TL çekildi. Yeni bakiye: {self.bakiye} TL"

    def bakiye_goster(self):
        return f"{self.sahip} ({self.numara}) - Bakiye: {self.bakiye} TL"

    def gecmis_dok(self):
        if not self.gecmis:
            return "Bu hesapta henüz işlem yok."
        sonuc = f"--- {self.sahip} işlem geçmişi ---"
        for i, kayit in enumerate(self.gecmis, 1):
            sonuc = sonuc + f"\n{i}. {kayit}"
        return sonuc


def hesap_bul(hesaplar, numara):
    if numara not in hesaplar:
        print("Hata: Bu numaraya ait hesap bulunamadı.")
        return None
    return hesaplar[numara]


def sayi_al(mesaj):
    while True:
        try:
            return int(input(mesaj))
        except ValueError:
            print("Lütfen geçerli bir sayı giriniz.")


def kaydet(hesaplar):
    veri = {}
    for no, hesap in hesaplar.items():
        veri[str(no)] = {
            "sahip": hesap.sahip,
            "bakiye": hesap.bakiye,
            "gecmis": hesap.gecmis,
        }
    try:
        with open(DOSYA, "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False, indent=2)
    except OSError:
        print("Hata: Kayıt dosyasına yazılamadı.")


def yukle():
    try:
        with open(DOSYA, "r", encoding="utf-8") as dosya:
            veri = json.load(dosya)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("Hata: Kayıt dosyası bozuk, boş başlanıyor.")
        return {}

    hesaplar = {}
    for no, bilgi in veri.items():
        hesap = Hesap(bilgi["sahip"], int(no), bilgi["bakiye"])
        hesap.gecmis = bilgi.get("gecmis", [])
        hesaplar[int(no)] = hesap
    return hesaplar


def main():
    hesaplar = yukle()
    if hesaplar:
        print(f"{len(hesaplar)} hesap kayıt dosyasından yüklendi.")
    while True:
        print("\n1. Hesap aç")
        print("2. Para yatır")
        print("3. Para çek")
        print("4. Bakiye görüntüle")
        print("5. İşlem geçmişi")
        print("0. Çıkış")
        try:
            secim = int(input("Seçiminiz: "))
        except ValueError:
            print("Lütfen sayı giriniz.")
            continue

        if secim == 1:
            sahip = input("Hesap sahibinin adı: ")
            numara = sayi_al("Hesap numarası: ")
            if numara in hesaplar:
                print("Hata: Bu numara zaten kayıtlı.")
                continue
            hesaplar[numara] = Hesap(sahip, numara)
            print("Hesap açıldı.")
            kaydet(hesaplar)
        elif secim == 2:
            numara = sayi_al("Hesap numarası: ")
            hesap = hesap_bul(hesaplar, numara)
            if hesap is None:
                continue
            tutar = sayi_al("Yatırılacak tutar: ")
            print(hesap.para_yatir(tutar))
            kaydet(hesaplar)
        elif secim == 3:
            numara = sayi_al("Hesap numarası: ")
            hesap = hesap_bul(hesaplar, numara)
            if hesap is None:
                continue
            tutar = sayi_al("Çekilecek tutar: ")
            print(hesap.para_cek(tutar))
            kaydet(hesaplar)
        elif secim == 4:
            numara = sayi_al("Hesap numarası: ")
            hesap = hesap_bul(hesaplar, numara)
            if hesap is None:
                continue
            print(hesap.bakiye_goster())
        elif secim == 5:
            numara = sayi_al("Hesap numarası: ")
            hesap = hesap_bul(hesaplar, numara)
            if hesap is None:
                continue
            print(hesap.gecmis_dok())
        elif secim == 0:
            kaydet(hesaplar)
            print("Çıkılıyor...")
            break
        else:
            print("Geçersiz seçim. Lütfen tekrar deneyiniz.")


main()
