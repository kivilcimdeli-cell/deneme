"""BOYDE Ramazan Bayramı ürünleri 01–30 (kendi çizimimiz). ~ ile başlayan parça dekordur, ürüne dahil değildir."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "isimlik50"))
from ortak import *  # noqa: E402,F403
from ortak import BB, SA, RENK, CrossSection, JoinType, Manifold, OpType, Parca, R, T, alta, en, ayak, c, cik, cizgi2, cok, daire, duvar, egik, kapi, kat, kutu2, logo_kat, math, np, p, qr2, rr, sil, taban, tasi, top, tup, y, yildiz  # noqa: E402

RENK.update({"zumrut": "#0F5B4A", "lacivert": "#16264D", "gok": "#3C6EA6", "cay": "#9A3412", "hurma": "#4A2012", "kagit": "#9DB58F", "cikolata": "#3E2317"})
PAC, FRA = "Pacifico-Regular", "Fraunces-SemiBold"
TAU = 2 * math.pi


# ------------------------------------------------ ortak biçimler

def hilal(r, ic=0.80, kay=0.36, a=0.0):
    """Hilal; ağzı a yönüne bakar (0 = sağ). Uçları yuvarlatılır."""
    h = daire(r) - daire(r * ic).translate((r * kay, 0))
    u = r * 0.018
    return h.offset(-u, JoinType.Round, 2, 24).offset(u, JoinType.Round, 2, 24).rotate(a)


def sekiz(r, k=0.0):
    """Selçuklu yıldızı: üst üste iki kare; r köşe yarıçapı."""
    s = kutu2(r * math.sqrt(2), r * math.sqrt(2))
    s = top(s, s.rotate(45))
    return s.offset(-k, JoinType.Round, 2, 24).offset(k, JoinType.Round, 2, 24) if k else s


def don3(pts, n=72):
    """(yarıçap, yükseklik) profilini z ekseninde döndürür."""
    return cok(*pts).revolve(n)


def minare2(h, w):
    return top(rr(w, h * 0.78, 0, 0, h * 0.39), rr(w * 1.7, h * 0.03, 0, 0, h * 0.52), rr(w * 1.5, h * 0.025, 0, 0, h * 0.7), cok((-w * 0.62, h * 0.77), (w * 0.62, h * 0.77), (0, h)))


def kubbe2(r, x=0.0, z=0.0, alem=True):
    k = top(daire(r) ^ rr(3 * r, 2 * r, 0, 0, r), cok((-r * 0.3, r * 0.92), (r * 0.3, r * 0.92), (0, r * 1.2)))
    if alem:
        k = top(k, rr(max(1.6, r * 0.05), r * 0.35, 0, 0, r * 1.25), hilal(max(3.2, r * 0.15), 0.74, 0.42, 90).translate((0, r * 1.42 + max(2.2, r * 0.1))))
    return k.translate((x, z))


def cami2(w, h, min_h=None, alem=True):
    """Genel cami silüeti (belirli bir yapı değil): taban y = 0."""
    k = w / 200
    s = top(rr(w * 0.66, h * 0.34, 0, 0, h * 0.17), kubbe2(44 * k, 0, h * 0.32, alem), *[kubbe2(20 * k, q * 50 * k, h * 0.33, False) for q in (-1, 1)], *[kubbe2(11 * k, q * 78 * k, h * 0.16, False) for q in (-1, 1)], rr(w * 0.88, h * 0.18, 0, 0, h * 0.09))
    return top(s, *[minare2(min_h or h * 1.05, 9 * k).translate((q * 92 * k, 0)) for q in (-1, 1)])


def sar(ad, cs, r, h, z, renk, a=0.0, gom=0.8, **k):
    """Düz kabartmayı r yarıçaplı dik silindirin önüne sarar; z: cs'in y = 0 yüksekliği."""
    def f(v):
        q, rr_ = v[:, 0] / r + math.radians(a), r - gom + v[:, 2]
        return np.c_[rr_ * np.sin(q), -rr_ * np.cos(q), v[:, 1] + z]
    return p(ad, cs.extrude(h + gom).refine_to_length(2.5).warp_batch(f), renk, **k)


def one(ad, cs, hacim, renk, z=0.0, derin=200):
    """Düz kabartmayı önden hacmin yüzeyine giydirir (hacim: yüzeyden kabartma kadar büyük gövde)."""
    return p(ad, cs.extrude(derin).rotate((90, 0, 0)).translate((0, 0, z)) ^ hacim, renk)


def yig(ad, L, renk, tur="parlak"):
    """Aynı renkteki çok sayıda küçük gövdeyi tek parça ağ yapar."""
    V, F, n = [], [], 0
    for m in L:
        g = m.to_mesh()
        v = np.array(g.vert_properties)[:, :3]
        V.append(v)
        F.append(np.array(g.tri_verts) + n)
        n += len(v)
    return Parca(ad, np.vstack(V), np.vstack(F), renk, tur)


def _bonbon():
    g = Manifold.sphere(1, 24).scale((10, 7.6, 7.6))
    u = sil(7, 1.8, 6.2, 10).rotate((0, 90, 0)).translate((8.4, 0, 0))
    return Manifold.batch_boolean([g, u, u.rotate((0, 0, 180))], OpType.Add)


def _cikolata():
    return cik(kutu2(19, 19, 3.5), 12, pah=3)


SEKER = ("kirmizi", "hardal", "petrol", "somon", "zumrut")


def doldur(cs, z, kat_=2, ara=14.0, tohum=1, renkler=SEKER, tip="bonbon", olcek=1.0, yuk=10.0):
    """Kabın içine şeker ya da çikolata serper (dekor)."""
    rg, b = np.random.default_rng(tohum), cs.bounds()
    ic = cs.offset(-(15.5 if tip == "bonbon" else 13.5) * olcek, JoinType.Round, 2, 24)
    m0 = (_bonbon() if tip == "bonbon" else _cikolata()).scale((olcek,) * 3)
    al = {r: [] for r in renkler}
    poly = [np.array(q) for q in ic.to_polygons()]

    def icinde(x, yy):
        s = False
        for q in poly:
            a, d = q, np.roll(q, -1, 0)
            k = ((a[:, 1] > yy) != (d[:, 1] > yy))
            with np.errstate(divide="ignore", invalid="ignore"):
                s ^= bool(np.sum(k & (x < (d[:, 0] - a[:, 0]) * (yy - a[:, 1]) / (d[:, 1] - a[:, 1]) + a[:, 0])) % 2)
        return s
    i = 0
    for kk in range(kat_):
        var = []
        for _ in range(900):
            x, yy = rg.uniform(b[0], b[2]), rg.uniform(b[1], b[3])
            if icinde(x, yy) and all((x - u) ** 2 + (yy - v) ** 2 > ara ** 2 for u, v in var):
                var.append((x, yy))
        for x, yy in var:
            m = m0.rotate((rg.uniform(-24, 24), rg.uniform(-24, 24), rg.uniform(0, 360))).translate((x, yy, z + 7 * olcek + kk * yuk + rg.uniform(-1, 1)))
            al[renkler[i % len(renkler)]].append(m)
            i += 1
    return [yig("~Şeker " + r, L, r) for r, L in al.items() if L]


def serp(nokta, renkler=SEKER, olcek=1.0):
    """Masaya tek tek şeker: [(x, y, açı)]."""
    return [yig(f"~Serpme {i}", [_bonbon().scale((olcek,) * 3).rotate((0, 0, a)).translate((x, yy, 7.4 * olcek))], renkler[i % len(renkler)]) for i, (x, yy, a) in enumerate(nokta)]


def kap(ad, cs, h, renk, et=3.0, tb=3.0, pah=1.0, **k):
    return p(ad, cik(cs, h, pah=pah) - cs.offset(-et, JoinType.Round, 2, 48).extrude(h).translate((0, 0, tb)), renk, **k)


def boru(ad, pts, r, renk, tur="pla", n=20):
    V, F = tup(pts, r, n)
    return Parca(ad, V, F, renk, tur)


