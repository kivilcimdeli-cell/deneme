"""01–25: bayraklı isimliğin kardeşleri, sade masa isimlikleri, yazı heykelleri, masada iş görenler."""
from ortak import *  # noqa: F403
from ortak import BB, BC, D0, GOVDE, H0, SA, W0, CrossSection, JoinType, Manifold, OpType, R, T, alta, ay_yildiz, ayak, c, capraz, cik, cizgi2, cok, daire, egik, en, kat, kutu2, logo, logo_kat, math, np, p, qr2, rr, sehpa, sil, taban, tasi, top, y, yazi2

X = -70.0


def u01():
    a, v = logo("simge", 31, X - 1, 0)
    return c(capraz("turuncu", "siyah", [(a, "beyaz"), (v, "siyah")], "AD SOYAD", "Genel Müdür"), az=-20, el=12)


def u02():
    ce = rr(50, 31, 4, X - 3) - rr(47.4, 28.4, 3, X - 3)
    kes = top(*[kutu2(3.2, 60).translate((X - 3 + i * 7.5, 0)) for i in range(-4, 5)], *[kutu2(80, 3.2).translate((X - 3, i * 7.2)) for i in (-1.5, -0.5, 0.5, 1.5)])
    return c(capraz("beyaz", "gece", [(ce - kes, "gece"), (y("SİZİN", 6, "Poppins-ExtraBold", 40, X - 3, 5.2, ara=0.5), "gece"), (y("LOGONUZ", 6, "Poppins-ExtraBold", 41, X - 3, -5.2, ara=0.5), "turuncu")], vurgu="turuncu"), az=-20, el=12)


def u03():
    return c(capraz("altin", "bordo", [(y("AS", 25, "Fraunces-Black", 46, X - 2, 0), "krem")], "Ad Soyad", "Kurucu Ortak", yazi="krem", cizgi="krem", font="Fraunces-SemiBold", boy=14), az=-20, el=12)


def terazi(x, k=1.0):
    def kefe(u):
        return top(cizgi2([(u, 11), (u - 7, -2)], 1.3), cizgi2([(u, 11), (u + 7, -2)], 1.3), daire(8) .translate((u, -2)) ^ kutu2(20, 8).translate((u, -6)))
    g = top(cizgi2([(0, 15), (0, -13)], 2.4), cizgi2([(-15, 11), (15, 11)], 2.2), daire(2.6).translate((0, 15)), kutu2(18, 3, 1.4).translate((0, -14)), kefe(-15), kefe(15))
    return g.scale((k, k)).translate((x, 0))


def u04():
    return c(capraz("yesil", "kemik", [(terazi(X - 3, 0.98), "altin")], "AV. AD SOYAD", "Hukuk Bürosu", yazi="siyah", cizgi="altin", vurgu="altin", sehpa_r="yesil"), az=-20, el=12)


def u05():
    sl = GOVDE ^ cok((-120, -40), (-54, -40), (-10, 40), (-120, 40))
    cz = top(*[kutu2(6, 60).translate((x, 0)) for x in (-94, -80, -66, -52, -38)]) ^ sl.offset(-1.6, JoinType.Miter)
    no = y("10", 27, BC, 60, X - 1)
    hl = no.offset(2.6, JoinType.Round, 2, 32)
    P = capraz("petrol", "siyah", [(cz - hl, "kemik")], "AD SOYAD", "Kaptan", cizgi="turuncu", vurgu="turuncu")
    return c(P + sehpa([kat("Numara", no, D0 - 1, D0 + 2.4, "turuncu")], W0, H0, D0)[:1], az=-20, el=12)


def u06():
    im = y("Ad Soyad", 11, "Caveat-Bold", 48, 0, 0, kalin=0.25).rotate(9).translate((X - 2, 2))
    t = np.linspace(0, 1, 40)
    k = cizgi2([(X - 25 + 44 * u, -11 + 5 * math.sin(u * 5.2) * (1 - u * 0.6) + 4 * u) for u in t], 1.3)
    return c(capraz("kemik", "gece", [(top(im, k), "mavi")], "AD SOYAD", "Yönetim Kurulu Başkanı", vurgu="altin", cizgi="altin"), az=-20, el=12)


