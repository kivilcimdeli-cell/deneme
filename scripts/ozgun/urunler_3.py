"""BOYDE özgün ürünler 26-36: oyunlu anahtarlıklar ve yalnız BOYDE'de olan yeni ürünler."""
import math

from cekirdek import *  # noqa: F403
from cekirdek import R, S, T, np
from urunler_1 import alt_simge, alttan, anahtar, civciv, diz, isim, manti
from urunler_2 import GOK, ahtapot, cogalt, spinner, yildiz2


def otur(P):
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def egri_dur(P, x=62, z=0):
    """Kartı arkaya yaslar."""
    return otur(tasi(P, R("z", z), R("x", x)))


# ---------------------------------------------------------------- 26 XOX

def xox(cerceve="murekkep", karo="kagit", x="turuncu", o="murekkep", durum="XOX.X.O.O", skor=(2, 1), don_=None):
    b, a = 14.0, 15.2
    w = 3 * a + 7
    g = kutu((0, -2.5, 4), (w, w + 12, 8), 2.4)
    del_ = [kutu(((i - 1) * a, (1 - j) * a + 3.4, 4), (b + 0.6, b + 0.6, 20), 1.2) for i in range(3) for j in range(3)]
    kan = [kapsul((sx * 14.5 - 6, -26.4, 9), (sx * 14.5 + 6, -26.4, 9), 2.1) for sx in (-1, 1)]
    P = [ag("Çerçeve", kes(birlik(g, kulp((-w / 2 - 1.2, w / 2 + 1.6, 4), 3.0, 1.7, "z")), *del_, *kan), (-w / 2 - 6, -w / 2 - 10, 0), (w / 2, w / 2 + 7, 8), cerceve, 0.38)]
    k = kutu((0, 0, 4), (b, b, 6.4), 1.3)
    X = birlik2(*[(lambda s: lambda u, v: np.maximum(np.abs(u - s * v) * 0.7071 - 1.05, np.abs(u + s * v) * 0.7071 - 5.0))(s) for s in (-1, 1)])
    O = lambda u, v: np.abs(np.hypot(u, v) - 3.7) - 1.05  # noqa: E731
    for n, h in enumerate(durum):
        i, j = n % 3, n // 3
        q = [ag("Döner karo", k, (-7, -7, 0.8), (7, 7, 7.2), karo, 0.3)]
        if h in "XO":
            q.append(isle(h, k, X if h == "X" else O, "ust", (-6, -6, 6, 6), x if h == "X" else o, 0.4, taban=3))
        elif h == ".":
            q += simge(k, 7.5, (0, 0), "ust", "gri", taban=3, turuncu="turuncu")
        d = R("x", 38) if don_ == n else np.eye(4)
        P += tasi(q, T((i - 1) * a, (1 - j) * a + 3.4, 4), d, T(0, 0, -4))
    for sx, sk, c in ((-1, skor[0], x), (1, skor[1], karo)):
        P.append(ag("Skor sürgüsü", silindir((sx * 14.5 - 6 + 4 * sk, -26.4, 6.2), 1.9, 3.4, 0.7), (sx * 14.5 - 9, -29, 6), (sx * 14.5 + 9, -24, 10), c, 0.22))
    P += halka((-w / 2 - 1.2, w / 2 + 1.6, 4), 30, 88, 2, 8)
    return P + yazi(kutu((0, -2.5, 4), (w, w + 12, 8), 2.4), "BOYDE", 3.4, (0, 4), "on", "kagit" if cerceve != "kagit" else "murekkep", taban=20, ara=0.8)


def u26():
    a, b = xox(), xox("mavi", "kagit", "sari", "gok", "OX.XXO.O.", (1, 3))
    return [dict(P=diz((a, -32, 0, 10), (b, 36, 6, -10)), az=-6, el=48), dict(P=xox(don_=4), az=-20, el=36, odak=((-20, -14, 0), (22, 22, 12))),
            dict(P=xox("pembe", "beyaz", "gul", "lila", "XO.OX..OX", (3, 0)), az=-14, el=26)]


# ---------------------------------------------------------------- 27 bulmaca

