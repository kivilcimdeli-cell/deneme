"""26–50: hareketli masa isimlikleri, mesleğe özel olanlar, ofis ve ev kapısı, masa ile kapı dışındakiler."""
from ortak import *  # noqa: F403
from ortak import BB, BC, SA, CrossSection, JoinType, Manifold, OpType, Parca, R, T, alta, ayak, c, cik, cizgi2, cok, daire, don, duvar, egik, en, halka, kalp2, kapi, kat, kutu2, logo, logo_kat, math, np, p, qr2, rr, sehpa, sil, silindir_x, taban, tasi, top, tup, y, yildiz


# ------------------------------------------------ dönen, değişen

def u26():
    s3 = math.sqrt(3)
    a = 46.0
    ic = a / 2 / s3
    u = CrossSection([[(-a / 2, -ic), (a / 2, -ic), (0, a / s3)]]).offset(-3, JoinType.Round, 2, 32).offset(3, JoinType.Round, 2, 32).rotate(-90)
    rl = u.extrude(150).translate((0, 0, -75)).rotate((90, 0, 0)).rotate((0, 0, 90))          # bir yüzü öne bakar
    b = rl.bounding_box()
    zc, yc = 31, 0
    P = [p("Makara", rl.translate((0, yc, zc)), "kemik")]
    P += [ayak(rr(146, 27, 2), 1.0, yc + b[1] + 0.5, zc, "yesil2", "Yeşil yüz"), ayak(y("MÜSAİT", 15, BC, 130, ara=2), 2, yc + b[1], zc, "beyaz", "Durum", 0.2)]
    for i, sx in enumerate((-1, 1)):
        P.append(p(f"Yanak {i}", Manifold.cube((9, 62, 62)).translate((sx * 81.5 - 4.5, -31, 0)), "siyah"))
        P.append(p(f"Mil {i}", silindir_x(4, 24, sx * 84, yc, zc), "siyah"))
        P.append(p(f"Çevirme topuzu {i}", silindir_x(13, 9, sx * 93, yc, zc), "turuncu"))
    P += [ayak(alta(rr(172, 42, 4)), 20, 10, 60, "siyah", "Ad bloğu", 1), ayak(y("AD SOYAD", 17, BB, 156, 0, 26, ara=0.8), 2.4, -9, 60, "beyaz", "Ad", 0.3), ayak(y("Unvan", 5, SA, 150, 0, 10, ara=0.5), 2, -9, 60, "turuncu", "Unvan")]
    return c(P, az=-20, el=12)


def u27():
    P = [p("Tepsi", cik(kutu2(196, 52, 4), 24, pah=1) - cik(kutu2(188, 40, 1), 40, 21).translate((0, 3, 0)), "ceviz")]
    P.append(ayak(y("AD SOYAD", 10, BB, 120, -90, 12.5, "s", ara=0.8), 1.8, -25, 0, "krem", "Ad", 0.2))
    P.append(ayak(y("Unvan", 5, SA, 60, 90, 12.5, "r", ara=0.5), 1.6, -25, 0, "krem", "Unvan"))

    def kup(x, d, w=38):
        k = cik(kutu2(w, w, 3), w, pah=1.2)
        return [p("Küp " + d, k.translate((x, 3, 21.2)), "krem"), ayak(y(d, 24, "Poppins-ExtraBold", w - 8, x), 1.2, 3 - w / 2 + 0.4, 21.2 + w / 2, "bordo", "Rakam " + d)]
    P += kup(-70, "1") + kup(-30, "4")
    P += [p("Ay çubuğu", cik(kutu2(96, 38, 3), 38, pah=1.2).translate((42, 3, 21.2)), "bordo"), ayak(y("ŞUBAT", 17, BB, 84, 42, 0, ara=1.5), 1.2, -15.6, 40.2, "krem", "Ay")]
    return c(P, az=-20, el=14, sahne="krem")


def raf_plaka(ad, un, x, z=0.0, renk="beyaz", yz="siyah", w=176):
    return [kat("Plaka", rr(w, 33, 2, x, z), 8.3, 11, renk), kat("Ad", y(ad, 11.5, BB, 150, x - w / 2 + 10, z + 3.6, "s", ara=0.6), 10.5, 12, yz), kat("Unvan", y(un, 4.6, SA, 150, x - w / 2 + 10, z - 9.6, "s", ara=0.5), 10.5, 11.8, "turuncu")]


