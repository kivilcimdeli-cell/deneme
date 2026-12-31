"""BOYDE özgün ürünler 01-10: yiyecek, kırtasiye ve kedi clicker'ları. Her işlev bir çekim listesi döndürür."""
from cekirdek import *  # noqa: F403
from cekirdek import R, S, T, np

BUN = (0, 0, 17)


def anahtar(z=0.0):
    """Klik çekirdeği: standart (MX tipi) klavye tuş anahtarı, 14 × 14 mm yuva."""
    g = birlik(kutu((0, 0, 3), (14, 14, 6), 0.6), kutu((0, 0, 5.4), (15.6, 15.6, 1.2), 0.4), silindir((0, 0, 6), 6.6, 4.6, 0.8, 5.2))
    s = birlik(kutu((0, 0, 12), (4.2, 1.5, 4), 0.2), kutu((0, 0, 12), (1.5, 4.2, 4), 0.2))
    return tasi([ag("Klik çekirdeği", g, (-8, -8, 0), (8, 8, 11), "koyugri", 0.3),
                 ag("Klik mili", s, (-2.4, -2.4, 10), (2.4, 2.4, 14.2), "turuncu", 0.15)], T(0, 0, z))


def alt_simge(f, s, renk="murekkep", c=(0, 0)):
    return simge(f, s, c, "alt", renk, taban=-1.2)


def alttan(P):
    """Alt yüzü yukarı çevirir ve zemine oturtur."""
    P = tasi(P, R("y", 180))
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def egik(P, d=90, z=0):
    P = tasi(P, R("z", z), R("x", d))
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def diz(*k):
    """(parçalar, x, y, dönüş) dizisi -> tek sahne."""
    out = []
    for P, x, y, *d in k:
        out += tasi(P, T(x, y, 0), R("z", d[0] if d else 0))
    return out


# ---------------------------------------------------------------- mantı

def _bun(r=15.0, z=17.0, n=16):
    g = erit(5, elips((0, 0, z), (r, r, r * 0.8)), kure((0, 0, z + r * 0.78), r * 0.2))

    def f(x, y, q):
        a = np.arctan2(y, x)
        k = np.clip((q - z - r * 0.18) / (r * 0.45), 0, 1)
        return g(x, y, q) + 0.045 * r * k * np.cos(n * a + 0.22 * (q - z)) * np.clip(np.hypot(x, y) / (r * 0.3), 0, 1)
    return f


def _sepet(r=18.0, h=13.0, renk="tahta", yazi_="BOYDE", ic=True):
    d = silindir((0, 0, 0), r, h, 1.4)
    g = kes(d, simit((0, 0, h * 0.70), r + 0.35, 0.8), simit((0, 0, h * 0.13), r + 0.35, 0.6))
    if ic:
        g = kes(g, silindir((0, 0, 3), r - 2.4, h))
    P = [ag("Sepet", g, (-r, -r, 0), (r, r, h), renk, 0.38),
         ag("Turuncu katman", simit((0, 0, h - 1.0), r - 0.7, 1.35), (-r - 1, -r - 1, h - 3), (r + 1, r + 1, h + 1), "turuncu", 0.35)]
    if yazi_:
        P += yazi(d, yazi_, h * 0.27, (0, h * 0.41), "on", "murekkep", taban=3, ara=0.35)
    return P + alt_simge(d, r * 1.05), d


def manti(renk="krem", sepet="tahta", hal="mutlu", askı=True):
    g = _bun()
    P = [ag("Mantı", g, (-16, -16, 8), (16, 16, 33), renk, 0.4)] + yuz(g, (0, 18.5), 5.0, hal, taban=4)
    s, _ = _sepet(renk=sepet)
    P += s
    if askı:
        P += halka((0, 0, 30.5), 20, 12, 2, 8)
    return P


