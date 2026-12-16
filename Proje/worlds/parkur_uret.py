"""S virajli, iki seritli kapali parkurun Webots world dosyasini uretir.

Kullanim:
    python parkur_uret.py

Cikti: ayni klasordeki parkur.wbt.

Parkur matematiksel olarak uretilir: duz parcalar ve yaylar birbirine
teget gecer, boylece yolun orta cizgisi kirilma yapmaz. Yolun ilk yarisi
duz + S viraji + iki 90 derecelik virajdan olusur; ikinci yari ilk yarinin
180 derece donmus halidir. Bu sayede parkur kendiliginden kapanir.
"""
import math
import os

# --- Parkur olculeri (metre) ---
YOL_GENISLIGI = 7.0                 # toplam yol genisligi (iki serit)
SERIT_GENISLIGI = YOL_GENISLIGI / 2.0
SERIT_MERKEZ_UZAKLIGI = YOL_GENISLIGI / 4.0  # serit merkezinin orta cizgiye uzakligi
# Yol yuzeyi zeminden bu kadar yukarida durur. Cok kucuk degerlerde
# (1 cm) zemin ile asfalt z-fighting yapip asfalti delikli gosteriyordu.
YOL_Z = 0.03
# BmwX5 protosu duz zeminde (z=0) bu yukseklikte durur; tekerlekler yola basar.
ARAC_TABAN_Z = 0.40
ORNEK_ADIMI = 1.0                   # waypoint araligi

R1 = 15.0                           # S virajindaki yaylarin yaricapi
S_ACI = math.radians(45.0)          # S virajindaki her yayin acisi
L1 = 15.0                           # ilk duz
L2 = 25.0                           # S viraji ile ilk 90 derecelik viraj arasi
R2 = 15.0                           # 90 derecelik koselerin yaricapi
L3 = 30.0                           # iki kose arasindaki duz

BASLANGIC_MESAFESI = 6.0            # aracin baslangic noktasinin yol uzerindeki konumu
DUNYA_GENISLIGI = 400.0
HASSAS_ADIM = 0.02                  # egri uretirken integrasyon adimi

# --- Parkur uzerindeki nesneler ---
# (doku dosyasinin adi, yol uzerindeki mesafe)
# Her tabela, yolun o noktadan SONRA giden yonune uygun secilir:
#   saga_mecburi / sola_donulmez  -> ileride SAGA viraj var
#   sola_mecburi / saga_donulmez  -> ileride SOLA viraj var
# Yolun viraj yonleri (parkur_uret ciktisindan):
#   13-27 SAG, 28-42 SOL, 61-91 SOL, 115-144 SOL, 153-168 SAG,
#   168-183 SOL, 202-231 SOL, 255-278 SOL
TABELALAR = [
    ("dur", 35.0),              # 42-61 duz: DUR, sonra duz devam
    ("saga_donulmez", 75.0),    # 61-91 SOL viraj icinde: saga donus yok
    ("sola_mecburi", 120.0),    # 115-144 SOL viraj: sola mecburi
    ("saga_mecburi", 148.0),    # 153-168 SAG viraj oncesi
    ("sola_mecburi", 190.0),    # 202-231 SOL viraj oncesi (2. engelden sonra)
    ("saga_donulmez", 240.0),   # 255-278 SOL viraj oncesi: saga donus yok
    ("sola_donulmez", 278.0),   # tur kapanisindan sonra 13-27 SAG viraj
]
TABELA_YAN_OFFSET = YOL_GENISLIGI / 2.0 + 1.6   # tabelanin yol kenarindan uzakligi
TABELA_PLAKA_YUKSEKLIGI = 2.05                   # plaka merkezinin yerden yuksekligi
TABELA_PLAKA_BOYU = 0.9
TABELA_RENKLERI = {
    # Recognition ile otomatik etiketleme icin her sinifa ayri renk
    "dur": "1 0 0",
    "saga_donulmez": "0 1 0",
    "sola_donulmez": "0 0 1",
    "saga_mecburi": "1 1 0",
    "sola_mecburi": "1 0 1",
}

TRAFIK_ISIGI_MESAFESI = 24.0        # ilk tabeladan once, yol kenarinda
TRAFIK_ISIGI_YAN_OFFSET = YOL_GENISLIGI / 2.0 + 1.4