def silüet():
    """İstanbul'u andıran sade silüet: cami, kule, köprü, binalar. Alt kenar y = 0."""
    def minare(x, h):
        return top(kutu2(3.2, h).translate((x, h / 2)), kutu2(5.4, 2).translate((x, h * 0.72)), cok((x - 1.9, h), (x + 1.9, h), (x, h + 9)))

    def kubbe(x, r, z):
        return top(daire(r).translate((x, z)) ^ kutu2(3 * r, 2 * r).translate((x, z + r)), kutu2(1, 5).translate((x, z + r + 2)))
    cami = top(kutu2(44, 16).translate((-4, 8)), kutu2(28, 8).translate((-4, 20)), kubbe(-4, 12.5, 23), kubbe(-21, 6, 15.5), kubbe(13, 6, 15.5), minare(-29, 36), minare(21, 36))
    kule = top(kutu2(12, 30).translate((-74, 15)), kutu2(15, 3).translate((-74, 29)), cok((-81, 30), (-67, 30), (-74, 47)))
    bina = top(*[kutu2(w, h).translate((x, h / 2)) for x, w, h in ((-94, 11, 14), (-87, 9, 21), (-60, 12, 17), (-50, 10, 23), (-40, 9, 13))])
    t = np.linspace(-1, 1, 41)
    kopru = top(kutu2(64, 3).translate((66, 12)), kutu2(3.4, 32).translate((48, 16)), kutu2(3.4, 32).translate((86, 16)), cizgi2([(67 + 19 * u, 15 + 15 * u * u) for u in t], 1.6),
                cizgi2([(48, 31), (34, 13)], 1.6), cizgi2([(86, 31), (98, 14)], 1.6), *[kutu2(1.1, 15 * u * u + 3).translate((67 + 19 * u, 13 + 7.5 * u * u)) for u in (-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75)])
    return top(cami, kule, bina, kopru, kutu2(200, 10).translate((0, 5)))


def u07():
    s = silüet() ^ kutu2(190, 200)
    P = [ayak(s, 7, 9, 26, "turuncu", "Silüet", 0.4), ayak(alta(rr(198, 40, 3)), 20, 4, 0, "siyah", "Blok", 1)]
    P += [ayak(y("AD SOYAD", 15, BB, 180, 0, 23.5, ara=1.2), 2.5, -15.5, 0, "beyaz", "Ad"), ayak(y("İstanbul Şube Müdürü", 5, SA, 180, 0, 9.5, ara=0.5), 2, -15.5, 0, "turuncu", "Unvan")]
    return c(P + [p("Silüet ayağı", Manifold.cube((198, 6, 27)).translate((-99, 3, 0)), "siyah")], az=-16, el=10, sahne="gri")


def u08():
    sl = GOVDE ^ cok((-120, -40), (-54, -40), (-10, 40), (-120, 40))
    ic = sl.offset(-0.01, JoinType.Miter)

    def dag(*n):
        return cok(*n, (40, -60), (-130, -60)) ^ ic
    d1, d2, d3 = dag((-130, -8), (-88, 11), (-72, 1), (-50, 15), (-20, -6)), dag((-130, -2), (-96, -14), (-74, -1), (-46, -14), (-20, -6)), dag((-130, -12), (-90, -17), (-66, -12), (-40, -18))
    P = capraz("somon", "petrol", [], "AD SOYAD", "Doğa Sporları", vurgu="sari")
    L = [kat("Güneş", daire(7).translate((-68, 12)), D0 - 1, D0 + 0.8, "sari"), kat("Dağ 1", d1, D0 - 1, D0 + 1.4, "lila"), kat("Dağ 2", d2, D0 - 1, D0 + 2.4, "mavi"), kat("Dağ 3", d3, D0 - 1, D0 + 3.4, "gece")]
    return c(P + sehpa(L, W0, H0, D0)[:4], az=-20, el=12)


