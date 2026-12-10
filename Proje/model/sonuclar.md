# YOLO Degerlendirme Sonuclari

- Tarih: 2026-12-10 19:24
- Model: `C:\Users\yusuf\yusuf_simsek_YODA_OTONOM_YAZILIM\Proje\model\best.pt`
- Veri seti: `C:\Users\yusuf\yusuf_simsek_YODA_OTONOM_YAZILIM\Proje\veri`
- Veri seti boyutu: train 222, val 55 goruntu (kaynak images/ toplam 277)
- Gorsel boyutu: 416, guven esigi: 0.001, IoU esigi: 0.70

## Komut

```
python Proje/model/degerlendir.py 
```

## Genel degerler (val)

| Metrik | Deger |
|---|---|
| Precision | 0.9850 |
| Recall | 0.8720 |
| mAP50 | 0.8693 |
| mAP50-95 | 0.7874 |

## Sinif bazinda

| Sinif | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| dur | 0.9861 | 0.7333 | 0.7327 | 0.6918 |
| saga_donulmez | 0.9963 | 0.8750 | 0.8713 | 0.6896 |
| sola_donulmez | 0.9626 | 1.0000 | 1.0000 | 0.9752 |
| saga_mecburi | 0.9850 | 0.9333 | 0.9307 | 0.8309 |
| sola_mecburi | 0.9954 | 0.8182 | 0.8119 | 0.7496 |

Not: val bolumunde hic bulunmayan siniflar tabloda yer almaz; mAP degeri tek basina kucuk val kumesinde dalgalanir.

## Gorseller

- `sonuc/confusion_matrix.png`
- `sonuc/confusion_matrix_normalized.png`
