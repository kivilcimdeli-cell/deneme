"""BOYDE isimlik kataloğu: ortak parçalar. Düz çizim (x sağ, y yukarı, z öne) egik() ile ayağa kaldırılır.
Adı ~ ile başlayan parça dekordur (kapı, kalem, telefon); ürüne dahil değildir, ölçüye girmez."""
import functools
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sevgili"))
from kit import *  # noqa: E402,F401,F403
from kit import KOK, R, T, CrossSection, JoinType, Manifold, OpType, RENK, cik, cizgi2, daire, en, kutu2, math, np, p, sigdir, tasi, yazi2  # noqa: E402

RENK.update({"kemik": "#EFE9DC", "mavi": "#1F4E8C", "petrol": "#155E63", "adacayi": "#8FA58B", "hardal": "#D99A2B", "kiremit": "#B9573A", "lila": "#9C8FC4",
             "bayrak": "#D20A14", "acikgri": "#CFCFCC", "ahsap": "#B98552", "kapi": "#E9E6E0", "koyukapi": "#5A3D2B", "plakamavi": "#1746A2", "yesil2": "#2E8B57", "sari": "#F2C230", "somon": "#E88C73"})
BB, BC, SA = "BebasNeue-Regular", "BarlowCondensed-ExtraBold", "Outfit-SemiBold"


def y(s, boy, font=SA, gen=999, x=0.0, yy=0.0, hiza="o", **k):
    """Metin; sığmazsa küçülür. (x, yy): hizaya göre büyük harf ortası."""
    return sigdir(s, boy, font, gen, hiza=hiza, **k).translate((x, yy))


def cok(*n):
    c = CrossSection([list(n)])
    return c if c.area() > 0 else CrossSection([list(n)[::-1]])


def top(*c):
    return CrossSection.batch_boolean(list(c), OpType.Add)


def kat(ad, cs, h0, h1, renk, pah=0.0, tur="pla", guc=None):
    return p(ad, cik(cs, h1 - h0, h0, pah), renk, tur, guc)


def egik(L, egim=12.0, yy=0.0, z=0.0, x=0.0):
    return tasi(L, T(x, yy, z), R("x", -egim), R("x", 90))


def rr(w, h, r=4.0, x=0.0, yy=0.0):
    return kutu2(w, h, r).translate((x, yy))


def don(cs, a):
    return cs.rotate(a)


@functools.lru_cache(None)
def _logo(tur):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.svgLib.path import parse_path
    s = open(os.path.join(KOK, "boyde_labs", "logo", f"boyde_{tur}_acik.svg")).read()
    out, yig = [], [(0.0, 0.0, 1.0)]
    for m in re.finditer(r"<g\b([^>]*)>|</g>|<path\b([^>]*)>", s):
        if m[0].startswith("</g"):
            yig.pop()
        elif m[0].startswith("<g"):
            tx, ty, k = yig[-1]
            a = re.search(r"translate\(([-\d.]+)[ ,]+([-\d.]+)\)", m[1] or "")
            b = re.search(r"scale\(([-\d.]+)", m[1] or "")
            if a:
                tx, ty = tx + k * float(a[1]), ty + k * float(a[2])
            yig.append((tx, ty, k * (float(b[1]) if b else 1.0)))
        else:
            d, f = re.search(r'\bd="([^"]+)"', m[2])[1], re.search(r'fill="([^"]+)"', m[2])
            tx, ty, k = yig[-1]
            pen = DecomposingRecordingPen({})
            parse_path(d, pen)
            cs, c = [], []
            for op, a in pen.value:
                if op == "moveTo":
                    c = [a[0]]
                elif op == "lineTo":
                    c.append(a[0])
                elif op == "curveTo":
                    o = c[-1]
                    c += [tuple((1 - u) ** 3 * o[i] + 3 * u * (1 - u) ** 2 * a[0][i] + 3 * u * u * (1 - u) * a[1][i] + u ** 3 * a[2][i] for i in (0, 1)) for u in np.linspace(0, 1, 13)[1:]]
                elif op == "qCurveTo":
                    o = c[-1]
                    c += [tuple((1 - u) ** 2 * o[i] + 2 * u * (1 - u) * a[0][i] + u * u * a[-1][i] for i in (0, 1)) for u in np.linspace(0, 1, 9)[1:]]
                elif len(c) > 2:
                    cs.append(c)
                    c = []
            if len(c) > 2:
                cs.append(c)
            g = CrossSection.even_odd([[(tx + k * u, -(ty + k * v)) for u, v in q] for q in cs])
            out.append((g, "vurgu" if f and f[1].lower() in ("#ff5a1f", "#ff5b1f") else "ana"))
    return out