def u01():
    a, b, c = manti("lila", hal="gulen"), manti("krem"), manti("nane", hal="uykulu")
    g = _bun()
    kafa = [ag("Mantı", kes(g, silindir((0, 0, 0), 9, 13)), (-16, -16, 8), (16, 16, 33), "lila", 0.45)] + yuz(g, (0, 18.5), 5.0, "gulen", taban=4)
    s, _ = _sepet()
    return [dict(P=diz((a, -39, 6, 14), (b, 0, -6, 0), (c, 39, 6, -14)), az=-14, el=20),
            dict(P=diz((s + anahtar(3), 0, 0)) + tasi(kafa, T(0, 0, 17)), az=-24, el=26),
            dict(P=alttan(s) + tasi(b, T(40, 10, 0)), az=-12, el=46)]


def ruh(renk="krem"):
    g = _bun(20, 24, 16)
    P = [ag("Mantı", g, (-21, -21, 9), (21, 21, 45), renk, 0.5)]
    for i, h in enumerate(("mutlu", "uykulu", "kizgin", "saskin")):
        P += tasi(yuz(g, (0, 26), 6.4, h, taban=6), R("z", 90 * i))
    s, d = _sepet(23.5, 16, yazi_="BUGÜN")
    ok = cokgen2([(-2.6, 0), (2.6, 0), (0, 3.4)])
    s.append(isle("Gösterge", silindir((0, 0, 0), 23.5, 30), lambda u, v: ok(u, v - 15.4), "on", (-3, 14, 3, 20), "turuncu", 0.5, 1.6, taban=8))
    return P, s


def u02():
    P, s = ruh()
    Q, _ = ruh("pembe")
    W, _ = ruh("limon")
    return [dict(P=diz((P + s, 0, -8, 0), (tasi(Q, R("z", -90)) + s, -54, 12, 14), (tasi(W, R("z", 180)) + s, 54, 12, -14)), az=-10, el=20),
            dict(P=diz(*[(tasi(P, R("z", -90 * i)), 45 * i - 67, 0) for i in range(4)]), az=0, el=12),
            dict(P=diz((s + anahtar(3), 0, 0)) + tasi(P, T(0, 0, 18), R("z", 35)), az=-20, el=22)]


# ---------------------------------------------------------------- makaron

def _kabuk(r=20.0, h=10.0):
    d = elips((0, 0, 0), (r, r, h))

    def f(x, y, z):
        a = np.arctan2(y, x)
        etek = np.sqrt((np.hypot(x, y) - r + 1.2) ** 2 + (z - 1.0) ** 2) - 1.7 - 0.28 * np.cos(46 * a) - 0.2 * np.sin(29 * a)
        return np.minimum(np.maximum(d(x, y, z), -z), np.maximum(etek, -z))
    return f


def makaron(renk="pembe", oyuk=False, ust=True):
    k = _kabuk()
    alt = tasi([ag("Alt kabuk", kes(k, silindir((0, 0, -1), 13, 6.5)) if oyuk else k, (-22, -22, 0), (22, 22, 11), renk, 0.4)], R("x", 180), T(0, 0, -10.4))
    P = alt
    for i, (c, q) in enumerate((("kagit", 0), ("turuncu", 1), ("kagit", 2))):
        g = silindir((0, 0, 10.4 + 1.8 * q), 18.2 - 0.5 * (q == 1), 1.75, 0.8)
        P.append(ag(f"Krema {i + 1}", kes(g, silindir((0, 0, 0), 13, 30)) if oyuk else g, (-19, -19, 10), (19, 19, 17), c, 0.35))
    U = [ag("Üst kabuk", k, (-22, -22, 0), (22, 22, 11), renk, 0.4)] + simge(k, 15, (0, 0.3), "ust", "kagit", taban=2)
    return (P + tasi(U, T(0, 0, 15.8)) if ust else P), tasi(U, T(0, 0, 0))