def bulmaca(cerceve="murekkep", renkler=("turuncu", "kagit", "kum", "gri"), resim=False, bos=15, kar=None):
    n, b = (3, 14.4) if resim else (4, 11.4)
    a = b + 0.4
    w = n * a + 6
    g = kutu((0, 0, 4), (w, w, 8), 2.4)
    P = [ag("Tepsi", kes(birlik(g, kulp((-w / 2 - 1, w / 2 + 1, 4), 3.0, 1.7, "z")), kutu((0, 0, 7.5), (n * a + 0.4, n * a + 0.4, 9), 0.8)), (-w / 2 - 6, -w / 2, 0), (w / 2, w / 2 + 6, 8), cerceve, 0.38)]
    sira = kar or list(range(n * n - 1))
    k = kutu((0, 0, 5.4), (b, b, 5.2), 1.0)
    ana, tur = simge2(n * a * 0.86)
    for p, no in enumerate(sira):
        if no is None:
            continue
        i, j = p % n, p // n
        x, y = (i - (n - 1) / 2) * a, ((n - 1) / 2 - j) * a
        r = "kagit" if resim else renkler[(no // n) % len(renkler)]
        q = [ag(f"Karo {no + 1}", k, (-b / 2, -b / 2, 2.8), (b / 2, b / 2, 8), r, 0.28)]
        if resim:
            hx, hy = (no % n - (n - 1) / 2) * a, ((n - 1) / 2 - no // n) * a
            for f, c in ((ana, "murekkep"), (tur, "turuncu")):
                ff = lambda u, v, f=f, hx=hx, hy=hy: np.maximum(f(u + hx, v + hy), np.maximum(np.abs(u), np.abs(v)) - b / 2 + 0.7)  # noqa: E731
                try:
                    q.append(isle("Resim", k, ff, "ust", (-b / 2, -b / 2, b / 2, b / 2), c, 0.35, taban=4))
                except ValueError:
                    pass
        else:
            q += yazi(k, str(no + 1), 5.0, (0, 0), "ust", "kagit" if r in ("murekkep", "turuncu", "mor", "mavi", "gul", "lacivert") else "murekkep", taban=4)
        P += tasi(q, T(x, y, 0))
    return P + halka((-w / 2 - 1, w / 2 + 1, 4), 30, 88, 2, 8), w


def u27():
    a, _ = bulmaca(kar=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, None, 10, 12, 13, 14, 11])
    b, _ = bulmaca("lacivert", ("lila", "gok", "nane", "sari"), kar=[4, 0, 2, 3, 8, 1, 5, 7, 12, 9, 6, 10, 13, 14, None, 11])
    r, _ = bulmaca("murekkep", resim=True, kar=[0, 1, 2, 3, 4, 5, 6, 7])
    k, _ = bulmaca("turuncu", resim=True, kar=[1, 4, 2, 0, 7, 5, 3, 6])
    s, w = bulmaca()
    arka = [p for p in s if p.tur != "metal"] + alt_simge(kutu((0, 0, 4), (w, w, 8), 2.4), 34, "kagit")
    return [dict(P=diz((a, -32, 0, 10), (b, 34, 6, -10)), az=-6, el=50), dict(P=diz((k, -31, 0, 6), (r, 31, 4, -6)), az=-4, el=54), dict(P=alttan(arka), az=-16, el=48)]


# ---------------------------------------------------------------- 28 jiroskop

def jiro(renkler=("murekkep", "turuncu", "kagit", "murekkep"), orta="@", egim=(0, 24, -30, 38), hr="kagit", kulak=True):
    P = []
    R0 = [24, 19.6, 15.2, 10.8]
    h = 8.0
    for i, r in enumerate(R0):
        ic = r - 3.5 if i < 3 else 0
        d = lambda x, y, z, r=r, ic=ic: np.maximum(np.maximum(np.sqrt(x * x + y * y + z * z) - r, np.abs(z) - h / 2 + 0.0), (ic - np.sqrt(x * x + y * y + z * z)) if ic else -9)  # noqa: E731
        f = d
        if i == 0:
            f = kes(d, *[silindir((26.2 * math.cos(t), 26.2 * math.sin(t), -9), 3.2, 18) for t in np.arange(12) * math.pi / 6 + math.pi / 12], k=1.0)
            if kulak:
                f = birlik(f, kulp((0, 26.6, 0), 3.0, 1.7, "z"))
        q = [ag(f"Halka {i + 1}", f, (-r, -r, -h / 2), (r, r + (6 if i == 0 else 0), h / 2), renkler[i], 0.34)]
        if i == 3:
            g = kesisim(kure((0, 0, 0), r), lambda x, y, z: np.abs(z) - h / 2)
            q += tasi(simge(g, 10.5, (0, 0), "ust", hr, taban=2) if orta == "@" else yazi(g, orta, 8.6 if len(orta) == 1 else 5.2, (0, 0), "ust", hr, taban=2), R("z", -25 * i))
        P += tasi(q, R("z", 25 * i), R("x", egim[i]))
    return P


def u28():
    def k(*a, **d):
        p = jiro(*a, **d)
        return otur(tasi(p + halka((0, 27.6, 0), 0, 0, 2, 8), R("x", 0))) if False else tasi(p, T(0, 0, 14))
    dik = lambda *a, **d: otur(tasi(jiro(*a, **d), R("x", 84)) + halka((0, 0, 29.8), 90, 6, 2, 8))  # noqa: E731
    a = dik()
    b = dik(("lila", "mor", "kagit", "mor"), "E")
    c = dik(("turkuaz", "kagit", "lacivert", "turuncu"), "07")
    return [dict(P=diz((a, 0, -8, 0), (b, -50, 8, 10), (c, 50, 8, -10)), az=-10, el=14),
            dict(P=diz((k(egim=(0, 0, 0, 0), kulak=False), -30, 0, 0), (k(egim=(0, 35, -55, 70), kulak=False), 30, 0, 0)), az=-8, el=34), dict(P=a, az=-26, el=20)]


# ---------------------------------------------------------------- 29 çay termosu

def termos(renk="turuncu", kap="murekkep", kapak=True, bardak=0.0):
    g = birlik(erit(2.5, silindir((0, 0, 0), 11.0, 38, 1.6), silindir((0, 0, 36), 10.6, 6, 1.0, 7.6)))
    ic = silindir((0, 0, 3), 8.6, 34, 1.0)
    bog = silindir((0, 0, 30), 6.0, 20)
    P = [ag("Gövde", kes(g, ic, bog), (-11.5, -11.5, 0), (11.5, 11.5, 42.5), renk, 0.34)]
    for z, c in ((6.0, "kagit"), (9.6, "kagit"), (13.2, "kagit")):
        P.append(ag("Bant", kes(silindir((0, 0, z), 11.45, 2.2, 0.5), silindir((0, 0, 0), 10, 60)), (-12, -12, z), (12, 12, z + 2.4), c if renk != "kagit" else ("turuncu" if z > 13 else "murekkep"), 0.3))
    P += simge(g, 11, (0, 25), "on", "kagit" if renk != "kagit" else "murekkep", taban=5)
    ku = yol([(10.5, 0, 33), (16.5, 0, 32), (18.4, 0, 27), (18.4, 0, 19), (16.5, 0, 14.6), (10.8, 0, 14)], 1.9)
    P.append(ag("Kulp", ku, (9.8, -2, 11.5), (20.5, 2, 35.5), kap, 0.3))
    B = [ag("Bardak kapak", kes(silindir((0, 0, 0), 9.4, 13, 1.4, 8.6), silindir((0, 0, -1), 7.6, 12, 0.6, 7.0)), (-9.6, -9.6, 0), (9.6, 9.6, 13.2), kap, 0.32),
         ag("Bardak halkası", simit((0, 0, 1.6), 8.9, 0.9), (-10, -10, 0), (10, 10, 3), "turuncu" if renk != "turuncu" else "kagit", 0.26),
         ag("Bardak kulbu", yol([(8.6, 0, 9.5), (13, 0, 9), (13, 0, 4.4), (8.8, 0, 3.8)], 1.3), (7.5, -1.4, 2), (14.6, 1.4, 11), kap, 0.24)]
    if kapak:
        P += tasi(B, T(0, 0, 41.4 + bardak))
    return P, B


def u29():
    def hk(p):
        return p + halka((18.4, 0, 30.5), 90, 24, 2, 7)
    a, b, c = hk(termos()[0]), hk(termos("yesil")[0]), hk(termos("lacivert", "kagit")[0])
    g, B = termos("kagit", "murekkep", False)
    bard = otur(tasi(B, R("x", 180)))
    nt = [ag("Rulo not", kes(silindir((0, 0, 0), 4.4, 22, 0.4), silindir((0, 0, -1), 3.4, 30)), (-4.6, -4.6, 0), (4.6, 4.6, 22), "beyaz", 0.26), ag("Kurdele", simit((0, 0, 14), 4.5, 0.7), (-6, -6, 12), (6, 6, 16), "turuncu", 0.2)]
    return [dict(P=diz((a, 0, -6, 0), (b, -44, 8, 0), (c, 44, 8, 0)), az=-12, el=14), dict(P=g + tasi(nt, T(0, 0, 32), R("x", 4)) + tasi(bard, T(30, -6, 0), R("z", -20)), az=-12, el=24),
            dict(P=diz((a, 0, 0, 0)), az=-28, el=18)]


# ---------------------------------------------------------------- 30 katman hayvanlar

HAY = {"kedi": ("turuncu", "kagit"), "ayi": ("kahve", "kum"), "tavsan": ("pembe", "beyaz"), "fil": ("gri", "pembe"), "tilki": ("simit", "beyaz"), "panda": ("beyaz", "murekkep"),
       "aslan": ("sari", "simit"), "penguen": ("lacivert", "beyaz"), "kurbaga": ("yesil", "limon"), "koala": ("koyugri", "gri"), "kuzu": ("krem", "kahve"), "domuz": ("gul", "pembe")}


def kafa(ad):
    r, r2 = HAY[ad]
    g = elips((0, 0, 11), (14, 11.5, 11))
    ek, P = [], []
    E = lambda n, f, lo, hi, c: P.append(ag(n, f, lo, hi, c, 0.32))  # noqa: E731
    if ad in ("kedi", "tilki"):
        for s in (-1, 1):
            ek.append(don(kesisim(silindir((0, 0, 0), 5.2, 10, 1.0, 0.9), lambda x, y, z: np.abs(y) - 2.8), T(s * 8.4, 0, 16.4) @ R("y", s * 18)))
    if ad in ("ayi", "koala"):
        k = 4.4 if ad == "ayi" else 7.0
        for s in (-1, 1):
            ek.append(elips((s * (10 if ad == "ayi" else 14), 0, 19.5 if ad == "ayi" else 16.5), (k, 2.8, k)))
            E("Kulak içi", elips((s * (10 if ad == "ayi" else 14.2), -2.0, 19.5 if ad == "ayi" else 16.5), (k * 0.6, 1.6, k * 0.6)), (-20, -4, 10), (20, 0, 26), r2)
    if ad == "panda":
        for s in (-1, 1):
            E("Kulak", elips((s * 10, 0, 19.6), (4.4, 3, 4.4)), (-15, -4, 14), (15, 4, 25), r2)
    if ad == "tavsan":
        for s in (-1, 1):
            q = T(s * 5.6, 1, 19) @ R("y", s * 10)
            ek.append(don(elips((0, 0, 8), (3.7, 2.6, 10.5)), q))
            E("Kulak içi", don(elips((0, -1.8, 8), (2.1, 1.4, 7.6)), q), (-14, -5, 16), (14, 1, 38), r2)
    if ad == "fil":
        for s in (-1, 1):
            ek.append(elips((s * 16.5, 2, 12), (8.6, 2.2, 9.6)))
            E("Kulak içi", elips((s * 17, 0.4, 12), (5.8, 1.6, 6.8)), (-26, -2, 3), (26, 3, 21), r2)
        ek.append(yol([(0, -10, 9.5), (0, -14.5, 7), (0, -16, 3.5), (0, -19, 2.2)], [3.2, 2.8, 2.4, 2.1]))
    if ad == "aslan":
        E("Yele", birlik(*[kure((15.0 * math.cos(t), 1.5, 11 + 12.4 * math.sin(t)), 4.6) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]), (-21, -4, -7), (21, 7, 29), r2)
        for s in (-1, 1):
            ek.append(elips((s * 9, -1.5, 19.8), (3.4, 2.6, 3.4)))
    if ad == "kurbaga":
        for s in (-1, 1):
            ek.append(kure((s * 7.4, -2, 20.5), 5.0))
            P.append(ag("Göz akı", kesisim(kure((s * 7.4, -2, 20.5), 5.3), kapsul((s * 7.4, -20, 21), (s * 7.4, -3, 21), 3.4)), (-13, -8, 16), (13, -2, 26), "beyaz", 0.24))
            P.append(ag("Göz bebeği", kesisim(kure((s * 7.4, -2, 20.5), 5.6), kapsul((s * 7.4, -20, 21), (s * 7.4, -3, 21), 1.8)), (-13, -8, 16), (13, -2, 26), "murekkep", 0.18))
    if ad == "kuzu":
        E("Yün", birlik(*[kure((x, y, z), q) for x, y, z, q in ((-8, 1, 19, 5), (0, 0, 21.4, 5.6), (8, 1, 19, 5), (-12.6, 3, 13.4, 4.8), (12.6, 3, 13.4, 4.8), (0, 6, 17, 7))]), (-18, -6, 8), (18, 14, 28), "beyaz")
        for s in (-1, 1):
            E("Kulak", don(elips((0, 0, 0), (5, 2.2, 2.6)), T(s * 15.6, 0, 9) @ R("y", s * 24)), (-22, -3, 4), (22, 3, 14), r2)
    if ad == "domuz":
        for s in (-1, 1):
            E("Kulak", don(kesisim(silindir((0, 0, 0), 4.4, 7.4, 1.2, 1.0), lambda x, y, z: np.abs(y) - 2.2), T(s * 8.6, -1, 17.6) @ R("y", s * 32) @ R("x", 14)), (-18, -6, 14), (18, 4, 27), "gul")
    if ad == "penguen":
        ek.append(kapsul((0, 1, 20.5), (0, 3, 25), 1.6, 0.8))
    P.insert(0, ag(f"Kafa {ad}", erit(2.0, g, *ek) if ek else g, (-26, -22, -1), (26, 13, 40), r, 0.38))
    lam = lambda f, c, b, n="Maske": P.append(isle(n, g, f, "on", b, c, 0.3, taban=1, h=0.24))  # noqa: E731
    ov = lambda x0, z0, a, b: (lambda u, v: (np.hypot((u - x0) / a, (v - z0) / b) - 1) * min(a, b))  # noqa: E731
    if ad == "panda":
        lam(birlik2(ov(-5.4, 11.8, 3.5, 4.1), ov(5.4, 11.8, 3.5, 4.1)), r2, (-10, 6, 10, 17))
    if ad in ("penguen", "tilki"):
        lam(birlik2(ov(-4.6, 9.0, 6.4, 6.8), ov(4.6, 9.0, 6.4, 6.8)), r2, (-12, 1, 12, 17))
    if ad in ("ayi", "aslan", "kedi"):
        lam(ov(0, 6.6, 5.0, 3.9), r2 if ad != "aslan" else "krem", (-6, 2, 6, 11), "Burun yastığı")
    if ad == "kurbaga":
        lam(lambda u, v: np.where(v < 9.0, np.abs(np.hypot(u, v - 14) - 8.4) - 0.5, 9), "murekkep", (-9, 3, 9, 10), "Ağız")
        lam(birlik2(ov(-9, 7.6, 1.7, 1.2), ov(9, 7.6, 1.7, 1.2)), "turuncu", (-12, 5, 12, 10), "Yanak")
        return P
    gg = P[0]
    del gg
    beyaz_goz = ad in ("panda", "penguen") and False
    y = yuz(sis(g, 0.12) if ad in ("panda", "penguen", "tilki") else g, (0, 11), 5.2, "mutlu", taban=1, yanak="gul" if r in ("turuncu", "simit") else "turuncu")
    del beyaz_goz
    if ad == "panda":
        y = [ag("Göz", birlik(*[kesisim(sis(g, 0.75), kapsul((s * 5.2, -20, 11.6), (s * 5.2, 0, 11.6), 1.5)) for s in (-1, 1)]), (-8, -13, 9), (8, -6, 14), "beyaz", 0.2)] + y[2:]
    if ad in ("fil", "domuz", "penguen", "koala", "tilki", "kedi", "ayi", "aslan"):
        pass
    P += y
    if ad == "domuz":
        f = elips((0, -11.6, 8.4), (4.2, 2.2, 3.0))
        P += [ag("Burun", f, (-4.4, -14, 5), (4.4, -9, 12), r2, 0.24), ag("Burun deliği", birlik(*[kesisim(sis(f, 0.25), kapsul((s * 1.5, -20, 8.4), (s * 1.5, -11, 8.4), 0.6)) for s in (-1, 1)]), (-3, -15, 7), (3, -12, 10), "gul", 0.14)]
    if ad == "penguen":
        P.append(ag("Gaga", elips((0, -12, 8.6), (2.6, 3, 1.4)), (-3, -15.2, 7), (3, -9, 10.2), "turuncu", 0.22))
    if ad == "koala":
        P.append(ag("Burun", elips((0, -11.4, 9.6), (2.2, 1.8, 3.1)), (-2.4, -13.4, 6), (2.4, -9, 13), "murekkep", 0.22))
    if ad in ("tilki", "kedi", "ayi", "aslan"):
        P.append(ag("Burun", elips((0, -12.0 if ad != "tilki" else -11.8, 9.0), (1.5, 1.1, 1.0)), (-1.8, -13.4, 7.6), (1.8, -10, 10.4), "murekkep" if ad != "kedi" else "gul", 0.16))
    return P


def hayvan(ad, askı=True):
    r, r2 = HAY[ad]
    g = erit(3.5, elips((0, 1, 9.5), (9.2, 8.2, 9.5)), *[elips((s * 5.8, -4.5, 3.0), (3.8, 5.2, 3.0)) for s in (-1, 1)], *[don(elips((0, 0, 0), (2.7, 2.7, 5.2)), T(s * 9.2, -1.5, 11) @ R("y", -s * 30)) for s in (-1, 1)])
    P = [ag("Gövde", g, (-14, -10.5, 0), (14, 10, 19.5), r, 0.36)]
    P += simge(g, 6.6, (0, 9.6), "on", "kagit" if r not in ("beyaz", "krem", "sari") else "murekkep", taban=1)
    if ad == "panda":
        P += [ag("Kol", don(elips((0, 0, 0), (3.0, 3.0, 5.5)), T(s * 9.2, -1.5, 11) @ R("y", -s * 30)), (-15, -5, 4), (15, 3, 18), r2, 0.3) for s in (-1, 1)]
    K = tasi(kafa(ad), T(0, 0, 15.2))
    if askı:
        ust = {"tavsan": 21.4, "kurbaga": 21.2, "penguen": 24.6, "kuzu": 26.0}.get(ad, 21.6)
        K += halka((0, 2, 15.2 + ust - 0.6), 20, 8, 2, 6.5)
    return P, K


def u30():
    H = []
    for i, ad in enumerate(HAY):
        p = sum(hayvan(ad, False), [])
        H += tasi(p, T((i % 6 - 2.5) * 43 + (10 if i < 6 else -8), 40 if i < 6 else 0, 16 if i < 6 else 0))
    bas = [ag("Basamak", kutu((10, 44, 8), (276, 40, 16), 3), (-128, 23, 0), (148, 65, 16), "kagit", 1.0)]
    b1, k1 = hayvan("panda", False)
    b2, k2 = hayvan("tilki", False)
    deg = diz((b1 + tasi(k2, T(0, 0, 13)), -22, 0, 10), (b2 + tasi(k1, T(0, 0, 13)), 22, 0, -10))
    tek = [sum(hayvan(k), []) for k in ("aslan", "kurbaga", "tavsan")]
    return [dict(P=H + bas, az=-4, el=15), dict(P=deg, az=-6, el=14), dict(P=diz((tek[0], -36, 0, 8), (tek[1], 0, -8, 0), (tek[2], 36, 0, -8)), az=-6, el=14)]


# ---------------------------------------------------------------- 31 üç kademe stres

def stres(renkler=("turuncu", "kagit", "murekkep"), ara=0.0, bas="murekkep"):
    P, z = [], 0.0
    H = 17.0
    for i, (n, s, k) in enumerate(((10, 4, 0.9), (8, 3, 2.0), (6, 3, 3.2))):
        def f(x, y, q, n=n, s=s, k=k):
            a = np.arctan2(y, x) / (2 * np.pi) * n
            v = (q / H) * s
            u = np.abs(np.mod(a + 0.5 * np.mod(np.floor(v), 2), 1) - 0.5) * 2
            w = np.abs(np.mod(v, 1) - 0.5) * 2
            d = np.hypot(x, y) - 10.2 - k * np.clip(1 - np.maximum(u, w), 0, 1)
            return np.maximum(d * (0.72 if k > 1.5 else 0.85), np.abs(q - H / 2) - H / 2 + 0.3)
        g = f if i == 0 else birlik(f, silindir((0, 0, -4), 6.0, 5, 0.6))
        P += tasi([ag(f"Kademe {i + 1}", g, (-14, -14, -4 if i else 0), (14, 14, H), renkler[i], 0.3)], T(0, 0, z))
        z += H + ara
    t = birlik(silindir((0, 0, 0), 9.6, 6, 1.6), silindir((0, 0, -4), 6.0, 5, 0.6), kulp((0, 0, 8), 3.0, 1.8, "y"))
    P += tasi([ag("Kapak", t, (-10, -10, -4), (10, 10, 13), bas, 0.32)], T(0, 0, z))
    al = silindir((0, 0, -5), 10.4, 5, 1.4)
    P += [ag("Taban", al, (-10.6, -10.6, -5), (10.6, 10.6, 0), bas, 0.32)] + simge(don(al, T(0, 0, 5)), 13, (0, 0), "alt", "kagit", taban=-1.2)[:0]
    return tasi(P, T(0, 0, 5)), z + 5


def u31():
    def tam(r, b="murekkep"):
        p, z = stres(r, bas=b)
        return p + halka((0, 0, z + 9.5), 0, 8, 2, 8)
    a, b, c = tam(("turuncu", "kagit", "murekkep")), tam(("nane", "turkuaz", "lacivert"), "kagit"), tam(("pembe", "gul", "mor"), "kagit")
    al = silindir((0, 0, 0), 10.4, 5, 1.4)
    yat = tasi(stres(("sari", "turuncu", "kirmizi"))[0], R("y", 90))
    q = [ag("Taban", al, (-10.6, -10.6, 0), (10.6, 10.6, 5), "murekkep", 0.3)] + alt_simge(al, 14, "kagit")
    return [dict(P=diz((a, 0, -6), (b, -36, 8), (c, 36, 8)), az=-10, el=12), dict(P=stres(ara=9)[0], az=-14, el=14), dict(P=diz((otur(yat), -30, 14, 0), (alttan(q), 0, -20, 0)), az=-14, el=40)]


# ---------------------------------------------------------------- 32 NOZİ (marka maskotu)

def nozi(renk="kagit", hal="mutlu", askı=False, kalk=0.0, taban="murekkep", yanak="turuncu"):
    g = erit(2.2, silindir((0, 0, 16), 14.5, 15, 3.6), silindir((0, 0, 4.6), 4.2, 12.5, 1.4, 13.8))
    K = [ag("Nozi", kes(g, *[kutu((s * 6.2, 0, 32.4), (1.5, 40, 6.4), 0.5) for s in (-1, 1)]), (-15, -15, 4), (15, 15, 31.5), renk, 0.38)]
    K += yuz(g, (0, 22.6), 5.6, hal, taban=4, yanak=yanak)
    K += [ag("Kol", don(kapsul((0, 0, 0), (0, 0, -7), 2.3, 2.7), T(s * 14.4, -1, 21.5) @ R("y", -s * 38)), (-24, -5, 10), (24, 3, 26), renk, 0.3) for s in (-1, 1)]
    K += simge(g, 11, (0, 22.6), "arka", "murekkep" if renk == "kagit" else "kagit", taban=4)
    if askı:
        K += halka((0, 0, 30.6), 20, 10, 2, 8)
    B = []
    for i in range(3):
        f = kutu((0, 0, 0), (40, 32, 4.0), 1.9)
        x = -6.5 if i == 2 else 0
        f = kutu((x, 0, 0), (27 if i == 2 else 40, 32, 4.0), 1.9)
        B.append(ag(f"Katman {i + 1}", don(f, T(0, 0, -11.2 + 4.9 * i)), (-20, -16, -13.4), (20, 16, 1), "turuncu" if i == 2 else taban, 0.34))
    B.append(ag("Ara göbek", kutu((-6, 0, -6.4), (22, 26, 11), 0.4), (-18, -14, -12.5), (6, 14, 0), taban, 0.6))
    B += yazi(kutu((0, 0, -6.3), (40, 32, 4.0), 1.9), "BOYDE", 2.3, (0, -6.3), "on", "kagit" if taban != "kagit" else "murekkep", taban=10, ara=0.6)
    return otur(B + tasi(K, T(0, 0, kalk - 3.6)))


def u32():
    a, b, c = nozi(), nozi("turuncu", "gulen", yanak="gul"), nozi("murekkep", "saskin", taban="kagit")
    c = [p.boya("beyaz") if p.ad == "Göz ve ağız" else p.boya("murekkep") if p.ad == "Göz ışığı" else p for p in c]
    d = nozi(kalk=17)
    k = tasi(anahtar(0), T(-5, 0, 13.6), S(0.95))
    return [dict(P=diz((a, 0, -8, 0), (b, -54, 10, 14), (c, 54, 10, -14)), az=-10, el=16), dict(P=d + k, az=-22, el=18), dict(P=a, az=158, el=20)]


# ---------------------------------------------------------------- 33 ince belli çay

def cay(renk="cay", tabak="kagit", seker=0.0, hal="mutlu"):
    pr = [(0, 9.0), (3, 10.2), (8, 11.6), (13, 10.6), (18, 8.8), (23, 8.6), (29, 10.6), (35, 12.6)]
    zs, rs = np.array(pr).T
    from scipy.interpolate import PchipInterpolator
    q = PchipInterpolator(zs, rs)

    def g(x, y, z):
        w = np.clip(z, 0, 35)
        return np.maximum((np.hypot(x, y) - q(np.broadcast_to(w, np.broadcast_shapes(np.shape(x), np.shape(y), np.shape(z))))) * 0.9, np.maximum(-z, z - 35))
    P = [ag("Bardak", kesisim(g, lambda x, y, z: z - 29.5), (-13, -13, 0), (13, 13, 29.5), renk, 0.34), ag("Bardak ağzı", kes(kesisim(g, lambda x, y, z: 29.4 - z), silindir((0, 0, 29), 9.4, 9, 0, 11.4)), (-13, -13, 29), (13, 13, 35), "kagit", 0.3),
         ag("Bel halkası", kesisim(sis(g, 0.5), lambda x, y, z: np.abs(z - 20.5) - 0.8), (-10, -10, 19), (10, 10, 22), "sari", 0.26)]
    P += yuz(g, (0, 10.2), 4.6, hal, taban=3, yanak="pembe")
    P = tasi(P, T(0, 0, 5.4))
    d = silindir((0, 0, 0), 15.5, 5.4, 1.4, 22)
    t = kes(d, silindir((0, 0, 3.2), 17.6, 6, 0.6, 21))
    B = [ag("Tabak", t, (-22.5, -22.5, 0), (22.5, 22.5, 5.6), tabak, 0.38), ag("Tabak şeridi", simit((0, 0, 5.2), 21.2, 0.9), (-23, -23, 4), (23, 23, 7), "turuncu", 0.32)] + alt_simge(d, 19, "murekkep" if tabak == "kagit" else "kagit")
    Kp = []
    for x, y, a in ((17.2, -6.4, 20), (17.8, 3.6, -10)):
        Kp += tasi([ag("Şeker tuşu", kutu((0, 0, 0), (7, 7, 6), 0.9), (-3.5, -3.5, -3), (3.5, 3.5, 3), "beyaz", 0.24)], T(x, y, 8.2 + seker), R("z", a))
    return P, B, Kp


def u33():
    a, b = sum(cay(), []), sum(cay("turuncu", "murekkep", hal="gulen"), [])
    c = sum(cay("yesil", "kagit", hal="uykulu"), [])
    P, B, K = cay(seker=9)
    kk = [q for x, y in ((17.2, -6.4), (17.8, 3.6)) for q in tasi(anahtar(0), T(x, y, 4.2), S(0.4))]
    return [dict(P=diz((a, 0, -8, 0), (b, -52, 8, 14), (c, 52, 8, -14)), az=-12, el=20), dict(P=tasi(P, T(0, 0, 13)) + B + K + kk, az=-20, el=24), dict(P=diz((alttan(B), -26, 0, 0), (a, 26, 4, 0)), az=-8, el=36)]


# ---------------------------------------------------------------- 34 simit çevirmece

def simit_(renk="simit", susam="susam", orta="turuncu"):
    n = 11
    Rr, r = 21.0, 6.4
    t = np.linspace(0, 2 * math.pi, 150)
    tup = []
    for f in (0, math.pi):
        pts = [((Rr + 3.0 * math.cos(n / 2 * a * 2 / 2 + f)) * math.cos(a), (Rr + 3.0 * math.cos(n / 2 * a * 2 / 2 + f)) * math.sin(a), 6.8 + 2.4 * math.sin(n / 2 * a * 2 / 2 + f)) for a in t[::1]]
        tup.append(pts)
    # iki burma: sık örnekli küre zinciri yerine kapsüller (uçlar üst üste)
    tur = 6

    def g(x, y, z):
        a = np.arctan2(y, x)
        q = np.hypot(x, y) - Rr
        d = 1e9
        for f in (0, math.pi):
            u, w = 3.0 * np.cos(tur * a + f), 3.0 * np.sin(tur * a + f)
            d = np.minimum(d, np.sqrt((q - u) ** 2 + (z - 7.0 - w) ** 2) - 4.1)
        return d * 0.86
    del tup, r
    P = [ag("Simit", g, (-30, -30, 0), (30, 30, 14.2), renk, 0.42)]
    rs = np.random.RandomState(3)
    Ms = []
    while len(Ms) < 210:                                       # susamlar üst yüze serpilir
        a, q = rs.rand() * 2 * math.pi, rs.uniform(-6.6, 6.6)
        x, y = (Rr + q) * math.cos(a), (Rr + q) * math.sin(a)
        z = 14.5
        for _ in range(40):
            d = float(g(np.array([x]), np.array([y]), np.array([z]))[0])
            z -= max(d, 0.03)
            if d < 0.04:
                break
        if z > 5:
            Ms.append(T(x, y, z + 0.15) @ R("z", rs.rand() * 360) @ R("x", rs.uniform(-20, 20)))
    s = ag("Susam", elips((0, 0, 0), (1.25, 0.7, 0.55)), (-1.3, -0.8, -0.6), (1.3, 0.8, 0.6), susam, 0.2)
    P.append(cogalt(s, Ms))
    b = kes(silindir((0, 0, 3.0), 13.8, 8, 1.0), silindir((0, 0, 0), 11.4, 20))
    P.append(ag("Rulman yuvası", b, (-14, -14, 3), (14, 14, 11), "murekkep", 0.32))
    d = silindir((0, 0, 2.2), 11.0, 9.6, 2.2)
    P += [ag("Parmak tutacağı", d, (-11, -11, 2), (11, 11, 12), orta, 0.32)] + simge(d, 11.5, (0, 0.2), "ust", "kagit" if orta != "kagit" else "murekkep", taban=6, turuncu="murekkep" if orta == "turuncu" else "turuncu")
    return P


def u34():
    a, b = simit_(), simit_("kahve", "krem", "kagit")
    dik = otur(tasi(b, R("z", 14), R("x", 72)))
    p = simit_()
    ay = p[:2] + tasi(p[2:3], T(0, 0, 12)) + tasi(p[3:], T(0, 0, 25))
    return [dict(P=diz((a, -14, -14, 0), (dik, 26, 22, -10)), az=-12, el=34), dict(P=ay, az=-16, el=24), dict(P=a, az=-10, el=62)]


# ---------------------------------------------------------------- 35 nazar çarkı

def nazar(egim=(0, 0, 0), dis="lacivert", hal=None):
    P = []
    K = ((25, 18.4, dis), (18.0, 12.4, "beyaz"), (12.0, 6.6, "gok"))
    h = 8.0
    for i, (r, ic, c) in enumerate(K):
        f = lambda x, y, z, r=r, ic=ic: np.maximum(np.maximum(np.sqrt(x * x + y * y + z * z) - r, ic - np.sqrt(x * x + y * y + z * z)), np.abs(z) - h / 2)  # noqa: E731
        if i == 0:
            f = birlik(f, kulp((0, 27.4, 0), 3.0, 1.8, "z"))
        q = [ag(f"Nazar halkası {i + 1}", f, (-r, -r, -h / 2), (r, r + (7 if i == 0 else 0), h / 2), c, 0.32)]
        if i == 0:
            q += yazi(lambda x, y, z: np.abs(z) - h / 2, "BOYDE", 2.9, (0, -21.2), "ust", "kagit", taban=2, ara=0.5)
        P += tasi(q, R("z", 0 if i == 0 else 90 * (i - 1)), R("x", egim[i]))
    g = elips((0, 0, 0), (6.2, 6.2, 5.4))
    P += [ag("Göz bebeği", g, (-6.3, -6.3, -5.5), (6.3, 6.3, 5.5), "murekkep", 0.26)] + simge(g, 5.6, (0, 0), "ust", "kagit", taban=1)
    return P


def u35():
    d = lambda e=(0, 18, -28), c="lacivert": otur(tasi(nazar(e, c), R("x", 84)) + halka((0, 0, 30.6), 90, 6, 2, 8))  # noqa: E731
    k = lambda e: tasi(nazar(e), T(0, 0, 20))  # noqa: E731
    return [dict(P=diz((d(), 0, -8, 0), (d((0, -22, 34), "mavi"), -54, 10, 12), (d((0, 30, 10), "turkuaz"), 54, 10, -12)), az=-10, el=14),
            dict(P=diz((tasi(nazar(), T(0, 0, 4)), -30, 0, 0), (k((0, 40, -62)), 32, 0, 0)), az=-6, el=36), dict(P=tasi(nazar(), T(0, 0, 4)), az=-8, el=58)]


# ---------------------------------------------------------------- 36 satış standı

def stant(dolu=True):
    g = kutu((0, 0, 5), (150, 78, 10), 3)
    P = [ag("Stant tabanı", g, (-75, -39, 0), (75, 39, 10), "murekkep", 0.7)]
    P += [ag("Turuncu katman", kutu((0, 8, 13.4), (142, 58, 6), 2.6), (-71, -21, 10), (71, 37, 17), "turuncu", 0.6), ag("Üst katman", kutu((0, 20, 22), (142, 34, 11), 3), (-71, 3, 16), (71, 37, 28), "kagit", 0.6)]
    s = kutu((0, 34, 74), (142, 5, 104), 2.4)
    P.append(ag("Pano", s, (-71, 31, 21), (71, 37, 126), "murekkep", 0.6))
    P += simge(s, 24, (-46, 108), "on", "kagit", taban=-33) + yazi(s, "BOYDE", 11.5, (20, 111), "on", "kagit", taban=-33, ara=1.0) + yazi(s, "Tıkla · çevir · tak", 5.0, (20, 98.6), "on", "turuncu", taban=-33)
    for x in (-54, -18, 18, 54):
        P.append(ag("Askı", birlik(kapsul((x, 32, 84), (x, 8, 84), 2.0), kapsul((x, 8, 84), (x, 7, 88), 2.0)), (x - 3, 4, 81), (x + 3, 33, 91), "turuncu", 0.45))
    if dolu:
        A = [ahtapot("mor", "turuncu", 0.40, 6, "gulen") + halka((0, 0, 18.6), 90, 6, 2, 7), manti("nane", hal="gulen"), tasi(ahtapot("turuncu", "kagit", 0.40, 6), T()) + halka((0, 0, 18.6), 90, 6, 2, 7), manti("lila")]
        for x, p in zip((-54, -18, 18, 54), A):
            p = tasi(p, S(0.92))
            P += tasi(p, T(x, 13, 86 - sinir(p)[1][2] + 1.5))
        P += diz((nozi(), -48, -4, 6), (civciv(), 0, -5, 0), (tasi(spinner("mavi", ("sari", "gok")), R("x", 74)), 46, 0, 0)) and []
        for p, x, y, z, a in ((nozi(), -50, -8, 16.4, 8), (civciv(), -12, -8, 16.4, 0), (civciv("turuncu", "nane"), 24, -8, 16.4, -6), (nozi("turuncu", "gulen", yanak="gul"), 60, -8, 16.4, -10)):
            P += tasi(otur(p), T(x, y, z), R("z", a), S(0.8))
        P += tasi(isim("BOYDE", [("kagit", "murekkep"), ("turuncu", "kagit")]), T(4, -30, 10), S(0.72))
    return P


def u36():
    b = stant(False)
    n = [p for p in stant() if True]
    return [dict(P=n, az=-14, el=14), dict(P=b, az=-26, el=20), dict(P=n, az=-10, el=16, odak=((-72, -38, 0), (30, 20, 62)))]
