"""BOYDE Sevgililer Günü 2027: 16 kişiye özel ürün. Her uXX() çekim listesi döndürür (P, sahne, az, el, ...)."""
import calendar
import datetime
import json
import math

import segno

from kit import *  # noqa: F403
from kit import CrossSection, JoinType, Manifold, OpType, np

VERI = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "veri.json")))  # noqa: F405
AY = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def _c(P, **k):
    return dict(P=P, **k)


# ---------------------------------------------------------------- 01 isim ışığı

def isim_isigi(ad="Elif & Mert", boy=27, yan="beyaz", taban="ceviz", acik=True, tarih="14.02.2021"):
    m = yazi2(ad, boy, "el", kalin=0.9)
    b = m.bounds()
    m = m.translate((0, -b[1] - 3.0))
    w = b[2] - b[0]
    on = m.offset(-1.3, JoinType.Round, 2.0, 24)
    P = [p("Gövde", dik(cik(m, 22)).translate((0, 11, 15)), yan),
         p("Işıklı yüz", dik(cik(on, 1.6, 21.2)).translate((0, 11, 15)), "isik" if acik else "krem", "isik" if acik else "pla", 5.5),
         p("Taban", cik(kutu2(w + 16, 46, 9), 16, pah=2), taban)]
    t = sigdir(tarih, 4.6, "sans", w * 0.5, ara=0.9)
    P.append(p("Tarih", dik(t.extrude(0.7)).translate((0, -23, 8)), "krem"))
    return P


def u01():
    a = isim_isigi()
    b = isim_isigi("Zeynep", 30, "kirmizi", "siyah", tarih="seni seviyorum")
    return [_c(a, sahne="gece", az=-16, el=9), _c(isim_isigi(acik=False), sahne="krem", az=-24, el=16), _c(b, sahne="gece", az=18, el=12)]


# ---------------------------------------------------------------- 02 iki isim

def iki_isim(a="CEREN", b="KEREM", h=40, w=25, renk="bordo", taban="krem", tarih="18 · 06 · 2022", alt=True):
    n = max(len(a), len(b))
    a, b = a.ljust(n, "♥"), b.ljust(n, "♥")
    P = []

    def harf(c):
        q = kalp2(w * 0.92) if c == "♥" else yazi2(c, h, "blok")
        g = q.bounds()
        return q.translate((-(g[0] + g[2]) / 2, -(g[1] + g[3]) / 2)).scale((w * 0.93 / (g[2] - g[0]), h / (g[3] - g[1])))
    L = w * 3
    hep = []
    for i in range(n):
        x = (i - (n - 1) / 2) * w * math.sqrt(2)
        A = dik(harf(a[i]).extrude(L).translate((0, 0, -L / 2))).rotate((0, 0, -45))
        B = dik(harf(b[i]).extrude(L).translate((0, 0, -L / 2))).rotate((0, 0, 45))
        hep.append((A ^ B).translate((x, 0, h / 2 + 9.6)))
    m = Manifold.batch_boolean(hep, OpType.Add)
    for q in m.decompose():
        if q.bounding_box()[2] > 10.5:
            raise ValueError(f"{a}/{b}: tabana değmeyen parça")
    P.append(p("Harfler", m, renk))
    W = n * w * math.sqrt(2) + 6
    P.append(p("Taban", cik(kutu2(W, 42, 8), 10, pah=1.6), taban))
    if alt:
        P.append(p("Tarih", dik(yazi2(tarih, 4.4, "sans", ara=0.7).extrude(0.7)).translate((0, -21, 4.6)), renk))
    return P


def u02():
    a = iki_isim()
    k = iki_isim("DEFNE", "BURAK", renk="siyah", taban="gul", tarih="14 · 02 · 2024")
    return [_c(a, sahne="gul", az=-34, el=14), _c(a, sahne="gul", az=-45, el=3, bosluk=1.16), _c(a, sahne="gul", az=45, el=3, bosluk=1.16), _c(k, sahne="krem", az=14, el=20)]


# ---------------------------------------------------------------- 03 fotoğraflı lamba

def _sahne_resmi():
    """Örnek fotoğraf yerine çizim: gün batımında el ele bir çift (gerçek kişi değildir)."""
    from PIL import Image, ImageDraw, ImageFilter
    yol = "/tmp/boyde_sevgili_foto.png"
    W, H = 900, 1200
    y, x = np.mgrid[0:H, 0:W]
    g = 0.50 + 0.38 * np.exp(-((y - 760) / 330.0) ** 2)
    r = np.hypot(x - 520, y - 610)
    g = g + 0.35 * np.exp(-(r / 260.0) ** 2)
    rs = np.random.RandomState(4)
    bulut = np.zeros((H, W))
    for _ in range(46):
        cx, cy, a, b = rs.uniform(0, W), rs.uniform(60, 560), rs.uniform(70, 210), rs.uniform(7, 22)
        bulut += rs.uniform(0.03, 0.1) * np.exp(-((x - cx) / a) ** 2 - ((y - cy) / b) ** 2)
    g = np.clip(g + bulut, 0, 1)
    im = Image.fromarray((g * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse((520 - 128, 610 - 128, 520 + 128, 610 + 128), fill=255)
    for k, (yy, ton, gen, f) in enumerate(((800, 150, 42, 1.3), (870, 112, 30, 2.1), (930, 74, 20, 2.9))):
        d.polygon([(0, H)] + [(i, yy + gen * math.sin(i / W * math.pi * f + k * 1.7)) for i in range(0, W + 10, 10)] + [(W, H)], fill=ton)
    im = im.filter(ImageFilter.GaussianBlur(2.0))
    # arkadan, yan yana oturan iki kişi: omuzlar kadrajın altında, başlar birbirine yaslı
    K = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(K)

    def el(cx, cy, a, b, don=0.0):
        t = np.linspace(0, 2 * math.pi, 90)
        u, v = a * np.cos(t), b * np.sin(t)
        q = math.radians(don)
        d.polygon([(2 * (cx + x * math.cos(q) - z * math.sin(q)), 2 * (cy + x * math.sin(q) + z * math.cos(q))) for x, z in zip(u, v)], fill=255)

    def cok(*n):
        d.polygon([(2 * a, 2 * b) for a, b in n], fill=255)
    el(585, 742, 74, 92, -8)                                       # o: baş, boyun, omuz
    el(583, 704, 79, 66, -8)
    cok((545, 800), (632, 800), (650, 905), (530, 905))
    el(610, 1120, 196, 250)
    el(395, 790, 68, 84, 15)                                       # diğeri: uzun saç
    cok((328, 780), (466, 776), (470, 900), (462, 1040), (322, 1040), (322, 900))
    el(372, 1180, 176, 222)
    K = K.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6))
    kn = np.asarray(K, float) / 255
    dis = np.asarray(K.filter(ImageFilter.GaussianBlur(9)), float) / 255
    A = np.asarray(im, float)
    A = A * (1 - kn) + kn * (6 + 60 * (1 - dis) ** 1.6)            # kenarlarda gün ışığı
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(yol)
    return yol