def rulo(x, yy, z, h=62, r=9):
    """Rulo yapılmış kâğıt para (dekor; gerçek banknot görüntüsü kullanılmaz)."""
    return p("~Para rulosu", (sil(h, r) - sil(h + 2, r - 2.2).translate((0, 0, -1))).translate((x, yy, z)), "kagit")


# ------------------------------------------------ 1. şeker ve ikram

def u01():
    """Hilal şekerlik: soyadı ön duvara sarılı, hilalin koynunda yıldız kap."""
    g = hilal(100, 0.66, 0.44, 90)
    st = yildiz(33, 0.56).offset(3, JoinType.Round, 2, 32).translate((0, 50))
    kp = cizgi2([(0, 20), (0, -30)], 16)
    P = [kap("Hilal", g, 34, "zumrut", 3.4), kap("Yıldız", st, 26, "altin", 2.8), p("Köprü", (kp - g.offset(-3.4, JoinType.Round, 2, 48) - st.offset(-2.8, JoinType.Round, 2, 48)).extrude(10), "zumrut")]
    P += [sar("Yazı", y("YILMAZ AİLESİ", 11, "Marcellus-Regular", 150, 0, 0, ara=1.6), 100, 1.8, 17, "krem")]
    P += doldur(g.offset(-3.4, JoinType.Round, 2, 48), 4, 3, 15, 3, yuk=10) + doldur(st.offset(-2.8, JoinType.Round, 2, 48), 4, 2, 15, 5, ("altin", "krem"), "cikolata", 0.8, 9)
    return c(P, az=-10, el=36, sahne="krem", bosluk=1.12)


def u02():
    """Kubbe kapaklı şekerlik."""
    r = 62
    yv = [(0, 0)] + [(r, 0), (r, 46), (r - 3.5, 46), (r - 3.5, 4), (0, 4)]
    P = [p("Gövde", don3(yv, 96), "krem"), p("Ayak", don3([(0, 0), (r + 5, 0), (r + 5, 5), (r, 8), (0, 8)], 96), "zumrut"), p("Bilezik", don3([(r - 6, 46), (r + 3.5, 46), (r + 3.5, 51), (r - 6, 51)], 96), "zumrut")]
    km = top(rr(15, 17, 0, 0, -2), daire(7.5).translate((0, 6.5)), cok((-3, 13), (3, 13), (0, 17)))
    for i in range(12):
        P.append(sar(f"Kemer {i}", (km - km.offset(-2, JoinType.Miter, 2, 24)).scale((1, 1.1)), r, 1.4, 27, "altin", i * 30))
    pr = [(0, 51)] + [(r * math.cos(t) * (1 + 0.05 * math.sin(3 * t)), 51 + 60 * math.sin(t) ** 0.9) for t in np.linspace(0, math.pi / 2 - 0.12, 30)] + [(4, 116), (0, 118)]
    kb = don3(pr, 96)
    P.append(p("Kapak", kb, "zumrut"))
    P += [p("Alem", Manifold.sphere(5, 32).translate((0, 0, 119)) + sil(8, 2, n=24).translate((0, 0, 121)), "altin"), ayak(hilal(10, 0.72, 0.4, 90), 4, 2, 137, "altin", "Hilal")]
    P += serp([(-88, -52, 20), (84, -48, -35), (104, -20, 60), (-104, -18, 100)])
    return c(P, az=-8, el=13, sahne="yesil", bosluk=1.14)


def u03():
    """Üç gözlü ikramlık; arkasında cami silüeti, önünde aile adı."""
    w, d = 200, 78
    dis = kutu2(w, d, 8)
    P = [p("Gövde", cik(dis, 30, pah=1) - Manifold.batch_boolean([kutu2(60, d - 8, 5).extrude(40).translate((x, 0, 4)) for x in (-64, 0, 64)], OpType.Add), "lacivert")]
    P += [ayak(cami2(196, 62, 66), 4, 41.5, 28, "lacivert", "Silüet"), ayak(rr(180, 20, 2, 0, 14), 4, 41.5, 8, "lacivert", "Silüet kökü")]
    P += [ayak(y("DEMİR AİLESİ", 12, "Marcellus-Regular", 168, 0, 15, ara=2), 1.8, -38.4, 0, "altin", "Ad")]
    P += doldur(rr(60, 70, 5, -64), 4, 2, 15, 2, yuk=10) + doldur(rr(60, 70, 5, 0), 4, 2, 17, 8, ("altin", "bordo"), "cikolata", 0.85, 10) + doldur(rr(60, 70, 5, 64), 4, 2, 15, 4, yuk=10)
    return c(P, az=-14, el=24, sahne="kum")


def u04():
    """İki katlı ikramlık, tepesinde hilal tutamak."""
    def tab(r, z, ad):
        s = top(*[daire(r * 0.34).translate((r * 0.7 * math.cos(i * TAU / 10), r * 0.7 * math.sin(i * TAU / 10))) for i in range(10)], daire(r * 0.8))
        return p(ad, (cik(s, 16, pah=1) - s.offset(-3, JoinType.Round, 2, 48).extrude(20).translate((0, 0, 3.2))).translate((0, 0, z)), "krem"), s
    a, sa = tab(96, 6, "Alt tabak")
    b, sb = tab(66, 78, "Üst tabak")
    P = [a, b, p("Ayak", don3([(0, 0), (50, 0), (46, 7), (0, 7)], 96), "zumrut"), p("Direk", don3([(0, 6), (11, 6), (6, 20), (5, 45), (9, 62), (16, 78.5), (0, 78.5)], 48) + don3([(0, 80), (10, 80), (5, 92), (4, 118), (0, 118)], 48), "zumrut"),
         ayak(hilal(20, 0.72, 0.4, 90), 6, 3, 134, "altin", "Hilal tutamak", 0.8)]
    P += doldur(sa - daire(24), 10, 1, 17, 6) + doldur(sb - daire(20), 82, 1, 17, 9, ("altin", "bordo", "krem"), "cikolata", 0.85)
    return c(P, az=-12, el=17, sahne="mavi", bosluk=1.12)


def u05():
    """Kolonya ve şeker tepsisi."""
    t = top(rr(200, 84, 20))
    P = [p("Tepsi", cik(t, 16, pah=1) - rr(192, 76, 16).extrude(20).translate((0, 0, 4)), "ceviz")]
    P += [p("Şişe yuvası", (sil(18, 32) - sil(20, 28.4).translate((0, 0, 1))).translate((-58, 0, 3)), "altin"), p("Kap", don3([(0, 0), (30, 0), (42, 26), (39, 26), (28, 3), (0, 3)], 72).translate((42, 0, 3.4)), "krem")]
    P += [ayak(y("HOŞ GELDİNİZ", 7.4, "Marcellus-Regular", 130, 0, 8, ara=1.6), 1.6, -41.4, 0, "altin", "Yazı")]
    sv = don3([(0, 0), (25, 0), (25, 62), (20, 74), (8, 82), (8, 90), (0, 90)], 64)
    P += [Parca("~Kolonya", *_vf(sv.translate((-58, 0, 5))), "#D9B24A", "parlak"), p("~Şişe etiketi", (sil(34, 25.4, n=96) - sil(40, 24, n=96).translate((0, 0, -2))).translate((-58, 0, 20)), "krem"), p("~Şişe kapağı", sil(17, 11).translate((-58, 0, 93)), "altin", "metal")]
    P.append(tasi([sar("~Etiket yazısı", y("KOLONYA", 6, "Marcellus-Regular", 36, 0, 0, ara=0.6), 25.4, 0.5, 38, "ceviz")], T(-58, 0, 0))[0])
    P += tasi(doldur(daire(36), 14, 3, 15, 4, yuk=8), T(42, 0, 0))
    return c(P, az=-14, el=20, sahne="krem")


def _vf(m):
    g = m.to_mesh()
    return np.array(g.vert_properties)[:, :3], np.array(g.tri_verts)