# --- Lidar montaji (aracin tavaninin ustunde) ---
# sensorsSlotTop yuvasinin orijini tavanda z=1.45 m'dedir. Lidar bu
# noktadan LIDAR_TEPE_Z kadar yukari, LIDAR_TEPE_X kadar ileri konur.
# Yerden yaklasik 1.75 m yuksekte, hafif asagi egimli calisir; boylece
# alçak engelleri (varil ~0.9 m) yeterince uzaktan gorebilir.
LIDAR_TEPE_X = 0.55
LIDAR_TEPE_Z = 0.12
# Egim, varilin gorulmeye basladigi mesafeyi belirler:
#   ilk gorunme ~ (lidar_yuksekligi - varil_yuksekligi) / tan(egim)
#   zemin yankisi ~ lidar_yuksekligi / tan(egim)
# 0.15 rad'da varil ancak 7 m'de goruluyordu (cok gec), 0.09 rad'da 12 m'de
# ama o mesafe engel esiginin disinda kaliyordu. 0.10 rad + 12 m esik,
# varili ~11 m'den itibaren gorup kacinmaya yeterli zaman birakir.
LIDAR_EGIM = 0.10

ENGEL_MESAFELERI = [95.0, 175.0]    # seritte duran sabit engeller
ENGEL_YAN_OFFSET = SERIT_MERKEZ_UZAKLIGI  # engel, aracin kullandigi seridin ortasinda


def ilerle(noktalar, x, y, aci, uzunluk, egrisellik):
    """Araci verilen egrisellikle (1/m) `uzunluk` kadar ilerletir.

    Egrisellik pozitifse sola (saat yonunun tersi), negatifse saga doner.
    Uretilen ara noktalar `noktalar` listesine eklenir.
    """
    adim_sayisi = max(1, int(round(abs(uzunluk) / HASSAS_ADIM)))
    ds = uzunluk / adim_sayisi
    for _ in range(adim_sayisi):
        aci += egrisellik * ds
        x += math.cos(aci) * ds
        y += math.sin(aci) * ds
        noktalar.append((x, y))
    return x, y, aci


def yarim_parkur():
    """(0, 0) noktasindan doguya bakarak baslayan yarim parkur."""
    noktalar = [(0.0, 0.0)]
    x = y = aci = 0.0
    x, y, aci = ilerle(noktalar, x, y, aci, L1, 0.0)
    # S viraji: once saga, sonra sola 45 derece
    x, y, aci = ilerle(noktalar, x, y, aci, R1 * S_ACI, -1.0 / R1)
    x, y, aci = ilerle(noktalar, x, y, aci, R1 * S_ACI, 1.0 / R1)
    x, y, aci = ilerle(noktalar, x, y, aci, L2, 0.0)
    # 90 derece sola, duz, 90 derece sola
    x, y, aci = ilerle(noktalar, x, y, aci, R2 * math.pi / 2.0, 1.0 / R2)
    x, y, aci = ilerle(noktalar, x, y, aci, L3, 0.0)
    x, y, aci = ilerle(noktalar, x, y, aci, R2 * math.pi / 2.0, 1.0 / R2)
    return noktalar, (x, y, aci)


def kapali_parkur():
    """Yarim parkuru 180 derece donmus haliyle birlestirip dongu olusturur."""
    yarim, (son_x, son_y, son_aci) = yarim_parkur()
    merkez = (son_x / 2.0, son_y / 2.0)

    if abs(abs(son_aci) - math.pi) > 1e-3:
        raise ValueError(
            "Yarim parkur batiya bakarak bitmeli, aci=%.4f rad" % son_aci
        )

    diger = [(2.0 * merkez[0] - x, 2.0 * merkez[1] - y) for (x, y) in yarim]
    # diger[0] zaten yarim[-1] ile ayni nokta ve en son nokta baslangica esit
    parkur = list(yarim) + diger[1:]

    fark = math.dist(parkur[-1], parkur[0])
    if fark > 1e-6:
        raise ValueError("Parkur kapanmadi: fark %.6f m" % fark)
    return parkur