def u03():
    a, b, c = makaron("pembe")[0], makaron("nane")[0], makaron("kahve")[0]
    alt, U = makaron("gok", True, False)
    not_ = [ag("Gizli not", kutu((0, 0, 0), (13, 9, 1.6), 0.4), (-7, -5, -1), (7, 5, 1), "beyaz", 0.25)]
    yan = tasi(U, T(41, 4, 9), R("y", 52))
    return [dict(P=diz((a, -34, 4, 0), (tasi(b, T(0, 0, 0)), 8, -8, 0), (c, 48, 8, 0)), az=-8, el=38),
            dict(P=alt + tasi(not_, T(0, 0, 13), R("z", 24), R("x", 14)) + tasi(yan, T(0, 0, 9)), az=-14, el=36),
            dict(P=a + tasi(makaron("sari")[0], T(1.5, 0, 26.6)) + tasi(makaron("lila")[0], T(-1, 1, 53.2)), az=-18, el=14)]


# ---------------------------------------------------------------- patates

def patates(renk="turuncu", kalk=0.0, hal="mutlu"):
    k0 = kutu((0, 0, 17), (30, 17, 34), 3.0)

    def kutu_(x, y, z):
        s = 0.80 + 0.20 * np.clip(z / 34, 0, 1)
        kep = z - (34 - 7.5 * np.exp(-(x / 9.0) ** 2) * (y < 0))
        return np.maximum(k0(x / s, y / s, z) * 0.85, kep)
    P = [ag("Kutu", kes(kutu_, kutu((0, 0, 24), (23, 11.5, 40), 2)), (-16, -9, 0), (16, 9, 35), renk, 0.4)]
    P += yuz(kutu_, (0, 15.5), 4.4, hal, taban=3, yanak="gul" if renk == "turuncu" else "turuncu")
    P += alt_simge(kutu_, 12, "kagit" if renk != "kagit" else "murekkep")
    s = [isle("Çizgi", kutu_, birlik2(*[kutu2((x, 5.0), (1.5, 5.4), 0.7) for x in (-9, -6, -3, 0, 3, 6, 9)]), "on", (-10.5, 1.5, 10.5, 8.5), "kagit", 0.3, taban=3)]
    rs = np.random.RandomState(4)
    F = []
    for i, (x, y) in enumerate([(-8.2, 3.2), (-3.0, 3.4), (2.4, 3.2), (7.8, 3.4)]):
        h = 27 + rs.randint(0, 9)
        q = don(kutu((0, 0, h / 2), (4.6, 4.6, h), 0.8), T(x, y, 14) @ R("y", (x * 0.9)) @ R("x", -4))
        F.append(ag("Patates", q, (-18, -4, 12), (18, 11, 56), "sari", 0.4))
    K = []
    for i, (x, h) in enumerate([(-7.4, 25), (0, 29), (7.4, 26)]):
        q = don(kutu((0, 0, h / 2), (5.8, 5.4, h), 1.0), T(x, -3.0, 14) @ R("y", x * 0.6))
        K.append(ag(f"Klik patates {i + 1}", q, (-16, -9, 12), (16, 3, 48), "sari", 0.38))
        uc = kesisim(sis(q, 0.12), lambda x_, y_, z_, h=h: 14 + h - 4.0 - z_)
        K.append(ag(f"Klik ucu {i + 1}", uc, (-16, -9, 30), (16, 3, 48), "krem" if renk == "turuncu" else "turuncu", 0.35))
    return P + s, tasi(F + K, T(0, 0, kalk))


def u04():
    a, b = patates()
    c, d = patates("kirmizi", hal="gulen")
    e, f = patates("kagit", hal="saskin")
    ka, kb = patates(kalk=26)
    ak = [q for x in (-7.4, 0, 7.4) for q in tasi(anahtar(0), T(x, -3, 9), S(0.42))]
    return [dict(P=diz((a + b, 0, -6), (c + d, -42, 8, 14), (e + f, 42, 8, -14)), az=-10, el=16),
            dict(P=ka + ak + kb, az=-26, el=24),
            dict(P=diz((alttan(a), 0, 0), (a + b, 40, 8, -20)), az=-14, el=40)]


# ---------------------------------------------------------------- kalem

def _alti(r):
    return lambda x, y: np.maximum(np.abs(y), np.maximum(np.abs(0.866 * x + 0.5 * y), np.abs(0.866 * x - 0.5 * y))) - r


