"""BOYDE özgün ürünler 11-25: esnek kedi, fidget oyuncaklar, esnek figürler."""
import math

from cekirdek import *  # noqa: F403
from cekirdek import R, S, T, np
from urunler_1 import _alti, _kursun, _yum, alt_simge, alttan, diz, yatir


def cogalt(p, Ms):
    """Bir parçayı dönüşümlerle çoğaltıp tek ağ yapar."""
    n = len(p.V)
    V = np.vstack([p.V @ M[:3, :3].T + M[:3, 3] for M in Ms])
    return Parca(p.ad, V, np.vstack([p.F + i * n for i in range(len(Ms))]), p.renk, p.tur)


def egri(f, n, t0=0.0, t1=1.0):
    """f(t) -> (x, y) eğrisi boyunca eşit aralıklı n nokta ve teğet açısı (derece)."""
    t = np.linspace(t0, t1, 800)
    P = np.array([f(q) for q in t])
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    u = np.interp(np.linspace(0, L[-1], n), L, t)
    e = 1e-3
    return [(f(q)[0], f(q)[1], math.degrees(math.atan2(f(q + e)[1] - f(q - e)[1], f(q + e)[0] - f(q - e)[0]))) for q in u], L[-1]


def boya_sira(parcalar, renkler):
    return [p.boya(renkler[i % len(renkler)]) for i, p in enumerate(parcalar)]


def bogum(boy, en, yuk, renk="turuncu", kanca=True, r=None):
    """Esnek gövde boğumu (x yönünde): yastık biçimli gövde, önde top, arkada yuva; yerinde eklemli basılır."""
    r = min(en, yuk) * 0.42 if r is None else r
    g = kutu((0, 0, yuk / 2), (boy * 0.86, en, yuk), r)
    P = [g]
    if kanca:
        P.append(kapsul((boy * 0.3, 0, yuk * 0.42), (boy * 0.62, 0, yuk * 0.42), min(en, yuk) * 0.2))
    return ag("Boğum", birlik(*P), (-boy * 0.45, -en / 2, 0), (boy * 0.8, en / 2, yuk), renk, max(0.35, en / 45))


# ---------------------------------------------------------------- 11 esnek kedi

def kedi_bas(renk, kulak="pembe", hal="gulen"):
    g = elips((0, 0, 9.5), (12.5, 9.5, 10))
    k = [don(kesisim(silindir((0, 0, 0), 4.6, 9, 1.2, 0.9), lambda x, y, z: np.abs(y) - 2.6), T(s * 7.2, 1, 15.0) @ R("y", s * 17)) for s in (-1, 1)]
    P = [ag("Kedi başı", erit(2.5, g, *k), (-14, -10, 0), (14, 10, 27), renk, 0.38)]
    P += [ag("Kulak içi", don(kesisim(silindir((0, 0, 0), 2.6, 5.4, 0.8, 0.5), lambda x, y, z: np.abs(y + 1.9) - 1.0), T(s * 7.2, 1, 16.2) @ R("y", s * 17)), (-14, -4, 14), (14, 4, 26), kulak, 0.25) for s in (-1, 1)]
    P += yuz(g, (0, 10.5), 5.0, hal, taban=3, yanak="gul" if renk == "turuncu" else "turuncu")
    return P + simge(g, 9.0, (0, 10.5), "arka", "kagit" if renk != "kagit" else "murekkep", taban=2)


def esnek_kedi(renk="turuncu", ikinci="kagit", kapali=False, ad=None):
    n = 17 if kapali else 13
    if kapali:
        N, _ = egri(lambda t: (27 * math.cos(-math.pi / 2 + 0.42 + t * 5.45), 27 * math.sin(-math.pi / 2 + 0.42 + t * 5.45)), n)
    else:
        N, _ = egri(lambda t: (t * 92, 15 * math.sin(t * 6.0)), n)
    P = []
    for i, (x, y, a) in enumerate(N):
        k = 1.0 - 0.45 * i / n
        b = [bogum(8.6, 15.5 * k, 12 * k, renk if i % 3 else ikinci)]
        P += tasi(b, T(x, y, 0), R("z", a + 180))
    x, y, a = N[0]
    b = tasi(kedi_bas(renk), R("x", 0))
    P += tasi(b, T(x, y, 0), R("z", a - 90 + (0 if kapali else 0)), T(0, -8.0, 0.5))
    x, y, a = N[-1]
    u = [ag("Kuyruk klipsi", erit(2, elips((0, 0, 4.5), (6.5, 5.5, 4.5)), simit((8.0, 0, 4.0), 3.6, 1.5)), (-7, -6, 0), (14, 6, 9.2), "kagit", 0.32)]
    return P + tasi(u, T(x, y, 0), R("z", a), T(5.5, 0, 0))


def u11():
    a, b = esnek_kedi(), esnek_kedi("koyugri", "lila")
    c = esnek_kedi("lila", "kagit", True)
    tek = diz((kedi_bas("turuncu"), -17, 0, 12), (kedi_bas("koyugri"), 17, 6, 172))
    return [dict(P=diz((a, -46, 8, -6), (b, -40, -34, -4)), az=-24, el=40), dict(P=c, az=-6, el=44), dict(P=tek, az=-4, el=16)]


# ---------------------------------------------------------------- 12 katman topu

def top(renkler=("murekkep", "kagit"), ac=0.0, don_=0.0):
    r, n = 23.0, 7
    P = []
    h = 2 * r * 0.88 / n
    for i in range(n):
        z0 = -n * h / 2 + i * h
        zm = z0 + h / 2
        dis = lambda x, y, z, zm=zm, z0=z0: np.maximum(kure((0, 0, 0), r)(x, y, z), np.abs(z - zm) - h / 2 + 0.35)  # noqa: E731
        dis_ = kes(dis, *[silindir((r * 1.04 * math.cos(t), r * 1.04 * math.sin(t), z0 - 1), 3.6, h + 2) for t in np.arange(6) * math.pi / 3], k=1.2)
        c = "turuncu" if i == n // 2 else renkler[i % 2]
        P += tasi([ag(f"Halka {i + 1}", dis_, (-r, -r, z0), (r, r, z0 + h), c, 0.42)], T(0, 0, r + 4 + i * ac), R("z", i * don_))
    for s, e in ((1, n - 1), (-1, 0)):
        g = silindir((0, 0, 0), 8.5, 5.2, 2.0)
        b = [ag("Bas-çevir tuşu", g, (-9, -9, 0), (9, 9, 5.4), "turuncu", 0.32)] + simge(g, 9.5, (0, 0.2), "ust", "kagit", taban=3)
        P += tasi(b, T(0, 0, r + 4 + e * ac + s * (r * 0.88 - 1.0)), R("x", 0 if s > 0 else 180))
    return P