def yeniden_ornekle(noktalar, adim):
    """Polilini esit araliklarla yeniden ornekler; (noktalar, toplam) dondurur."""
    kumulatif = [0.0]
    for i in range(1, len(noktalar)):
        kumulatif.append(kumulatif[-1] + math.dist(noktalar[i - 1], noktalar[i]))
    toplam = kumulatif[-1]

    adet = int(round(toplam / adim))
    sonuc = []
    j = 0
    for k in range(adet):
        hedef = k * adim
        while j + 1 < len(kumulatif) - 1 and kumulatif[j + 1] < hedef:
            j += 1
        a = noktalar[j]
        b = noktalar[j + 1]
        aralik = kumulatif[j + 1] - kumulatif[j]
        oran = 0.0 if aralik == 0.0 else (hedef - kumulatif[j]) / aralik
        sonuc.append((a[0] + (b[0] - a[0]) * oran, a[1] + (b[1] - a[1]) * oran))
    sonuc.append(sonuc[0])
    return sonuc, toplam


def en_yakin_komsu_disari(noktalar):
    """Dongu uzerinde komsu olmayan iki nokta arasindaki en kucuk mesafe."""
    n = len(noktalar) - 1  # son nokta ilk noktanin tekrari
    en_az = float("inf")
    for i in range(0, n, 2):
        xi, yi = noktalar[i]
        for j in range(0, n, 2):
            fark = abs(i - j)
            fark = min(fark, n - fark)
            if fark < 25:  # 25 m'den yakin komsulara bakma
                continue
            d = math.hypot(xi - noktalar[j][0], yi - noktalar[j][1])
            if d < en_az:
                en_az = d
    return en_az


def en_kucuk_yaricap(noktalar, adim):
    """Ayrik noktalardan yaklasik en kucuk egri yaricapini hesaplar."""
    n = len(noktalar) - 1
    en_az = float("inf")
    for i in range(n):
        a = noktalar[(i - 1) % n]
        b = noktalar[i]
        c = noktalar[(i + 1) % n]
        ab = math.dist(a, b)
        bc = math.dist(b, c)
        ca = math.dist(c, a)
        # uc noktadan gecen cemberin yaricapi
        alan2 = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
        if alan2 < 1e-9:
            continue
        r = (ab * bc * ca) / (2.0 * alan2)
        if r < en_az:
            en_az = r
    return en_az


def arac_baslangici(noktalar):
    """Baslangic noktasindaki konum ve aracin bakis acisini hesaplar."""
    i = int(round(BASLANGIC_MESAFESI / ORNEK_ADIMI))
    p = noktalar[i]
    onceki = noktalar[i - 1]
    sonraki = noktalar[i + 1]
    tx = sonraki[0] - onceki[0]
    ty = sonraki[1] - onceki[1]
    uzunluk = math.hypot(tx, ty)
    tx, ty = tx / uzunluk, ty / uzunluk

    # gidis yonunun sagi: (ty, -tx)
    x = p[0] + ty * SERIT_MERKEZ_UZAKLIGI
    y = p[1] - tx * SERIT_MERKEZ_UZAKLIGI
    aci = math.atan2(ty, tx)
    return x, y, aci


def bakis_rotation(konum, hedef):
    """Viewpoint'in hedefe bakmasi icin gereken eksen-acisini dondurur."""
    fx = hedef[0] - konum[0]
    fy = hedef[1] - konum[1]
    fz = hedef[2] - konum[2]
    uzunluk = math.sqrt(fx * fx + fy * fy + fz * fz)
    fx, fy, fz = fx / uzunluk, fy / uzunluk, fz / uzunluk

    # yerel y ekseni = dunya yukari vektoru x ileri
    yx, yy, yz = -fy, fx, 0.0
    y_uzunluk = math.hypot(yx, yy)
    if y_uzunluk < 1e-9:
        return "0 1 0 0"
    yx, yy = yx / y_uzunluk, yy / y_uzunluk

    # yerel z ekseni = ileri x yerel y
    ux = fy * yz - fz * yy
    uy = fz * yx - fx * yz
    uz = fx * yy - fy * yx

    # donus matrisinin sutunlari (f, y, u)
    m00, m01, m02 = fx, yx, ux
    m10, m11, m12 = fy, yy, uy
    m20, m21, m22 = fz, 0.0, uz

    iz = m00 + m11 + m22
    aci = math.acos(max(-1.0, min(1.0, (iz - 1.0) / 2.0)))
    eksen_x = m21 - m12
    eksen_y = m02 - m20
    eksen_z = m10 - m01
    norm = math.sqrt(eksen_x ** 2 + eksen_y ** 2 + eksen_z ** 2)
    if norm < 1e-9:
        return "0 1 0 0"
    return "%.6f %.6f %.6f %.6f" % (
        eksen_x / norm,
        eksen_y / norm,
        eksen_z / norm,
        aci,
    )


