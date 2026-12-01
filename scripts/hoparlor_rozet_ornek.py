"""Hoparlör rozetleri: kullanıcının gönderdiği örneklerin 3D baskı hâli (birebir çizim).

Örnekler: RGB halkalı hoparlörün ortasında (1) güneş gözlüklü, ağzı açık gülen mantar (kırmızı şapka, beyaz benekler,
gri alt yüz, krem gövde); (2) gümüş eğik Y ve altında kırmızı çift kanatlı swoosh; (3) aynı tarzda K.

Yapı hoparlor_rozet.py ile aynı: Ø70 mm siyah gövde (3 mm, ızgaranın siyahında kaybolur), renkli öğeler 0,6–1,6 mm
kabartma, yüzü yukarı düz basılır, arkası düz (3M VHB bant). Harfler gümüş (PLA Silk Silver) – örnekteki krom görünüm.
Kontroller: öğelerde 0,6 mm'den ince yer yok, öğeler rozetin içinde.

Çıktı : hoparlor_rozet/ornek_<ad>.png (ön, perspektif, hoparlörde), ornek_musteri.png
Kullanım: python3 scripts/hoparlor_rozet_ornek.py
"""
import math
import os
import sys

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_konsept as K  # noqa: E402
import hoparlor_rozet as H  # noqa: E402
from cift_tarafli_isimlik import render, rotation  # noqa: E402

BLACK, WHITE, RED = H.BLACK, H.WHITE, H.RED
SILVER = (196, 200, 206)
GRAY = (150, 150, 154)
KREM = (236, 228, 210)
H.AD.update({SILVER: "gümüş (Silk Silver)", GRAY: "gri", KREM: "krem"})


def dondur(cs, deg, cx=0.0, cy=0.0):
    return H.dondur(cs.translate((-cx, -cy)), deg).translate((cx, cy))


def elips(a, b, cx=0.0, cy=0.0, t0=0.0, t1=2 * math.pi, n=120, kapali=True):
    t = np.linspace(t0, t1, n)
    return np.c_[cx + a * np.cos(t), cy + b * np.sin(t)]


def poly(pts):
    return A.polygon([tuple(p) for p in pts])


def serit(pts, w):
    """Genişliği nokta nokta değişen şerit (w: dizi)."""
    pts = np.asarray(pts, float)
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    w = np.asarray(w)[:, None] / 2
    return m3.CrossSection([np.vstack([pts + n * w, (pts - n * w)[::-1]])], m3.FillRule.NonZero)


def kanat(x0, x1, y0, y1, wmax, tepe=0.35, us=1.4, n=80):
    """Swoosh kanadı: soldan sağa yükselen yay; ince başlar, tepe noktasında wmax, sağ uçta incelir."""
    u = np.linspace(0, 1, n)
    x = x0 + (x1 - x0) * u
    y = y0 + (y1 - y0) * u ** us
    w = np.where(u < tepe, 0.7 + (wmax - 0.7) * (u / tepe) ** 0.8, 0.5 + (wmax - 0.5) * ((1 - u) / (1 - tepe)) ** 1.3)
    return serit(np.c_[x, y], w)


KAYNAK = os.path.join(H.OUT, "kaynak", "mantar_ornek.png")      # kullanıcının gönderdiği örnek (122 × 126 px)
BOY_MM = 58.0                                                   # mantarın boyu (rozet hoparlörün ortasına)
# Temiz çizim: her biçim, örnek görselden okunan geçiş noktalarından (kaynak piksel) geçen kapalı düzgün eğri.
SAPKA = [(30.6, 70.0), (29.2, 60.0), (32.6, 49.0), (39.0, 41.4), (47.0, 37.0), (56.0, 36.2), (64.5, 38.6),
         (72.5, 42.0), (79.0, 46.0), (82.6, 50.6), (82.0, 54.4), (78.0, 53.4), (70.0, 51.2), (60.0, 51.6),
         (50.6, 54.4), (42.6, 58.8), (37.0, 64.4), (34.0, 70.6), (32.2, 72.4)]
ALT = [(31.5, 66.0), (40.0, 50.0), (60.0, 46.0), (79.0, 48.0), (80.4, 56.0), (79.0, 60.2), (70.0, 61.4),
       (60.0, 62.2), (54.0, 64.0), (50.4, 68.6), (48.0, 74.4), (43.0, 77.6), (37.0, 77.4), (32.8, 74.4)]
