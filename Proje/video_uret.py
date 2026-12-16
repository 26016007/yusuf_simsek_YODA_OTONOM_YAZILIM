# -*- coding: utf-8 -*-
"""Kaydedilmis karelerden (kare_*.png + kus_*.png) mp4 video uretir.

Kullanim:
    python Proje/video_uret.py --klasor <kayit_klasoru> --cikis Proje/video/robotaksi.mp4

Kayit klasoru `ROBOTAKSI_KAYIT=<klasor>` ile toplanir. Kamera goruntusunun
sag alt kosesine kus bakisi (perspektif) penceresi yerlestirilir; Boylece tek
videoda hem serit algilama hem kus bakisi gorunur.

fps verilmezse kare dosya adlarindaki zaman damgalarindan otomatik bulunur
(ornegin 0.2 s aralikla kayit -> 5 fps).
"""
import argparse
import os
import re
import sys

import cv2
import numpy as np

KARE_DESENI = re.compile(r"kare_(\d+(?:\.\d+)?)")
KUS_DESENI = re.compile(r"kus_(\d+(?:\.\d+)?)")

KUS_GENISLIK = 224      # kus bakisi penceresinin videodaki genisligi (piksel)
KENAR = 3               # kus bakisi cercevesi kalinligi


def _kareler(klasor, desen, onek):
    """(zaman, yol) listesini zamana gore sirali dondurur."""
    liste = []
    for ad in os.listdir(klasor):
        if not ad.lower().endswith(".png") or not ad.startswith(onek):
            continue
        eslesme = desen.search(ad)
        if not eslesme:
            continue
        liste.append((float(eslesme.group(1)), os.path.join(klasor, ad)))
    liste.sort(key=lambda x: x[0])
    return liste


def _fps_bul(zamanlar, varsayilan=5.0):
    """Ardisik kareler arasindaki ortanca farktan fps uretir."""
    if len(zamanlar) < 2:
        return varsayilan
    farklar = np.diff(np.asarray(zamanlar, dtype=float))
    farklar = farklar[farklar > 1e-6]
    if farklar.size == 0:
        return varsayilan
    ortanca = float(np.median(farklar))
    if ortanca <= 0.0:
        return varsayilan
    return max(1.0, min(30.0, 1.0 / ortanca))


def _kus_ekle(kare, kus_yolu, olcek=1.0):
    """Kamera goruntusunun sag alt kosesine kus bakisi penceresini ekler."""
    kus = cv2.imread(kus_yolu, cv2.IMREAD_COLOR)
    if kus is None:
        return kare
    h, w = kare.shape[:2]
    hedef_genislik = max(1, int(round(KUS_GENISLIK * olcek)))
    olcek = hedef_genislik / float(max(1, kus.shape[1]))
    yeni = (hedef_genislik, max(1, int(round(kus.shape[0] * olcek))))
    kucuk = cv2.resize(kus, yeni, interpolation=cv2.INTER_NEAREST)
    if kucuk.shape[0] > h - 2 * KENAR:
        olcek = (h - 2 * KENAR) / float(kucuk.shape[0])
        kucuk = cv2.resize(kucuk, (max(1, int(kucuk.shape[1] * olcek)), h - 2 * KENAR),
                           interpolation=cv2.INTER_NEAREST)
    kh, kw = kucuk.shape[:2]
    x = max(0, w - kw - KENAR)
    y = max(0, h - kh - KENAR)
    kare[y:y + kh, x:x + kw] = kucuk
    cv2.rectangle(kare, (x - 1, y - 1), (x + kw, y + kh), (255, 255, 255), 1)
    cv2.putText(kare, "kus bakisi", (x + 4, y + int(16 * olcek)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45 * olcek, (255, 255, 255), 1)
    return kare


def main():
    ayr = argparse.ArgumentParser(description="Kayitli karelerden mp4 video uretir.")
    ayr.add_argument("--klasor", required=True, help="kare_*.png dosyalarinin klasoru")
    ayr.add_argument("--cikis", default=os.path.join("Proje", "video", "robotaksi.mp4"))
    ayr.add_argument("--fps", type=float, default=0.0, help="0 = otomatik")
    ayr.add_argument("--kus", type=int, default=1, help="1: kus bakisi penceresini ekle")
    ayr.add_argument("--kare-siniri", type=int, default=0, help="0 = hepsi")
    ayr.add_argument("--olcek", type=float, default=1.0,
                     help="cikti buyutme carpani (2 = 1280x960)")
    args = ayr.parse_args()

    if not os.path.isdir(args.klasor):
        print("HATA: klasor yok -> %s" % args.klasor)
        return 2

    kareler = _kareler(args.klasor, KARE_DESENI, "kare_")
    if not kareler:
        print("HATA: klasorde kare_*.png yok -> %s" % args.klasor)
        return 2
    if args.kare_siniri > 0:
        kareler = kareler[:args.kare_siniri]

    kusler = dict(_kareler(args.klasor, KUS_DESENI, "kus_"))
    fps = args.fps if args.fps > 0 else _fps_bul([z for z, _ in kareler])
    zamanlar = [z for z, _ in kareler]

    ilk = cv2.imread(kareler[0][1], cv2.IMREAD_COLOR)
    if ilk is None:
        print("HATA: ilk kare okunamadi -> %s" % kareler[0][1])
        return 2
    h, w = ilk.shape[:2]
    if args.olcek and args.olcek != 1.0:
        w = int(round(w * args.olcek))
        h = int(round(h * args.olcek))

    klasor = os.path.dirname(os.path.abspath(args.cikis))
    if klasor and not os.path.isdir(klasor):
        os.makedirs(klasor, exist_ok=True)

    yazici = cv2.VideoWriter(args.cikis, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not yazici.isOpened():
        print("HATA: video yazici acilamadi -> %s" % args.cikis)
        return 2

    yazilan = 0
    for zaman, yol in kareler:
        kare = cv2.imread(yol, cv2.IMREAD_COLOR)
        if kare is None:
            continue
        if kare.shape[1] != w or kare.shape[0] != h:
            kare = cv2.resize(kare, (w, h),
                              interpolation=cv2.INTER_CUBIC)
        if args.kus:
            eslesen = kusler.get(zaman)
            if eslesen:
                kare = _kus_ekle(kare, eslesen, args.olcek)
        yazici.write(kare)
        yazilan += 1
        if yazilan % 50 == 0:
            print("  %d kare yazildi (t=%.1f s)" % (yazilan, zaman), flush=True)

    yazici.release()
    if yazilan == 0:
        print("HATA: hic kare yazilamadi")
        return 2

    sure = yazilan / fps if fps > 0 else 0.0
    print("tamam: %d kare, %.1f fps, %.1f s -> %s"
          % (yazilan, fps, sure, os.path.abspath(args.cikis)))
    if sure < 120.0:
        print("NOT: video %.0f s; odev 2-5 dk istiyor. Daha sik kayit "
              "(ROBOTAKSI_KAYIT_ARALIGI=0.2) veya daha uzun surus kullanilabilir."
              % sure)
    return 0


if __name__ == "__main__":
    sys.exit(main())
