def veri_oku(dosya_adi):
    try:
        with open(dosya_adi, "r", encoding="utf-8") as dosya:
            satirlar = dosya.readlines()
    except FileNotFoundError:
        print("Dosya bulunamadı.", dosya_adi)   
        return None
    satirlar = satirlar[1:]
    zamanlar=[]
    hizlar=[]
    eksik=0
    for satir in satirlar:
        satir = satir.strip()
        if satir == "":
            continue
        parcalar = satir.split(",")
        if parcalar[1] == "":
            eksik += 1
            continue 
        zamanlar.append(int(parcalar[0]))
        hizlar.append(float(parcalar[1]))
    return zamanlar, hizlar, eksik 
def ortalama_hiz(hizlar):
    return sum(hizlar) / len(hizlar)
def maksimum_hiz(zamanlar, hizlar):
    en_buyuk= max(hizlar)
    indeks = hizlar.index(en_buyuk)
    return en_buyuk, zamanlar[indeks]  
def durma_suresi(hizlar):
    return sum(1 for h in hizlar if h==0)
def limit_asimi(hizlar, limit=30):
    return sum(1 for h in hizlar if h > limit  )
def mesafe_hesapla(hizlar):
    return sum(h/3.6 for h in hizlar)   
def sonuc_yazdir(sonuclar):
    for satir in sonuclar:
        print(satir)
    with open ("sonuc.txt","w", encoding="utf-8")as dosya:
        for satir in sonuclar:
            dosya.write(satir + "\n")
def main():
    veri= veri_oku("surus_verisi.csv")
    if veri is None:
        return
    zamanlar, hizlar, eksik = veri 
    sonuclar = []
    sonuclar.append(f"Toplam ölçüm sayısı: {len(zamanlar) + eksik}")
    sonuclar.append(f"Eksik ölçüm sayısı: {eksik}")
    sonuclar.append(f"Geçerli ölçüm sayısı: {len(hizlar)}")
    sonuclar.append(f"Ortalama hız: {ortalama_hiz(hizlar):.2f} km/h")
    en_buyuk, zaman = maksimum_hiz(zamanlar,hizlar)
    sonuclar.append(f"Maksimum hız: {en_buyuk} km/h ({zaman}. saniyede)")
    sonuclar.append(f"Aracın durduğu süre: {durma_suresi(hizlar)}  saniye")
    sonuclar.append(f"30 km/h limiti aşılan ölçüm: { limit_asimi(hizlar)}")
    sonuclar.append(f"Yaklaşık mesafe: {mesafe_hesapla(hizlar):.1f} metre")
    sonuc_yazdir(sonuclar)
main()    