KAFA = [(56.5, 60.5), (63.0, 59.6), (70.0, 60.0), (73.4, 66.0), (75.0, 75.0), (75.4, 85.0), (73.6, 93.4),
        (67.4, 98.4), (60.4, 98.2), (53.4, 95.2), (49.4, 89.0), (50.0, 81.6), (52.2, 73.8), (54.6, 66.0)]
AGIZ = [(59.4, 77.8), (65.6, 77.4), (72.2, 76.6), (71.6, 82.2), (69.4, 86.8), (65.8, 89.4), (62.0, 88.6),
        (59.6, 84.6), (59.0, 80.6)]
# beyaz benekler: (x, y, yarı en, yarı boy, açı) – şapkanın kubbesinde, kenara doğru basık
BENEK = [(37.6, 44.6, 2.4, 1.9, 35), (34.0, 52.0, 1.5, 1.9, 60), (44.6, 39.8, 1.7, 1.3, 20),
         (55.4, 41.6, 3.6, 2.1, 5), (64.8, 40.4, 1.6, 1.2, -10), (71.0, 45.0, 2.6, 1.7, -25),
         (78.0, 49.4, 1.5, 1.3, -40), (48.6, 46.6, 2.0, 1.6, 10), (60.8, 47.0, 2.0, 1.3, -5),
         (40.6, 51.4, 1.6, 1.3, 30), (68.4, 49.0, 1.3, 0.9, -15), (53.0, 49.8, 1.2, 0.9, 0),
         (32.6, 60.6, 1.0, 1.5, 75)]
MERKEZ = (56.4, 67.4)                                           # kaynak piksel; rozetin ortası


def _egri(noktalar, n=240):
    """Geçiş noktalarından kapalı, düzgün (periyodik kübik) eğri."""
    from scipy.interpolate import splev, splprep
    p = np.asarray(noktalar, float)
    tck, _ = splprep([np.r_[p[:, 0], p[0, 0]], np.r_[p[:, 1], p[0, 1]]], s=0, per=1)
    x, y = splev(np.linspace(0, 1, n, endpoint=False), tck)
    return np.c_[x, y]


def _kapali(pts):
    return m3.CrossSection([np.asarray(pts)], m3.FillRule.NonZero)


def mantar():
    r = H.Rozet("ornek_mantar", "Gözlüklü mantar", "Örnekteki mantar, temiz çizim: kırmızı şapka, 13 beyaz benek, gri "
                "alt yüz; güneş gözlüklü, ağzı açık gülen krem baş. Rozet mantarın kendi biçiminde kesik.")
    s = BOY_MM / (98.4 - 36.2)                                  # mm / kaynak piksel

    def mm(pts):
        p = np.asarray(pts, float)
        return np.c_[(p[:, 0] - MERKEZ[0]) * s, -(p[:, 1] - MERKEZ[1]) * s]

    def kp(x, y):
        return mm([(x, y)])[0]

    sapka = _kapali(mm(_egri(SAPKA)))
    alt = _kapali(mm(_egri(ALT)))
    kafa = _kapali(mm(_egri(KAFA)))
    t = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    benek = A.union(*[H.dondur(_kapali(np.c_[a * s * np.cos(t), b * s * np.sin(t)]), -aci).translate(tuple(kp(x, y)))
                      for x, y, a, b, aci in BENEK]) ^ sapka.offset(-0.9, H.J)

    def cam(x, y, w, h, deg, p=3.2):                          # wayfarer: köşeleri yuvarlak, üstü daha düz
        c, sn = np.cos(t), np.sin(t)
        e = np.c_[w / 2 * np.sign(c) * np.abs(c) ** (2 / p), h / 2 * np.sign(sn) * np.abs(sn) ** (2 / p)]
        e[:, 1] = np.where(e[:, 1] > 0, e[:, 1] * 0.86, e[:, 1])
        return H.dondur(_kapali(e), deg).translate(tuple(kp(x, y)))
    # iki cam aynı boyda, aynı hizada, düz; köprü yatay (yamuk durmasın)
    gy, gw, gh = 68.8, 12.6 * s, 9.6 * s                      # yüzün ortasında, iki yana biraz taşar
    kopru = A.stroke([kp(62.4, gy - 2.0), kp(65.4, gy - 2.0)], 1.6 * s)
    gozluk = A.union(cam(57.0, gy, gw, gh, 0), cam(70.8, gy, gw, gh, 0), kopru)
    agiz = _kapali(mm(_egri(AGIZ)))
    ic = agiz.offset(-0.7, H.J)
    dis = A.rect(-30, kp(0, 79.2)[1], 30, 30) ^ ic                         # üstte diş bandı
    dil = _kapali(np.c_[3.6 * s * np.cos(t), 2.5 * s * np.sin(t)]).translate(tuple(kp(64.8, 86.2))) ^ ic
    # sıra: baş, gri alt yüz (başın tepesi altından çıkar), şapka, benekler, gözlük, ağız
    for cs, col, h in ((kafa, KREM, 1.0), (alt, GRAY, 0.6), (sapka, RED, 1.2), (benek, WHITE, 1.4),
                       (gozluk, BLACK, 1.6), (agiz, BLACK, 1.2), (dil, RED, 1.4), (dis, WHITE, 1.4)):
        r.ekle(cs, col, h)
    siluet = A.union(alt, kafa, sapka, gozluk)
    r.taban = siluet.offset(1.6, H.J).offset(-2.0, H.J).offset(2.0, H.J)    # 1,6 mm siyah kenar, girintiler dolu
    return r