def logo(tur="simge", h=30.0, x=0.0, yy=0.0):
    """BOYDE işareti: (ana, vurgu) alanları; yüksekliği h, ortası (x, yy)."""
    L = _logo(tur)
    a = top(*(c for c, _ in L)).bounds()
    k = h / (a[3] - a[1])

    def g(r):
        q = [c for c, n in L if n == r]
        return top(*q).translate((-(a[0] + a[2]) / 2, -(a[1] + a[3]) / 2)).scale((k, k)).translate((x, yy)) if q else CrossSection()
    return g("ana"), g("vurgu")


def logo_kat(tur, h, x, yy, z0, z1, ana="beyaz", vurgu="turuncu"):
    a, v = logo(tur, h, x, yy)
    return [kat("Logo", a, z0, z1, ana)] + ([kat("Logo vurgu", v, z0, z1, vurgu)] if not v.is_empty() else [])


def ay_yildiz(G, x=0.0, yy=0.0):
    """Türk bayrağı kanunundaki oranlarla ay yıldız; G: bayrak yüksekliği. (x, yy): şeklin ortası."""
    ay = daire(G / 4) - daire(G / 5).translate((G / 16, 0))
    yx = G / 16 - G / 5 + G / 3 + G / 8
    r = G / 8
    n = [(yx + q * math.cos(math.pi + i * math.pi / 5), q * math.sin(math.pi + i * math.pi / 5)) for i in range(10) for q in (r if i % 2 == 0 else r * 0.381966,)]
    c = top(ay, cok(*n))
    b = c.bounds()
    return c.translate((x - (b[0] + b[2]) / 2, yy))


def yildiz(r, k=0.42, n=5, a=90):
    return cok(*[((r if i % 2 == 0 else r * k) * math.cos(math.radians(a + i * 180 / n)) * 1.0, (r if i % 2 == 0 else r * k) * math.sin(math.radians(a + i * 180 / n))) for i in range(2 * n)])


def sil(h, r, r2=None, n=64):
    """Silindir ya da koni (z ekseni)."""
    return CrossSection.circle(r, n).extrude(h, scale_top=((r2 or r) / r,) * 2)


def silindir_x(r, h, x=0.0, yy=0.0, z=0.0, n=64):
    """Ekseni x olan silindir; ortası (x, yy, z)."""
    return sil(h, r, n=n).translate((0, 0, -h / 2)).rotate((0, 90, 0)).translate((x, yy, z))


def qr2(veri, w):
    import segno
    M = [list(r) for r in segno.make(veri, error="m", boost_error=False, micro=False).matrix]
    n, out = len(M), []
    k = w / n
    for j, r in enumerate(M):
        i = 0
        while i < n:
            if r[i]:
                b = i
                while i < n and r[i]:
                    i += 1
                out.append(CrossSection.square(((i - b) * k + 0.02, k + 0.02)).translate((b * k - w / 2 - 0.01, w / 2 - (j + 1) * k - 0.01)))
            else:
                i += 1
    return top(*out)


def sehpa(L, W, H, D, egim=12.0, renk="siyah", oran=0.8, yuk=10.0, kon=2.0, on=8.0, ark=11.0):
    """Levhayı (ortası 0,0; arkası z=0; kalınlığı D) yuvalı sehpasına eğik oturtur."""
    c, s = math.cos(math.radians(egim)), math.sin(math.radians(egim))
    zc = kon + H / 2 * c
    yuva = Manifold.cube((W + 1, H, D + 0.5)).translate((-W / 2 - 0.5, -H / 2, -0.25))
    yuva = yuva.rotate((90, 0, 0)).rotate((-egim, 0, 0)).translate((0, 0, zc))
    y0, y1 = -D * c - H / 2 * s - on, -H / 2 * s + ark
    t = cik(kutu2(W * oran, y1 - y0, 4).translate((0, (y0 + y1) / 2)), yuk, pah=1.4) - yuva
    return egik(L, egim, 0, zc) + [p("Sehpa", t, renk)]