# ------------------------------------------------ 2. çocuklar ve harçlık

def u06():
    """Bonbon biçimli harçlık kutusu: ortadan açılır, içine rulo para girer."""
    r, b = 27, 52
    yr = [(0, 0), (r, 0), (r, b - 10), (r - 3, b - 3), (11, b), (9, b + 4), (0, b + 4)]
    yy = don3(yr, 72)
    fan = Manifold.batch_boolean([don3([(0, 0), (8, 0), (27, 24), (25, 26.5), (0, 8)], 72)] + [Manifold.cube((60, 1.8, 30)).translate((-30, -0.9, 0)).rotate((0, 0, i * 22.5)) ^ don3([(0, 0), (9, 0), (29, 24), (26, 28), (0, 10)], 72) for i in range(8)], OpType.Add).translate((0, 0, b + 2))
    yar = yy + fan
    oy = sil(b - 7, r - 3, n=72)
    sag = (yar - oy.translate((0, 0, -1))).rotate((0, 90, 0))
    sol = (yar - oy.translate((0, 0, -1)) + (sil(20, r - 3.3, n=72) - sil(24, r - 5.4, n=72).translate((0, 0, -2))).translate((0, 0, -9))).rotate((0, -90, 0))
    a = 17
    P = [p("Sol yarım", sol.translate((-a - 4, 0, r)), "kirmizi"), p("Sağ yarım", sag.translate((a + 4, 0, r)), "krem")]
    gv = sil(b - 11, r + 1.6, n=72).rotate((0, 90, 0))
    P += [one("Ad", y("DEFNE", 12, "Baloo2-ExtraBold", 33, a + 4 + 22, 0), gv.translate((a + 4, 0, 0)), "kirmizi")]
    P[-1] = tasi([P[-1]], T(0, 0, r))[0]
    P += [one("Yazı", top(y("Bayram", 7.5, PAC, 38, -a - 4 - 21, 6), y("harçlığın", 7.5, PAC, 38, -a - 4 - 21, -7)), gv.translate((-a - 4 - b + 11, 0, 0)), "krem")]
    P[-1] = tasi([P[-1]], T(0, 0, r))[0]
    P += [p("~Para rulosu", (sil(70, 11) - sil(80, 8.8).translate((0, 0, -4))).rotate((0, 90, 0)).translate((-33, 0, r)), "kagit")]
    return c(P, az=-16, el=18, sahne="mavi")


def u07():
    """Ay kumbara."""
    R_ = 62
    g = cik(daire(R_), 46, pah=5).rotate((90, 0, 0)).translate((0, 23, R_ + 8)) + cik(kutu2(120, 62, 12), 14, pah=2)
    g -= Manifold.cube((40, 4.5, 40)).translate((-20, -2.2, 2 * R_ - 10))
    P = [p("Kumbara", g, "lacivert")]
    ay = hilal(44, 0.78, 0.42, 22)
    z = R_ + 8
    gz = top(*[cizgi2([(-27 + 8.5 * math.cos(t), 8 + 7 * math.sin(t)) for t in np.linspace(math.pi * 1.1, math.pi * 1.9, 9)], 2.2)])
    P += [ayak(ay, 3.6, -22, z, "sari", "Ay", 1), ayak(top(gz, cizgi2([(-24 + 6 * math.cos(t), -14 + 5 * math.sin(t)) for t in np.linspace(math.pi * 1.2, math.pi * 1.9, 8)], 2)), 1.4, -25, z, "lacivert", "Yüz"), ayak(daire(3.4).translate((-34, -8)), 1.2, -25, z, "somon", "Yanak")]
    P += [ayak(yildiz(r, 0.5).offset(1, JoinType.Round, 2, 16).translate((x, q)), 3, -22, z, "krem", f"Yıldız {i}", 0.6) for i, (x, q, r) in enumerate(((20, 8, 12), (36, -16, 7), (12, 38, 6)))]
    P += [ayak(y("KEREM", 9, "Baloo2-ExtraBold", 90, 0, 7), 1.8, -30.6, 0, "sari", "Ad")]
    P += [p("~Para", Manifold.cube((32, 1, 40)).translate((-16, -0.5, 2 * R_ - 8)), "kagit")]
    return c(P, az=-18, el=12, sahne="mavi", bosluk=1.14)


def u08():
    """Çocuğun şeker toplama sepeti."""
    r, h = 62, 78
    g = don3([(0, 0), (r, 0), (r, h), (r - 3, h), (r - 3, 3.5), (0, 3.5)], 96)
    for i in range(10):
        a = i * 36 + 18
        g -= (yildiz(6.5, 0.5).offset(0.6, JoinType.Round, 2, 16) if i % 2 else hilal(7, 0.76, 0.4, 20)).extrude(30).rotate((90, 0, 0)).translate((0, -r + 12, 62)).rotate((0, 0, a))
    P = [p("Sepet", g, "turuncu"), p("Ağız", don3([(r - 3.5, h - 1), (r + 3, h - 1), (r + 3, h + 5), (r - 3.5, h + 5)], 96), "krem"), p("Dip", don3([(0, 0), (r + 3, 0), (r + 3, 6), (0, 6)], 96), "krem")]
    t = np.linspace(0, math.pi, 50)
    P.append(boru("Sap", np.c_[(r + 1) * np.cos(t), np.zeros(50), h - 4 + 66 * np.sin(t)], 4.5, "krem"))
    P += [p(f"Sap pimi {q}", sil(10, 7).rotate((0, 90, 0)).translate((q * r - 5, 0, h - 8)), "krem") for q in (-1, 1)]
    P += [sar("Ad", y("ELİF", 24, "Baloo2-ExtraBold", 90), r, 2.4, 33, "krem")]
    P += doldur(daire(r - 3), h - 26, 3, 16, 7, yuk=8) + serp([(-92, -40, 30), (88, -50, -20), (104, -24, 70)])
    return c(P, az=-14, el=18, sahne="krem", bosluk=1.1)


def u09():
    """Harçlık feneri: küçük fener kutunun içine para sarılıp konur."""
    def bir(x, yy, r, ren, ad, a):
        al = CrossSection.circle(25, 6)
        g = al.extrude(60) - al.offset(-2.6, JoinType.Miter).extrude(70).translate((0, 0, 3))
        km = top(rr(13, 30, 0, 0, 24), daire(6.5).translate((0, 39)), cok((-3, 44), (3, 44), (0, 49)))
        for i in range(6):
            g -= km.extrude(30).rotate((90, 0, 0)).translate((0, -10, 0)).rotate((0, 0, 30 + 60 * i))
        ct = Manifold.batch_boolean([al.offset(3, JoinType.Miter).extrude(4), al.offset(1, JoinType.Miter).extrude(20, scale_top=(0.3, 0.3)).translate((0, 0, 4)), sil(6, 3).translate((0, 0, 22))], OpType.Add).translate((0, 0, 60))
        P = [p("Fener", g, ren), p("Dip", al.offset(3, JoinType.Miter).extrude(5), "altin"), p("Kapak", ct, "altin"), ayak(daire(8) - daire(5.4), 3, 1.5, 93, "altin", "Halka")]
        b = rr(40, 14, 3)
        P += tasi([kat("Ad plakası", b, 0, 2.4, "krem", 0.4), kat("Ad", y(ad, 7.4, "Baloo2-ExtraBold", 34), 2, 3.6, ren)], T(0, -24.2, 11), R("x", 90))
        P.append(rulo(0, 0, 3.4, 48, 10))
        return tasi(P, T(x, yy, 0), R("z", a))
    return c(bir(-62, 8, 0, "zumrut", "ELİF", -6) + bir(0, -12, 0, "kirmizi", "YUSUF", 0) + bir(62, 8, 0, "lacivert", "ZEYNEP", 6), az=-8, el=14, sahne="kum", olcu=bir(0, 0, 0, "zumrut", "ELİF", 0))