# ---------------------------------------------------------------- araç (SOYLU OTO LASTİK minibüsü)
ARAC_EN = 100.0                         # mm; yazılar (bant, plaka) 3 mm'nin altına inmesin diye 100 mm
# fotoğraftan (597 × 457) 3 kat büyütülmüş piksel koordinatları; düz kenarlı, köşeleri yuvarlatılmış çokgenler
GOVDE = [(165, 75), (430, 42), (760, 38), (1100, 58), (1215, 125), (1300, 215), (1385, 330), (1462, 520),
         (1560, 680), (1625, 840), (1650, 960), (1652, 1185), (1628, 1240), (1300, 1268), (700, 1282), (632, 1236),
         (598, 1120), (588, 990), (562, 900), (520, 878), (482, 896), (458, 960), (444, 1052), (250, 905),
         (244, 850), (228, 790), (198, 756), (165, 762), (142, 800), (128, 840), (122, 690), (130, 460), (145, 250)]
ON_CAM = [(552, 250), (1280, 245), (1330, 330), (1395, 440), (1460, 548), (1440, 586), (1300, 602), (950, 602),
          (780, 584), (690, 556), (640, 510), (600, 420), (570, 330)]
YAN_CAM = [(415, 252), (500, 242), (545, 300), (560, 420), (548, 470), (505, 492), (445, 496), (430, 460)]
AYNA = [(395, 498), (520, 490), (526, 640), (492, 666), (402, 662)]
KAPUT_SIPER = [(730, 716), (900, 700), (1100, 690), (1300, 690), (1480, 680), (1566, 690), (1522, 732),
               (1300, 770), (1000, 792), (960, 808), (900, 782), (760, 742)]
FAR_SOL = [(640, 682), (660, 752), (702, 842), (860, 882), (906, 852), (906, 792), (872, 762), (762, 742)]
FAR_SAG = [(1506, 722), (1560, 692), (1592, 742), (1600, 830), (1546, 852), (1502, 822)]
IZGARA = [(946, 842), (1000, 782), (1430, 782), (1490, 822), (1506, 900), (1496, 982), (1440, 1002), (990, 1002),
          (950, 982), (940, 900)]
PLAKA = (1086, 1024, 1420, 1128)
BASAMAK = [(232, 905), (252, 888), (472, 1064), (456, 1086)]