def yol_cercevesi(noktalar, mesafe):
    """Yol uzerindeki `mesafe` noktasinda konum ve ilerleme yonunu dondurur."""
    n = len(noktalar) - 1  # son nokta ilk noktanin tekrari
    i = int(round(mesafe / ORNEK_ADIMI)) % n
    p = noktalar[i]
    onceki = noktalar[(i - 3) % n]
    sonraki = noktalar[(i + 3) % n]
    tx = sonraki[0] - onceki[0]
    ty = sonraki[1] - onceki[1]
    uzunluk = math.hypot(tx, ty)
    return p[0], p[1], tx / uzunluk, ty / uzunluk


def yan_konum(noktalar, mesafe, yan):
    """Yol merkezinden `yan` metre saga kaydirilmis konum ve yon aci."""
    x, y, tx, ty = yol_cercevesi(noktalar, mesafe)
    # gidis yonunun sagi: (ty, -tx)
    return x + ty * yan, y - tx * yan, math.atan2(ty, tx)


def tabela_bloklari(noktalar):
    """Yolun sag tarafindaki trafik tabelalarini uretir.

    Direk ayri bir Solid'dir. Plaka ise ayri bir Solid olarak uretilir;
    uzerindeki `model` ve `recognitionColors` alanlari sayesinde kamera
    Recognition dugumu ile plakayi tam sinir kutusuyla tanir. Bu, veri
    setinin otomatik etiketlenmesinde kullanilir.
    """
    parcalar = []
    for sira, (ad, mesafe) in enumerate(TABELALAR):
        x, y, aci = yan_konum(noktalar, mesafe, TABELA_YAN_OFFSET)
        # plakanin on yuzu gelen araca bakar: +x ekseni yolun tersine cevrilir
        yaw = aci + math.pi
        parcalar.append(
            """Solid {
  name "direk_%(sira)02d_%(ad)s"
  translation %(x).3f %(y).3f %(zemin).3f
  children [
    Transform {
      translation 0 0 1.05
      children [
        Shape {
          appearance PBRAppearance {
            baseColor 0.55 0.57 0.60
            roughness 0.5
            metalness 0.6
          }
          geometry Cylinder {
            radius 0.045
            height 2.1
          }
        }
      ]
    }
  ]
}

Solid {
  name "tabela_%(sira)02d_%(ad)s"
  model "%(ad)s"
  translation %(x).3f %(y).3f %(yukseklik).2f
  rotation 0 0 1 %(yaw).5f
  recognitionColors [ %(renk)s ]
  children [
    Shape {
      appearance PBRAppearance {
        baseColor 0.9 0.9 0.9
        baseColorMap ImageTexture {
          url [ "textures/%(ad)s.png" ]
        }
        roughness 0.45
        metalness 0
      }
      geometry Box {
        size 0.02 %(boy).2f %(boy).2f
      }
    }
  ]
  boundingObject Box {
    size 0.02 %(boy).2f %(boy).2f
  }
}"""
            % {
                "sira": sira,
                "ad": ad,
                "x": x,
                "y": y,
                "yaw": yaw,
                "yukseklik": YOL_Z + TABELA_PLAKA_YUKSEKLIGI,
                "boy": TABELA_PLAKA_BOYU,
                "renk": TABELA_RENKLERI[ad],
                "zemin": YOL_Z,
            }
        )
    return "\n\n".join(parcalar)