def u28():
    g = [kat("Gövde", rr(190, 54, 4), 0, 8.1, "siyah", 0), kat("Üst ray", rr(190, 8.5, 2, 0, 22.7), 7, 15, "siyah", 0.6), kat("Alt ray", rr(190, 8.5, 2, 0, -22.7), 7, 15, "siyah", 0.6), kat("Dayama", rr(8, 50, 2, -91), 7, 15, "siyah", 0.6)]
    L = g + raf_plaka("YENİ İSİM", "Yeni görev", 42, w=174)
    P = sehpa(L, 190, 54, 8, oran=0.75, yuk=9)
    es = egik([kat("Eski plaka", rr(174, 33, 2), 0, 2.7, "turuncu"), kat("Eski ad", y("ESKİ İSİM", 11.5, BB, 150, -77, 3.6, "s", ara=0.6), 2, 3.8, "beyaz"), kat("Eski unvan", y("Çekmecede bekliyor", 4.6, SA, 150, -77, -9.6, "s", ara=0.5), 2, 3.6, "beyaz")], 84, 0, 2)
    return c(P + tasi(es, T(0, -62, 0), R("z", 7)), az=-14, el=24, olcu=[q for q in P if q.ad != "Plaka" and q.ad != "Ad"])


def u29():
    t = y("AD SOYAD", 24, "Outfit-ExtraBold", 172, 0, 4, ara=1.4)
    a, v = logo("simge", 12, 0, -19)
    L = [kat("Kasa", rr(206, 64, 7), 0, 26, "siyah", 1), kat("Işıklı ad", t, 25, 27, "isik", tur="isik", guc=5.0), kat("Işıklı çizgi", top(kutu2(70, 1.6, 0.7).translate((-52, -19)), kutu2(70, 1.6, 0.7).translate((52, -19))), 25, 26.6, "turuncu", tur="isik", guc=3.0),
         kat("Işıklı logo", top(a, v), 25, 26.8, "isik", tur="isik", guc=4.0)]
    return c(egik(L, 0, 0, 32), az=-16, el=8, sahne="gece")


def u30():
    P = [p("Ray", cik(kutu2(206, 40, 4), 16, pah=1) - cik(kutu2(199, 11.4), 30, 5), "siyah")]
    h = "MEHMET"
    for i, k in enumerate(h + "♦"):
        x = (i - 3) * 27.4
        lg = k == "♦"
        P.append(ayak(alta(rr(25.4, 52, 3)).translate((x, 0)), 10.6, 5.3, 5.2, "turuncu" if lg else ("kemik" if i % 2 == 0 else "ahsap"), f"Taş {i}", 0.7))
        if lg:
            for q in logo("simge", 18):
                P.append(ayak(q.translate((x, 32)), 1.6, -5, 5.2, "beyaz", "Logo"))
        else:
            P.append(ayak(y(k, 20, "Poppins-ExtraBold", 21, x, 32), 1.6, -5, 5.2, "siyah", f"Harf {i}"))
    P.append(ayak(y("Harfleri çıkar, başka isim diz", 4.4, SA, 180, ara=0.5), 1.2, -19.4, 8, "beyaz", "Alt yazı"))
    return c(P, az=-20, el=14)


# ------------------------------------------------ mesleğe özel

def u31():
    r = 25.0
    altg = CrossSection.circle(r, 6)

    def x_boy(cs, h, x, k=1.0):
        return cs.extrude(h, scale_top=(k, k)).rotate((90, 0, 0)).rotate((0, 0, 90)).translate((x, 0, 0))
    z = r * math.cos(math.pi / 6) + 6
    P = [p("Gövde", x_boy(altg, 150, -75), "sari"), p("Uç", x_boy(altg, 30, 74.9, 0.34), "ahsap"), p("Kurşun", x_boy(altg.scale((0.34, 0.34)), 14, 104.8, 0.12), "siyah"),
         p("Bilezik", silindir_x(r * 0.93, 16, -83, 0, 0, 64), "gumus"), p("Silgi", silindir_x(r * 0.9, 16, -98, 0, 0, 64), "somon")]
    P = tasi(P, T(0, 0, z), R("x", -60))
    yz = tasi([kat("Ad", y("AD SOYAD", 15, BB, 140, 0, 0, ara=1.2), -1, 1.8, "siyah", 0.2)], T(0, 0, z), R("x", 60), T(0, 0, r * math.cos(math.pi / 6)))
    P += yz
    dst = [p(f"Ayak {i}", Manifold.cube((14, 44, 16)).translate((x - 7, -22, 0)) - x_boy(altg.offset(0.2, JoinType.Miter), 40, x - 20).translate((0, 0, z)), "siyah") for i, x in enumerate((-48, 48))]
    return c(P + dst, az=-18, el=24)