def arac():
    r = H.Rozet("ornek_arac", "Soylu minibüs", "Fotoğraftaki minibüs, temiz çizim: beyaz gövde, siyah camlar ve ızgara, "
                "gümüş çubuklar ve farlar, ön camda SOYLU OTO LASTİK, plaka.")
    s = ARAC_EN / (1652 - 122)
    cx, cy = (1652 + 122) / 2, (38 + 1282) / 2

    def mm(pts):
        p = np.asarray(pts, float)
        return np.c_[(p[:, 0] - cx) * s, -(p[:, 1] - cy) * s]

    def sek(pts, rr=0.8):                                         # köşeleri yuvarlatılmış çokgen
        return _kapali(mm(pts)).offset(-rr, H.J).offset(rr, H.J)

    def kut(x0, y0, x1, y1, rr=0.6):
        return sek([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], rr)

    def elps(x, y, a, b, n=72):
        t = np.linspace(0, 2 * math.pi, n, endpoint=False)
        return _kapali(mm(np.c_[x + a * np.cos(t), y + b * np.sin(t)]))

    lastik = A.union(elps(548, 1080, 80, 178), elps(186, 868, 48, 118))
    jant = A.union(elps(552, 1080, 46, 118), elps(190, 868, 28, 78))
    govde = sek(GOVDE, 1.2)
    r.ekle(lastik, BLACK, 0.6)
    r.ekle(jant, SILVER, 0.9)
    r.ekle(govde, WHITE, 0.8)
    r.ekle(sek(BASAMAK, 0.3), SILVER, 1.0)
    r.ekle(sek(YAN_CAM, 0.8), BLACK, 1.0)
    # gövde hatları: ön yüz ile yan yüzün ayrımı, kapı aralığı
    cizgi = A.union(A.stroke(mm([(560, 300), (610, 520), (640, 690), (612, 860), (592, 990)]), 0.8),
                    A.stroke(mm([(405, 500), (418, 700), (452, 880)]), 0.7))
    r.ekle(cizgi, BLACK, 1.0)
    # yan yüzdeki yazı: SOYLU (siyah) ve kırmızı şeritte OTO LASTİK
    yan = H.yazi("SOYLU", 7.0, 0, 0, w=(400 - 200) * s, tracking=0.3, egik=0.2).translate(tuple(mm([(300, 250)])[0]))
    r.ekle(yan, BLACK, 1.2)
    r.ekle(kut(212, 336, 392, 372, 0.4), RED, 1.0)          # kırmızı şerit (yazı bu boyda basılamaz)
    on = sek(ON_CAM, 1.2)
    r.ekle(on, BLACK, 1.0)
    # ön camın üstündeki bant yazısı (beyaz), fotoğraftaki gibi eğik
    bant = H.yazi("SOYLU OTO LASTİK", 3.6, 0, 0, w=(1250 - 610) * s, tracking=0.25, egik=0.2)
    bant = bant.translate(tuple(mm([(944, 300)])[0]))
    r.ekle(bant, WHITE, 1.4)
    ayna = sek(AYNA, 0.8)
    r.ekle(ayna.offset(0.7, H.J), BLACK, 1.1)                                             # aynanın siyah kenarı
    r.ekle(ayna, WHITE, 1.3)
    r.ekle(A.union(kut(836, 624, 1080, 652), kut(1216, 614, 1414, 642)), BLACK, 1.0)          # kaput hava girişleri
    r.ekle(sek(KAPUT_SIPER, 0.8), BLACK, 1.2)
    r.ekle(A.union(sek(FAR_SOL, 1.0), sek(FAR_SAG, 0.8)), SILVER, 1.2)
    izg = sek(IZGARA, 1.6)
    r.ekle(izg, BLACK, 1.0)
    cub = A.union(*[kut(985, y - 9, 1462, y + 9, 0.3) for y in (818, 878, 952)],
                  *[kut(x - 9, 800, x + 9, 990, 0.3) for x in (1100, 1240, 1380)]) ^ izg.offset(-0.4, H.J)
    r.ekle(cub, SILVER, 1.4)
    r.ekle(kut(1050, 1134, 1416, 1170), BLACK, 1.0)                                          # tampon ızgarası
    r.ekle(kut(1136, 1204, 1366, 1226), BLACK, 1.0)
    r.ekle(A.union(kut(836, 1214, 1000, 1250), kut(1486, 1170, 1596, 1206)), SILVER, 1.2)      # gündüz farları
    r.ekle(A.union(elps(778, 1118, 32, 34), elps(1612, 1070, 24, 28)), SILVER, 1.2)           # sis farları
    x0, y0, x1, y1 = PLAKA
    r.ekle(kut(x0, y0, x1, y1, 0.4), BLACK, 1.2)
    r.ekle(kut(x0 + 10, y0 + 9, x1 - 10, y1 - 9, 0.3), WHITE, 1.3)
    py = mm([((x0 + x1) / 2, (y0 + y1) / 2)])[0]
    plaka = A.Font("BarlowCondensed-ExtraBold.ttf")
    cap = plaka.fit_cap("07 CFP 015", 4.0, (x1 - x0 - 50) * s, 0.3)
    r.ekle(plaka.text("07 CFP 015", cap, py[0], py[1], align="c", valign="m", tracking=0.3), BLACK, 1.5)
    siluet = A.union(govde, lastik, sek(BASAMAK, 0.3), ayna.offset(0.7, H.J))
    r.taban = siluet.offset(1.6, H.J).offset(-2.0, H.J).offset(2.0, H.J)
    return r