def litofan(W=92, H=122, acik=True, egri=70.0):
    from PIL import Image
    yol = _sahne_resmi()
    n, m = 260, 340
    g = np.asarray(Image.open(yol).convert("L").resize((n, m), Image.LANCZOS), float)[::-1] / 255
    kal = 0.8 + 2.4 * (1 - g)
    u = np.linspace(-0.5, 0.5, n)
    a = u * W / egri
    X, Y = egri * np.sin(a), egri * (1 - np.cos(a))
    z = np.linspace(0, H, m)
    on = np.stack([np.broadcast_to(X, (m, n)) - 0 * kal, np.broadcast_to(Y, (m, n)) - kal, np.broadcast_to(z[:, None], (m, n))], -1)
    ark = np.stack([np.broadcast_to(X, (m, n)), np.broadcast_to(Y, (m, n)), np.broadcast_to(z[:, None], (m, n))], -1)
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij")
    k = (i * n + j).ravel()
    U = np.vstack([np.c_[k, k + 1, k + n], np.c_[k + 1, k + n + 1, k + n]])
    N = n * m
    V = np.vstack([on.reshape(-1, 3), ark.reshape(-1, 3)])
    kn = list(range(n)) + [q * n + n - 1 for q in range(1, m)] + [(m - 1) * n + q for q in range(n - 2, -1, -1)] + [q * n for q in range(m - 2, 0, -1)]
    Y2 = [f for s, t in zip(kn, kn[1:] + kn[:1]) for f in ((s, s + N, t), (t, s + N, t + N))]
    uv = np.stack(np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)), -1).reshape(-1, 2)
    return Parca("Işıkta foto", V, np.vstack([U, U[:, ::-1] + N, Y2]), "beyaz", "foto" if acik else "pla", np.vstack([uv, uv]), yol, 3.2)  # noqa: F405


def foto_lamba(acik=True, taban="ceviz", yazi="Elif & Mert", alt="Ağva, 2023"):
    L = litofan(acik=acik)
    P = [L.tasi(T(0, -7, 16))]  # noqa: F405
    u = np.linspace(-0.5, 0.5, 40) * (92 + 5) / 70
    yay = [(70 * math.sin(q), 70 * (1 - math.cos(q)) - 7 - 1.0) for q in u]
    raf = cizgi2(yay, 6.5)  # noqa: F405
    g = kutu2(116, 56, 12)
    P.append(p("Taban", cik(g, 15, pah=2.2), taban))
    P.append(p("Yuva", cik(raf, 5, 14), "siyah"))
    P.append(p("İsim", dik(yazi2(yazi, 5.4, "zarif").extrude(0.7)).translate((0, -28, 8.6)), "krem"))
    for s in (-1, 1):
        q = cizgi2([(s * 50.5, 9.0 + 0), (s * 50.5, 9.1)], 5)  # noqa: F405
        P.append(p("Yan çıta", cik(q, 124, 15, pah=1.0), taban))
    return P


def u03():
    return [_c(foto_lamba(), sahne="gece", az=-12, el=8), _c(foto_lamba(False), sahne="krem", az=-26, el=12), _c(foto_lamba(True, "siyah"), sahne="gece", az=24, el=14, odak=((-48, -30, 30), (48, 12, 112)))]


# ---------------------------------------------------------------- 04 yıldız haritası