def u10():
    """İlk orucum madalyası."""
    kn = top(*[daire(9).translate((48 * math.cos(i * TAU / 20), 48 * math.sin(i * TAU / 20))) for i in range(20)], daire(50))
    L = [kat("Madalya", kn, 0, 5, "altin", 1), kat("Zemin", daire(46), 4, 6, "lacivert"), kat("Hilal", hilal(17, 0.76, 0.4, 20).translate((-3, 20)), 5, 8, "sari", 0.4), kat("Yıldız", yildiz(7, 0.5).translate((9, 22)), 5, 8, "sari", 0.4),
         kat("Yazı", y("İLK ORUCUM", 11, "Baloo2-ExtraBold", 80, 0, -8), 5, 7.6, "beyaz"), kat("Ad", y("Ahmet · 2027", 7, "Baloo2-ExtraBold", 66, 0, -24), 5, 7.2, "sari"), kat("Kulp", rr(34, 12, 4, 0, 60) - rr(26, 5, 2, 0, 61), 0, 4, "altin")]
    ser = [kat("~Kurdele", top(cizgi2([(-4, 61), (-34, 190)], 22), cizgi2([(4, 61), (34, 190)], 22)) ^ rr(200, 200, 0, 0, 160.5), 1.2, 2.6, "kirmizi"), kat("~Kurdele çizgi", top(cizgi2([(-4, 61), (-34, 190)], 6), cizgi2([(4, 61), (34, 190)], 6)) ^ rr(200, 200, 0, 0, 160.5), 2.4, 3, "beyaz")]
    return c(kapi(700, 520, "kapi", False) + duvar(L + ser), az=-16, el=5, odak=((-74, -8, -66), (74, 0, 92)), bosluk=1.06, sahne="krem", olcu=duvar(L))


# ------------------------------------------------ 3. Ramazan boyunca

