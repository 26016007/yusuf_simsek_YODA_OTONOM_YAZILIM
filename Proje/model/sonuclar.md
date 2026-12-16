# YOLO Degerlendirme Sonuclari

- Tarih: 2026-12-13 13:20
- Model: `C:\Users\yusuf\yusuf_simsek_YODA_OTONOM_YAZILIM\Proje\model\best.pt`
- Veri seti: `C:\Users\yusuf\yusuf_simsek_YODA_OTONOM_YAZILIM\Proje\veri`
- Veri seti boyutu: train 166, val 41 goruntu (kaynak images/ toplam 207)
- Gorsel boyutu: 416, guven esigi: 0.001, IoU esigi: 0.70

## Komut

```
python Proje/model/degerlendir.py 
```

## Genel degerler (val)

| Metrik | Deger |
|---|---|
| Precision | 0.9803 |
| Recall | 0.8177 |
| mAP50 | 0.8366 |
| mAP50-95 | 0.7421 |

## Sinif bazinda

| Sinif | Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|---|
| dur | 0.9638 | 0.7500 | 0.7525 | 0.7030 |
| saga_donulmez | 0.9920 | 0.8462 | 0.8416 | 0.7222 |
| sola_donulmez | 0.9764 | 0.8333 | 0.8317 | 0.7599 |
| saga_mecburi | 0.9979 | 0.9091 | 0.9010 | 0.8140 |
| sola_mecburi | 0.9714 | 0.7500 | 0.8564 | 0.7116 |

Not: val bolumunde hic bulunmayan siniflar tabloda yer almaz; mAP degeri tek basina kucuk val kumesinde dalgalanir.

## Gorseller

- `sonuc/confusion_matrix.png`
- `sonuc/confusion_matrix_normalized.png`