def trafik_isigi_bloku(noktalar):
    """Kirmizi/yesil donusen, kontrolcunun okudugu trafik isigi.

    Lambalarin her biri ayri bir `Solid` ve `DEF` adiyla uretilir; controller
    Supervisor API'siyle (`getFromDef`) bu lambalarin `emissiveColor`
    alanini degistirerek isigi yakar/sondurur. Isik lojik olarak kirmiziyken
    arac yaklasirsa durur, yesilken gecer.
    """
    x, y, aci = yan_konum(noktalar, TRAFIK_ISIGI_MESAFESI, TRAFIK_ISIGI_YAN_OFFSET)
    yaw = aci + math.pi
    return """DEF TRAFIK_ISIGI Solid {
  name "trafik_isigi"
  translation %(x).3f %(y).3f %(zemin).3f
  children [
    Transform {
      translation 0 0 1.6
      children [
        Shape {
          appearance PBRAppearance { baseColor 0.22 0.24 0.26 roughness 0.7 metalness 0.3 }
          geometry Cylinder { radius 0.06 height 3.2 }
        }
      ]
    }
    Transform {
      translation 0 0 3.0
      rotation 0 0 1 %(yaw).5f
      children [
        Shape {
          appearance PBRAppearance { baseColor 0.08 0.09 0.10 roughness 0.8 metalness 0.2 }
          geometry Box { size 0.16 0.42 1.05 }
        }
        Solid {
          name "isik_kirmizi"
          translation 0.09 0 0.31
          children [
            Shape {
              appearance DEF ISIK_KIRMIZI_GORUNUM PBRAppearance {
                baseColor 0.85 0.05 0.05
                emissiveColor 0.9 0.05 0.05
                roughness 0.3
              }
              geometry Sphere { radius 0.12 }
            }
          ]
        }
        Solid {
          name "isik_yesil"
          translation 0.09 0 -0.31
          children [
            Shape {
              appearance DEF ISIK_YESIL_GORUNUM PBRAppearance {
                baseColor 0.05 0.18 0.06
                emissiveColor 0 0 0
                roughness 0.5
              }
              geometry Sphere { radius 0.12 }
            }
          ]
        }
      ]
    }
  ]
}""" % {"x": x, "y": y, "yaw": yaw, "zemin": YOL_Z}


def engel_bloklari(noktalar):
    """Seritte duran, lidar ile algilanacak sabit varil engelleri."""
    parcalar = []
    for sira, mesafe in enumerate(ENGEL_MESAFELERI):
        x, y, _ = yan_konum(noktalar, mesafe, ENGEL_YAN_OFFSET)
        parcalar.append(
            """Solid {
  name "engel_%(sira)d"
  translation %(x).3f %(y).3f %(zemin).3f
  children [
    Transform {
      translation 0 0 0.45
      children [
        Shape {
          appearance PBRAppearance { baseColor 0.95 0.42 0.05 roughness 0.6 metalness 0 }
          geometry Cylinder { radius 0.30 height 0.90 }
        }
      ]
    }
    Transform {
      translation 0 0 0.62
      children [
        Shape {
          appearance PBRAppearance { baseColor 0.95 0.95 0.95 roughness 0.6 metalness 0 }
          geometry Cylinder { radius 0.315 height 0.14 }
        }
      ]
    }
    Transform {
      translation 0 0 0.22
      children [
        Shape {
          appearance PBRAppearance { baseColor 0.95 0.95 0.95 roughness 0.6 metalness 0 }
          geometry Cylinder { radius 0.315 height 0.14 }
        }
      ]
    }
  ]
  boundingObject Transform {
    translation 0 0 0.45
    children [
      Cylinder { radius 0.30 height 0.90 }
    ]
  }
}"""
            % {"sira": sira, "x": x, "y": y, "zemin": YOL_Z}
        )
    return "\n\n".join(parcalar)