def u09():
    return c(capraz("beyaz", "siyah", [(qr2("https://instagram.com/boydelabs", 33).translate((X - 4, 0)), "siyah")], "AD SOYAD", "Okutun, bana ulaşın", vurgu="turuncu", cizgi="turuncu"), az=-16, el=12)


def u10():
    P = capraz("bayrak", "siyah", [(ay_yildiz(42, X - 3), "beyaz")], "AD SOYAD", "Unvan", gen=70, boy=15)
    for q in P:
        if q.ad in ("Ad", "Unvan", "Çizgi"):
            q.V = q.V + [-19, 0, 0]
    a, v = logo("simge", 25, 78, 0)
    L = [kat("Logo", a, D0 - 1, D0 + 2, "beyaz"), kat("Logo vurgu", v, D0 - 1, D0 + 2, "turuncu"), kat("Ayraç", kutu2(0.9, 30).translate((57.5, 0)), D0 - 1, D0 + 1, "gri")]
    return c(P + sehpa(L, W0, H0, D0)[:3], az=-16, el=12)


# ------------------------------------------------ sade

def u11():
    L = [kat("Blok", rr(200, 40, 1.5), 0, 22, "siyah", 0.8), kat("Ad", y("AD SOYAD", 13, SA, 170, -88, 3.5, "s", ara=1.4), 21, 24, "beyaz", 0.3), kat("Unvan", y("Unvan", 5.4, SA, 160, -88, -10.5, "s", ara=0.8), 21, 23.4, "gri"),
         kat("Nokta", daire(3.4).translate((88, -10.5)), 21, 24, "turuncu", 0.3)]
    return c(egik(L, 0, 0, 20), az=-22, el=12)


def u12():
    L = [kat("Blok", rr(200, 47, 23.4), 0, 20, "adacayi", 2), kat("Ad", y("AD SOYAD", 18, BC, 150, 0, 0, ara=2), 19, 25, "adacayi", 0.5)]
    return c(sehpa(L, 200, 47, 20, renk="adacayi", oran=0.55), az=-24, el=14)


def u13():
    a = math.degrees(math.atan2(27, 52))
    g = CrossSection([[(-27, 0), (27, 0), (0, 52)]]).offset(-3, JoinType.Round, 2, 32).offset(3, JoinType.Round, 2, 32)
    pr = g.extrude(200).translate((0, 0, -100)).rotate((90, 0, 0)).rotate((0, 0, 90))

    def yuz(A, u, r):
        return egik([kat("Ad", y(A, 14, "Fraunces-SemiBold", 176, 0, 3, ara=0.4), -1, 2, r, 0.3), kat("Unvan", y(u, 5.4, SA, 170, 0, -12.5, ara=0.5), -1, 1.6, r)], a, -13.5, 26)
    return c([p("Prizma", pr, "ceviz")] + yuz("Ad Soyad", "Unvan", "krem") + tasi(yuz("Ad Soyad", "Unvan", "krem"), R("z", 180)), az=-26, el=14)


def u14():
    def kemer(r):
        return top(daire(r), kutu2(2 * r, 62).translate((0, -31))) ^ kutu2(400, 300).translate((0, 150 - 52))
    R_ = (62, 49, 36)
    L = [kat("Kemer 1", kemer(62), 0, 8, "kiremit", 0.8), kat("Kemer 2", kemer(49), 7, 10, "somon", 0.6), kat("Kemer 3", kemer(36), 9, 12, "hardal", 0.6)]
    L += [kat("Ad bandı", rr(150, 38, 4, 0, -33), 0, 14, "kemik", 1), kat("Ad", y("Ad Soyad", 12.5, "Fraunces-SemiBold", 134, 0, -27), 13, 16, "kiremit", 0.3), kat("Unvan", y("Unvan", 5, SA, 130, 0, -40, ara=0.6), 13, 15.4, "kiremit")]
    return c(egik(L, 0, 0, 52) + [taban(150, 34, 4, "kemik", 4, 1, yy=-3)], az=-20, el=10)