def kalem(renk="turuncu", ad="BOYDE", parca=False):
    a6 = _alti(8.6)
    govde = uzat(a6, 14, 52, 0.9)
    koni = lambda x, y, z: (np.hypot(x, y) - np.clip((74 - z) * 0.43, 0, 20)) * 0.9  # noqa: E731
    uc = kesisim(koni, lambda x, y, z: 51.5 - z, uzat(a6, 40, 90))
    P = [ag("Gövde", kes(govde, silindir((0, 0, 0), 6.2, 48)) if parca else govde, (-10.5, -9, 13.5), (10.5, 9, 52.5), renk, 0.35),
         ag("Ahşap uç", kesisim(uc, lambda x, y, z: z - 67), (-10, -9, 50), (10, 9, 68), "tahta", 0.32),
         ag("Kurşun uç", sis(kesisim(uc, lambda x, y, z: 67 - z), 0.0), (-4, -4, 66), (4, 4, 75), "murekkep", 0.22)]
    P += [q for q in tasi(yazi(don(govde, R("y", 90)), ad, 5.2, (32.5, 0), "on", "kagit", taban=3), R("y", -90))]
    f = silindir((0, 0, 7), 9.0, 7.6, 0.8)
    f = kes(f, simit((0, 0, 9.4), 9.3, 0.7), simit((0, 0, 12.0), 9.3, 0.7))
    B = [ag("Bilezik", f, (-9.5, -9.5, 7), (9.5, 9.5, 15), "gri", 0.32)]
    g = silindir((0, 0, 0), 8.2, 8, 2.2)
    D = [ag("Silgi tuşu", g, (-9, -9, 0), (9, 9, 8.2), "pembe", 0.35)] + simge(g, 9, (0, 0), "alt", "kagit", taban=-1.5)
    return P, B, D


def yatir(P, z=0):
    P = tasi(P, R("z", z), R("y", 90))
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def u05():
    a = sum(kalem(), [])
    b = sum(kalem("sari"), [])
    c = sum(kalem("gok"), [])
    G, B, D = kalem("turuncu", parca=True)
    uclar = [ag("Yedek uç", silindir((x, y, 0), 0.7, 34, 0.3), (x - 1, y - 1, 0), (x + 1, y + 1, 34), "murekkep", 0.2) for x, y in ((-2, 0), (1, 2), (2, -2), (0, -1))]
    acik = tasi(G, T(0, 0, 0)) + tasi(uclar, T(0, 0, 2 + 0)) + tasi(B, T(0, 0, -16)) + tasi(D, T(0, 0, -26))
    dik = tasi(a, R("x", 180))
    dik = tasi(dik, T(0, 0, -sinir(dik)[0][2]))
    return [dict(P=diz((a, 0, 12, 0), (yatir(b), -34, -16, 24), (c, 30, 18, 0)), az=-10, el=18),
            dict(P=yatir(acik, 0), az=6, el=30),
            dict(P=yatir(a, 0) + tasi(D, T(14, -26, 0), R("x", -78), T(0, 0, 0)), az=-52, el=20)]


# ---------------------------------------------------------------- isim tuşu

def tus(h, kap="kagit", taban="murekkep", harf="murekkep", ec=True):
    b = kutu((0, 0, 4.5), (19, 19, 9), 1.6)
    gec = kutu((9.6, 0, 4.5), (3.4, 6.0, 5.0), 0.8)
    P = [ag("Tuş yuvası", birlik(b, gec) if ec else b, (-9.6, -9.6, 0), (11.6, 9.6, 9), taban, 0.35)]

    def c(x, y, z):
        s = 1 - 0.24 * np.clip((z - 9) / 9.5, 0, 1)
        oy = np.sqrt(x * x + y * y + (z - 38.5) ** 2) - 20.6
        return np.maximum(kutu((0, 0, 13.6), (17.6, 17.6, 9.4), 2.0)(x / s, y / s, z) * 0.9, -oy)
    P.append(ag("Tuş", c, (-9, -9, 8.8), (9, 9, 18.6), kap, 0.32))
    if h == "@":
        P += simge(c, 9, (0, 0), "ust", harf, taban=12)
    elif h:
        P += yazi(c, h, 6.4, (0, 0), "ust", harf, taban=12)
    return P