def u32():
    def tus(w, d, renk, x, yaz, yr, b=11.0, font="Outfit-ExtraBold"):
        alt_, us = kutu2(w, d, 2).extrude(0.5), kutu2(w - 7, d - 7, 2.6).extrude(0.5).translate((0, 1, 11))
        g = Manifold.batch_hull([alt_, us]).translate((x, 0, 6))
        return [p("Tuş " + str(yaz), g, renk)] + ([kat("Harf " + yaz, y(yaz, b, font, w - 9, x, 1), 17, 18.2, yr)] if yaz else [])
    L = [kat("Kasa", kutu2(212, 62, 6).translate((0, -5)), 0, 8, "antrasit", 1)]
    ad = "KEREM"
    for i, k in enumerate(ad):
        L += tus(27.5, 27.5, "kemik", -86.5 + i * 29, k, "siyah", 11)
    L += tus(50, 27.5, "turuncu", 70, "", "beyaz")
    a, v = logo("simge", 15, 70, 1)
    L.append(kat("Logo", top(a, v), 17, 18.2, "beyaz"))
    L.append(kat("Unvan", y("Yazılım Geliştirici", 5.4, "SpaceGrotesk_700Bold", 180, -99, -26, "s", ara=0.4), 7, 9, "turuncu"))
    P = tasi(L, T(0, 0, 11), R("x", 18))
    P += [p("Arka ayak", Manifold.cube((190, 8, 18)).translate((-95, 14, 0)), "antrasit"), p("Ön ayak", Manifold.cube((190, 8, 4)).translate((-95, -32, 0)), "antrasit")]
    return c(P, az=-16, el=38)


def u33():
    lv = alta(rr(214, 46, 3))
    L = [ayak(lv, 7, 3.5, 6, "sari", "Cetvel", 0.6)]
    cz = []
    for mm in range(0, 201):
        h = 9 if mm % 10 == 0 else (6.5 if mm % 5 == 0 else 4)
        cz.append(kutu2(0.5 if mm % 10 else 0.9, h).translate((mm - 100, 46 - h / 2 - 0.2)))
    L.append(ayak(top(*cz), 0.8, -3, 6, "siyah", "Çizgiler"))
    L += [ayak(top(*[y(str(i), 3.6, SA, 9, i * 10 - 100, 33.2) for i in range(1, 20)]), 0.8, -3, 6, "siyah", "Rakamlar")]
    L += [ayak(y("AD SOYAD", 13, BB, 120, -98, 18, "s", ara=0.8), 1.8, -3, 6, "siyah", "Ad", 0.2), ayak(y("Mimar", 7, SA, 70, 98, 15.4, "r", ara=0.5), 1.6, -3, 6, "bordo", "Unvan")]
    return c(L + [taban(160, 34, 10, "siyah", 5)], az=-18, el=12)


def u34():
    n = [(-98, 30), (-62, 30), (-56, 38), (-50, 30), (-42, 30), (-36, 20), (-26, 70), (-16, 10), (-9, 30), (4, 30), (12, 42), (20, 30), (34, 30)]
    kb = kalp2(44).translate((62, 34))
    ic = kalp2(31).translate((62, 34.6))
    eg = top(cizgi2(n, 5), kb - ic, *[kutu2(5, 24).translate((q, 15)) for q in (-90, 62)], kutu2(6, 14).translate((-16, 6)))
    P = [ayak(eg, 11, 12, 15, "kirmizi", "Kalp ritmi", 0.8), taban(206, 48, 20, "beyaz", 5)]
    P += [ayak(y("DR. AD SOYAD", 9.5, BB, 110, -92, 10, "s", ara=0.7), 1.8, -23, 0, "gece", "Ad", 0.2), ayak(y("Kardiyoloji", 5, SA, 70, 92, 10, "r", ara=0.5), 1.6, -23, 0, "kirmizi", "Unvan")]
    return c(P, az=-20, el=12)