def u15():
    L = [kat("Levha", rr(190, 52, 6), 0, 6, "beyaz", 0.8), kat("Ad", y("AD SOYAD", 14, SA, 170, 0, 4.5, ara=1.2), 5, 8, "siyah", 0.3), kat("Unvan", y("Unvan", 5.6, SA, 170, 0, -13.5, ara=0.8), 5, 7.4, "turuncu")]
    dk = [p(f"Dikme {i}", sil(44, 4, n=48).translate((x, 5, 8)), "turuncu") for i, x in enumerate((-60, 60))]
    return c(egik(L, 0, 2, 26 + 20) + dk + [taban(160, 44, 10, "siyah", 20)], az=-24, el=12)


# ------------------------------------------------ yazı heykelleri

def u16():
    m = alta(y("ARDA", 46, "Poppins-ExtraBold", 400, ara=3))
    w = en(m)
    return c([ayak(m, 24, 12, 11, "turuncu", "Harfler", 1.2), taban(w + 24, 48, 12, "siyah", 5), ayak(y("Proje Müdürü", 5, SA, 150, ara=0.6), 1.4, -23.2, 6, "beyaz", "Unvan")], az=-24, el=12)


def u17():
    m = y("Zeynep", 27, "Pacifico-Regular", 400, kalin=0.8)
    b = m.bounds()
    m = m.translate((-(b[0] + b[2]) / 2, -b[1] - 3))
    w = b[2] - b[0]
    return c([ayak(m, 13, 6.5, 12, "petrol", "İsim", 1.2), taban(w + 16, 40, 13, "ahsap", 19, 2), ayak(y("Müşteri İlişkileri", 4.8, SA, w * 0.6, ara=0.5), 1.4, -19.2, 6.5, "petrol", "Unvan")], az=-20, el=10)


def u18():
    t = y("AD SOYAD", 25, BC, 178, 0, 2, ara=2)
    L = [kat("Zemin", rr(192, 44, 3), 3, 20.6, "turuncu"), kat("Kabuk", rr(200, 52, 4) - t, 20.4, 24, "antrasit", 0.6), kat("Kenar", rr(200, 52, 4) - rr(192, 44, 3), 0, 20.5, "antrasit")]
    return c(egik(L, 0, 0, 26), az=-24, el=14)


def u19():
    b = alta(y("D", 112, "Fraunces-Black", 400))
    bd = kutu2(168, 27, 3)
    return c([ayak(b, 24, 12, 7, "bordo", "Baş harf", 1.2), ayak(bd, 9, -10, 48, "krem", "Ad bandı", 0.8), ayak(y("DENİZ ARSLAN", 11.5, BB, 150, ara=1), 2.4, -18, 50, "bordo", "Ad", 0.3),
              ayak(y("Unvan", 4, SA, 150, ara=0.6), 2, -18, 39.5, "bordo", "Unvan"), taban(122, 62, 8, "krem", 5)], az=-20, el=10)


def u20():
    from urunler import iki_isim
    P = iki_isim("SERKAN", "AVUKAT", renk="turuncu", taban="siyah", alt=False)
    return c(tasi(P, T(-94, 0, 0), R("z", 45)) + tasi(P, T(94, 0, 0), R("z", -45)), az=0, el=6, bosluk=1.12, olcu=P)


# ------------------------------------------------ masada iş görenler

def kalem(x, yy, z, boy, r, egim, yon, L=None):
    from ortak import RENK  # noqa: F401
    g = [p("~Kalem", sil(boy, 3.6, n=6), r), p("~Kalem ucu", sil(14, 3.6, 0.9, n=24).translate((0, 0, boy)), "ahsap"), p("~Kalem ucu 2", sil(4, 1.2, 0.3, n=16).translate((0, 0, boy + 12)), "siyah")]
    return tasi(g, T(x, yy, z), R("z", yon), R("y", egim))