def zemin_kaplama_bloku(noktalar):
    """Yolun altina gorunmez, duz ve STATIK bir fizik yuzeyi koyar.

    Webots `Road` protosu yalnizca goruntudur; araba fiziksel olarak zemine
    (`Floor`, z=0) oturur. Yol yuzeyi ise z-fighting'i onlemek icin
    `YOL_Z = 0.03` kadar yukaridadir. Bu yuzden tekerlekler asfalta 3 cm
    gomuluyordu. Bu Solid'in gorunusu yoktur; yalnizca `boundingObject`
    kutusu vardir ve ust yuzeyi tam olarak yol seviyesine (`YOL_Z`) gelir,
    boylece araba tekerlekleri asfalta basar.

    ONEMLI: `physics` alani BILEREK yok. Webots'ta `physics` alani olan bir
    Solid dinamik govdedir; `density -1` onu statik yapmaz (kutle ~1 kg olur
    ve yerçekimiyle duser). Fizik alani olmayan Solid ise statiktir ve
    çarpışır. Ilk denemede `physics Physics { density -1 }` yazildigi icin
    platform yerçekimiyle dusup hiçbir ise yaramamisti.
    """
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    merkez_x = (min(xs) + max(xs)) / 2.0
    merkez_y = (min(ys) + max(ys)) / 2.0
    # Parkuru rahat kapsayacak kadar buyuk (kenar bosluklari dâhil)
    genislik = (max(xs) - min(xs)) + 40.0
    derinlik = (max(ys) - min(ys)) + 40.0
    kalinlik = 0.20
    # Kutunun merkezi oyle secilir ki UST yuzeyi YOL_Z olsun
    return """Solid {
  name "zemin_kaplama"
  translation %.3f %.3f %.3f
  children [ ]
  boundingObject Box { size %.1f %.1f %.2f }
}""" % (
        merkez_x,
        merkez_y,
        YOL_Z - kalinlik / 2.0,
        genislik,
        derinlik,
        kalinlik,
    )


def dunya_yaz(noktalar, baslangic):
    waypoints = ",\n        ".join(
        "%.3f %.3f %.3f" % (x, y, YOL_Z) for (x, y) in noktalar
    )

    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    merkez = ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)
    boyut = max(max(xs) - min(xs), max(ys) - min(ys))
    gorunum_konum = (merkez[0] - 0.25 * boyut, merkez[1] - 0.95 * boyut, 0.95 * boyut)
    gorunum = bakis_rotation(gorunum_konum, (merkez[0], merkez[1], 0.0))

    arac_x, arac_y, arac_aci = baslangic
    # Arac, yol yuzeyinin YOL_Z kadar ustunde durmali; aksi halde tekerlekleri
    # asfalta gomulur ve govdesi "yeraltinda" gorunur.
    arac_z = ARAC_TABAN_Z + YOL_Z

    world = """#VRML_SIM R2025a utf8
# S virajli, iki seritli kapali parkur.
# Bu dosya parkur_uret.py tarafindan uretilmistir; elle duzenlemek yerine
# scripti guncelleyip yeniden calistirin.

EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2025a/projects/objects/floors/protos/Floor.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2025a/projects/objects/road/protos/Road.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2025a/projects/objects/road/protos/RoadLine.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2025a/projects/vehicles/protos/bmw/BmwX5.proto"

WorldInfo {
  basicTimeStep 32
  title "YODA - S Parkuru"
  info [
    "Iki seritli, S virajli kapali parkur"
    "parkur_uret.py ile uretildi"
  ]
}

Viewpoint {
  position %(gorunum_x).2f %(gorunum_y).2f %(gorunum_z).2f
  orientation %(gorunum_rot)s
}

Background {
  skyColor [ 0.55 0.78 0.94 ]
}

DirectionalLight {
  direction -0.4 0.5 -1
  intensity 2.2
  ambientIntensity 0.5
  castShadows TRUE
}

Floor {
  size %(dunya).0f %(dunya).0f
  tileSize 10 10
  appearance PBRAppearance {
    baseColor 0.32 0.45 0.27
    roughness 1
    metalness 0
  }
}

Road {
  width %(yol_genisligi).1f
  numberOfLanes 2
  numberOfForwardLanes 1
  lines [
    RoadLine {
      type "dashed"
      width 0.15
    }
  ]
  roadBorderWidth [ 0.5 ]
  roadBorderHeight 0.06
  rightBorder TRUE
  leftBorder TRUE
  splineSubdivision 0
  appearance PBRAppearance {
    baseColor 0.13 0.13 0.14
    roughness 0.85
    metalness 0
  }
  pavementAppearance PBRAppearance {
    baseColor 0.62 0.62 0.60
    roughness 0.9
    metalness 0
  }
  wayPoints [
        %(waypoints)s
  ]
}

%(nesneler)s

DEF ARAC BmwX5 {
  translation %(arac_x).3f %(arac_y).3f %(arac_z).3f
  rotation 0 0 1 %(arac_aci).5f
  name "robotaksi"
  controller "robotaksi"
  supervisor TRUE
  color 0.10 0.32 0.72
  windshieldWipers FALSE
  sensorsSlotTop [
    Camera {
      name "kamera"
      translation 0.70 0 -0.05
      rotation 0 1 0 0.16
      width 640
      height 480
      fieldOfView 0.9
      near 0.05
      far 200
      recognition Recognition {
        maxRange 60
        maxObjects 20
        occlusion 0
        frameColor 1 0 0
        frameThickness 2
      }
    }
    Lidar {
      name "lidar"
      translation %(lidar_x).2f 0 %(lidar_z).2f
      rotation 0 1 0 %(lidar_egim).3f
      horizontalResolution 180
      fieldOfView 3.1416
      verticalFieldOfView 0.05
      numberOfLayers 1
      minRange 0.1
      maxRange 20
      type "fixed"
      children [
        Transform {
          translation 0 0 0.0
          children [
            Shape {
              appearance PBRAppearance { baseColor 0.12 0.13 0.14 roughness 0.6 metalness 0.4 }
              geometry Cylinder {
                radius 0.022
                height 0.26
              }
            }
          ]
        }
        Transform {
          translation 0 0 0.055
          children [
            Shape {
              appearance PBRAppearance {
                baseColor 0.07 0.08 0.09
                roughness 0.5
                metalness 0.4
              }
              geometry Cylinder {
                radius 0.09
                height 0.11
              }
            }
          ]
        }
        Transform {
          translation 0 0 0.115
          children [
            Shape {
              appearance PBRAppearance { baseColor 0.1 0.35 0.7 roughness 0.4 metalness 0.2 }
              geometry Cylinder { radius 0.055 height 0.02 }
            }
          ]
        }
      ]
    }
  ]
}
""" % {
        "gorunum_x": gorunum_konum[0],
        "gorunum_y": gorunum_konum[1],
        "gorunum_z": gorunum_konum[2],
        "gorunum_rot": gorunum,
        "dunya": DUNYA_GENISLIGI,
        "yol_genisligi": YOL_GENISLIGI,
        "waypoints": waypoints,
        "arac_x": arac_x,
        "arac_y": arac_y,
        "arac_z": arac_z,
        "arac_aci": arac_aci,
        "lidar_x": LIDAR_TEPE_X,
        "lidar_z": LIDAR_TEPE_Z,
        "lidar_egim": LIDAR_EGIM,
        "nesneler": "\n\n".join(
            [
                zemin_kaplama_bloku(noktalar),
                trafik_isigi_bloku(noktalar),
                tabela_bloklari(noktalar),
                engel_bloklari(noktalar),
            ]
        ),
    }

    hedef = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parkur.wbt")
    with open(hedef, "w", encoding="utf-8", newline="\n") as dosya:
        dosya.write(world)
    print("Yazildi:", hedef)