def isim(ad, renkler, taban="murekkep", ara=19.0, son=None):
    n = len(ad)
    P = []
    for i, h in enumerate(ad):
        kap, hr = renkler[i % len(renkler)]
        P += tasi(tus(h, kap, taban, hr, ec=ara > 19.5 or i == n - 1 and False), T((i - (n - 1) / 2) * ara, 0, 0))
    x = -(n - 1) / 2 * ara - 11.2
    P.append(ag("Kulak", kulp((x, 0, 4.5), 2.9, 1.5, "z"), (x - 5, -5, 2), (x + 5, 5, 7), taban, 0.3))
    return P


def u06():
    a = isim("BOYDE@", [("kagit", "murekkep"), ("kagit", "murekkep"), ("turuncu", "kagit"), ("kagit", "murekkep"), ("kagit", "murekkep"), ("murekkep", "kagit")])
    b = isim("ELİF", [("pembe", "beyaz"), ("lila", "beyaz")], "beyaz")
    c = isim("MERT", [("gok", "beyaz"), ("nane", "murekkep")], "lacivert")
    acik = isim("ADA", [("sari", "murekkep"), ("turuncu", "kagit"), ("gul", "kagit")], "murekkep", 30)
    t = tus("", "kagit")
    tek = [t[0]] + tasi(anahtar(0), T(0, 0, 4), S(0.9)) + tasi(tus("B", "turuncu", harf="kagit")[1:], T(0, 0, 14))
    return [dict(P=diz((a, 0, 0, 0), (b, -20, 34, 6), (c, 26, -34, -6)), az=-16, el=42),
            dict(P=acik, az=-12, el=36), dict(P=tek, az=-28, el=22)]


# ---------------------------------------------------------------- civciv

def _yum(z0=20.0):
    return lambda x, y, z: elips((0, 0, z0), (16.5, 16.5, 20))(x, y, z)


def civciv(renk="sari", kabuk="kagit", sapka=True, hal="mutlu"):
    y0 = _yum()

    def zik(a, n=11, g=2.2):
        return g * (2 * np.abs(((a * n / (2 * np.pi)) % 1) - 0.5) * 2 - 1)
    alt = lambda x, y, z: np.maximum(np.maximum(y0(x, y, z), -y0(x, y, z) - 2.0), (z - 19 - zik(np.arctan2(y, x))) * 0.8)  # noqa: E731
    P = [ag("Yumurta", alt, (-17, -17, 0), (17, 17, 22), kabuk, 0.38)]
    b = [isle("Turuncu katman", y0, lambda u, v: np.abs(v - 9.5) - 1.1, yon, (-17, 8, 17, 11), "turuncu", 0.45, taban=0) for yon in ("on", "arka")]
    P += b + alt_simge(kesisim(y0, lambda x, y, z: 0.8 - z), 9)
    g = erit(4, elips((0, 0, 25), (13.8, 13.4, 13.5)), elips((-13, 0, 22), (4, 6, 5)), elips((13, 0, 22), (4, 6, 5)))
    P.append(ag("Civciv", g, (-18, -14.5, 11), (18, 14.5, 39.5), renk, 0.4))
    P += yuz(g, (0, 28), 5.2, hal, taban=4)[: 2 if hal == "mutlu" else 1] + yuz(g, (0, 28), 5.2, "mutlu", taban=4)[2:]
    gaga = elips((0, -13.8, 25.6), (3.0, 3.4, 1.9))
    P.append(ag("Gaga", gaga, (-3.2, -17.5, 23), (3.2, -10, 28), "turuncu", 0.25))
    if sapka:
        ust = lambda x, y, z: np.maximum(np.maximum(y0(x, y, z), -y0(x, y, z) - 2.0), (27.5 - z + zik(np.arctan2(y, x), 9, 1.8)) * 0.8)  # noqa: E731
        P += tasi([ag("Şapka kapak", ust, (-17, -17, 25), (17, 17, 40.5), kabuk, 0.38)], T(0, 1.0, 6.2), R("x", -7))
    return P