def u11():
    """30 çekmeceli iftar takvimi; cami biçimli dolap."""
    w, cw, ch, d = 176, 27, 23, 42
    gv = top(rr(w, 122, 2, 0, 61), kubbe2(52, 0, 120, False), kubbe2(17, -66, 120, False), kubbe2(17, 66, 120, False))
    P = [ayak(gv, d, d / 2, 0, "lacivert", "Dolap"), ayak(rr(3, 12, 0, 0, 186) + hilal(9, 0.74, 0.42, 90).translate((0, 199)), 4, 2, 0, "altin", "Alem"), taban(214, 54, 6, "altin", 4)]
    for q in (-1, 1):
        m = don3([(0, 0), (9, 0), (9, 100), (12, 104), (12, 109), (8, 110), (8, 150), (11, 153), (11, 157), (8.5, 158), (0, 192)], 48)
        P += [p(f"Minare {q}", m.translate((q * 97, 4, 4)), "krem")]
    renk = ("krem", "altin", "zumrut", "somon")
    for i in range(30):
        x, z = -70 + (i % 6) * 28, 110.5 - (i // 6) * 23.1
        on = 24 if i == 15 else 0
        r = renk[(i * 3 + i // 6) % 4]
        P.append(ayak(rr(cw - 1.5, ch - 2, 2), 3 + on, -d / 2 + 1, z, r, f"Çekmece {i + 1}", 0.6))
        P.append(ayak(y(str(i + 1), 9.5, "Baloo2-ExtraBold", 22, x=x - x), 1.4, -d / 2 - 1.8 - on, z, "lacivert" if r in ("krem", "altin", "somon") else "krem", f"Gün {i + 1}"))
        P[-1] = tasi([P[-1]], T(x, 0, 0))[0]
        P[-2] = tasi([P[-2]], T(x, 0, 0))[0]
        if on:
            P += tasi(serp([(0, 0, 15)], ("kirmizi",), 0.85), T(x, -d / 2 - 11, z + 8))
    P += [ayak(y("HOŞ GELDİN", 9, "Marcellus-Regular", 80, 0, 143, ara=1), 1.6, -d / 2 + 0.4, 0, "altin", "Yazı"), ayak(y("RAMAZAN", 9, "Marcellus-Regular", 70, 0, 130, ara=1), 1.6, -d / 2 + 0.4, 0, "altin", "Yazı 2")]
    return c(P, az=-16, el=8, sahne="kum", bosluk=1.18)


def u12():
    """Hurmalık: Selçuklu yıldızı kap, ortasında çekirdek gözü."""
    s = sekiz(100, 2)
    P = [kap("Yıldız kap", s, 26, "petrol", 3.4), p("Çekirdek kabı", (sil(30, 27) - sil(40, 24).translate((0, 0, 3))), "altin")]
    ic = s.offset(-3.4, JoinType.Round, 2, 32) - daire(28)
    rg = np.random.default_rng(4)
    h = []
    for k, (r, n) in enumerate(((42, 10), (59, 13), (77, 8), (50, 12))):
        for i in range(n):
            a = i * TAU / n + (0 if k == 2 else k * 0.3)
            h.append(Manifold.sphere(1, 20).scale((16, 8.4, 8)).rotate((0, rg.uniform(-12, 12), math.degrees(a) + (0 if k == 2 else rg.uniform(70, 110)))).translate((r * math.cos(a), r * math.sin(a), 12 + (11 if k == 3 else 0))))
    del ic
    P.append(yig("~Hurma", h, "hurma"))
    P.append(yig("~Çekirdek", [Manifold.sphere(1, 12).scale((9, 3, 3)).rotate((0, 10, q)).translate((x, yy, 8)) for x, yy, q in ((-6, 3, 20), (7, -5, 80), (3, 9, 140))], "ahsap"))
    return c(P, az=-6, el=34, sahne="krem", bosluk=1.1)


def u13():
    """Oruç çetelesi: tutulan her gün için deliğe bir yıldız takılır."""
    L = [kat("Levha", rr(200, 128, 10), 0, 7, "krem", 1), kat("Üst bant", rr(200, 34, 10, 0, 47) + rr(200, 17, 0, 0, 38.5), 6, 9, "zumrut", 0.5), kat("Ad", y("YUSUF'UN ORUÇLARI", 11, "Baloo2-ExtraBold", 150, 14, 47), 8, 10.6, "krem"), kat("Hilal", hilal(11, 0.76, 0.4, 20).translate((-78, 47)), 8, 10.6, "sari")]
    yv, yl, sy, cr = [], [], [], []
    for i in range(30):
        x, z = -82 + (i % 10) * 18.2, 12 - (i // 10) * 28
        cr.append((daire(8) - daire(6.6)).translate((x, z)))
        if i < 17:
            yl.append(yildiz(8, 0.52).offset(0.8, JoinType.Round, 2, 16).translate((x, z)))
        else:
            sy.append(y(str(i + 1), 5.2, "Baloo2-ExtraBold", 11, x, z))
            yv.append(daire(6.6).translate((x, z)))
    L += [kat("Yuva", top(*cr), 6, 8, "altin"), kat("Yıldızlar", top(*yl), 6, 11.5, "sari", 0.8), kat("Gün sayıları", top(*sy), 6.5, 7.8, "zumrut")]
    P = egik(L, 14, 0, 0)
    P = tasi(P, T(0, 0, 64)) + [p("Ayak", cik(kutu2(150, 60, 6), 9, pah=1).translate((0, 2, 0)), "zumrut")]
    P = tasi([q for q in P if q.ad != "Ayak"], T(0, 2, 4)) + [q for q in P if q.ad == "Ayak"]
    P += [yig("~Yedek yıldız", [cik(yildiz(8, 0.52).offset(0.8, JoinType.Round, 2, 16), 5, pah=0.8).rotate((0, 0, a)).translate((x, yy, 0)) for x, yy, a in ((88, -46, 20), (104, -34, 50), (78, -58, 5))], "sari", "pla")]
    return c(P, az=-12, el=16, sahne="yesil", bosluk=1.12)


def u14():
    """İftar ve bayram sofrası isimlikleri."""
    def bir(ad, x, yy, a, r1, r2):
        h = hilal(24, 0.78, 0.4, 24)
        P = [ayak(h, 7, 3.5, 30, r1, "Hilal", 0.8), ayak(yildiz(6.5, 0.5).offset(0.6, JoinType.Round, 2, 16).translate((9, 3)) + cizgi2([(9, 3), (9, -25)], 1.6), 5, 2.5, 30, r2, "Yıldız"), taban(78, 30, 15, r1, 6), ayak(y(ad, 8.4, PAC, 68, 0, 8), 1.8, -14.6, 0, r2, "Ad")]
        return tasi(P, T(x, yy, 0), R("z", a))
    P = bir("Anneannem", -68, 26, -8, "zumrut", "altin") + bir("Dedem", 42, 34, 8, "lacivert", "altin") + bir("Ayşe", -22, -34, -2, "krem", "kiremit") + bir("Mehmet", 84, -28, 6, "bordo", "altin")
    return c(P, az=-10, el=24, sahne="krem", olcu=bir("Dedem", 0, 0, 0, "zumrut", "altin"))


def u15():
    """Cami silüetli peçetelik."""
    s = cami2(150, 92, 100)
    ic = top(*[top(rr(9, 16, 0, x, 8), daire(4.5).translate((x, 16)), cok((x - 2, 20), (x + 2, 20), (x, 23))) for x in (-34, -17, 0, 17, 34)])
    P = [ayak(s - ic, 4.5, -17, 8, "zumrut", "Ön silüet", 0.5), ayak(s, 4.5, 21.5, 8, "zumrut", "Arka silüet", 0.5), taban(160, 56, 10, "altin", 6)]
    for i in range(7):
        P.append(p(f"~Peçete {i}", cik(kutu2(118, 118, 3), 3.6, pah=1).rotate((90, 0, 0)).translate((0, 14 - i * 4.4, 69 + (i % 2) * 1.5)), "beyaz" if i % 3 else "pudra"))
    P.append(ayak(y("AFİYET OLSUN", 5.4, "Marcellus-Regular", 120, 0, 5, ara=1), 1.4, -27.5, 0, "zumrut", "Yazı"))
    return c(P, az=-16, el=14, sahne="mavi", bosluk=1.12)


# ------------------------------------------------ 4. ışık ve süs

NOKTA = {"İ": "00100 00000 01110 00100 00100 00100 01110", "Y": "10001 10001 01010 00100 00100 00100 00100", "B": "11110 10001 10001 11110 10001 10001 11110", "A": "01110 10001 10001 11111 10001 10001 10001",
         "R": "11110 10001 10001 11110 10100 10010 10001", "M": "10001 11011 10101 10101 10001 10001 10001", "L": "10000 10000 10000 10000 10000 10000 11111"}


def u16():
    """Masa mahyası: iki minare arasında ışıklı yazı; yazı çerçevesi değişir."""
    k, P = 3.35, [taban(236, 56, 14, "siyah", 5)]
    for q in (-1, 1):
        P.append(p(f"Minare {q}", don3([(0, 0), (10, 0), (10, 10), (7.5, 14), (7.5, 104), (11, 109), (11, 114), (7, 115), (7, 158), (10, 162), (10, 166), (7.5, 167), (0, 212)], 48).translate((q * 104, 0, 10)), "krem"))
        P += [p(f"Şerefe ışığı {q}{i}", (sil(2.4, r + 0.7) - sil(5, r - 1).translate((0, 0, -1))).translate((q * 104, 0, z)), "isik", "isik", 6.0) for i, (r, z) in enumerate(((11, 120.4), (10, 173)))]
    teller, nk = [], []
    for s, z0 in (("İYİ", 158), ("BAYRAMLAR", 118)):
        n = len(s) * 6 - 1
        for i in range(7):
            z = z0 + 24 - i * k * 1.1
            teller.append(Manifold.cube((208, 1.2, 1.2)).translate((-104, -0.6, z - 0.6)))
            for j, h in enumerate(s):
                for m, v in enumerate(NOKTA[h].split()[i]):
                    if v == "1":
                        nk.append(Manifold.sphere(1.45, 10).translate(((j * 6 + m - (n - 1) / 2) * k, -0.9, z)))
    P += [p("Teller", Manifold.batch_boolean(teller, OpType.Add), "siyah"), Parca("Işıklı yazı", *(lambda q: (q.V, q.F))(yig("x", nk, "isik")), "isik", "isik", guc=9.0)]
    bd = top(rr(150, 34, 0, 0, 17), kubbe2(34, 0, 32), kubbe2(17, -46, 32, False), kubbe2(17, 46, 32, False))
    pn = top(*[top(rr(7, 13, 0, x, 14), daire(3.5).translate((x, 20.5))) for x in range(-63, 64, 14)])
    P += [ayak(bd - pn, 26, 13, 12, "krem", "Cami"), ayak(pn, 20, 8, 12, "isik", "Pencereler", tur="isik", guc=3.0), ayak(y("YILMAZ AİLESİ", 6.4, "Marcellus-Regular", 130, 0, 7, ara=1.4), 1.6, -27.6, 0, "altin", "Ad", tur="isik", guc=1.0)]
    return c(P, az=-10, el=5, sahne="gece", bosluk=1.16)


def u17():
    """Selçuklu yıldızlı fener."""
    al = CrossSection.circle(48, 8).rotate(22.5)
    ap = 48 * math.cos(math.pi / 8)
    g = al.extrude(112) - al.offset(-3, JoinType.Miter).extrude(120).translate((0, 0, -2))
    ds = []
    for z in (22, 56, 90):
        ds.append((sekiz(14.5) - sekiz(9)).translate((0, z)))
        ds.append(sekiz(6).translate((0, z)))
    for z in (39, 73):
        ds += [kutu2(7, 7).rotate(45).translate((x, z)) for x in (-11, 11)] + [kutu2(5, 5).rotate(45).translate((0, z))]
    d = top(*ds) ^ rr(31, 104, 0, 0, 56)
    bag = top(*[rr(1.6, 30, 0, 0, z).rotate(0) for z in (22, 56, 90)], *[rr(30, 1.6, 0, 0, z) for z in (22, 56, 90)])
    d = d - bag
    for i in range(8):
        g -= d.extrude(20).rotate((90, 0, 0)).translate((0, -ap + 10, 0)).rotate((0, 0, 45 * i))
    P = [p("Kafes", g.translate((0, 0, 10)), "lacivert"), p("Dip", al.offset(6, JoinType.Miter).extrude(6) + al.offset(2, JoinType.Miter).extrude(11), "altin"), p("Işık", sil(104, 36).translate((0, 0, 14)), "isik", "isik", 2.6)]
    P += [p("Çatı", al.offset(7, JoinType.Miter).extrude(6).translate((0, 0, 121)) + al.offset(2, JoinType.Miter).extrude(30, scale_top=(0.32, 0.32)).translate((0, 0, 127)) + don3([(0, 156), (15, 156), (17, 164), (12, 174), (3, 182), (0, 182)], 48), "altin"), ayak(daire(14) - daire(10.5), 4, 2, 193, "altin", "Halka")]
    return c(P, az=-10, el=8, sahne="gece", bosluk=1.1)


def u18():
    """Işıklı hilal isimlik."""
    h = hilal(92, 0.80, 0.34, 18)
    z = 104
    ad = y("Yılmaz", 42, PAC, 152, 20, 0, kalin=0.7)
    P = [ayak(h, 20, 10, z, "krem", "Hilal gövde", 1), ayak(h.offset(-4, JoinType.Round, 2, 48), 2, -9.4, z, "isik", "Işıklı hilal", tur="isik", guc=4.2), ayak(ad, 9, -9, z, "turuncu", "Ad"), ayak(y("AİLESİ", 9, "Marcellus-Regular", 60, 40, -46, ara=2.4, kalin=0.3) + cizgi2([(-70, -51.4), (70, -51.4)], 2.6), 4, -9, z, "siyah", "Ailesi"), taban(150, 56, 16, "ceviz", 8)]
    return c(P, az=-14, el=6, sahne="antrasit", bosluk=1.1)


def u19():
    """Katmanlı gece lambası."""
    d = daire(88)
    z = 100
    P = [ayak(daire(96) - daire(87), 46, 23, z, "ahsap", "Çerçeve", 1), taban(120, 60, 12, "ceviz", 6), ayak(d, 2, 21, z, "#5B8FC9", "Gök", tur="isik", guc=0.9), ayak(daire(24).translate((-34, 42)), 1.6, 19, z, "isik", "Ay", tur="isik", guc=5.0)]

    def tepe(y0, g, f, k):
        return cok(*[(x, y0 + g * math.sin(x / k + f)) for x in np.linspace(-100, 100, 60)], (100, -120), (-100, -120))
    P += [ayak(tepe(-4, 9, 0.5, 26) ^ d, 3, 14, z, "#41699C", "Tepe 1", tur="isik", guc=0.55), ayak(top(cami2(150, 70, 84).translate((8, -22)), rr(200, 90, 0, 0, -66)) ^ d, 3, 6, z, "#2A5288", "Cami", tur="isik", guc=0.42),
          ayak(top(tepe(-36, 7, 2.0, 19), *[top(rr(10, 34, 0, x, -38 + q), cok((x - 7, -21 + q), (x + 7, -21 + q), (x, -13 + q))) for x, q in ((-62, 2), (-46, -3), (50, -2), (66, 3))]) ^ d, 3, -3, z, "#1B3A68", "Mahalle", tur="isik", guc=0.32), ayak((tepe(-62, 6, 0.2, 15)) ^ d, 3, -12, z, "#0E2144", "Ön", tur="isik", guc=0.25)]
    P.append(ayak(y("Nice bayramlara", 8, PAC, 104, 0, -74), 2, -14.4, z, "isik", "Yazı", tur="isik", guc=2.5))
    return c(P, az=-12, el=5, sahne="gece", bosluk=1.08)


def yaprak(r, a, e, i, h=3, L=17, W=7):
    yp = CrossSection.hull(daire(1).translate((0, L)) + daire(W).translate((0, 1)) + daire(1.2).translate((0, 2 - L)))
    f = (yp - cizgi2([(0, 4 - L), (0, L - 4)], 1.1)).rotate(a - 90 + e)
    return f.translate((r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))


def cicek(x, yy, r, ren, z0, ad):
    f = top(*[daire(r * 0.52).translate((r * 0.62 * math.cos(i * TAU / 5), r * 0.62 * math.sin(i * TAU / 5))) for i in range(5)])
    return [kat(ad, f.translate((x, yy)), z0, z0 + 5, ren, 1.6), kat(ad + " göbek", daire(r * 0.34).translate((x, yy)), z0 + 3, z0 + 6.5, "altin", 1)]


def u20():
    """Hilal kapı süsü."""
    h = hilal(104, 0.77, 0.34, 40)
    L = [kat("Hilal", h, 0, 6, "altin", 1)]
    for i, a in enumerate(range(118, 322, 9)):
        s = math.sin(math.radians((a - 110) / 222 * 180))
        r = 104 - 15 * s
        L.append(kat(f"Yaprak {i}", yaprak(r + (7 if i % 2 else -7) * s, a, (48 if i % 2 else -48), i, W=4 + 3 * s, L=10 + 7 * s), 2, 9 + (i % 3) * 1.4, ("yesil", "adacayi", "zumrut")[i % 3], 0.5))
    for i, (a, r, ren) in enumerate(((196, 15, "bordo"), (222, 18, "krem"), (250, 15, "kiremit"), (172, 11, "krem"), (272, 10, "bordo"))):
        q = math.radians(a)
        L += cicek(88 * math.cos(q), 88 * math.sin(q), r, ren, 9, f"Çiçek {i}")
    L += [kat("Yıldız", yildiz(27, 0.56).offset(3, JoinType.Round, 2, 24).translate((36, 22)), 3, 9, "krem", 0.8), kat("Harf", y("Y", 21, FRA, 30, 36, 21), 8, 11, "bordo"), kat("İp", cizgi2([(36, 46), (4, 101.5)], 1.6), 2, 4, "altin")]
    L += [kat("Bant", rr(150, 40, 6, 40, -42), 5, 13, "krem", 1), kat("Yazı", y("İyi Bayramlar", 14, PAC, 136, 40, -35), 12, 15, "bordo", 0.3), kat("Aile", y("YILMAZ AİLESİ", 5, SA, 120, 40, -55.5, ara=1.2), 12, 14, "zumrut")]
    return c(kapi(760, 520, "koyukapi") + duvar(L), az=-14, el=5, odak=((-112, -14, -108), (118, 0, 108)), bosluk=1.03, sahne="krem")


# ------------------------------------------------ 5. iş yerleri

def u21():
    """Logolu çikolata kutusu."""
    w, d = 200, 132
    P = [p("Kutu", cik(kutu2(w, d, 6), 26, pah=0.8) - kutu2(w - 7, d - 7, 4).extrude(30).translate((0, 0, 3)), "siyah")]
    iz = top(*[rr(1.6, d - 8, 0, -96.5 + i * 32.17) for i in range(1, 6)], *[rr(w - 8, 1.6, 0, 0, -62.5 + i * 31.25) for i in range(1, 4)])
    P.append(p("Bölmeler", iz.extrude(16).translate((0, 0, 2.5)), "siyah"))
    ren, M = ("altin", "cikolata", "krem"), {}
    for i in range(6):
        for j in range(4):
            M.setdefault(ren[(i + j) % 3], []).append(cik(kutu2(25, 24, 4), 17, pah=3.5).translate((-80.4 + i * 32.17, -46.9 + j * 31.25, 3.5)))
    P += [yig("~Çikolata " + r, L, r) for r, L in M.items()]
    k = [kat("Kapak", rr(204, 136, 7), 0, 9, "siyah", 1), kat("Kapak çerçevesi", rr(190, 122, 4) - rr(187, 119, 3), 8, 9.8, "altin"), *logo_kat("yatay", 32, 0, 26, 8, 10.6, "beyaz"), kat("Yazı", y("Bayramınız kutlu olsun", 11, PAC, 160, 0, -18), 8, 10.4, "altin"), kat("Alt yazı", y("SİZİN LOGONUZ · SİZİN MESAJINIZ", 4.6, SA, 160, 0, -42, ara=1), 8, 10, "beyaz")]
    P += tasi(egik(k, 16, 0, 0), T(0, 100, 66))
    return c(P, az=-16, el=28, sahne="kum", bosluk=1.18, olcu=P[:2] + [q for q in tasi(k, T(0, 0, 26))])


def u22():
    """Kurumsal bayram tebrik plaketi."""
    lv = top(rr(128, 90, 0, 0, 45), CrossSection.hull(daire(64).translate((0, 90)) ^ rr(200, 200, 0, 0, 190)) + cok((-26, 148), (26, 148), (0, 170)))
    lv = lv.offset(-3, JoinType.Round, 2, 32).offset(3, JoinType.Round, 2, 32)
    L = [ayak(lv, 12, 6, 14, "lacivert", "Levha", 1.2), ayak(lv.offset(-4, JoinType.Round, 2, 48) - lv.offset(-5.4, JoinType.Round, 2, 48), 1.8, -5.4, 14, "altin", "Çerçeve"), ayak(hilal(20, 0.76, 0.4, 22).translate((-3, 122)), 2.6, -5.4, 14, "altin", "Hilal", 0.3), ayak(yildiz(8, 0.45).translate((11, 124)), 2.6, -5.4, 14, "altin", "Yıldız", 0.3),
         ayak(y("Ramazan", 15, FRA, 108, 0, 84), 2.2, -5.4, 14, "krem", "Yazı 1", 0.2), ayak(y("Bayramınız", 15, FRA, 108, 0, 64), 2.2, -5.4, 14, "krem", "Yazı 2", 0.2), ayak(y("kutlu olsun", 11, PAC, 108, 0, 44), 2.2, -5.4, 14, "altin", "Yazı 3")]
    q = logo_kat("yatay", 20, 0, 19, 0, 1.8, "beyaz")
    L += tasi(q, T(0, -5.4, 14), R("x", 90)) + [taban(150, 50, 17, "ceviz", 4, 2)]
    return c(L, az=-18, el=8, sahne="krem", bosluk=1.12)


def u23():
    """Kasa üstü şekerlik: önünde logo, arkasında kartvizit."""
    P = [p("Gövde", cik(kutu2(150, 110, 10), 40, pah=1.2) - cik(kutu2(140, 74, 7), 50, 4).translate((0, -12, 0)) - Manifold.cube((96, 12, 60)).translate((-48, 33, 8)), "turuncu"), p("Kart arkası", cik(rr(110, 34, 5), 6, pah=1).rotate((90, 0, 0)).translate((0, 52, 50)), "turuncu")]
    P += tasi(logo_kat("yatay", 23, -28, 0, 0, 2, "beyaz", "siyah"), T(0, -54.6, 20), R("x", 90)) + [ayak(y("İyi Bayramlar", 7.6, PAC, 62, 38, 20), 1.8, -54.6, 0, "siyah", "Yazı")]
    P += tasi([p("~Kartlar", Manifold.cube((88, 8, 54)).translate((-44, 35, 9)), "beyaz")] + tasi(logo_kat("~x" if False else "yatay", 13, 0, 0, 0, 0.5, "siyah"), T(0, 35, 51), R("x", 90)))
    for q in P[-2:]:
        q.ad = "~" + q.ad
    P += doldur(rr(138, 72, 7, 0, -12), 12, 3, 15, 11, yuk=9)
    return c(P, az=-16, el=24, sahne="mavi", bosluk=1.14)


def u24():
    """Hediye paketi etiketleri."""
    def ta(cs, r, ic, x, yy, a, dx=0.0, dz=0.0):
        L = [kat("Etiket", cs - daire(2.4).translate((dx, dz)), 0, 3, r, 0.5)] + ic
        return tasi(L, T(x, yy, 0), R("z", a))
    fn = top(rr(40, 44, 3, 0, -4), cok((-24, 17), (24, 17), (12, 32), (-12, 32)), rr(48, 6, 1.5, 0, -28), daire(8).translate((0, 36)))
    yz = sekiz(33, 2)
    hl = hilal(38, 0.70, 0.46, 90)
    dk = rr(74, 40, 8)
    P = ta(fn, "zumrut", logo_kat("simge", 20, 0, -2, 2.5, 4.4, "krem", "turuncu"), -68, 30, 8, 0, 36.5)
    P += ta(yz, "lacivert", [kat("Yazı", top(y("İYİ", 8, BB, 40, 0, 7, ara=0.6), y("BAYRAMLAR", 8, BB, 42, 0, -5, ara=0.4)), 2.5, 4.4, "altin")], 10, 36, -6, 0, 25.5)
    P += ta(dk, "krem", [kat("Yazı", top(y("SİZİN", 7, SA, 44, 6, 6, ara=0.5), y("LOGONUZ", 7, SA, 50, 6, -6, ara=0.5)), 2.5, 4.2, "kiremit")], -48, -40, -5, -30, 0)
    P += ta(hl, "altin", [kat("Yazı", y("Elif'e", 11, PAC, 32, 0, -23), 2.5, 4.4, "lacivert")], 86, 26, -14, -30.5, 3)
    P += ta(rr(74, 40, 8), "turuncu", logo_kat("yatay", 19, 5, 0, 2.5, 4.4, "beyaz", "siyah"), 46, -42, 6, -31, 0)
    def ip(x, yy, a):
        t = np.linspace(0, 1, 30)
        V, F = tup(np.c_[x + math.cos(a) * 34 * t + 5 * np.sin(5 * t) * t, yy + math.sin(a) * 34 * t, 3.6 - 2 * t], 0.9, 10)
        return Parca("~İp", V, F, "ahsap")
    P += [ip(-73, 66, 1.9), ip(12.7, 61.5, 1.3), ip(-78, -37.5, 2.9), ip(57, 36, 2.2), ip(15, -45, -1.9)]
    tek = ta(dk, "krem", [], 0, 0, 0, -30, 0)
    return c(P, az=-8, el=52, sahne="kum", bosluk=1.1, olcu=tek)


def u25():
    """Karekodlu bayram tebriği."""
    h = hilal(74, 0.80, 0.30, 90)
    z = 88
    P = [ayak(h, 12, 6, z, "altin", "Hilal", 1.2), ayak(rr(74, 108, 6, 0, 22), 9, 4.5, z, "krem", "Kart", 0.8), ayak(qr2("https://instagram.com/boydelabs", 56).translate((0, 40)), 1.6, -4.2, z, "lacivert", "Karekod"), ayak(y("Bayram mesajımız", 6.6, PAC, 64, 0, 1), 1.6, -4.2, z, "bordo", "Yazı"), ayak(y("OKUTUN, DİNLEYİN", 4, SA, 60, 0, -11, ara=0.5), 1.4, -4.2, z, "lacivert", "Alt yazı"), taban(130, 50, 17, "lacivert", 6)]
    P += tasi(logo_kat("yatay", 12, 0, 0, 0, 1.6, "beyaz"), T(0, -24.6, 8.5), R("x", 90))
    return c(P, az=-16, el=9, sahne="yesil", bosluk=1.12)


# ------------------------------------------------ 6. aile ve misafir

def u26():
    """Ayakta Bayram yazısı."""
    a = y("Bayram", 50, PAC, 196, kalin=0.8)
    tz = 17 + y("B", 50 * 1.0, PAC).bounds()[3] * en(a) / max(en(y("Bayram", 50, PAC, kalin=0.8)), 1)
    a = a ^ rr(400, 200, 0, 0, 101 - tz)
    P = [ayak(a, 20, 10, tz, "zumrut", "Yazı", 1), taban(216, 62, 18, "ceviz", 29), ayak(y("YILMAZ AİLESİ · 2027", 7, "Marcellus-Regular", 130, 0, 9, ara=1.4), 1.6, -30.4, 0, "krem", "Aile"), ayak(hilal(15, 0.75, 0.4, 20) + cizgi2([(-2, -14), (-2, -78)], 3.2), 6, 15, 90, "altin", "Hilal", 0.6)]
    P[-1] = tasi([P[-1]], T(62, 6, 0))[0]
    return c(P, az=-18, el=10, sahne="krem")


def u27():
    """Bayram hatırası çerçevesi."""
    def kemer(w, h):
        r = w * 0.62
        return CrossSection.hull((daire(r).translate((r - w / 2, h)) ^ daire(r).translate((w / 2 - r, h)) ^ rr(400, 400, 0, 0, h + 200)) + rr(w, 2, 0, 0, h)) + rr(w, h, 0, 0, h / 2)
    d, i = kemer(140, 104), kemer(104, 92).translate((0, 20))
    z = 8
    P = [ayak(d - i, 12, 6, z, "petrol", "Çerçeve", 1), ayak(d.offset(-3, JoinType.Round, 2, 32), 3, 6, z, "petrol", "Arkalık"), ayak(i.offset(2.6, JoinType.Round, 2, 32) - i, 2, -5.4, z, "altin", "İç çizgi"), ayak(i, 0.6, 2.9, z, "#D8CDB8", "~Fotoğraf")]

    def kisi(x, b, r, sac, yy):
        gv = top(rr(b * 0.42, b * 0.62, b * 0.14, x, 20 + b * 0.31)) ^ i
        return [ayak(gv, 0.5, yy, z, r, "~Kişi"), ayak(daire(b * 0.15).translate((x, 20 + b * 0.77)), 0.5, yy, z, "#E3B992", "~Baş"), ayak((daire(b * 0.17).translate((x, 20 + b * 0.79)) ^ rr(60, 40, 0, x, 20 + b * 0.79 + 20)), 0.5, yy - 0.3, z, sac, "~Saç")]
    P += kisi(-24, 84, "gok", "#3A2A20", 2.2) + kisi(22, 78, "kiremit", "#5A3A22", 2.2) + kisi(-4, 52, "hardal", "#2A1D15", 1.5) + kisi(39, 44, "adacayi", "#3A2A20", 1.5)
    P += [ayak(y("Bayram hatırası 2027", 7, PAC, 116, 0, 9.6), 1.8, -5.4, z, "krem", "Yazı"), taban(160, 48, 11, "ceviz", 5)]
    return c(P, az=-16, el=8, sahne="yesil", bosluk=1.1)


def u28():
    """Yıldız bardak altlıkları ve standı."""
    s = sekiz(48, 1.5)
    mt = top(sekiz(37) - sekiz(34), sekiz(22) - sekiz(19.5), *[cizgi2([(22 * math.cos(q), 22 * math.sin(q)), (34 * math.cos(q), 34 * math.sin(q))], 2) for q in np.arange(8) * TAU / 8])

    def bir(r, v, ad="Altlık"):
        return [kat(ad, s, 0, 4, r, 0.5), kat(ad + " motif", mt, 3.4, 5, v)]
    P = tasi(bir("petrol", "altin"), T(-62, -18, 0), R("z", 8)) + tasi(bir("krem", "kiremit"), T(26, -46, 0), R("z", -12))
    st = []
    for i, (r, v) in enumerate((("bordo", "altin"), ("lacivert", "altin"), ("zumrut", "krem"), ("krem", "petrol"))):
        st += tasi(bir(r, v), T(0, 12 - i * 8, 52), R("x", 90))
    st += [p("Stand", cik(kutu2(70, 50, 6), 14, pah=1) - Manifold.cube((60, 33, 30)).translate((-30, -17, 5)), "ceviz")]
    P += tasi(st, T(70, 34, 0), R("z", -10))
    dis = [(20, 0), (22, 4), (16, 26), (18, 42), (23, 57)]
    cy = don3([(0, 0), *dis, (0, 57)], 72)                  # dekor: çay bardağın dış yüzüne kadar dolu çizilir
    bd = don3([(23, 57), (25, 68), (23.8, 68), (21.8, 57)], 72)
    P += tasi([p("~Bardak", bd, "beyaz", "cam"), p("~Çay", cy, "cay", "parlak")], T(-62, -18, 5))
    return c(P, az=-10, el=26, sahne="krem", bosluk=1.08, olcu=bir("krem", "altin"))


def u29():
    """Buzdolabı mıknatısları."""
    L = []

    def ek(x, z, *k):
        L.extend(tasi(list(k), T(x, z, 0)))
    ek(-74, 30, kat("Hilal", hilal(27, 0.76, 0.38, 20), 0, 5, "altin", 1), kat("Hilal yıldız", yildiz(11, 0.5).offset(0.8, JoinType.Round, 2, 16).translate((11, 2)), 0, 5, "altin", 0.8), kat("Hilal bağ", cizgi2([(-16, 0), (8, 2)], 2.6), 0, 2.4, "altin"))
    fn = top(rr(28, 32, 2, 0, -2), cok((-18, 13), (18, 13), (7, 26), (-7, 26)), rr(36, 5, 1.5, 0, -20))
    ek(-24, 30, kat("Fener", top(fn, daire(6).translate((0, 28)) - daire(3).translate((0, 29))), 0, 4, "zumrut", 0.6), kat("Fener camı", top(*[rr(5.6, 22, 2.6, x, -2) for x in (-8.4, 0, 8.4)]), 3.4, 5, "sari"))
    ek(24, 30, kat("Bardak", CrossSection.hull(rr(32, 2, 0.9, 0, 27) + rr(18, 2, 0.9, 0, 3)) + CrossSection.hull(rr(18, 2, 0.9, 0, 3) + rr(28, 3, 1.4, 0, -19)), 0, 4, "beyaz", 0.5), kat("Çay", CrossSection.hull(rr(24, 2, 0.9, 0, 17) + rr(12, 2, 0.9, 0, 3)) + CrossSection.hull(rr(12, 2, 0.9, 0, 3) + rr(21, 2, 0.9, 0, -15)), 3.4, 5.4, "cay", 0.4), kat("Tabak", rr(44, 6, 2.9, 0, -23), 0, 5, "kirmizi", 0.8))
    bn = top(CrossSection.hull(daire(13).translate((-4, 0)) + daire(13).translate((4, 0))), *[cok((q * 12, 0), (q * 30, 12), (q * 26, 0), (q * 30, -12)) for q in (-1, 1)]).offset(1, JoinType.Round, 2, 16)
    ek(75, 30, kat("Bonbon", bn, 0, 5, "kirmizi", 1), kat("Bonbon çizgi", top(*[rr(4, 24, 0, x).rotate(-20) for x in (-8, 1, 10)]) ^ daire(12.5), 4.4, 6, "beyaz"))
    ek(-46, -30, kat("Plaka", rr(96, 38, 10), 0, 4, "lacivert", 0.8), kat("Plaka yazı", y("Bayram 2027", 11, PAC, 82, 0, 4), 3.4, 5.4, "krem"), kat("Plaka alt", y("YILMAZ AİLESİ", 4.4, SA, 80, 0, -11, ara=0.8), 3.4, 5, "altin"))
    bk = kutu2(34, 34, 2).rotate(45).scale((1.5, 0.95))
    ek(52, -32, kat("Baklava", bk, 0, 5, "hardal", 1), kat("Baklava kat", bk.offset(-4, JoinType.Round, 2, 16) - bk.offset(-5.6, JoinType.Round, 2, 16), 4.4, 6, "ahsap"), kat("Fıstık", top(*[daire(2.6).translate(q) for q in ((0, 0), (-7, 2), (7, 1), (-2, 6), (3, -6), (-5, -4), (13, -1), (-13, -1))]), 4.4, 6.6, "yesil2", 0.6))
    tek = duvar(L[:3])
    return c(kapi(900, 520, "acikgri", False) + duvar(L), az=-16, el=5, odak=((-108, -8, -58), (112, 0, 64)), bosluk=1.06, sahne="krem", olcu=tek)


def u30():
    """Tespih askısı, büyüklere."""
    h = hilal(52, 0.74, 0.42, 90)
    P = [taban(140, 76, 14, "ceviz", 12), ayak(cizgi2([(0, 8), (0, 60)], 11), 11, 15.5, 4, "ceviz", "Direk", 1), ayak(h, 11, 15.5, 118, "altin", "Hilal", 1.4), ayak(y("Canım Dedeme", 8.4, PAC, 110, 0, 7.4), 1.6, -37.4, 0, "krem", "Ad"), p("Tabak", don3([(28, 0), (33, 0), (33, 5), (28, 5)], 64).translate((0, -8, 13)), "altin")]
    # tespih hilalin iki ucundan sarkar (dekor)
    pts = []
    for t in np.linspace(0, 1, 34):
        a = math.pi * t
        pts.append((-47 * math.cos(a), 2 - 9 * math.sin(a), 128 - 78 * math.sin(a) ** 0.9))
    pts = np.array(pts)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    u = np.linspace(0, s[-1], 27)
    q = np.c_[[np.interp(u, s, pts[:, i]) for i in range(3)]].T
    P += [yig("~Tespih", [Manifold.sphere(4.1, 20).translate(tuple(v)) for v in q], "bordo"), Parca("~Tespih ipi", *tup(pts, 0.8, 10), "altin")]
    o = q[13]
    P += [p("~İmame", don3([(0, 0), (3.4, 2), (2.2, 10), (3.4, 20), (0, 22)], 24).translate((o[0], o[1], o[2] - 25)), "bordo", "parlak")]
    return c(P, az=-16, el=10, sahne="kum", bosluk=1.12)