def main():
    parkur = kapali_parkur()
    ornek, uzunluk = yeniden_ornekle(parkur, ORNEK_ADIMI)

    print("Yol uzunlugu: %.1f m" % uzunluk)
    print("Waypoint sayisi: %d" % len(ornek))

    en_yakin = en_yakin_komsu_disari(ornek)
    print("Komsu olmayan en yakin mesafe: %.2f m" % en_yakin)
    if en_yakin < YOL_GENISLIGI + 2.0:
        raise ValueError(
            "Yol kendine cok yaklasiyor (%.2f m); seritler cakisiyor" % en_yakin
        )

    yaricap = en_kucuk_yaricap(ornek, ORNEK_ADIMI)
    print("En kucuk donus yaricapi: %.2f m" % yaricap)
    if yaricap < R1 * 0.9:
        raise ValueError("Donus yaricapi beklenenden kucuk: %.2f m" % yaricap)

    baslangic = arac_baslangici(ornek)
    print(
        "Arac baslangici: (%.2f, %.2f), yon %.3f rad"
        % (baslangic[0], baslangic[1], baslangic[2])
    )

    xs = [p[0] for p in ornek]
    ys = [p[1] for p in ornek]
    print(
        "Sinirlar: x %.1f..%.1f, y %.1f..%.1f"
        % (min(xs), max(xs), min(ys), max(ys))
    )

    dunya_yaz(ornek, baslangic)


if __name__ == "__main__":
    main()