def _gok(tarih=(2021, 2, 14, 18, 0), lat=41.01, lon=28.98):
    """UTC tarih ve konum için ufuk üstündeki yıldızlar: kutupsal izdüşüm (yarıçap 1), doğu solda."""
    d = datetime.datetime(*tarih)
    jd = d.toordinal() + 1721424.5 + (d.hour + d.minute / 60) / 24
    gmst = (280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360
    lst = math.radians(gmst + lon)
    fi = math.radians(lat)

    def iz(ra, de):
        ha, de = lst - math.radians(ra), math.radians(de)
        sh = math.sin(fi) * math.sin(de) + math.cos(fi) * math.cos(de) * math.cos(ha)
        h = math.asin(max(-1, min(1, sh)))
        az = math.atan2(-math.cos(de) * math.sin(ha), math.sin(de) * math.cos(fi) - math.cos(de) * math.sin(fi) * math.cos(ha))
        r = math.tan((math.pi / 2 - h) / 2)
        return (-r * math.sin(az), r * math.cos(az), h)
    return [(*iz(a, b)[:2], float(m)) for a, b, m in VERI["yildiz"] if float(m) < 4.4 and iz(a, b)[2] > 0.06], [[iz(*q) for q in s] for s in VERI["cizgi"]]


def yildiz_haritasi(acik=True, ust="O gece, İstanbul", alt="14 Şubat 2021 · 21.00", ad="Elif & Mert", renk="gece"):
    Rg, W, H = 62, 150, 200
    Y, C = _gok()
    cy = 24
    yi = [CrossSection.circle(max(0.42, 1.75 - 0.33 * m), 14).translate((x * Rg, y * Rg + cy)) for x, y, m in Y if math.hypot(x, y) < 0.965]
    yi = CrossSection.batch_boolean(yi, OpType.Add)
    ci = []
    for s in C:
        for a, b in zip(s[:-1], s[1:]):
            if a[2] > 0.06 and b[2] > 0.06 and math.hypot(*a[:2]) < 0.96 and math.hypot(*b[:2]) < 0.96:
                ci.append(CrossSection.hull(CrossSection.circle(0.28, 8).translate((a[0] * Rg, a[1] * Rg + cy)) + CrossSection.circle(0.28, 8).translate((b[0] * Rg, b[1] * Rg + cy))))
    ci = CrossSection.batch_boolean(ci, OpType.Add) - yi.offset(0.5)
    cer = daire(Rg + 2.2).translate((0, cy)) - daire(Rg + 0.9).translate((0, cy))
    g = kutu2(W, H, 6)
    yaz = yazi2(ad, 9.5, "zarif").translate((0, -57)) + yazi2(ust, 4.0, "sans", ara=0.5).translate((0, -73)) + yazi2(alt, 3.5, "sans", ara=0.4).translate((0, -82))
    L = [p("Pano", g.extrude(5), renk), p("Çerçeve", cik(g - kutu2(W - 7, H - 7, 4), 10, pah=1), "siyah" if renk == "gece" else renk), p("Çizgiler", cik(ci, 0.5, 5), "gul" if renk != "gece" else "gri"),
         p("Halka", cik(cer, 0.7, 5), "krem"), p("Yıldızlar", cik(yi, 0.7, 5), "isik" if acik else "beyaz", "isik" if acik else "pla", 4.5), p("Yazı", cik(yaz, 0.8, 5), "krem")]
    L = tasi(L, R("x", 82))  # noqa: F405
    L = otur(L)  # noqa: F405
    ay = p("Ayak", cik(kutu2(60, 52, 6), 5, pah=1), "siyah").tasi(T(0, 26, 0))  # noqa: F405
    return L + [ay]


def u04():
    return [_c(yildiz_haritasi(), sahne="gece", az=-14, el=7), _c(yildiz_haritasi(), sahne="gece", az=-6, el=10, odak=((-44, -4, 92), (44, 24, 168))), _c(yildiz_haritasi(False, renk="bordo", ad="Ada & Kaan"), sahne="krem", az=20, el=9)]


# ---------------------------------------------------------------- 05 gizli bölmeli kalp kutu

def kalp_kutu(renk="bordo", ic="krem", ad="Elif & Mert", tarih="14.02.2027", kapak=0.0, yan=None, mesaj="Benimle evlenir misin?"):
    W, H = 110, 40
    K = kalp2(W)
    g = cik(K, H) - cik(K.offset(-3.0, JoinType.Round, 2, 48), H, 4) + cik(K.offset(-2.6, JoinType.Round, 2, 48) - K.offset(-4.2, JoinType.Round, 2, 48), H + 3)
    P = [p("Kutu", g, renk)]
    ta = K.offset(-4.6, JoinType.Round, 2, 48)
    P.append(p("İç tepsi", cik(ta, 14, 4.2) - cik(kutu2(30, 28, 8).translate((0, -12)), 20, 8), ic))
    y = CrossSection()
    for i, s in enumerate((mesaj,)):
        y = y + sigdir(s, 6.4, "zarif", 74).translate((0, 14 - 9 * i))
    P.append(p("Mesaj", cik(y, 0.6, 18.2), renk))
    k = cik(K.offset(0.4, JoinType.Round, 2, 48), 9, pah=3.2) - cik(K.offset(-2.2, JoinType.Round, 2, 48), 4, -0.1)
    n = [p("Kapak", k, renk), p("İsimler", cik(sigdir(ad, 11, "zarif", 70).translate((0, 6)), 0.9, 9), ic), p("Tarih", cik(yazi2(tarih, 4.2, "sans", ara=0.8).translate((0, -9)), 0.9, 9), ic)]
    if yan is None:
        P += tasi(n, T(0, 0, H + kapak))  # noqa: F405
    else:
        P += tasi(n, *yan)  # noqa: F405
    return P


def yuzuk(x=0, y=0, z=0, a=0, tas=True):
    t = np.linspace(0, 2 * math.pi, 97)
    V, Fa = tup(np.c_[9 * np.cos(t), 0 * t, 9 * np.sin(t)], 0.95, 16)  # noqa: F405
    P = [Parca("Yüzük", V, Fa, "altin", "metal")]  # noqa: F405
    if tas:
        m = CrossSection.circle(2.6, 8).extrude(1.0, 0, 0, (0.6, 0.6)) + CrossSection.circle(0.2, 8).extrude(2.2, 0, 0, (13, 13)).translate((0, 0, -2.2))
        P.append(p("Taş", m.translate((0, 0, 12.2)), "beyaz", "cam"))
    return tasi(P, T(x, y, z), R("z", a))  # noqa: F405


def u05():
    ac = kalp_kutu(yan=(T(92, -18, 0), R("z", -20)))  # noqa: F405
    return [_c(kalp_kutu(), sahne="gul", az=-16, el=36), _c(ac + yuzuk(0, -12, 17.5, 25), sahne="gul", az=-8, el=58), _c(ac + yuzuk(0, -12, 17.5, 25), sahne="gul", az=-10, el=60, odak=((-42, -38, 10), (42, 26, 30)))]


# ---------------------------------------------------------------- 06 solmayan gül

def gul_basi(c=34.0):
    nx, nt = 26, 900
    t = np.linspace(0.4 * math.pi, 15 * math.pi, nt)
    x = np.linspace(0.02, 1, nx)
    X_, Th = np.meshgrid(x, t, indexing="ij")
    fi = (math.pi / 2) * np.exp(-Th / (8 * math.pi))
    X = 1 - 0.5 * ((5 / 4) * (1 - np.mod(3.6 * Th, 2 * math.pi) / math.pi) ** 2 - 1 / 4) ** 2
    y = 1.95653 * X_ ** 2 * (1.27689 * X_ - 1) ** 2 * np.sin(fi)
    r = X * (X_ * np.sin(fi) + y * np.cos(fi))
    return np.stack([c * r * np.sin(Th), c * r * np.cos(Th), c * X * (X_ * np.cos(fi) - y * np.sin(fi))], -1)


def yaprak(L=34, w=17, kiv=0.35):
    u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 17), indexing="ij")
    g = w / 2 * np.sin(math.pi * np.clip(u, 0.01, 0.995) ** 0.8) ** 0.85 * (1 + 0.04 * np.sin(u * 60))
    return np.stack([L * u, v * g, 5.0 * np.abs(v) * np.sin(math.pi * u) - kiv * L * u ** 2 + 0.18 * L * u], -1)