def u12():
    a, b, c = top(don_=9), top(("lila", "mor"), don_=9), top(("nane", "turkuaz"), don_=9)
    t = lambda P: tasi(P, T(0, 0, -sinir(P)[0][2]))  # noqa: E731
    return [dict(P=diz((t(a), 0, -8), (t(b), -52, 8), (t(c), 52, 8)), az=-12, el=20), dict(P=t(top(ac=6.5, don_=14)), az=-20, el=16),
            dict(P=t(a), az=-24, el=50)]


# ---------------------------------------------------------------- 13 ejderha yumurtası

def pullu(f, z0, z1, sira=11, tur=13, k=1.5):
    def g(x, y, z):
        v = (z - z0) / (z1 - z0) * sira
        a = np.arctan2(y, x) / (2 * np.pi) * tur
        i = np.floor(v)
        d = 1e9
        for q in (0, 1):
            j = i - q
            u = np.mod(a + 0.5 * np.mod(j, 2), 1) - 0.5
            w = v - j                                          # pul: altı geniş, ucu yukarıda sivri değil yuvarlak
            kal = np.clip(1 - np.hypot(u * 1.75, (w - 0.35) * 0.78), 0, 1)
            d = np.minimum(d, -k * np.sqrt(kal) * (1 if q == 0 else 0.92))
        return (f(x, y, z) + d + 0.5) * 0.8
    return g


def bebek(renk="turuncu", karin="kagit", boy=1.0, kanat="murekkep"):
    """Bebek ejderha: iri baş, küçük kanat, sırtta üç katman plaka."""
    g = erit(5, elips((0, 1, 9), (9, 8.6, 9)), elips((0, -1.5, 22), (11.2, 10, 9.4)), elips((0, -9.0, 19.4), (6.2, 4.4, 4.2)))
    P = [ag("Ejderha", erit(3, g, elips((-6, -4, 2.8), (3.6, 5, 2.8)), elips((6, -4, 2.8), (3.6, 5, 2.8)), yol([(0, 7, 5), (6, 12, 4), (13, 11, 3.6), (17, 6, 3.4)], [5, 4, 3, 1.8])), (-12, -15, 0), (20, 17, 33), renk, 0.4)]
    P += yuz(g, (0, 24.2), 5.6, "mutlu", taban=0.5, ara=1.05)[:1] + yuz(g, (0, 24.2), 5.6, "mutlu", taban=0.5, ara=1.05)[1:2]
    P += [ag("Karın", kesisim(sis(g, 0.35), elips((0, -9, 8), (6, 6, 7.4))), (-7, -12, 0), (7, 0, 16), karin, 0.35)]
    P += [ag("Boynuz", birlik(*[yol([(s * 6.2, 1, 28.5), (s * 8, 2.4, 33), (s * 8.4, 4.6, 36)], [2.1, 1.5, 0.7]) for s in (-1, 1)]), (-10, -2, 26), (10, 7, 37), karin, 0.3)]
    P += [ag("Sırt katmanı", kutu((0, y, z), (2.6, 6, 6), 1.2), (-2, y - 4, z - 4), (2, y + 4, z + 4), c, 0.3) for y, z, c in ((8.2, 27, "murekkep"), (9.4, 19.5, "murekkep"), (10.2, 12, "murekkep"))]
    P += [ag("Kanat", don(kesisim(elips((s * 6, 0, 3), (8, 1.4, 7)), lambda x, y, z: -z - 1.5), T(s * 7, 7, 8.5) @ R("z", s * 24)), (-26, -4, 5), (26, 16, 21), kanat, 0.35) for s in (-1, 1)]
    return tasi(P, S(boy))


def yumurta(renk="turuncu", koyu="murekkep", acik=0.0, dolu=True):
    y0 = lambda x, y, z: elips((0, 0, 30), (22, 22, 29))(x, y, z + 0 * x)  # noqa: E731
    p = pullu(y0, 1, 59)
    kab = kes(p, sis(y0, -3.0)) if acik else p
    bol = 30.0
    alt = [ag("Alt yarı", kesisim(kab, lambda x, y, z: z - bol + 0.3), (-24, -24, 2), (24, 24, bol), renk, 0.42)]
    ust = [ag("Üst yarı", kesisim(kab, lambda x, y, z: bol + 0.3 - z), (-24, -24, bol), (24, 24, 61), renk, 0.42)]
    k = [ag("Kilit halkası", kes(silindir((0, 0, bol - 2.4), 23.4, 4.8, 1.2), silindir((0, 0, 0), 19, 60)) if acik else silindir((0, 0, bol - 2.4), 23.4, 4.8, 1.2), (-24, -24, bol - 3), (24, 24, bol + 3), koyu, 0.38)]
    k += yazi(silindir((0, 0, bol - 2.4), 23.4, 4.8), "BOYDE", 2.7, (0, bol), "on", "kagit" if koyu != "kagit" else "murekkep", taban=6, ara=1.4)
    ped = [ag("Yuva", kes(silindir((0, 0, 0), 15, 8, 2.4, 12.5), sis(y0, 0.4)), (-15, -15, 0), (15, 15, 8), koyu, 0.4)]
    return ped + alt + k, tasi(ust, T(0, 0, 0))


def u13():
    A = [yumurta(), yumurta("mor", "kagit"), yumurta("turkuaz", "murekkep")]
    a, b, c = [q[0] + q[1] for q in A]
    alt, ust = yumurta("turuncu", "murekkep", 1)
    beb = tasi(bebek("nane", "kagit", 0.98), T(0, 0, 15))
    kapak = tasi(ust, T(46, 10, -30.3))
    return [dict(P=diz((a, 0, -8), (b, -48, 8), (c, 48, 8)), az=-10, el=16), dict(P=alt + beb + kapak, az=-12, el=18),
            dict(P=diz((bebek("nane"), 0, 0, 0), (bebek("lila", kanat="mor"), 34, 8, -14), (bebek("turuncu"), -34, 8, 14)), az=-6, el=16)]