def u07():
    a, b = civciv(), civciv("turuncu", "nane", hal="mutlu")
    ac = civciv(sapka=False)
    y0 = _yum()
    kapali = [ag("Yumurta", y0, (-17, -17, 0), (17, 17, 40.5), "lila", 0.45),
              *[isle("Turuncu katman", y0, lambda u, v: np.abs(v - 9.5) - 1.1, k, (-17, 8, 17, 11), "turuncu", 0.45) for k in ("on", "arka")],
              *simge(y0, 13, (0, 24), "on", "kagit", taban=5)]
    kapak = [p for p in civciv() if p.ad == "Şapka kapak"]
    return [dict(P=diz((a, 0, -6), (b, 40, 8, -16), (kapali, -40, 8, 10)), az=-8, el=16),
            dict(P=ac + tasi(kapak, T(38, -6, -10.5)), az=-16, el=24), dict(P=kapali + tasi(ac, T(39, 6, 0), R("z", -18)), az=-6, el=20)]


# ---------------------------------------------------------------- hamam kapibarası

def kapibara(aks="portakal", tas="bakir"):
    dis = silindir((0, 0, 0), 14.5, 17, 1.6, 21)
    P = [ag("Hamam tası", birlik(kes(dis, silindir((0, 0, 2.5), 12.5, 17, 1.0, 19.2)), simit((0, 0, 16.6), 20.6, 1.1)), (-22, -22, 0), (22, 22, 18), tas, 0.4)]
    P += simge(dis, 10, (0, 8.4), "on", "kagit", taban=6) + alt_simge(dis, 14, "kagit")
    P += [ag("Köpük", erit(2, *[kure((17.0 * np.cos(a) * k, 17.0 * np.sin(a) * k, 15.6), r) for a, r, k in
                                zip(np.linspace(0, 6.28, 15)[:-1], [3.0, 2.3, 3.4, 2.6, 3.1, 2.2, 3.3, 2.7, 3.0, 2.4, 3.3, 2.5, 2.9, 2.6], [0.92, 1, 0.9, 0.96] * 4)],
                             silindir((0, 0, 11), 17.5, 4, 1)), (-21, -21, 11), (21, 21, 20), "beyaz", 0.42)]
    g = erit(6, elips((0, 1, 20), (12.5, 12.5, 12)), kutu((0, -4.0, 32.5), (22, 23, 16.5), 7.0), elips((0, 5, 35), (10, 8, 7)))
    P.append(ag("Kapibara", birlik(erit(1.5, g, elips((-8.6, 5, 41.6), (2.4, 1.8, 2.8)), elips((8.6, 5, 41.6), (2.4, 1.8, 2.8)))), (-15, -17, 12), (15, 16, 45), "acikkahve", 0.4))
    P += yuz(g, (0, 33.4), 5.4, "uykulu", taban=6, ara=1.15)[:1]
    P.append(isle("Burun", g, birlik2(*[(lambda i: lambda u, v: np.hypot((u - i * 2.6) / 1.1, (v - 36.4) / 0.8) - 1)(i) for i in (-1, 1)]), "on", (-4.4, 35, 4.4, 38), "kahve", 0.35, taban=4))
    P.append(isle("Yanak", g, birlik2(*[(lambda i: lambda u, v: np.hypot((u - i * 7.6) / 1.5, (v - 30.8) / 1.0) - 1)(i) for i in (-1, 1)]), "on", (-10, 29, 10, 32), "turuncu", 0.3, taban=6))
    return P + tasi(aksesuar(aks), T(0, 3.2, 41.4))