def u35():
    d = rr(206, 46, 5)
    L = [kat("Plaka", d, 0, 10, "beyaz", 0.6), kat("Kenar", d.offset(-1.2, JoinType.Round, 2, 32) - d.offset(-3, JoinType.Round, 2, 32), 9, 11.4, "siyah")]
    mv = d.offset(-3.6, JoinType.Round, 2, 32) ^ kutu2(20, 60).translate((-90, 0))
    L += [kat("Mavi bant", mv, 9, 10.8, "plakamavi"), kat("TR", y("TR", 7, SA, 16, -90, -11), 10, 11.6, "beyaz"), kat("Yazı", y("34 MERT 01", 25, BC, 160, 10, 0, ara=1.8), 9, 12, "siyah", 0.2)]
    return c(sehpa(L, 206, 46, 10, renk="siyah", oran=0.7), az=-18, el=12)


# ------------------------------------------------ ofis kapısı

def u36():
    L = [kat("Levha", rr(200, 92, 5), 0, 5, "siyah", 0.8), kat("Yan bant", rr(200, 92, 5) ^ kutu2(54, 200).translate((-100 + 27, 0)), 4, 6.4, "turuncu", 0.4), *logo_kat("simge", 34, -73, 0, 6, 8, "beyaz", "siyah"),
         kat("Ad", y("AD SOYAD", 17, BB, 128, -36, 12, "s", ara=0.8), 4, 7, "beyaz", 0.3), kat("Çizgi", kutu2(26, 1.8, 0.8).translate((-23, -4)), 4, 6.6, "turuncu"), kat("Unvan", y("Genel Müdür", 7, SA, 128, -36, -16, "s", ara=0.5), 4, 6.4, "beyaz")]
    return c(kapi(620, 420) + duvar(L), az=-16, el=5, odak=((-125, -10, -70), (125, 0, 70)), bosluk=1.0)


def u37():
    """Sürgü 124 mm: yarısı MÜSAİT, yarısı DOLU. 60 mm kayınca 58 mm'lik pencerede öbür yazı görünür; iki uçta da gövdenin içinde kalır."""
    zp, zy, k = -10, -35.5, 30.0                           # pencere ve yarık yüksekliği, sürgünün yeri (+30 müsait, -30 dolu)
    pen, yar = kutu2(58, 28, 3).translate((0, zp)), kutu2(71, 9, 4.4).translate((0, zy))
    yol = kutu2(186, 44, 2).translate((0, -19))             # sürgünün yatağı
    sol, sag = kutu2(62, 42, 1).translate((k - 31, -19)), kutu2(62, 42, 1).translate((k + 31, -19))
    L = [kat("Gövde", rr(200, 94, 6), 0, 3, "kemik"), kat("Yatak çerçevesi", rr(200, 94, 6) - yol, 2.9, 7.6, "kemik"), kat("Ön", rr(200, 94, 6) - pen - yar, 7.5, 10, "kemik", 0.8),
         kat("Sürgü müsait", sol, 3.3, 6.2, "yesil2"), kat("Sürgü dolu", sag, 3.3, 6.2, "kirmizi"), kat("Müsait", y("MÜSAİT", 12, BC, 50, k - 30, zp, ara=0.8), 6, 7.2, "beyaz", 0.2), kat("Dolu", y("DOLU", 12, BC, 50, k + 30, zp, ara=0.8), 6, 7.2, "beyaz", 0.2),
         kat("Topuz", daire(4).translate((k, zy)), 6, 11, "siyah"), kat("Topuz başı", daire(7).translate((k, zy)), 10.4, 17, "siyah", 1),
         kat("Ad", y("AD SOYAD", 17, BB, 130, -88, 27, "s", ara=0.8), 9, 11.6, "siyah", 0.3), kat("Unvan", y("Unvan", 6.4, SA, 60, 88, 24.6, "r", ara=0.5), 9, 11.2, "turuncu"),
         kat("Yazı", y("müsait", 4.6, SA, 40, 44, zy, "s", ara=0.3), 9, 10.8, "yesil2"), kat("Yazı 2", y("dolu", 4.6, SA, 40, -44, zy, "r", ara=0.3), 9, 10.8, "kirmizi")]
    return c(kapi(620, 420, "koyukapi") + duvar(L), az=-16, el=5, odak=((-125, -10, -70), (125, 0, 70)), bosluk=1.0, sahne="krem")