def gul(renk="kirmizi", boy=128, bas=33.0, egim=0.0):
    V, Fa = kabuk(gul_basi(bas), 0.9)  # noqa: F405
    P = tasi([Parca("Gül", V, Fa, renk)], T(0, 0, boy))  # noqa: F405
    s = np.linspace(0, 1, 30)
    sap = np.c_[2.5 * np.sin(s * 3.1), 1.5 * np.sin(s * 2.2), boy * s]
    sap = sap - np.outer(s, sap[-1] - [0, 0, boy])
    V, Fa = tup(sap, 2.3)  # noqa: F405
    P.append(Parca("Sap", V, Fa, "yesil"))  # noqa: F405
    for k in range(5):
        V, Fa = kabuk(yaprak(21, 8, 0.1), 0.8)  # noqa: F405
        P += tasi([Parca("Çanak", V, Fa, "yesil")], T(0, 0, boy - 1), R("z", 72 * k), R("y", 10))  # noqa: F405
    for z, a in ((boy * 0.42, 20), (boy * 0.60, 195)):
        V, Fa = kabuk(yaprak(44, 24), 0.9)  # noqa: F405
        P += tasi([Parca("Yaprak", V, Fa, "yesil")], T(0, 0, z), R("z", a), R("y", -32))  # noqa: F405
    return P


def gul_taban(ad="Elif", alt="solmasın diye", renk="siyah"):
    return [p("Taban", cik(daire(36), 13, pah=2), renk)] + [p("Plaka", dik(kutu2(50, 11, 2.5).extrude(4)).translate((0, -33.0, 7.6)), renk), p("İsim", dik(sigdir(ad, 5.6, "zarif", 44).extrude(0.8)).translate((0, -37, 7.6)), "krem")]


def u06():
    a = tasi(gul(), T(0, 0, 10)) + gul_taban("Elif & Mert")  # noqa: F405
    b = tasi(gul("pudra", 112, 30), T(0, 0, 10)) + gul_taban("Zeynep", renk="ceviz")  # noqa: F405
    c = tasi(gul("siyah", 128, 31), T(0, 0, 10)) + gul_taban("Ceren", renk="bordo")  # noqa: F405
    return [_c(a, sahne="krem", az=-12, el=14), _c(a, sahne="krem", az=-20, el=34, odak=((-32, -32, 126), (32, 32, 176))), _c(diz((b, -44, 0), (c, 46, 12)), sahne="gul", az=-6, el=12)]  # noqa: F405


# ---------------------------------------------------------------- 07 lale buketi

def lale(renk, boy=150, c=17.0, a=0, yat=0):
    from scipy.interpolate import PchipInterpolator
    pr = PchipInterpolator([0, 0.08, 0.25, 0.5, 0.78, 1], [0.12, 0.52, 0.93, 1.0, 0.80, 0.52])
    P = []
    for kat, (ol, of) in enumerate(((0.90, 0), (1.0, 60))):
        for k in range(3):
            u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 21), indexing="ij")
            gen = math.radians(66) * np.sqrt(np.clip(1 - np.clip((u - 0.45) / 0.55, 0, 1) ** 2.3, 0.0004, 1))
            r = c * ol * pr(u) * (1 + 0.07 * (1 - v * v) * u)
            f = math.radians(of + 120 * k) + v * gen
            G = np.stack([r * np.cos(f), r * np.sin(f), c * 2.55 * u], -1)
            V, Fa = kabuk(G[:, ::-1], 1.0)  # noqa: F405
            P.append(Parca("Taç yaprak", V, Fa, renk))  # noqa: F405
    P = tasi(P, T(0, 0, boy))  # noqa: F405
    V, Fa = tup(np.c_[np.zeros(20), np.zeros(20), np.linspace(0, boy + 1, 20)], 2.4)  # noqa: F405
    P.append(Parca("Sap", V, Fa, "yesil"))  # noqa: F405
    u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 13), indexing="ij")
    w = 11 * np.sin(math.pi * (0.12 + 0.88 * u)) ** 0.8
    G = np.stack([v * w, 3 + 14 * u ** 1.8 - 3.5 * (1 - v * v), boy * (0.50 + 0.42 * u)], -1)
    V, Fa = kabuk(G, 1.0)  # noqa: F405
    P.append(Parca("Yaprak", V, Fa, "yesil"))  # noqa: F405
    return tasi(P, R("z", a), R("y", yat))  # noqa: F405