def aksesuar(k):
    if k == "portakal":
        g = kure((0, 0, 4.4), 5.0)
        return [ag("Portakal", g, (-5, -5, -1), (5, 5, 9.6), "turuncu", 0.3), ag("Yaprak", don(elips((2.6, 0, 0), (3.2, 1.5, 0.5)), T(0, 0, 9.6) @ R("y", -18)), (-1, -2, 8), (7, 2, 13), "yesil", 0.2)]
    if k == "havlu":
        P = [ag("Havlu", kutu((0, 0, 1.6 + 2.5 * i), (13 - i, 9 - i, 2.3), 1.05), (-7, -5, 0), (7, 5, 9), c, 0.28) for i, c in enumerate(("kagit", "turuncu", "kagit"))]
        return P
    g = erit(1.6, elips((0, 0.8, 2.8), (3.8, 5.2, 3.0)), kure((0, -1.6, 6.6), 2.8))
    return [ag("Ördek", g, (-4.4, -5, -0.4), (4.4, 6.4, 9.8), "sari", 0.25), ag("Ördek gagası", elips((0, -4.6, 6.2), (1.5, 1.7, 0.7)), (-2, -7, 5), (2, -2.6, 7.2), "turuncu", 0.16),
            ag("Ördek gözü", birlik(kure((-1.5, -3.7, 7.5), 0.45), kure((1.5, -3.7, 7.5), 0.45)), (-2.2, -4.5, 6.8), (2.2, -3, 8.2), "murekkep", 0.12)]


def u08():
    a, b, c = kapibara(), kapibara("havlu", "turkuaz"), kapibara("ordek", "gri")
    yan = diz((aksesuar("portakal"), -17, -2, 0), (aksesuar("havlu"), 0, 0, 0), (aksesuar("ordek"), 17, -2, -14))
    return [dict(P=diz((a, 0, -8), (b, -50, 10, 16), (c, 50, 10, -16)), az=-8, el=17), dict(P=yan, az=-10, el=24), dict(P=diz((a, 0, 0, 18)), az=-4, el=30)]


# ---------------------------------------------------------------- minder kedisi

def kedi(renk="turuncu", minder="murekkep", hal="gulen", kuyruk="kalem"):
    g = erit(7, elips((0, 3, 24), (15.5, 17.5, 11.5)), elips((0, -9, 30), (12.5, 10.5, 10.5)))
    kul = lambda s: don(kesisim(silindir((0, 0, 0), 5.2, 9.5, 1.2, 0.9), lambda x, y, z: np.abs(y) - 2.6), T(s * 7.4, -7, 36.2) @ R("y", s * 16))  # noqa: E731
    f = erit(2.5, g, kul(-1), kul(1))
    P = [ag("Kedi", f, (-17, -21, 12), (17, 22, 48), renk, 0.42)]
    P += yuz(g, (0, 30.5), 5.0, hal, taban=6, yanak="gul" if renk == "turuncu" else "turuncu")
    ic = lambda s: ag("Kulak içi", don(kesisim(silindir((0, 0, 0), 3.0, 5.8, 0.8, 0.6), lambda x, y, z: np.abs(y + 1.9) - 1.0), T(s * 7.4, -7, 37.2) @ R("y", s * 16)), (-15, -12, 34), (15, -6, 48), "pembe", 0.25)  # noqa: E731
    P += [ic(-1), ic(1)]
    P.append(isle("Biyik", g, birlik2(*[(lambda i, d: lambda u, v: np.maximum(np.abs(v - 28.8 - d - (u - i * 10) * i * 0.12 * d) - 0.22, np.abs(u - i * 10.2) - 1.9))(i, d) for i in (-1, 1) for d in (-0.8, 0.9)]),
                  "on", (-13, 26, 13, 32), "murekkep", 0.35, taban=2))
    t = np.linspace(0, 1, 16)
    kuy = [(0, 19 + 4 * np.sin(q * 3.1), 20 + 30 * q) for q in t]
    P.append(ag("Kuyruk", yol(kuy, list(np.linspace(3.6, 3.0, 16))), (-4, 14, 15), (4, 28, 54), renk, 0.35))
    ust = kuy[-1]
    P.append(ag("Kuyruk halkası", simit((ust[0], ust[1], ust[2] + 5.4), 6.0, 2.3, "z" if kuyruk == "kalem" else "x"), (-9, 10, 45), (9, 29, 66), "kagit", 0.32))
    M = katman_taban(0, 13, minder, kare=(42, 48), ara=0.35)
    b = kutu((0, 0, 6.5), (42, 48, 13), 0.5)
    M += simge(kutu((0, 0, 0), (42, 48, 40)), 0.001 + 11, (0, 0), "alt", "kagit", taban=0)[:0]
    M += yazi(kutu((0, 0, 2.2), (42, 48, 4), 1.8), "BOYDE", 2.5, (0, 2.15), "on", "kagit", taban=10, ara=0.6)
    return P + M