def u38():
    yn = [kat("Panel", rr(150, 92, 6), -5, 5, "turuncu", 0.6), kat("Oda no", y("204", 40, BC, 130, 0, 11, ara=1), 4, 7, "beyaz", 0.3), kat("Oda adı", y("Muhasebe", 11, SA, 130, 0, -28, ara=0.6), 4, 6.6, "beyaz")]
    P = tasi(yn, T(0, -86, 0), R("z", -90), R("x", 90))
    P += duvar([kat("Duvar plakası", rr(40, 112, 6), 0, 7, "siyah", 1)]) + [p("Kol", Manifold.cube((9, 12, 76)).translate((-4.5, -15, -38)), "siyah")]
    return c(kapi(1300, 560, "kapi", False) + P, az=-52, el=6, odak=((-40, -165, -70), (60, 0, 70)), bosluk=1.25)


def u39():
    L = [kat("Taban", rr(200, 150, 5), 0, 4, "gece"), kat("Başlık", rr(200, 36, 5, 0, 57), 3, 10, "gece", 0.8), kat("Birim", y("TASARIM EKİBİ", 11, BB, 150, -90, 57, "s", ara=1), 9, 11.6, "beyaz", 0.2), *logo_kat("simge", 20, 82, 57, 9, 11.4, "beyaz")]
    for z in (37, 2.5, -32, -70.5):
        L.append(kat("Ray", rr(200, 6, 2, 0, z), 3, 10, "gece", 0.6))
    for i, (a, u) in enumerate((("Ad Soyad", "Ekip Lideri"), ("Ad Soyad", "3D Tasarımcı"), ("Yeni arkadaş", "Pazartesi başlıyor"))):
        z, dx = 19.7 - i * 35.2, (0, 0, 26)[i]
        L += [kat("İsim çubuğu", rr(194, 30, 1, dx, z), 4, 7, ("kemik", "kemik", "turuncu")[i]), kat("Ad", y(a, 9.5, "Outfit-ExtraBold", 110, -88 + dx, z, "s"), 6, 8.2, ("gece", "gece", "beyaz")[i]), kat("Görev", y(u, 5.4, SA, 70, 88 + dx, z, "r", ara=0.3), 6, 8, ("turuncu", "turuncu", "beyaz")[i])]
    return c(kapi(700, 520) + duvar(L), az=-16, el=5, odak=((-110, -10, -82), (136, 0, 82)), bosluk=1.06)


def braille(s, x, yy, k=1.0):
    """Nokta alanları; Türkçe kabartma yazıdaki a, d, o ile rakamlar (baskıdan önce kullanıcı örgütüyle doğrulanır)."""
    H = {"#": "3456", "0": "245", "1": "1", "2": "12", "3": "14", "4": "145", "5": "15", "6": "124", "7": "1245", "8": "125", "9": "24", "o": "135", "d": "145", "a": "1", " ": ""}
    return [(x + i * 6.2 * k + (0 if int(n) < 4 else 2.5 * k), yy - ((int(n) - 1) % 3 - 1) * 2.5 * k) for i, h in enumerate(s) for n in H[h]]


def u40():
    L = [kat("Levha", rr(130, 180, 8), 0, 5, "petrol", 0.8), kat("No", y("12", 62, BC, 110, 0, 42, ara=2), 4, 7.4, "beyaz", 0.3), kat("Ad", y("TOPLANTI", 15, BB, 106, 0, -12, ara=1.2), 4, 6.6, "beyaz"), kat("Ad 2", y("ODASI", 15, BB, 106, 0, -33, ara=1.2), 4, 6.6, "beyaz"),
         kat("Kabartma bandı", rr(106, 24, 5, 0, -66), 4, 5.6, "turuncu", 0.3)]
    n = braille("oda #12", -24.5, -66, 1.3)
    k = Manifold.sphere(1.25, 24).scale((1, 1, 0.9))
    L.append(p("Kabartma yazı", Manifold.batch_boolean([k.translate((a, b, 5.6)) for a, b in n], OpType.Add), "beyaz"))
    return c(kapi(640, 460, "kapi", False) + duvar(L), az=-20, el=5, odak=((-90, -8, -96), (90, 0, 96)), bosluk=1.06)


# ------------------------------------------------ ev kapısı