def u21():
    dis = CrossSection([[((33 + 1.6 * math.cos(24 * a)) * math.cos(a), (33 + 1.6 * math.cos(24 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 481)[:-1]]])
    kap = dis.extrude(88) - sil(100, 29, n=128).translate((0, 0, 4))
    P = tasi([p("Kalemlik", kap, "turuncu")], T(-72, 0, 0))
    lv = ayak(kutu2(140, 44, 4).translate((24, 22)), 18, -4, 0, "siyah", "Ad bloğu", 1)
    oy = sil(200, 36, n=128).translate((-72, 0, -10))
    from manifold3d import Mesh
    P += [p("Ad bloğu", Manifold(Mesh(lv.V.astype(np.float32), lv.F.astype(np.uint32))) - oy, "siyah"), p("Bağlantı", (cik(kutu2(60, 30, 4), 6).translate((-40, -6, 0)) - sil(20, 30, n=64).translate((-72, 0, 4))), "siyah")]
    P += [ayak(y("AD SOYAD", 18, BB, 112, 29, 27, ara=0.8), 2.5, -21, 0, "beyaz", "Ad", 0.3), ayak(y("Unvan", 5.4, SA, 92, 29, 10, ara=0.5), 2, -21, 0, "turuncu", "Unvan")]
    return c(P + kalem(-80, 6, 6, 118, "kirmizi", -10, 20) + kalem(-64, 8, 6, 126, "mavi", 9, 10) + kalem(-74, -8, 6, 108, "sari", 4, 60), az=-18, el=14)


def u22():
    yan = cok((-34, 0), (34, 0), (34, 34), (10, 34), (-34, 16)).offset(-2, JoinType.Round, 2, 24).offset(2, JoinType.Round, 2, 24)
    g = yan.extrude(112).translate((0, 0, -56)).rotate((90, 0, 0)).rotate((0, 0, 90))
    yuva = Manifold.cube((94, 15, 60)).translate((-47, 12, 7))
    yuva = yuva + Manifold.cube((60, 30, 60)).translate((-30, 20, 20))
    g = g - yuva
    a = math.degrees(math.atan2(44, 18))
    L = [kat("Ad", y("AD SOYAD", 11, BB, 92, 0, 6, ara=0.8), -1, 2, "beyaz", 0.3), kat("Unvan", y("Unvan", 4.4, SA, 92, 0, -6, ara=0.5), -1, 1.6, "turuncu"), kat("Çizgi", kutu2(92, 1.2, 0.5).translate((0, -13)), -1, 1.4, "turuncu")]
    K = [p("~Kartlar", Manifold.cube((85, 11, 55)).translate((-42.5, 13.5, 7.2)), "beyaz")]
    lg = logo_kat("yatay", 15, 0, 41, 0, 0.3, "siyah")
    for q in lg:
        q.ad = "~" + q.ad
    return c([p("Gövde", g, "siyah")] + egik(L, a, -12, 25) + K + tasi(lg, T(0, 13.5, 0), R("x", 90)), az=-22, el=22)


def u23():
    yan = cok((-44, 0), (40, 0), (40, 6), (4, 78), (-4, 78), (-18, 21), (-30, 15), (-30, 24), (-44, 24)).offset(-1.4, JoinType.Round, 2, 24).offset(1.4, JoinType.Round, 2, 24)
    g = yan.extrude(96).translate((0, 0, -48)).rotate((90, 0, 0)).rotate((0, 0, 90))
    P = [p("Stand", g, "adacayi"), ayak(y("Ad Soyad", 9.5, "Fraunces-SemiBold", 84, 0, 12.4), 2.2, -43, 0, "gece", "Ad", 0.3)]
    a = math.degrees(math.atan2(14, 57))
    tl = [kat("~Telefon", rr(72, 148, 10), 0, 8, "siyah", 1.5), kat("~Ekran", rr(67, 143, 8), 7.5, 8.1, "ekran", tur="cam_siyah"), kat("~Saat", y("09:41", 13, SA, 60, 0, 38), 8, 8.25, "beyaz"), kat("~Tarih", y("14 Şubat Pazar", 3.8, SA, 60, 0, 55), 8, 8.25, "beyaz")]
    return c(P + tasi(tl, T(0, -20.5, 16.5), R("x", -a), R("x", 90), T(0, 74, 0)), az=-24, el=12, bosluk=1.15)


def bitki(r=17):
    L = []
    for kt, (n, e, b, k) in enumerate(((8, 22, 1.0, 1), (7, 44, 0.82, 0.9), (5, 64, 0.62, 0.8), (3, 80, 0.45, 0.6))):
        yp = Manifold.sphere(1, 24).scale((r * 0.62 * b, r * 0.27 * k, r * 0.10)).translate((r * 0.60 * b, 0, 0))
        uc = Manifold.sphere(1, 16).scale((r * 0.2, r * 0.07, r * 0.05)).translate((r * 1.12 * b, 0, 0))
        hl = Manifold.batch_hull([yp, uc])
        L.append(Manifold.batch_boolean([hl.rotate((0, -e, 0)).rotate((0, 0, i * 360 / n + kt * 23)) for i in range(n)], OpType.Add))
    return Manifold.batch_boolean(L, OpType.Add)


def u24():
    def alti(r, h, k):
        return CrossSection.circle(r, 8).rotate(22.5).extrude(h, scale_top=(k, k))
    sk = alti(21, 42, 1.28) - alti(18, 50, 1.28).translate((0, 0, 4))
    P = tasi([p("Saksı", sk, "kiremit"), p("~Toprak", CrossSection.circle(21.5, 8).rotate(22.5).extrude(2).translate((0, 0, 34)), "ceviz"), p("~Bitki", bitki(25).translate((0, 0, 37)), "yesil2")], T(70, 0, 0))
    P += [ayak(alta(rr(136, 42, 4)).translate((-24, 0)), 18, 9, 0, "kemik", "Ad bloğu", 1), ayak(y("Ad Soyad", 13, "Fraunces-SemiBold", 108, -30, 25), 2.4, -8, 0, "kiremit", "Ad", 0.3), ayak(y("Unvan", 5, SA, 108, -30, 9.5, ara=0.5), 2, -8, 0, "kiremit", "Unvan")]
    P.append(taban(190, 52, 4, "kemik", 10, 1, yy=0))
    return c(P, az=-18, el=16)


def u25():
    kutu = cik(kutu2(92, 92, 6), 18, pah=1) - cik(kutu2(78, 78, 2), 30, 4) - sil(120, 13, n=64).rotate((90, 0, 0)).translate((0, 0, 22))
    P = [p("Kutu", kutu, "siyah"), p("~Not kâğıdı", Manifold.cube((76, 76, 15)).translate((-38, -38, 4)), "sari")]
    im = [y("Bugün aranacaklar", 5.4, "Caveat-Bold", 60, 0, 22), y("teklif · kargo · çay", 4.6, "Caveat-Bold", 60, 0, 10)]
    P += [p("~Not", q.extrude(0.2).translate((0, 0, 19)), "gece") for q in im]
    lv = alta(rr(92, 62, 6))
    P += [ayak(lv, 8, 50, 0, "siyah", "Sırt", 0.8), ayak(y("AD SOYAD", 12, BB, 78, 0, 46, ara=0.6), 2.2, 43, 0, "beyaz", "Ad", 0.3), ayak(y("Unvan", 4.6, SA, 78, 0, 32, ara=0.5), 1.8, 43, 0, "turuncu", "Unvan")]
    return c(P, az=-24, el=30)