def onizle(r, path, k=14):
    """2B renkli önizleme (çözümlenmiş öğeler, rozet zemini siyah)."""
    from galeri_isik_anahtarlik import paint
    items = [(H.disk(H.R0), BLACK)] + [(cs, col) for cs, col, _ in r.cozumle()]
    paint(items, (230, 230, 232), k, pad=2).save(path)


def _temas(a, b, yon, esik, adim=0.08, en_cok=40.0):
    """b'yi yon (birim vektör) doğrultusunda a'ya doğru kaydırır; kesişim alanı esik mm²'ye ulaşınca durur. b başta
    a'dan uzakta olmalı. Döner: kaydırılmış b."""
    d = np.asarray(yon, float)
    for k in range(int(en_cok / adim)):
        bb = b.translate(tuple(d * k * adim))
        if (a ^ bb).area() >= esik:
            return bb
    raise ValueError("temas bulunamadı")


def _noktali(f, ch, cap, esik=1.0):
    """İ, Ö, Ü...: noktalar temiz kalır, yalnızca aşağı kayıp gövdeye hafifçe değer (tek parça)."""
    g = f.text(ch, cap, 0.0, 0.0, align="l", valign="m")
    parca = sorted(g.decompose(), key=lambda q: -q.area())
    if len(parca) == 1:
        return g
    govde = parca[0]
    for nokta in parca[1:]:
        govde = govde + _temas(govde, nokta, (0.0, -1.0), esik, adim=0.04)
    return govde


def yapisik_kelime(f, kelime, cap, esik=0.8, aralik=None):
    """Harfleri tek tek dizer: her harf bir öncekine değene (kesişim esik mm²) kadar sola kayar. aralik verilirse
    değdiği yerden o kadar geri açılır (harfler ayrı durur, okunaklı). Yatayda ortalı, büyük harf ortası y = 0."""
    out = None
    for ch in kelime:
        g = _noktali(f, ch, cap)
        if out is None:
            out, son = g, g
            continue
        g = g.translate((son.bounds()[2] + 3.0 - g.bounds()[0], 0.0))
        g = _temas(son, g, (-1.0, 0.0), esik if aralik is None else 0.01)
        if aralik is not None:
            g = g.translate((aralik, 0.0))
        out, son = out + g, g
    b = out.bounds()
    return out.translate((-(b[0] + b[2]) / 2, 0.0))


def alt_swoosh(kelime, ust_pay=1.6):
    """Kelimenin altına yapışık kırmızı swoosh: üst kenarı düz (bütün harflerin tabanına değer), altı solda kalın,
    sağa doğru incelir; altında ikinci küçük kanat."""
    b = kelime.bounds()
    x0, x1, ust = b[0] - 3.0, b[2] + 7.0, b[1] + ust_pay
    u = np.linspace(0.0, 1.0, 60)
    x = x0 + (x1 - x0) * u
    w = np.where(u < 0.3, 3.4 + 2.8 * (u / 0.3) ** 0.7, 1.2 + 5.0 * ((1 - u) / 0.7) ** 0.9)
    serit_ = A.polygon(list(zip(x, np.full_like(x, ust))) + list(zip(x[::-1], (ust - w)[::-1])))
    ikinci = kanat(x0 + 5.0, x0 + 0.55 * (x1 - x0), ust - 8.6, ust - 5.0, 3.6, tepe=0.45)
    return A.union(serit_, ikinci).offset(-0.3, H.J).offset(0.3, H.J)


def _ust_uste(ust, alt_, esik):
    """alt_'ı ust'ün altından yukarı kaydırıp değdirir."""
    alt_ = alt_.translate((0.0, ust.bounds()[1] - alt_.bounds()[3] - 2.0))
    return _temas(ust, alt_, (0.0, 1.0), esik)


def harf(ch):
    """Zeminsiz: gümüş eğik harf ve altına yapışık kırmızı swoosh, tek parça; üstü pahlı kabartma."""
    r = H.Rozet(f"ornek_{ch.lower()}", f"{ch} harfi", f"Gümüş, eğik, kalın {ch}; altında ona yapışık kırmızı çift kanatlı "
                "swoosh. Zemin yok, tek parça.")
    r.serbest = True
    f = A.Font("Archivo-ExpandedBold.ttf")
    h = H.yazi(ch, 31, 0.5, 6.5, font=f, egik=0.24)
    sw = A.union(kanat(-26.0, 25.0, -19.0, -10.4, 6.4), kanat(-17.0, 7.0, -23.0, -16.4, 4.4, tepe=0.45))
    sw = _ust_uste(h, sw, 4.0)
    r.ekle(sw, RED, 0.8)
    r.ekle(h, SILVER, 1.4)
    return r