def u41():
    ev = top(kutu2(150, 78, 3).translate((0, -24)), cok((-92, 12), (92, 12), (0, 76)), kutu2(16, 40).translate((48, 52)))
    L = [kat("Ev", ev.offset(-2, JoinType.Round, 2, 24).offset(2, JoinType.Round, 2, 24), 0, 6, "kemik", 0.8), kat("Çatı", cok((-98, 9), (-89, 9), (0, 70), (89, 9), (98, 9), (0, 81)).offset(1.5, JoinType.Round, 2, 24), 5, 11, "kiremit", 0.8),
         kat("Kalp", kalp2(22).translate((0, 32)), 5, 9, "kiremit", 0.4), kat("Ad", y("YILMAZ", 19, BB, 130, 0, -6, ara=1.6), 5, 8.4, "gece", 0.3), kat("Aile", y("ailesi", 13, "Pacifico-Regular", 100, 0, -29), 5, 8, "kiremit"), kat("No", y("No 7", 6.5, SA, 60, 0, -50, ara=0.5), 5, 7.4, "gece")]
    return c(kapi(640, 460, "koyukapi") + duvar(L), az=-16, el=5, odak=((-105, -10, -72), (105, 0, 88)), bosluk=1.06, sahne="krem")


def u42():
    bl = top(*[daire(r).translate((x, z)) for x, z, r in ((-62, -6, 34), (-28, 20, 40), (20, 26, 44), (64, 0, 36), (0, -12, 40))], kutu2(130, 50, 24).translate((0, -20)))
    L = [kat("Bulut", bl, 0, 7, "beyaz", 2)]
    renk = ("somon", "hardal", "yesil2", "lila", "petrol")
    w = (-54, -27, 0, 27, 54)
    for h, x, q, e in zip("DEFNE", w, renk, (4, -3, 5, -2, 4)):
        L.append(kat("Harf " + h, y(h, 27, "Baloo2-ExtraBold", 26, 0, 0, kalin=0.5).translate((x, -6 + e)), 6, 12, q, 0.8))
    ay = daire(16) - daire(13.5).translate((7.5, 4))
    L += [kat("Ay", ay.rotate(20).translate((-70, 50)), 0, 6, "hardal", 0.6), kat("Ay bağı", kutu2(9, 26, 4).translate((-61, 35)), 0, 3, "hardal")]
    L += [kat(f"Yıldız {i}", yildiz(r, 0.5).offset(1, JoinType.Round, 2, 16).translate((x, z)), 0, 6, "hardal", 0.6) for i, (x, z, r) in enumerate(((84, 40, 12), (92, -29, 11)))]
    return c(kapi(680, 480, "adacayi") + duvar(L), az=-16, el=5, odak=((-102, -10, -52), (112, 0, 76)), bosluk=1.08)


def u43():
    g = rr(96, 236, 12)
    kes = top(daire(30).translate((0, 72)), cok((-16, 92), (22, 98), (70, 140), (40, 160)))
    L = [kat("Askı", g - kes, 0, 5, "turuncu", 0.8), kat("Yazı 1", y("ŞU AN", 11, BB, 76, 0, 18, ara=1), 4, 6.8, "beyaz"), kat("Yazı 2", y("TOPLANTIDAYIM", 14, BB, 80, 0, -1, ara=0.3), 4, 7, "beyaz", 0.2), kat("Çizgi", kutu2(30, 1.8, 0.8).translate((0, -17)), 4, 6.4, "beyaz"),
         kat("Yazı 3", y("Arkamda “buyurun” yazıyor", 4.3, SA, 80, 0, -28), 4, 6, "beyaz"), *logo_kat("simge", 34, 0, -72, 4, 6.6, "beyaz", "siyah")]
    t = np.linspace(0, 1, 24)
    V, F_ = tup(np.r_[np.c_[np.zeros(24), -52 * t, np.zeros(24)], np.c_[-104 * t[1:], np.full(23, -52.0), np.zeros(23)]], 9, 24)
    kl = tasi([Parca("~Kapı kolu", V, F_, "gumus", "metal"), p("~Rozet", sil(8, 25).rotate((90, 0, 0)), "gumus", "metal")], T(0, 0, 90))
    return c(kapi(700, 560, "kapi", False) + kl + tasi(duvar(L), T(0, -24, 0)), az=14, el=5, odak=((-110, -60, -112), (100, 0, 130)), bosluk=1.03, olcu=L_olcu(L))


def L_olcu(L):
    return duvar(L)