def vazo(ad="Elif", renk="krem", yr="bordo", h=92, r=27):
    yl = CrossSection([[((r + 1.5 * math.cos(9 * t)) * math.cos(t), (r + 1.5 * math.cos(9 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 361)[:-1]]])
    g = yl.extrude(h, 70, 80, (0.86, 0.86)) - yl.offset(-2.2, JoinType.Round, 2, 24).extrude(h, 70, 80, (0.86, 0.86)).translate((0, 0, 2.5))
    P = [p("Vazo", g, renk), p("Ayak", cik(daire(r + 4), 9, pah=1.5), yr)]
    et = [p("Etiket", dik(cik(kutu2(44, 17, 4), 3, pah=0.6)).translate((0, -r - 0.6, 34)), yr), p("İsim", dik(sigdir(ad, 6.4, "zarif", 36).extrude(0.8)).translate((0, -r - 3.6, 34)), "krem")]
    return P + et


def buket(renkler=("kirmizi", "gul", "pudra"), **k):
    P = vazo(**k)
    yer = ((0, 0, 168, 8, 0, 0), (-7, 3, 146, 130, -11, 0), (7, 2, 150, 250, 11, 0), (-2, 9, 158, 60, -4, 9), (3, -6, 138, 300, 4, -9))
    for i, (x, y, b, a, yat, on) in enumerate(yer[:5]):
        P += tasi(lale(renkler[i % len(renkler)], b, 16.0, a), T(x, y, 4), R("y", yat), R("x", on))  # noqa: F405
    return P


def u07():
    a = buket(ad="Elif'e")
    b = buket(("beyaz", "pudra"), ad="Annem", renk="gul", yr="bordo")
    return [_c(a, sahne="pudra", az=-10, el=12), _c(a, sahne="pudra", az=-20, el=22, odak=((-44, -36, 148), (44, 36, 214))), _c(b, sahne="krem", az=16, el=14)]


# ---------------------------------------------------------------- 08 yarım kalp anahtarlık

def yarim_kalp(a="E", b="M", r1="bordo", r2="krem", ayr=0.0, tarih="14.02.21", halkali=True):
    K = kalp2(50).offset(0.6, JoinType.Round, 2, 48)
    dil = daire(4.6).translate((3.6, -2)) + kutu2(8, 4.4).translate((-1, -2))
    sol = (CrossSection.square((60, 90)).translate((-60, -45)) + dil) ^ K
    sag = K - sol.offset(0.25, JoinType.Round, 2, 24)
    sol = K ^ (CrossSection.square((60, 90)).translate((-60.0, -45)) + dil)
    P = []
    for cs, harf, x, c, c2, s in ((sol, a, -12.5, r1, r2, -1), (sag, b, 14.5, r2, r1, 1)):
        ku = (daire(4.4) + kutu2(6, 9).translate((-s * 1, -5))).translate((s * 15.5, 24.5))
        g = cik(cs + ku, 6, pah=1.1) - cik(daire(2.3).translate((s * 15.5, 25.0)), 9, -1)
        q = [p("Yarım kalp", g, c), p("Harf", cik(yazi2(harf, 10.5, "serif").translate((x, 7)), 0.8, 6), c2)]
        if s > 0:
            q.append(p("Tarih", cik(yazi2(tarih[:5], 2.7, "mini").translate((8.6, -12.8)), 0.8, 6), c2))
        else:
            q.append(p("Kalp", cik(kalp2(4.6).translate((-9, -12.0)), 0.8, 6), c2))
        P += tasi(q, T(s * ayr / 2, 0, 0))  # noqa: F405
        if halkali:
            P += tasi(halka(0, 0, 0, 11, 1.8), T(s * (15.5 + ayr / 2), 34.2, 3.2), R("z", 90 - s * 8), R("y", 0), R("x", 0), R("z", -90), R("x", 78))  # noqa: F405
    return P


def u08():
    return [_c(yarim_kalp(ayr=9), sahne="gul", az=-10, el=56), _c(yarim_kalp(halkali=True), sahne="gul", az=-8, el=62), _c(yarim_kalp("A", "K", "siyah", "kirmizi", 8), sahne="krem", az=12, el=54)]


# ---------------------------------------------------------------- 09 bizim şarkımız (plak)

def qr2(metin, gen):
    q = segno.make(metin, error="m", micro=False)
    M = [list(r) for r in q.matrix]
    n = len(M)
    k = gen / n
    return CrossSection.batch_boolean([CrossSection.square((k + 0.02, k + 0.02)).translate((j * k - gen / 2, gen / 2 - (i + 1) * k)) for i in range(n) for j in range(n) if M[i][j]], OpType.Add), n


def plak(renk="siyah", et="bordo", sarki="İlk Dansımız", ad="Elif & Mert", kilif="krem", yz="bordo", don=0):
    D = daire(56)
    g = D.extrude(3.4) - Manifold.batch_boolean([(daire(r + 0.28) - daire(r - 0.28)).extrude(1).translate((0, 0, 3.0)) for r in np.arange(24, 54, 1.5)], OpType.Add)
    et_ = daire(20)
    pl = [p("Plak", g - daire(3).extrude(9).translate((0, 0, -1)), renk), p("Göbek", cik(et_ - daire(3), 0.6, 3.4), et),
          p("Göbek yazı", cik(sigdir(ad, 4.4, "zarif", 30).translate((0, 8.6)) + yazi2("14.02.2021", 2.5, "sans", ara=0.3).translate((0, -9.5)), 0.5, 4.0), "krem" if et != "krem" else "bordo")]
    pl = tasi(pl, R("z", don))  # noqa: F405
    W, H = 120, 120
    kl = [p("Kılıf", cik(kutu2(W, H, 3), 5, pah=0.8), kilif)]
    kl.append(p("Başlık", cik(sigdir(sarki, 9.5, "zarif", 92).translate((0, 37)), 0.7, 5), yz))
    kl.append(p("Alt", cik(yazi2("bizim şarkımız", 3.6, "sans", ara=0.8).translate((0, 22)), 0.7, 5), yz))
    q, n = qr2("https://www.shopier.com/boyde", 46)
    koyu = kilif not in ("krem", "beyaz", "pudra")                 # karekod hep açık zemine koyu basılır: ters renk okunmuyor
    if koyu:
        kl.append(p("Karekod zemini", cik(kutu2(56, 56, 3).translate((0, -10)), 0.8, 5), "krem"))
    kl.append(p("Karekod", cik(q.translate((0, -10)), 0.7, 5.8 if koyu else 5), "siyah"))
    cz = cizgi2([(-44, -47), (44, -47)], 1.3) + daire(2.6).translate((-8, -47))  # noqa: F405
    kl.append(p("Çalma çizgisi", cik(cz, 0.7, 5), yz))
    P = tasi(kl, T(-16, 0, 72), R("x", 80)) + tasi(pl, T(66, 11, 72), R("x", 80))  # noqa: F405
    t = p("Ayak", cik(kutu2(176, 44, 8), 11, pah=1.8).translate((16, 6, 2.0)), "ceviz")
    return P + [t]


def u09():
    return [_c(plak(), sahne="pudra", az=-14, el=9), _c(plak(), sahne="pudra", az=10, el=8, odak=((30, -4, 18), (124, 22, 130))), _c(plak("kirmizi", "krem", "Yine Sen", "Ada & Kaan", "siyah", "krem"), sahne="krem", az=18, el=10)]


# ---------------------------------------------------------------- 10 uzakta yakın

def mesafe(a=("İstanbul", 28.98, 41.01), b=("Van", 43.38, 38.50), pano="gece", kara="krem", adlar="Elif & Mert"):
    def km():
        f1, f2, dl = math.radians(a[2]), math.radians(b[2]), math.radians(b[1] - a[1])
        return round(6371 * math.acos(math.sin(f1) * math.sin(f2) + math.cos(f1) * math.cos(f2) * math.cos(dl)))
    W, H = 210, 138
    k = 11.0

    def pr(lo, la):
        return (lo - 35.3) * k * math.cos(math.radians(39)) * 1.06, (la - 39.05) * k * 1.06 + 17
    tr = CrossSection.batch_boolean([CrossSection.non_zero([pr(*q) for q in s]) for s in VERI["turkiye"]], OpType.Add).offset(0.35, JoinType.Round, 2, 8).simplify(0.05)
    pa, pb = np.array(pr(a[1], a[2])), np.array(pr(b[1], b[2]))
    t = np.linspace(0, 1, 120)
    yay = np.outer(1 - t, pa) + np.outer(t, pb) + np.outer(np.sin(t * math.pi) * 24, [0, 1])
    bo = np.cumsum(np.r_[0, np.linalg.norm(np.diff(yay, axis=0), axis=1)])
    nk = CrossSection.batch_boolean([CrossSection.circle(0.85, 14).translate((float(np.interp(s, bo, yay[:, 0])), float(np.interp(s, bo, yay[:, 1])))) for s in np.arange(7, bo[-1] - 5, 3.9)], OpType.Add)
    g = kutu2(W, H, 7)
    kl = kalp2(8.5).translate(tuple(pa)) + kalp2(8.5).translate(tuple(pb))
    sh = CrossSection()
    for (s_, lo, _), q in ((a, pa), (b, pb)):                     # kıyı şehirlerinin adı karaya doğru yazılır
        sh = sh + (yazi2(s_, 3.5, "mini", hiza="s").translate((q[0] + (1.5 if lo > 28 else 4.5), q[1] - 9.5)) if lo < 30 else yazi2(s_, 3.5, "mini").translate((q[0], q[1] - 9)))
    yz = yazi2(f"{km():,} km".replace(",", "."), 12.5, "serif").translate((0, -41)) + yazi2("aramızdaki tek şey yol", 4.0, "sans", ara=0.5).translate((0, -56))
    L = [p("Pano", cik(g, 6, pah=1.2), pano), p("Türkiye", cik(tr - sh.offset(0.0), 2, 6, pah=0.5), kara), p("Yol", cik(nk, 3.0, 6), "kirmizi"), p("Kalpler", cik(kl, 4.6, 6, pah=1), "kirmizi"),
         p("Şehirler", cik(sh, 2.3, 6), pano), p("Yazı", cik(yz, 0.9, 6), kara)]
    L = otur(tasi(L, R("x", 79)))  # noqa: F405
    return L + [p("Ayak", cik(kutu2(120, 40, 6), 6, pah=1).translate((0, 17, 0)), "siyah")]


def u10():
    return [_c(mesafe(), sahne="krem", az=-14, el=10), _c(mesafe(), sahne="krem", az=-8, el=14, odak=((-76, -4, 60), (10, 26, 130))), _c(mesafe(("Ankara", 32.85, 39.93), ("İzmir", 27.14, 38.42), "bordo", "pudra"), sahne="pudra", az=18, el=10)]


# ---------------------------------------------------------------- 11 o ay (takvim)

def takvim(y=2022, a=6, g=18, pano="krem", yz="siyah", vur="kirmizi", alt="her şeyin başladığı gün", adlar="Ceren & Kerem"):
    W, H = 128, 150
    L = [p("Pano", cik(kutu2(W, H, 7), 7, pah=1.4), pano)]
    bas = yazi2(AY[a - 1], 14, "zarif", hiza="s").translate((-52, 54)) + yazi2(str(y), 8, "sans", hiza="r").translate((52, 52))
    gun = CrossSection()
    dx, dy = 104 / 7, 13.6
    for i, s in enumerate("Pt Sa Ça Pe Cu Ct Pz".split()):
        gun = gun + yazi2(s, 2.9, "mini").translate((-52 + dx * (i + 0.5), 35))
    r0, ka = 23, None
    for h, hf in enumerate(calendar.Calendar(0).monthdayscalendar(y, a)):
        for i, d in enumerate(hf):
            if d:
                x, yy = -52 + dx * (i + 0.5), r0 - dy * h
                if d == g:
                    ka = kalp2(15.5).translate((x, yy - 0.5))
                    kn = yazi2(str(d), 4.3, "mini").translate((x, yy + 0.4))
                else:
                    gun = gun + yazi2(str(d), 4.3, "sans").translate((x, yy))
    L += [p("Ay", cik(bas, 0.9, 7), vur), p("Günler", cik(gun, 0.8, 7), yz), p("O gün", cik(ka, 2.6, 7, pah=0.8), vur), p("Gün", cik(kn, 0.7, 9.6), pano if pano != "siyah" else "krem"),
          p("Not", cik(yazi2(alt, 3.9, "sans", ara=0.3).translate((0, -64.5)), 0.8, 7), yz)]
    L = otur(tasi(L, R("x", 78)))  # noqa: F405
    return L + [p("Ayak", cik(kutu2(84, 46, 6), 7, pah=1.2).translate((0, 20, 0)), vur)]


def u11():
    return [_c(takvim(), sahne="gul", az=-14, el=10), _c(takvim(), sahne="gul", az=-10, el=16, odak=((0, -4, 50), (62, 30, 106))), _c(takvim(2024, 10, 5, "siyah", "krem", "gul", "ilk kahvemiz"), sahne="krem", az=18, el=10)]


# ---------------------------------------------------------------- 12 sesin bende

def ses(renk="kirmizi", taban="siyah", alt="“Seni seviyorum”", yz="krem"):
    rs = np.random.RandomState(7)
    n = 43
    x = np.linspace(-1, 1, n)
    zarf = 0.9 * np.exp(-((x + 0.62) / 0.2) ** 2) + 1.0 * np.exp(-((x - 0.02) / 0.24) ** 2) + 0.72 * np.exp(-((x - 0.66) / 0.17) ** 2)
    h = 7 + 62 * np.clip(zarf * (0.55 + 0.45 * rs.rand(n)), 0, 1)
    P, dx = [], 4.3
    m = []
    for i, q in enumerate(h):
        m.append(cik(kutu2(2.9, q, 1.4), 7).translate(((i - (n - 1) / 2) * dx, 0, 0)))
    m = dik(Manifold.batch_boolean(m, OpType.Add)).translate((0, 3.5, 54))
    eks = dik(cik(kutu2(n * dx + 2, 2.6, 1.2), 5)).translate((0, 2.5, 54))
    P.append(p("Ses dalgası", m + eks, renk))
    for s in (-1, 1):
        P.append(p("Direk", daire(2.4).extrude(46).translate((s * (n - 1) / 2 * dx, 0, 9)), taban))
    P.append(p("Taban", cik(kutu2(n * dx + 22, 54, 10), 11, pah=1.8), taban))
    q, _ = qr2("https://www.shopier.com/boyde", 30)
    P.append(p("Karekod zemini", cik(kutu2(36, 36, 3), 1.2, 11).translate((70, -6, 0)), "krem"))
    P.append(p("Karekod", cik(q, 0.6, 12.2).translate((70, -6, 0)), "siyah"))
    P.append(p("Söz", cik(sigdir(alt, 8, "zarif", 100).translate((-32, -9)), 0.8, 11), yz))
    return P


def u12():
    return [_c(ses(), sahne="pudra", az=-16, el=18), _c(ses(), sahne="pudra", az=14, el=34, odak=((30, -28, 4), (96, 20, 50))), _c(ses("krem", "bordo", "“İyi ki varsın”"), sahne="bordo", az=18, el=16)]


# ---------------------------------------------------------------- 13 gece standı (erkeğe)

def telefon():
    g = kutu2(74, 154, 9)
    return [p("Telefon", cik(g, 8, pah=1.2), "antrasit"), p("Ekran", cik(kutu2(69, 149, 7), 0.3, 8), "ekran", "cam_siyah")]


def gece_standi(tel=True, renk="siyah", vur="kirmizi", ad="Mert", mesaj=("Telefonu bırak,", "bana bak."), esya=True):
    W, D = 216, 116
    g = cik(kutu2(W, D, 14), 18, pah=2.2)
    g = g - cik(kutu2(92, 46, 9).translate((48, -28)), 20, 7) - cik(kutu2(40, 40, 18).translate((76, 30)), 20, 8)
    P = [p("Taban", g, renk)]
    P.append(p("Göz tabanı", cik(kutu2(91, 45, 8.5).translate((48, -28)), 0.8, 7), vur))
    P.append(p("İsim", dik(yazi2(ad, 6.2, "sans", ara=0.9).extrude(0.8)).translate((-54, -D / 2, 9)), "krem"))
    sirt = [p("Sırt", cik(kutu2(84, 104, 9).translate((0, 52)), 9, pah=1.6), renk), p("Mesaj", cik(sigdir(mesaj[0], 8.6, "serif", 70).translate((0, 72)) + sigdir(mesaj[1], 8.6, "serif", 70).translate((0, 55)) + kalp2(11).translate((0, 34)), 0.8, 9), vur if vur != "siyah" else "krem")]
    if tel:
        sirt += tasi(telefon(), T(0, 84, 9.8))  # noqa: F405
    P += tasi(sirt, T(-54, 22, 14), R("x", 70))  # noqa: F405
    P.append(p("Tırnak", cik(kutu2(84, 7, 3).translate((-54, -5)), 10, 17, pah=1.5), renk))
    P.append(p("Saat kolu", cik(kutu2(15, 9, 4), 66, 16).translate((18, 34, 0)), renk))
    sa = dik(cik(kutu2(38, 38, 17), 12, pah=2)).translate((18, 34, 84))
    P.append(p("Saat yuvası", sa, renk))
    if esya:
        for s in (-1, 1):
            P.append(p("Saat kayışı", dik(cik(kutu2(21, 30, 5), 4)).translate((18, 22, 84 + s * 28)), "antrasit"))
        P.append(p("Saat", dik(cik(kutu2(35, 41, 9), 9, pah=2)).translate((18, 22, 84)), "gumus", "metal"))
        P.append(p("Saat ekranı", dik(cik(kutu2(31, 37, 7.5), 0.5)).translate((18, 13, 84)), "ekran", "cam_siyah"))
        ku = cik(kutu2(48, 38, 15), 21, 8, pah=5)
        P.append(p("Kulaklık kutusu", ku.scale((0.78, 0.9, 1)).translate((76, 30, 0)), "beyaz", "parlak"))
        P += tasi(halka(0, 0, 0, 13, 2), T(34, -26, 9), R("x", 90))  # noqa: F405
        ak = daire(8.5) + kutu2(34, 7, 1).translate((22, 0)) - daire(3).translate((-3, 0))
        P += tasi([p("Anahtar", cik(ak, 2.2), "gumus", "metal")], T(50, -30, 8.4), R("z", 14))  # noqa: F405
    return P


def u13():
    return [_c(gece_standi(), sahne="antrasit", az=-20, el=22), _c(gece_standi(False), sahne="antrasit", az=-30, el=16, odak=((-98, -20, 14), (-10, 60, 112))), _c(gece_standi(renk="ceviz", vur="krem", ad="Kerem"), sahne="krem", az=22, el=24)]


# ---------------------------------------------------------------- 14 yüzük tabağı

def tabak(renk="pudra", vur="bordo", ad="Zeynep", koni=True):
    K = kalp2(118)
    ic = [K.offset(-3.0 - 17 + 17 * math.sin(a), JoinType.Round, 2, 48).extrude(0.45 if i < 47 else 8).translate((0, 0, 4 + i * 0.4)) for i, a in enumerate(np.linspace(0.05, math.pi / 2, 48))]
    dis = [K.offset(-17 + 17 * math.sin(a), JoinType.Round, 2, 48).extrude(0.5).translate((0, 0, i * 0.45)) for i, a in enumerate(np.linspace(0.3, math.pi / 2, 48))]
    g = Manifold.batch_boolean(dis, OpType.Add) - Manifold.batch_boolean(ic, OpType.Add)
    P = [p("Tabak", g, renk), p("İsim", cik(sigdir(ad, 8.5, "zarif", 42).translate((0, -9)), 0.8, 4), vur)]
    if koni:
        P.append(p("Yüzük kulesi", CrossSection.circle(8.5, 64).extrude(44, 0, 0, (0.38, 0.38)).translate((0, 17, 3.8)) + Manifold.sphere(3.3, 48).translate((0, 17, 47.5)), vur))
    return P


def u14():
    tk = tasi(yuzuk(), T(0, 17, 19), R("x", 84)) + tasi(yuzuk(tas=False), T(1, 17, 24), R("x", 97), S_(0.8))  # noqa: F405
    ku = []
    for x, y in ((-30, 10), (-24, 1)):
        ku.append(p("İnci küpe", Manifold.sphere(3.6, 48).translate((x, y, 7.6)), "beyaz", "parlak"))
    return [_c(tabak() + tk + ku, sahne="krem", az=-14, el=36), _c(tabak() + tk + ku, sahne="krem", az=-22, el=26, odak=((-34, -24, 4), (34, 30, 50))), _c(tabak("siyah", "altin", "Ceren") + tk, sahne="gul", az=14, el=38)]


def S_(k):
    M = np.eye(4)
    M[:3, :3] *= k
    return M


# ---------------------------------------------------------------- 15 aşk kuponları

KUPON = [("Kahvaltı", "benden"), ("Film seçimi", "sende"), ("10 dakika", "masaj"), ("Haklısın", "konu kapandı"), ("Sürpriz", "gün"), ("Bulaşıklar", "bende"), ("Uzun", "sarılma"), ("Gece", "yürüyüşü"), ("Telefonsuz", "akşam"), ("Dilek", "hakkı")]


def kupon(i, renk, yz):
    a, b = KUPON[i]
    g = cik(daire(22), 4, pah=0.6)
    y = sigdir(a, 5.2, "zarif", 34).translate((0, 4)) + sigdir(b, 3.5, "mini", 30).translate((0, -5)) + kalp2(4).translate((0, -13))
    return [p("Kupon", g, renk), p("Kenar", cik(daire(20.6) - daire(19.9), 0.6, 4), yz), p("Yazı", cik(y, 0.7, 4), yz)]


def kupon_seti(ad="Elif'e 10 söz", r=("kirmizi", "krem", "gul", "bordo", "pudra"), taban="ceviz", bos=()):
    L = 74
    sil = Manifold.cylinder(L - 12, 23.2, 23.2, 96).rotate((0, 90, 0)).translate((-(L - 12) / 2, 0, 28))
    P = [p("Kutu", cik(kutu2(L, 60, 9), 24, pah=2) - sil, taban), p("Başlık", dik(sigdir(ad, 6.4, "zarif", 58).extrude(0.8)).translate((0, -30, 11)), "krem")]
    for i in range(10):
        if i in bos:
            continue
        c = r[i % len(r)]
        yz = "krem" if c in ("kirmizi", "bordo", "siyah", "gul", "ceviz") else "bordo"
        P += tasi(kupon(i, c, yz), T(-(L - 12) / 2 + 3 + i * 5.4, 0, 28 + 0.2), R("y", 90), R("z", 90))  # noqa: F405
    return P


def u15():
    onde = []
    for i, x, y, a, c in ((0, -62, -52, 8, "kirmizi"), (3, -12, -66, -6, "krem"), (6, 40, -54, 10, "gul")):
        onde += tasi(kupon(i, c, "krem" if c != "krem" else "bordo"), T(x, y, 0), R("z", a))  # noqa: F405
    sira = []
    for i in range(10):
        c = ("kirmizi", "krem", "gul", "bordo", "pudra")[(i * 2 + i // 5) % 5]
        sira += tasi(kupon(i, c, "krem" if c in ("kirmizi", "bordo", "gul") else "bordo"), T((i % 5 - 2) * 48, -(i // 5) * 48, 0))  # noqa: F405
    return [_c(tasi(kupon_seti(bos=(0, 3, 6)), R("z", -24)) + onde, sahne="pudra", az=-4, el=36), _c(sira, sahne="pudra", az=0, el=70), _c(tasi(kupon_seti("Mert'e 10 söz", taban="siyah"), R("z", 30)), sahne="krem", az=0, el=26)]  # noqa: F405


# ---------------------------------------------------------------- 16 kalp puzzle

def puzzle(mesaj=("Benimle", "evlenir", "misin?"), renk="kirmizi", yz="krem", cer="krem", eksik=None, patlat=0.0):
    W = 150
    K = kalp2(W)
    xs, ys = (-90, -34, 34, 90), (-90, -15, 18, 90)

    def tirnak(x, y, dikey, yon):
        q = daire(4.3).translate((4.6 * yon, 0)) + kutu2(7, 4.8).translate((0.8 * yon, 0))
        return (q.rotate(90) if dikey else q).translate((x, y))
    P = []
    hucre = {}
    for i in range(3):
        for j in range(3):
            hucre[i, j] = CrossSection.square((xs[i + 1] - xs[i], ys[j + 1] - ys[j])).translate((xs[i], ys[j]))
    for (i, j, x, y, dikey, yon) in ((0, 1, -34, 12.6, False, 1), (1, 1, 34, 12.6, False, -1), (0, 2, -34, 49, False, -1), (1, 2, 34, 49, False, 1), (0, 0, -34, -21, False, 1), (1, 0, 34, -21, False, -1),
                                     (1, 0, 0, -15, True, 1), (1, 1, 0, 18, True, 1), (0, 1, -54, 18, True, 1), (2, 1, 54, 18, True, -1), (0, 0, -44, -15, True, -1), (2, 0, 44, -15, True, 1)):
        t = tirnak(x, y, dikey, yon)
        ki = (i, j + 1) if dikey else (i + 1, j)
        al, ve = ((i, j), ki) if yon > 0 else (ki, (i, j))
        hucre[al] = hucre[al] + t
        hucre[ve] = hucre[ve] - t
    yazi = sigdir(mesaj[0], 12, "serif", 60).translate((0, 34)) + sigdir(mesaj[1], 12, "serif", 60).translate((0, 0.5)) + yazi2(mesaj[2], 11, "serif").translate((0, -30))
    for (i, j), h in hucre.items():
        c = (h ^ K)
        if c.area() < 30 or (i, j) == eksik:
            continue
        # küçük uç parçaları ana parçada kalsın
        c = max(c.decompose(), key=lambda q: q.area()).offset(-0.16, JoinType.Round, 2, 16)
        q = [p("Parça", cik(c, 6, 3), renk)]
        y = yazi ^ c.offset(-0.05, JoinType.Round, 2, 16)
        if y.area() > 1:
            q.append(p("Yazı", cik(y, 0.8, 9), yz))
        P += tasi(q, T((i - 1) * patlat, (j - 1) * patlat, 0))  # noqa: F405
    if not patlat:
        D = K.offset(7, JoinType.Round, 2, 48)
        P.append(p("Çerçeve", cik(D, 8, pah=1.4) - cik(K.offset(0.3, JoinType.Round, 2, 48), 20, 3), cer))
    return P


def u16():
    ayakli = otur(tasi(puzzle(("İyi ki", "varsın", "Ada"), "siyah", "gul", "gul"), R("x", 76)))  # noqa: F405
    return [_c(puzzle(), sahne="pudra", az=-8, el=52), _c(tasi(puzzle(patlat=8), T(0, 0, -3)), sahne="pudra", az=-6, el=60),  # noqa: F405
            _c(ayakli + [p("Ayak", cik(kutu2(80, 40, 6), 8, pah=1).translate((0, 14, 0)), "siyah")], sahne="krem", az=16, el=10)]