W0, H0, D0 = 200.0, 47.0, 20.0
GOVDE = rr(W0, H0, 4)


def capraz(sol, sag, ic, ad="AD SOYAD", alt="Unvan", yazi="beyaz", cizgi="beyaz", vurgu=None, font=BB, serit=True, x0=-32.0, egri=24.0, boy=17.0, gen=116, sehpa_r=None):
    """Bayraklı isimliğin gövdesi: çapraz bölmeli blok. ic: [(alan, renk)] sol bölmenin kabartması; ortası x = -69."""
    sl = GOVDE ^ cok((-120, -40), (x0 - egri / 2 * 80 / 47 - 0, -40), (x0 + egri / 2 * 80 / 47, 40), (-120, 40))
    st = GOVDE ^ cok((x0 - egri / 2 * 80 / 47, -40), (x0 - egri / 2 * 80 / 47 + 3.2, -40), (x0 + egri / 2 * 80 / 47 + 3.2, 40), (x0 + egri / 2 * 80 / 47, 40))
    L = [kat("Sol bölme", sl, 0, D0, sol, 0.8), kat("Gövde", GOVDE - sl, 0, D0, sag, 0.8)]
    if serit:
        L.append(kat("Şerit", st, D0 - 1, D0 + 1.4, cizgi))
    xm, v = 36.0, vurgu or sol
    yu = 4.5 if alt else 1.5
    a = y(ad, boy, font, gen, xm, yu, ara=0.5)
    b = a.bounds()
    L.append(kat("Ad", a, D0 - 1, D0 + 2, yazi, 0.3))
    L.append(kat("Çizgi", kutu2(b[2] - b[0], 1.5, 0.7).translate(((b[0] + b[2]) / 2, yu - boy / 2 - 3.6)), D0 - 1, D0 + 1.4, v))
    if alt:
        L.append(kat("Unvan", y(alt, 5.2, SA, gen, xm, yu - boy / 2 - 10.2, ara=0.5), D0 - 1, D0 + 1.4, yazi))
    L += [kat(f"Simge {i}", c, D0 - 1, D0 + 2, r, 0.25) for i, (c, r) in enumerate(ic)]
    return sehpa(L, W0, H0, D0, renk=sehpa_r or sag)


def taban(w, d, h, renk, r=6.0, pah=1.6, ad="Taban", yy=0.0):
    return p(ad, cik(kutu2(w, d, r).translate((0, yy)), h, pah=pah), renk)


def ayak(cs, h, yy, z, renk, ad="Parça", pah=0.0, x=0.0, tur="pla", guc=None):
    """Düz alanı ayağa kaldırır: ön yüzü y = yy - h, alt çizgisi z."""
    return p(ad, cik(cs, h, pah=pah).rotate((90, 0, 0)).translate((x, yy, z)), renk, tur, guc)


def alta(cs):
    """Alanın alt kenarını y = 0'a, ortasını x = 0'a taşır."""
    b = cs.bounds()
    return cs.translate((-(b[0] + b[2]) / 2, -b[1]))


def kapi(w=520, h=400, renk="kapi", kasa=True):
    """Kapı yüzeyi (dekor): ön yüzü y = 0, ortası z = 0."""
    L = [p("~Kapı", Manifold.cube((w, 30, h)).translate((-w / 2, 0, -h / 2)), renk)]
    if kasa:
        L.append(p("~Kapı çıtası", ((kutu2(w - 90, h - 70, 2) - kutu2(w - 104, h - 84, 1)).extrude(4)).rotate((90, 0, 0)), renk))
    return L


def duvar(L, x=0.0, z=0.0):
    """Düz çizimi kapıya asar (arkası y = 0)."""
    return tasi(L, T(x, 0, z), R("x", 90))


def c(P, **k):
    return dict(P=P, **k)