def soylu():
    """Örnekteki orta rozet: SOYLU / OTO (kırmızı) / LASTİK üç satır, kalın eğik yazı, altında kırmızı swoosh; hepsi
    sağa doğru hafif yükselir. Zemin yok: harfler yan yana, satırlar üst üste birbirine yapışık, tek parça."""
    r = H.Rozet("ornek_soylu", "SOYLU OTO LASTİK", "Üç satır kalın eğik yazı: gümüş SOYLU ve LASTİK, kırmızı OTO; altında "
                "kırmızı swoosh. Zemin yok: harfler ve satırlar birbirine yapışık, tek parça.")
    r.serbest = True
    f = A.Font("Poppins-ExtraBoldItalic.ttf")
    aci, cap = 4.0, 11.0
    s1 = yapisik_kelime(f, "SOYLU", cap)
    s2 = _ust_uste(s1, yapisik_kelime(f, "OTO", cap), 1.2)
    s3 = _ust_uste(s2, yapisik_kelime(f, "LASTİK", cap, aralik=0.9), 1.2)   # LASTİK harfleri ayrı (K okunur)
    sw = alt_swoosh(s3)                                       # LASTİK'in harflerini alttan birleştirir
    hepsi = A.union(s1, s2, s3, sw)
    b = hepsi.bounds()
    k = min(1.0, 52.0 / (b[2] - b[0]))                        # en çok 52 mm en
    merk = (-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    yer = lambda cs: H.dondur(cs.translate(merk).scale((k, k)), aci)  # noqa: E731
    r.ekle(yer(sw), RED, 0.8)
    r.ekle(yer(s1), SILVER, 1.4)
    r.ekle(yer(s3), SILVER, 1.4)
    r.ekle(yer(s2), RED, 1.4)
    return r


ORNEKLER = [mantar, lambda: harf("Y"), lambda: harf("K"), soylu, arac]


def main():
    os.makedirs(H.OUT, exist_ok=True)
    hepsi = [fn() for fn in ORNEKLER]
    ust = []
    for i, r in enumerate(hepsi, 1):
        print(f"{r.key:16s} {'; '.join(r.kontrol()) or 'kontroller tamam'}")
        H.sayfa(r, i)
        ust.append(render(H.parcalar(r), 1000, rotation(0, 0), margin=0.0, flat=0.72))
    # müşteri sayfası: örneklerle yan yana
    W = 60 + 520 * len(hepsi)
    im = Image.new("RGB", (W, 1500), (14, 14, 16))
    dr = ImageDraw.Draw(im)
    dr.text((60, 40), "HOPARLÖR ROZETLERİ · ÖRNEKLERİN 3D BASKI HÂLİ", font=K.fnt(44), fill=(245, 245, 245))
    dr.text((62, 104), "Renkli kabartma, tek parça · ızgaranın ortasına çift taraflı bantla yapıştırılır",
            font=K.fnt(24), fill=(190, 190, 196))
    for k, (r, u) in enumerate(zip(hepsi, ust)):
        hp = H.hoparlor(u, 500)
        x = 52 + k * 520
        im.paste(hp, (x, 170))
        dr.text((x + 250 - dr.textlength(r.ad, font=K.fnt(30)) / 2, 690), r.ad, font=K.fnt(30), fill=(245, 245, 245))
        pr = A.fit_into(render(H.parcalar(r), 900, rotation(-20, -48), margin=0.02), 460, 420)
        K.paste_center(im, pr, (x + 20, 760, x + 480, 1200))
        renk = " · ".join(H.AD[c] for c in r.renkler())
        dr.text((x + 250 - dr.textlength(renk, font=K.fnt(19)) / 2, 1215), renk, font=K.fnt(19), fill=(170, 170, 176))
    foot = "Ölçü hoparlöre göre ayarlanır; harfler istenen harfle değiştirilebilir."
    dr.text((W / 2 - dr.textlength(foot, font=K.fnt(26)) / 2, 1400), foot, font=K.fnt(26), fill=(245, 245, 245))
    im.save(os.path.join(H.OUT, "ornek_musteri.png"))


if __name__ == "__main__":
    main()