# ---------------------------------------------------------------- 14 isim küpü, 15 duyu küpü

def kup(b=17.0, renk="murekkep", h=0.36):
    return ag("Küp", kutu((0, 0, b / 2), (b - 0.5, b - 0.5, b - 0.5), 2.2), (-b / 2, -b / 2, 0), (b / 2, b / 2, b), renk, h)


def harfli(h, renk, hr, b=17.0, yonler=("on", "ust", "sag")):
    P = [kup(b, renk)]
    g = kutu((0, 0, b / 2), (b - 0.5,) * 3, 2.2)
    for y in yonler:
        c = (0, 0) if y == "ust" else (0, b / 2)
        P += simge(g, b * 0.6, c, y, hr, taban=4, turuncu="turuncu" if renk != "turuncu" else "murekkep") if h == "@" else yazi(g, h, b * 0.42, c, y, hr, taban=4)
    return P


def u14():
    b = 17.0
    sec = [("B", "murekkep", "kagit"), ("O", "kagit", "murekkep"), ("Y", "turuncu", "kagit"), ("D", "kagit", "murekkep"), ("E", "murekkep", "kagit"), ("@", "kagit", "murekkep"), ("L", "turuncu", "kagit"), ("@", "murekkep", "kagit")]
    H = [harfli(*q) for q in sec]
    kapali = []
    for i, p in enumerate(H):
        kapali += tasi(p, T((i % 4 % 2 - 0.5) * b, ((i // 2) % 2 - 0.5) * b, (1 - i // 4) * b))
    acik = []
    for i, p in enumerate(H):
        acik += tasi(p, T((i % 4 - 1.5) * b, 0, (1 - i // 4) * b))
    ment = [ag("Menteşe", birlik(*[don(silindir((0, 0, -3), 1.6, 6, 0.4), T((x) * b, -b / 2, z) @ R("x", 90) @ R("x", 90)) for x in (-1, 1) for z in (b * 0.5,)]), (-b * 2, -b, 0), (b * 2, 0, b * 2), "gri", 0.4)]
    yarim = []
    for i, p in enumerate(H):
        k = i // 2
        yarim += tasi(p, T((k - 1.5) * b * 1.08, 0, 0), R("z", (-1) ** k * 16), T(0, (i % 2 - 0.5) * b, 0))
    ad = []
    for i, (h, r, q) in enumerate((("D", "pembe", "beyaz"), ("E", "beyaz", "gul"), ("F", "gul", "beyaz"), ("N", "beyaz", "gul"), ("E", "pembe", "beyaz"), ("@", "gul", "beyaz"), ("@", "beyaz", "murekkep"), ("@", "pembe", "beyaz"))):
        ad += tasi(harfli(h, r, q), T((i % 4 - 1.5) * b, (0.5 - i // 4) * b, 0))
    del ment
    return [dict(P=diz((acik, -8, 0, 8), (kapali, 52, -4, -20)), az=-14, el=22), dict(P=yarim, az=-16, el=36), dict(P=ad, az=-18, el=40)]


def dokulu(k, renk, b=17.0):
    g = kutu((0, 0, b / 2), (b - 0.5,) * 3, 2.4)

    def d(x, y, z):
        q = z - b / 2
        if k == "nokta":
            p = 3.6
            s = lambda u, v: np.clip(1.35 - np.hypot(np.mod(u + p / 2, p) - p / 2, np.mod(v + p / 2, p) - p / 2), 0, 1)  # noqa: E731
        elif k == "tirtik":
            s = lambda u, v: 0.75 * (0.5 + 0.5 * np.cos(2 * np.pi * u / 2.8))  # noqa: E731
        elif k == "dalga":
            s = lambda u, v: 0.8 * (0.5 + 0.5 * np.cos(2 * np.pi * (u + 1.3 * np.sin(v * 0.75)) / 4.0))  # noqa: E731
        else:
            def s(u, v):
                p = 5.0
                e = 1e9
                for ox, oy in ((0, 0), (p / 2, p * 0.866)):
                    a, c = np.mod(u + ox + p / 2, p) - p / 2, np.mod(v + oy + p * 0.866, 2 * p * 0.866) - p * 0.866
                    e = np.minimum(e, np.maximum(np.abs(a), np.abs(a) * 0.5 + np.abs(c) * 0.866))
                return -1.0 * (e < p / 2 - 0.55)
        ax, ay, az = np.abs(x), np.abs(y), np.abs(q)
        m = np.maximum(np.maximum(ax, ay), az)
        w = np.where(m == ay, s(x, q), np.where(m == ax, s(y, q), s(x, y)))
        ic = np.clip((b / 2 - 1.7 - np.where(m == ay, np.maximum(ax, az), np.where(m == ax, np.maximum(ay, az), np.maximum(ax, ay)))) / 1.0, 0, 1)
        return (g(x, y, z) - w * ic) * 0.75
    return [ag(f"Duyu küpü {k}", d, (-b / 2 - 1.2, -b / 2 - 1.2, -1.2), (b / 2 + 1.2, b / 2 + 1.2, b + 1.2), renk, 0.3)]


def u15():
    b = 17.6
    K = [("nokta", "turuncu"), ("tirtik", "murekkep"), ("dalga", "kagit"), ("petek", "turuncu")]
    D = [dokulu(*q) for q in K]
    L_ = harfli("@", "kagit", "murekkep")
    a = []
    for i in range(8):
        p = D[(i + i // 4) % 4] if i != 6 else L_
        a += tasi(p, T((i % 4 - 1.5) * b, 0, (1 - i // 4) * b))
    k2 = [renkle(D[i], turuncu="lila", murekkep="mor", kagit="pembe") for i in range(4)]
    kp = []
    for i in range(8):
        kp += tasi(k2[(i + i // 2) % 4], T((i % 2 - 0.5) * b, ((i // 2) % 2 - 0.5) * b, (i // 4) * b))
    sira = diz(*[(tasi(D[i], R("z", 20)), (i - 1.5) * 27, 0) for i in range(4)])
    return [dict(P=diz((a, -10, 0, 8), (kp, 52, 0, -18)), az=-14, el=22), dict(P=sira, az=0, el=28), dict(P=diz((kp, 0, 0, 30)), az=-10, el=30)]


# ---------------------------------------------------------------- 16 kirpi küre

def kirpi(r1="turuncu", r2="kagit", kat=9, don_=0.0, ac=0.0):
    r = 21.0
    d = ag("Diken", silindir((0, 0, -1.2), 1.95, 5.8, 0.35, 0.55), (-2.2, -2.2, -1.4), (2.2, 2.2, 5), r1, 0.22)
    n = 230
    M = {r1: [], r2: []}
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * math.pi * (3 - math.sqrt(5))
        q = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        m = T(*(q * r)) @ R("z", math.degrees(math.atan2(q[1], q[0]))) @ R("y", math.degrees(math.acos(z)))
        s = 0 if z > 0 else 1
        dl = T(0, 0, ac / 2 if s == 0 else -ac / 2) @ R("z", don_ if s == 0 else 0)
        M[r2 if int((z + 1) / 2 * kat) % 3 == 1 else r1].append(dl @ m)
    P = [cogalt(d.boya(k), v) for k, v in M.items()]
    for s in (1, -1):
        f = kesisim(kure((0, 0, 0), r), lambda x, y, z, s=s: -s * z + 0.6)
        P += tasi([ag("Yarı küre", f, (-r, -r, 0 if s > 0 else -r), (r, r, r if s > 0 else 0), r1, 0.42)], T(0, 0, s * ac / 2))
    P.append(ag("Döner halka", silindir((0, 0, -1.6 - ac / 2), r - 0.6, 3.2 + ac, 0.8), (-r, -r, -3 - ac), (r, r, 3 + ac), "murekkep", 0.38))
    return tasi(P, T(0, 0, r + 4.2 + ac / 2))


def u16():
    a, b, c = kirpi(), kirpi("fosfor", "nane"), kirpi("mor", "lila")
    halk = silindir((0, 0, 20.2), 20.4, 10)
    d = kirpi(ac=7) + yazi(halk, "BOYDE", 5.0, (0, 28.7), "on", "kagit", taban=5, ara=1.2)
    g = [Parca(p.ad, p.V, p.F, "fosfor", "isik") if p.renk == "fosfor" else p for p in b]
    return [dict(P=diz((a, 0, -8), (b, -54, 8), (c, 54, 8)), az=-10, el=20), dict(P=tasi(d, T(0, 0, 0)), az=-12, el=14), dict(P=g, az=-16, el=18, zemin="#1B2233")]


# ---------------------------------------------------------------- 17 dişli yüzük

def disli2(z, m=1.0, ic=False, faz=0.0):
    r = z * m / 2
    a, d = (0.95 * m, 1.15 * m)
    ro, rk = (r + a, r - d) if not ic else (r + d, r - a)
    p = []
    for i in range(z):
        t = 2 * math.pi * i / z + faz
        w = 2 * math.pi / z
        for f, q in ((-0.29, rk), (-0.14, ro), (0.14, ro), (0.29, rk)) if not ic else ((-0.36, rk), (-0.2, ro), (0.2, ro), (0.36, rk)):
            p.append((q * math.cos(t + f * w), q * math.sin(t + f * w)))
    return p


def spinner(dis="murekkep", gezegen=("turuncu", "kagit"), gunes="kagit"):
    h = 7.0
    N = 96
    cev = [((24.2 + 0.7 * math.cos(24 * t)) * math.cos(t), (24.2 + 0.7 * math.cos(24 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 4 * N, endpoint=False)]
    f = cokgen2([cev, disli2(36, 1.0, True, 0.0)], 14)
    P = [ag("Dış halka", uzat(f, 0, h, 0.5), (-26, -26, 0), (26, 26, h), dis, 0.3)]
    g9 = cokgen2([disli2(9, 1.0)], 20)
    for i in range(6):
        t = math.radians(60 * i)
        q = lambda x, y, g=g9: np.maximum(g(x, y), 1.5 - np.hypot(x, y))  # noqa: E731
        P += tasi([ag(f"Gezegen dişli {i + 1}", uzat(q, 0.2, h - 0.2, 0.4), (-6, -6, 0), (6, 6, h), gezegen[i % len(gezegen)], 0.24)],
                  T(13.5 * math.cos(t), 13.5 * math.sin(t), 0), R("z", 60 * i + 180 + 20))
    s = cokgen2([disli2(18, 1.0)], 16)
    S_ = uzat(s, 0, h, 0.4)
    P.append(ag("Güneş dişli", S_, (-10.5, -10.5, 0), (10.5, 10.5, h), gunes, 0.26))
    return P + simge(S_, 11, (0, 0), "ust", "murekkep" if gunes != "murekkep" else "kagit", taban=4)


def u17():
    a, b, c = spinner(), spinner("turuncu", ("murekkep", "kagit"), "murekkep"), spinner("mavi", ("sari", "gok"), "kagit")
    dik = tasi(b, R("z", -20), R("x", 78))
    dik = tasi(dik, T(0, 0, -sinir(dik)[0][2]))
    par = spinner()
    ay = [par[0]] + [q for i, p in enumerate(par[1:7]) for q in tasi([p], T(math.cos(math.radians(60 * i)) * 26, math.sin(math.radians(60 * i)) * 26, 0))] + tasi(par[7:], T(0, 0, 12))
    ay = [ay[0]] + ay[1:]
    return [dict(P=diz((a, -14, -12, 10), (dik, 20, 26, -12), (c, 44, -8, 0)), az=-12, el=34), dict(P=ay, az=-14, el=42), dict(P=a, az=-8, el=62)]


# ---------------------------------------------------------------- 18 katman kule

def yildiz2(r, n=6, ic=0.72, yum=0.16):
    t = np.linspace(0, 2 * math.pi, 240, endpoint=False)
    k = ic + (1 - ic) * (0.5 + 0.5 * np.cos(n * t)) ** (1 + yum * 2)
    return cokgen2([[(r * q * math.cos(a), r * q * math.sin(a)) for a, q in zip(t, k)]], 14)


def kule(renkler=("murekkep", "kagit"), adim=7.0, n=10, ac=0.0):
    P = []
    h = 4.0
    for i in range(n):
        r = 27 - 1.75 * i
        c = "turuncu" if i == n - 1 else renkler[i % len(renkler)]
        P += tasi([ag(f"Katman {i + 1}", uzat(yildiz2(r), 0, h - 0.4, 0.9), (-r, -r, 0), (r, r, h), c, 0.36)], T(0, 0, i * (h + ac)), R("z", i * adim))
    g = silindir((0, 0, 0), 7.6, 3.4, 1.3)
    b = [ag("Çevirme tuşu", g, (-8, -8, 0), (8, 8, 3.6), "kagit", 0.3)] + simge(g, 8.6, (0, 0.2), "ust", "murekkep", taban=2)
    if ac:
        P.append(ag("Mil", silindir((0, 0, 0), 3.0, n * (h + ac) - ac, 0.5), (-3.2, -3.2, 0), (3.2, 3.2, n * (h + ac)), "gri", 0.35))
    return P + tasi(b, T(0, 0, n * (h + ac) - ac - 0.4))


def u18():
    return [dict(P=diz((kule(), 0, -8, 0), (kule(("mor", "lila"), 0), -58, 12, 0), (kule(("turkuaz", "nane"), 15), 58, 12, 0)), az=-12, el=28),
            dict(P=kule(ac=4.0, adim=10), az=-18, el=16), dict(P=kule(adim=12), az=-10, el=64)]


# ---------------------------------------------------------------- 19 vites

def vites(govde="murekkep", topuz="turuncu", plaka="34 BOYDE", kafa="top", kalk=0.0):
    g = kutu((0, 0, 15), (40, 34, 30), 5)
    yuva = birlik(*[kapsul((x, -8, 33), (x, 8, 33), 3.4) for x in (-10.5, 0, 10.5)], kapsul((-10.5, 0, 33), (10.5, 0, 33), 3.4))
    P = [ag("Gövde", kes(g, yuva, kutu((0, -17.4, 11), (30.6, 2, 8.6), 0.5)), (-20, -17, 0), (20, 17, 30), govde, 0.38)]
    pl = kutu((0, -16.6, 11), (30, 1.6, 8), 0.7)
    P += [ag("Plaka", pl, (-15.2, -17.6, 6.5), (15.2, -15.6, 15.5), "beyaz", 0.25), ag("Plaka bandı", kutu((-13.3, -17.3, 11), (3.2, 0.8, 7.4), 0.3), (-15, -18, 7), (-11.5, -16.6, 15), "mavi", 0.2)]
    P += yazi(pl, plaka, 3.3, (1.7, 11), "on", "murekkep", taban=15, ara=0.1)
    for t, x, y in (("1", -15.4, 9), ("3", -5.2, 13.4), ("5", 15.4, 9), ("2", -15.4, -9), ("4", -5.2, -13.0), ("R", 15.4, -9)):
        P += yazi(g, t, 3.6, (x, y), "ust", "kagit" if t != "R" else "turuncu", taban=25)
    P += alt_simge(g, 20, "kagit")
    k = [ag("Vites kolu", silindir((0, 0, 0), 2.2, 24, 0.4, 1.8), (-2.4, -2.4, 0), (2.4, 2.4, 24), "metal", 0.3, "metal"), ag("Körük", kes(silindir((0, 0, -1), 5.4, 7, 1, 3.0), *[simit((0, 0, z), 5.2 - z * 0.3, 0.45) for z in (1, 3, 5)]), (-6, -6, -1), (6, 6, 6.2), "koyugri", 0.28)]
    if kafa == "top":
        f = elips((0, 0, 30), (9, 9, 8.6))
    elif kafa == "kisa":
        f = erit(3, silindir((0, 0, 20), 5, 14, 2, 7.4), elips((0, 0, 34), (7.6, 7.6, 4)))
    else:
        f = lambda x, y, z: (uzat(_alti(7.6), 21, 37, 2.2)(x, y, z))  # noqa: E731
    k += tasi([ag("Topuz", f, (-10, -10, 19), (10, 10, 40), topuz, 0.32)] + simge(f, 8.2, (0, 0.2), "ust", "kagit" if topuz != "kagit" else "murekkep", taban=30), T(0, 0, kalk))
    return P, tasi(k, T(-10.5, 0, 26), R("x", -13), R("y", -4))


def u19():
    a = sum(vites(), [])
    b = sum(vites("kirmizi", "kagit", "ELİF 16", "kisa"), [])
    c = sum(vites("koyugri", "sari", "07 USTA", "alti"), [])
    baslar = []
    for i, (k, r) in enumerate((("top", "turuncu"), ("kisa", "kagit"), ("alti", "sari"))):
        v = [p for p in vites(topuz=r, kafa=k)[1] if p.ad in ("Topuz", "BOYDE simgesi", "BOYDE turuncu katman")]
        lo = sinir(v)[0]
        baslar += tasi(v, T((i - 1) * 26 + 10.5, -4, -lo[2]))
    return [dict(P=diz((a, 0, -8, 6), (b, -54, 12, 16), (c, 54, 12, -14)), az=-12, el=26), dict(P=baslar, az=-8, el=34), dict(P=a, az=-10, el=56)]


# ---------------------------------------------------------------- 20 / 25 ahtapot

def ahtapot(renk="mor", ikinci="turuncu", boy=1.0, kol=11, hal="mutlu", kablo=False):
    g = erit(8, elips((0, 0, 30), (19, 18, 18)), silindir((0, 0, 5), 14.5, 14, 4))
    P = [ag("Ahtapot başı", g, (-20, -19, 4), (20, 19, 49), renk, 0.5)] + yuz(g, (0, 28), 7.0, hal, taban=6)
    P += simge(g, 12, (0, 32), "arka", "kagit", taban=6)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        rad, z, fi = 13.0, 6.0, 0.0
        for j in range(kol):                                   # önce yerde, sonra yukarı kıvrılan kanca
            q = j / (kol - 1)
            rr = 6.0 - 3.0 * q
            if j:
                fi += 0.0 if q < 0.55 else 1.02 * (7 / kol) ** 0.4
                ad = rr * 1.02
                rad, z = rad + ad * math.cos(fi), max(rr, z - 0.32 if fi == 0 else z + ad * math.sin(fi))
            b = a + 0.34 * q * (1 if i % 2 else -1)
            f = elips((0, 0, 0), (rr * 0.78, rr, rr * 0.94))
            P += tasi([ag("Kol boğumu", f, (-rr, -rr, -rr), (rr, rr, rr), ikinci if j == kol - 1 else renk, 0.45)],
                      T(rad * math.cos(b), rad * math.sin(b), z), R("z", math.degrees(b)), R("y", -math.degrees(fi)))
    return tasi(P, S(boy))


KANCA = (43.0, 10.5)                                       # kol ucundaki kancanın içi (yarıçap, yükseklik)


def u20():
    a, b = ahtapot(), ahtapot("turkuaz", "turuncu", 0.62, hal="gulen")
    c = ahtapot("pembe", "turuncu", 0.62, hal="uykulu")
    KR, KZ = KANCA
    kab = []
    for i, r in ((0, "murekkep"), (7, "kagit"), (6, "gok")):
        t = math.radians(22.5 + 45 * i) + 0.24 * (1 if i % 2 else -1)
        d = np.array([math.cos(t), math.sin(t)])
        n = np.array([-d[1], d[0]])
        pts = [(*(d * (KR + 0.4) + n * u), KZ + 0.6 * math.sin(u * 0.1)) for u in np.linspace(-34, 34, 14)]
        f = yol(pts, 1.7)
        q = np.array(pts)
        kab.append(ag("Kablo", f, q.min(0) - 2, q.max(0) + 2, r, 0.4))
    return [dict(P=diz((a, 0, 0, 0), (b, 70, -34, -16), (c, -72, -30, 14)), az=-8, el=26), dict(P=a + kab, az=26, el=34), dict(P=a, az=170, el=24)]


def u25():
    m = lambda r, h: ahtapot(r, "turuncu" if r != "turuncu" else "kagit", 0.42, 6, h) + halka((0, 0, 19.5), 20, 10, 2, 7)  # noqa: E731
    k = tasi(_kursun(95, "sari"), T(0, 0, 0))
    ust = ahtapot("turuncu", "kagit", 0.42, 6, "gulen")
    kal = tasi(k, T(0, 0, 0)) + tasi(ust, T(0, 0, 88))
    return [dict(P=diz((m("turuncu", "mutlu"), 0, -8, 0), (m("mor", "gulen"), -42, 8, 10), (m("nane", "saskin"), 42, 8, -10)), az=-8, el=20),
            dict(P=kal, az=-16, el=8, odak=((-14, -14, 60), (14, 14, 110))), dict(P=m("lila", "uykulu"), az=160, el=22)]


# ---------------------------------------------------------------- 21 esnek ejderha

def ejderha(renk="turuncu", sirt="murekkep", karin="kagit", n=22, f=None, son=True):
    f = f or (lambda t: (150 * t - 75, 24 * math.sin(t * 8.2)))
    N, _ = egri(f, n)
    P = []
    for i, (x, y, a) in enumerate(N):
        q = i / (n - 1)
        k = (0.8 + 0.5 * math.sin(min(1, q * 2.2) * math.pi / 2)) * (1 - 0.62 * max(0, q - 0.35) / 0.65)
        en, yk, bo = 17 * k, 13.5 * k, 8.0
        b = [bogum(bo, en, yk, renk)]
        p = kesisim(kutu((0, 0, yk), (2 + 4.2 * k, 2.8 * k + 0.6, 9.5 * k), 1.0), lambda u, v, z, yk=yk: yk * 0.7 - z)
        b.append(ag("Sırt katmanı", p, (-4, -3, yk * 0.7), (4, 3, yk + 6 * k), sirt if i % 3 else karin, 0.32))
        P += tasi(b, T(x, y, 0), R("z", a + 180))
    x, y, a = N[0]
    g = erit(5, elips((0, 0, 10), (12, 11, 10)), kutu((0, -11, 7.5), (13.5, 15, 10.5), 4.8))
    B = [ag("Ejderha başı", g, (-13, -20, 0), (13, 12, 21), renk, 0.4)]
    B += yuz(g, (0, 13.0), 6.2, "mutlu", taban=1.5, yanak=None, ara=1.05)[1:2]
    B += [ag("Göz", kesisim(sis(g, 0.4), elips((s * 7.4, -7.0, 14.6), (2.2, 5, 2.7))), (-13, -14, 11), (13, -2, 19), "murekkep", 0.24) for s in (-1, 1)]
    B += [ag("Göz ışığı", kesisim(sis(g, 0.6), elips((s * 7.9, -8.8, 15.8), (0.9, 3, 0.9))), (-13, -13, 14), (13, -4, 18), "beyaz", 0.14) for s in (-1, 1)]
    B[1:2] = []
    B += [ag("Burun", kesisim(sis(g, 0.35), elips((s * 3.0, -18, 9.8), (1.0, 3, 0.8))), (-5, -20, 8), (5, -14, 12), "murekkep", 0.16) for s in (-1, 1)]
    B += [ag("Boynuz", birlik(*[yol([(s * 6.5, 3, 17), (s * 9, 9, 21.5), (s * 9.6, 14.5, 23)], [2.6, 1.9, 0.8]) for s in (-1, 1)]), (-12, 0, 14), (12, 16, 25), karin, 0.3)]
    B += [ag("Yanak", kesisim(sis(g, 0.3), elips((s * 8.4, -11.5, 9.4), (3, 1.8, 1.3))), (-13, -15, 7), (13, -8, 12), "gul" if renk == "turuncu" else "turuncu", 0.2) for s in (-1, 1)]
    P += tasi(B, T(x, y, 0), R("z", a - 90), T(0, -11, 0))
    if son:
        x, y, a = N[-1]
        k = kesisim(uzat(cokgen2([[(0, -2.4), (6, -7), (17, 0), (6, 7), (0, 2.4)]]), 0, 5, 1.4), lambda u, v, z: -z)
        P += tasi([ag("Kuyruk ucu", k, (-1, -8, 0), (18, 8, 5.2), sirt, 0.3)], T(x, y, 0), R("z", a), T(3, 0, 0))
    return P


def u21():
    sp = lambda t: ((14 + 46 * t) * math.cos(0.6 + t * 9.5), (14 + 46 * t) * math.sin(0.6 + t * 9.5))  # noqa: E731
    a = ejderha()
    b = ejderha("turkuaz", "lacivert", "limon", 34, lambda t: sp(1 - t))
    e = tasi([p for i in range(5) for p in tasi([bogum(8, 19, 15, "turuncu" if i % 2 else "murekkep")], T(i * 15, 0, 0))], S(1.0))
    g = kutu((0, 0, 7.5), (6.9, 19, 15), 6.0)
    e += [q for i in range(5) for q in tasi(simge(g, 7.0, (0, 0), "ust", "kagit", taban=8), T(i * 15, 0, 0))]
    return [dict(P=diz((a, 0, 0, 0)), az=-18, el=38), dict(P=b, az=-10, el=52), dict(P=e, az=-24, el=34)]


# ---------------------------------------------------------------- 22 aksolotl

def aksolotl(renk="pembe", solungac="gul", ek=True, isik=False):
    g = elips((0, 0, 10.5), (17, 12.5, 10.5))
    P = [ag("Baş", g, (-17.2, -13, 0), (17.2, 13, 21.2), renk, 0.42)] + yuz(g, (0, 11), 8.4, "mutlu", taban=2, yanak="turuncu", ara=1.15)
    P += simge(g, 7.0, (0, -4.0), "ust", "murekkep" if renk == "kagit" else "kagit", taban=12)
    for s in (-1, 1):
        for i, (u, z) in enumerate(((52, 15), (22, 11.5), (-8, 8))):
            t = math.radians(u)
            p0 = np.array([s * 14, 3, z])
            d = np.array([s * math.cos(t), 0.25, math.sin(t)])
            f = [kapsul(p0, p0 + d * 12, 2.0, 1.3)] + [kapsul(p0 + d * k, p0 + d * k + np.array([s * 2.2 * math.cos(t + q), 0, 2.2 * math.sin(t + q)]) * 1.4, 1.0) for k in (5, 8, 11) for q in (0.9, -0.9)]
            q = np.array([p0 - 3, p0 + d * 12 - 5, p0 + d * 12 + 5, p0 + 3])
            P.append(ag("Solungaç", birlik(*f), q.min(0), q.max(0), solungac, 0.32, "isik" if isik else "pla"))
    Q = []
    for i in range(4):
        k = 1 - 0.14 * i
        Q += tasi([bogum(9.5, 17 * k, 15 * k, renk)], T(0, 15.5 + 8.9 * i, 0), R("z", 90 + 180))
        if i in (0, 2):
            Q += [ag("Ayak", elips((s * (9.6 * k), 15.5 + 8.9 * i, 2.6), (4.2, 2.8, 2.6)), (-16, 10, 0), (16, 40, 5.4), renk, 0.32) for s in (-1, 1)]
    f = kesisim(elips((0, 56, 8), (2.4, 11, 9)), lambda x, y, z: -z)
    Q.append(ag("Kuyruk", f, (-3, 44, 0), (3, 68, 17.4), solungac, 0.32, "isik" if isik else "pla"))
    if ek:
        Q += tasi([ag("Kulak", kulp((0, 0, 0), 2.7, 1.4, "x"), (-2, -5, -5), (2, 5, 5), renk, 0.28)], T(0, 4, 21.6)) + halka((0, 4, 22), 80, 14, 2, 7.5)
    return P + Q


def u22():
    a, b, c = aksolotl(), aksolotl("lila", "mor"), aksolotl("kagit", "turuncu")
    d = aksolotl("kagit", "fosfor", False, True)
    sol = [p for p in aksolotl("kagit", "turuncu", False) if p.ad == "Solungaç"]
    alt = [p for p in aksolotl("kagit", "turuncu", False) if p.ad != "Solungaç"]
    set2 = alt + tasi(sol[:3], T(-9, 0, 0)) + tasi(sol[3:], T(9, 0, 0))
    return [dict(P=diz((a, 0, -8, 18), (b, -48, 10, 30), (c, 50, 10, -8)), az=-8, el=26), dict(P=d, az=-24, el=26, zemin="#1B2233"), dict(P=set2, az=-10, el=30)]


# ---------------------------------------------------------------- 23 köpekbalığı mandal

def kopekbaligi(renk="gok", karin="kagit", agiz=16.0, not_=False):
    P = []
    g = erit(4, elips((0, 0, 0), (13, 21, 11)))
    ust = kesisim(g, lambda x, y, z: -z - 1.0, lambda x, y, z: y - 12)
    alt = kesisim(g, lambda x, y, z: z + 1.0, lambda x, y, z: y - 12)
    U = [ag("Üst çene", ust, (-14, -22, -1), (14, 12.5, 12), renk, 0.4)]
    U += [ag("Üst dişler", birlik(*[don(silindir((0, 0, -3.0), 0.5, 3.2, 0.2, 1.6), T(12.0 * math.sin(t), -20.0 * math.cos(t) * 0.96, -0.6)) for t in np.linspace(-1.1, 1.1, 9)]), (-14, -22, -4), (14, 0, 1), "beyaz", 0.24)]
    U += [ag("Göz", kesisim(sis(g, 0.4), elips((s * 10.5, -7, 5.4), (4, 1.7, 2.1))), (-14, -10, 3), (14, -4, 8), "murekkep", 0.22) for s in (-1, 1)]
    U += [ag("Göz ışığı", kesisim(sis(g, 0.6), elips((s * 10.5, -7.6, 6.2), (4, 0.6, 0.7))), (-14, -9, 5), (14, -6, 7.5), "beyaz", 0.13) for s in (-1, 1)]
    yz = uzat(cokgen2([[(-6, 0), (8, 0), (9, 11.5), (5, 11)]]), -1.7, 1.7, 1.2)
    U.append(ag("Sırt yüzgeci", don(yz, T(0, 2, 8) @ R("z", 90) @ R("x", 90)), (-3, -8, 5), (3, 14, 21), renk, 0.32))
    U += simge(g, 7.5, (0, -8.5), "ust", "kagit", taban=4)
    Al = [ag("Alt çene", alt, (-14, -22, -12), (14, 12.5, 0), karin, 0.4), ag("Alt dişler", birlik(*[don(silindir((0, 0, -0.2), 1.6, 3.2, 0.2, 0.5), T(11.2 * math.sin(t), -19.0 * math.cos(t) * 0.96, -0.9)) for t in np.linspace(-1.0, 1.0, 8)]), (-14, -22, -2), (14, 0, 3), "beyaz", 0.24)]
    P += tasi(U, T(0, 12, 12), R("x", -agiz * 0.75), T(0, -12, 0)) + tasi(Al, T(0, 12, 12), R("x", agiz * 0.25), T(0, -12, 0))
    for i in range(3):
        k = 0.98 - 0.2 * i
        P += tasi([bogum(10, 22 * k, 19 * k, renk)], T(0, 17 + 9.4 * i, 12 - 9.5 * k), R("z", 270))
    P += [ag("Yan yüzgeç", don(uzat(cokgen2([[(-5, -6), (14, 6), (13, 10), (-5, 7)]]), -1.7, 1.7, 1.2), T(s * 9.5, 13, 10) @ (R("y", 0) if s > 0 else R("y", 180)) @ R("y", 24 if s > 0 else -24)), (-28, 4, -4), (28, 30, 20), renk, 0.32) for s in (-1, 1)]
    ku = uzat(cokgen2([[(-4, -3), (6, -13), (10, -12), (5, 0), (11, 15), (6, 16), (-4, 3)]]), -1.7, 1.7, 1.2)
    P.append(ag("Kuyruk", don(ku, T(0, 47, 12) @ R("z", 90) @ R("x", 90)), (-3, 40, -2), (3, 60, 30), renk, 0.34))
    P = tasi(P, T(0, 0, 0))
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def u23():
    a, b = kopekbaligi(agiz=22), kopekbaligi("koyugri", agiz=22)
    c = kopekbaligi("turuncu", agiz=22)
    k = kopekbaligi(agiz=9)
    n = kutu((0, 0, 0), (46, 40, 0.9), 0.4)
    nt = [ag("Not kâğıdı", n, (-23, -20, -0.6), (23, 20, 0.6), "beyaz", 0.35)] + yazi(n, "Süt al!", 5.0, (0, -6), "ust", "mavi", kabar=0.12, der=0.2, font="Caveat-Bold.ttf")
    ag_ = tasi(nt, T(0, -33, 12.2))
    pak = tasi(k, T(0, 0, 0))
    return [dict(P=diz((a, 0, -10, 28), (b, -44, 12, 34), (c, 48, 8, 14)), az=-6, el=22), dict(P=pak + ag_, az=-34, el=34), dict(P=kopekbaligi(agiz=36), az=-52, el=14)]


# ---------------------------------------------------------------- 24 cetvel yılan

def yilan(renkler, f=None, n=16, rakam="kagit"):
    P = []
    f = f or (lambda t: (t * 10 * (n - 1), 0))
    N, L_ = egri(f, n)
    g = kutu((0, 0, 4.5), (9.3, 13, 9), 3.0)
    for i, (x, y, a) in enumerate(N):
        c = renkler[i % len(renkler)]
        b = [bogum(10, 13, 9, c, i < n - 1, 3.0)]
        b += yazi(g, str(i + 1), 4.0 if i < 9 else 3.5, (0, 1.2), "ust", rakam if c != "kagit" else "murekkep", taban=5)
        b.append(isle("Çizgi", g, birlik2(kutu2((4.0, -4.4), (0.7, 3.6), 0.2), kutu2((-1.0, -5.2), (0.5, 2.0), 0.2)), "ust", (-2, -7, 5, -2), rakam if c != "kagit" else "murekkep", 0.3, taban=4))
        P += tasi(b, T(x, y, 0), R("z", a))
    x, y, a = N[0]
    h = erit(4, elips((-9, 0, 5.6), (10, 9.2, 5.8)))
    B = [ag("Yılan başı", h, (-19.5, -9.6, 0), (1.5, 9.6, 11.6), renkler[0], 0.36)]
    B += [ag("Göz", kesisim(sis(h, 0.4), elips((-13.2, s * 5.4, 9.2), (1.8, 1.5, 3))), (-16, -8, 6), (-10, 8, 12), "murekkep", 0.2) for s in (-1, 1)]
    B += [ag("Göz ışığı", kesisim(sis(h, 0.6), elips((-13.9, s * 5.4 + 0.4, 9.8), (0.6, 0.6, 3))), (-16, -8, 6), (-10, 8, 12), "beyaz", 0.12) for s in (-1, 1)]
    B += simge(h, 6.4, (-7.0, 0), "ust", "kagit" if renkler[0] != "kagit" else "murekkep", taban=6, turuncu="murekkep" if renkler[0] == "turuncu" else "turuncu")
    B += [ag("Dil", uzat(cokgen2([[(-19, -0.8), (-23, -0.8), (-26, -2.6), (-24.4, 0), (-26, 2.6), (-23, 0.8), (-19, 0.8)]]), 3.4, 4.6, 0.3), (-27, -3, 3), (-18, 3, 5), "gul", 0.2)]
    P += tasi(B, T(x, y, 0), R("z", a), T(-3.4, 0, 0))
    x, y, a = N[-1]
    P += tasi([ag("Kuyruk", kapsul((4, 0, 4), (17, 0, 2.2), 4.0, 1.6), (0, -5, 0), (20, 5, 9), renkler[(n) % len(renkler)], 0.34)], T(x, y, 0), R("z", a), T(2, 0, 0))
    return P


GOK = ["kirmizi", "turuncu", "sari", "yesil", "gok", "mavi", "mor"]


def u24():
    d = yilan(["turuncu", "murekkep", "murekkep"])
    e = yilan(GOK, lambda t: (t * 120, 14 * math.sin(t * 7.5)))
    sp = lambda t: ((36 - 22 * t) * math.cos(3.4 - t * 6.6), (36 - 22 * t) * math.sin(3.4 - t * 6.6))  # noqa: E731
    k = tasi(_kursun(100, "sari"), R("y", 90))
    k = tasi(k, T(0, 0, -sinir(k)[0][2]))
    return [dict(P=diz((d, -75, 0, 0), (e, -64, 38, 0)), az=-12, el=46), dict(P=diz((yilan(GOK, sp), 0, 0, 0)), az=-6, el=54),
            dict(P=diz((d, -75, 0, 0), (k, -58, -16, 0)), az=-6, el=52, odak=((-95, -20, 0), (20, 10, 10)))]