def u44():
    L = [kat("Levha", rr(96, 150, 10) - daire(15).translate((0, -34)), 0, 6, "antrasit", 0.8), kat("Halka", (daire(22) - daire(16)).translate((0, -34)), 5, 8.4, "turuncu", 0.5), kat("Ad", y("KAYA", 21, BB, 80, 0, 48, ara=1.6), 5, 8, "beyaz", 0.3),
         kat("Aile", y("AİLESİ", 9, BB, 80, 0, 28, ara=2.2), 5, 7.4, "beyaz"), kat("Çizgi", kutu2(30, 1.6, 0.7).translate((0, 15)), 5, 7.2, "turuncu"), kat("Kapı no", y("Daire 5", 6.4, SA, 70, 0, 2, ara=0.4), 5, 7, "beyaz")]
    zil = duvar([kat("~Zil", daire(14.4).translate((0, -34)), 0, 8, "beyaz", 1), kat("~Zil ışığı", daire(3).translate((0, -34)), 7, 8.6, "turuncu")])
    return c(kapi(640, 440, "acikgri", False) + duvar(L) + zil, az=-18, el=5, odak=((-70, -10, -84), (70, 0, 84)), bosluk=1.06)


def u45():
    L = [kat("Halka", daire(83) - daire(72), 0, 5, "ahsap", 0.8)]
    yp = CrossSection.hull(daire(1).translate((0, 17)) + daire(7).translate((0, 1)) + daire(1.2).translate((0, -15)))
    dm = cizgi2([(0, -13), (0, 13)], 1.1)
    for i in range(34):
        a = i * 360 / 34
        r, e = (86, 42) if i % 2 else (71, -40)
        h = 3 + (i % 3) * 1.5
        f = (yp - dm).rotate(a - 90 + e - 30).translate((r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
        L.append(kat(f"Yaprak {i}", f, 2, h + 4, ("yesil", "adacayi", "yesil2")[i % 3], 0.5))
    for a in (20, 75, 140, 205, 268, 330):
        L.append(kat(f"Meyve {a}", daire(5).translate((79 * math.cos(math.radians(a)), 79 * math.sin(math.radians(a)))), 3, 12.5, "kirmizi", 2.4))
    L += [kat("Bant", rr(190, 52, 5, 0, -14), 3, 14, "kemik", 1), kat("Yazı", y("Hoş geldiniz", 16, "Pacifico-Regular", 168, 0, -3), 13, 16.4, "bordo", 0.3), kat("Ad", y("DEMİR AİLESİ", 5.6, SA, 150, 0, -32, ara=1.4), 13, 15.4, "bordo")]
    return c(kapi(680, 480, "koyukapi") + duvar(L), az=-14, el=5, odak=((-108, -14, -104), (108, 0, 104)), bosluk=1.04, sahne="krem")


# ------------------------------------------------ masa ile kapı dışında

def u46():
    P = []
    for i, (x, yy, a, r, yz, v) in enumerate(((-46, 24, 5, "siyah", "beyaz", "turuncu"), (46, 20, -4, "kemik", "gece", "turuncu"), (0, -30, 2, "turuncu", "beyaz", "siyah"))):
        L = [kat("Kart", rr(82, 30, 5), 0, 3, r, 0.5), *logo_kat("simge", 17, -29, 0, 2.5, 4.2, yz, v), kat("Ad", y("AD SOYAD", 8.4, BB, 52, -15, 3.4, "s", ara=0.4), 2.5, 4.4, yz), kat("Görev", y(("Satış Danışmanı", "Servis", "Mağaza Müdürü")[i], 4, SA, 52, -15, -7.2, "s", ara=0.3), 2.5, 4, v)]
        P += tasi(L, T(x, yy, 0), R("z", a))
    tek = [q for q in P[:5]]
    return c(P, az=-14, el=48, bosluk=1.15, olcu=tasi(tek, R("z", -5), T(46, -24, 0)))


def u47():
    ek = [p("~Monitör", cik(kutu2(400, 250, 5), 16, pah=1).rotate((90, 0, 0)), "siyah"), ayak(kutu2(388, 238, 2), 0.6, -15.9, 0, "#2E5E7A", "~Ekran", tur="cam_siyah")]
    L = [kat("Ad bloğu", rr(150, 36, 5), 0, 9, "turuncu", 1), kat("Ad", y("AD SOYAD", 15, BB, 120, -66, 3.5, "s", ara=0.8), 8, 11, "beyaz", 0.3), kat("Unvan", y("Unvan", 4.8, SA, 100, -66, -10.4, "s", ara=0.5), 8, 10.4, "siyah"), *logo_kat("simge", 20, 58, 0, 8, 10.6, "beyaz", "siyah")]
    P = tasi(egik(L, 0, 0, 0), T(0, -18, 125 + 12))
    P += [p("Kanca üst", Manifold.cube((110, 30, 4)).translate((-55, -21, 125.3)), "turuncu"), p("Kanca arka", Manifold.cube((110, 4, 26)).translate((-55, 5, 103)), "turuncu")]
    return c(ek + P, az=-18, el=10, odak=((-105, -30, 84), (105, 0, 172)), bosluk=1.1)


def u48():
    kv = top(daire(45).translate((0, 75)), kutu2(90, 75).translate((0, 37.5)))
    L = [ayak(kv, 9, 4.5, 6, "gece", "Gövde", 1), ayak((kv.offset(-3.4, JoinType.Round, 2, 48) - kv.offset(-4.8, JoinType.Round, 2, 48)), 1.4, -4, 6, "altin", "Çerçeve"), ayak(y("12", 30, "Fraunces-Black", 60, 0, 92), 2, -4, 6, "altin", "Masa no", 0.3),
         ayak(y("REZERVE", 9, "Marcellus-Regular", 72, 0, 64, ara=1), 1.6, -4, 6, "krem", "Yazı"), ayak(kutu2(37, 37, 3).translate((0, 31)), 1.2, -4, 6, "beyaz", "Karekod zemini"), ayak(qr2("https://instagram.com/boydelabs", 31).translate((0, 31)), 1.8, -4.4, 6, "gece", "Karekod")]
    return c(L + [taban(106, 44, 9, "altin", 21)], az=-20, el=10, sahne="krem")


def u49():
    L = []
    for i, (s, r, yz) in enumerate((("ÇAY", "kirmizi", "beyaz"), ("KAHVE", "ceviz", "krem"), ("ŞEKER", "kemik", "siyah"), ("KIRTASİYE", "turuncu", "beyaz"), ("FATURALAR", "gece", "beyaz"), ("ANAHTARLAR", "adacayi", "gece"))):
        x, z = (-78, 0, 78)[i % 3], (24, -24)[i // 3]
        L += [kat("Etiket", rr(68, 26, 12.9, x, z), 0, 4, r, 0.7), kat("Yazı", y(s, 8.4, BB, 52, x, z, ara=0.8), 3.5, 5.6, yz, 0.2)]
    cz = [p(f"~Çekmece {i}", (kutu2(300, 58, 2).extrude(6)).rotate((90, 0, 0)).translate((0, 0, z)), "kapi") for i, z in enumerate((31, -31))]
    tek = duvar(L[:2])
    return c(kapi(700, 420, "acikgri", False) + cz + tasi(duvar(L), T(0, -5.9, 0)), az=-16, el=6, odak=((-122, -10, -50), (122, 0, 50)), bosluk=1.06, olcu=tek)


def u50():
    lv = top(daire(60).translate((0, 92)) ^ kutu2(300, 300).translate((0, 150 + 92)), kutu2(120, 92).translate((0, 46)))
    dl = []
    for s in (-1, 1):
        for i in range(8):
            a = math.radians(-62 + i * 21)
            f = CrossSection.hull(daire(0.8).translate((0, 7)) + daire(2.9) + daire(0.8).translate((0, -6)))
            dl.append(f.rotate(s * (math.degrees(a) + 22)).translate((s * 31 * math.cos(a), 31 * math.sin(a))))
    df = top(*dl).translate((0, 104))
    L = [ayak(lv, 12, 6, 14, "siyah", "Levha", 1.2), ayak(df, 2.4, -5.4, 14, "altin", "Defne"), ayak(y("10", 24, "Fraunces-Black", 44, 0, 107), 2.4, -5.4, 14, "altin", "Yıl", 0.3), ayak(y("YIL", 6, SA, 40, 0, 88, ara=1.4), 2, -5.4, 14, "altin", "Yıl yazısı"),
         ayak(y("Ad Soyad", 11.5, "Fraunces-SemiBold", 104, 0, 54), 2.2, -5.4, 14, "krem", "Ad", 0.2), ayak(y("Emekleriniz için teşekkür ederiz", 4.3, SA, 104, 0, 38, ara=0.2), 1.6, -5.4, 14, "krem", "Yazı")]
    a, v = logo("yatay", 17, 0, 16)
    L += [ayak(a, 1.8, -5.4, 14, "beyaz", "Logo"), ayak(v, 1.8, -5.4, 14, "turuncu", "Logo vurgu")]
    return c(L + [taban(150, 52, 17, "ceviz", 4, 2)], az=-20, el=9, sahne="krem")