def _kursun(L=110, renk="turuncu"):
    g = uzat(_alti(3.4), 0, L, 0.4)
    return [ag("Kalem", g, (-4.2, -3.6, 0), (4.2, 3.6, L), renk, 0.35), ag("Kalem ucu", lambda x, y, z: (np.hypot(x, y) + (z) * 0.28) * 0.96 - 3.3, (-4, -4, 0), (4, 4, 12), "tahta", 0.25)]


def u09():
    a, b = kedi(), kedi("koyugri", "lila", "mutlu")
    c = kedi("krem", "gok", "uykulu")
    k = _kursun()
    kal = tasi(k[:1], T(0, 19.3, 14))
    return [dict(P=diz((a, 0, -6, 0), (b, -56, 14, 18), (c, 56, 14, -18)), az=-10, el=18),
            dict(P=a + kal, az=-58, el=16), dict(P=diz((kedi("kagit", "murekkep", "kizgin"), 0, 0)), az=-16, el=20)]


# ---------------------------------------------------------------- pati

def pati(renk="lila", ped="kagit", kalk=0.0):
    b = erit(6, silindir((0, -4, 0), 16, 13, 3), silindir((-13.5, 9, 0), 8, 13, 3), silindir((-5, 17, 0), 8, 13, 3), silindir((5, 17, 0), 8, 13, 3), silindir((13.5, 9, 0), 8, 13, 3))
    P = [ag("Gövde", kes(b, sis(b, -2.4), k=0) if False else b, (-23, -22, 0), (23, 27, 13.2), renk, 0.42)]
    P += [ag("Turuncu katman", kesisim(sis(b, 0.45), lambda x, y, z: np.abs(z - 6.4) - 1.0), (-24, -23, 5), (24, 28, 8), "turuncu", 0.35)]
    P += alt_simge(b, 20, "kagit")
    pd = [erit(5, elips((0, -7, 13), (10, 7.2, 4.6)), elips((-6, -9, 13), (5, 5, 4)), elips((6, -9, 13), (5, 5, 4)), elips((0, -1.5, 13), (6, 5, 4.4)))]
    pd += [elips((x, y, 13), (4.6, 5.4, 4.4)) for x, y in ((-13.2, 8.6), (-5, 16.2), (5, 16.2), (13.2, 8.6))]
    K = [ag(f"Ped tuşu {i + 1}", kesisim(f, lambda x, y, z: 11.5 - z), (-19, -18, 11), (19, 23, 18.5), ped, 0.35) for i, f in enumerate(pd)]
    return P, tasi(K, T(0, 0, kalk))


def u10():
    a, b, c = pati("lila"), pati("gok", "beyaz"), pati("pembe", "gul")
    g, k = pati("sari", "murekkep", 17)
    ak = [q for x, y in ((0, -7), (-13.2, 8.6), (-5, 16.2), (5, 16.2), (13.2, 8.6)) for q in tasi(anahtar(0), T(x, y, 10.5), S(0.42))]
    return [dict(P=diz((a[0] + a[1], 0, -6, 6), (b[0] + b[1], -50, 14, 14), (c[0] + c[1], 50, 14, -14)), az=-8, el=40),
            dict(P=g + ak + k, az=-20, el=28), dict(P=alttan(a[0] + a[1]) + tasi(b[0] + b[1], T(50, 8, 0), R("z", -20)), az=-10, el=46)]
