"""D&K MOBİLYA anahtarlık önerileri: 25 model, siyah, altın ve beyaz; logodaki sadeleştirilmiş D&K ile.

Logo scripts/dk_mobilya_logo.py'den (boyuna göre çatı + lamba + dolap, yalnız lamba ya da düz D&K). Önde D&K ve
MOBİLYA, arkada TASARIM VE UYGULAMA ile telefon. Kaynak logoda "UYGULMA" yazıyor (harf eksik); burada doğrusu yazıldı.
Telefon müşteriden gelmedi: TEL örnektir, gelince değiştirilip yeniden üretilir (sayfalarda da not var).
Biçimler: rozet, kartlar, künye, kare, kapsül ve mobilyacıya özel ev, sarkıt lamba, koltuk, dolap.
Sayfa düzeni BOYDE LABS (scripts/kilic_oto_anahtarlik.py), kontroller galeri_isik_anahtarlik.check.

Çıktı : anahtarlik/dk_mobilya/<nn>_<model>_<renk>.png, hepsi.png, musteri_0_kapak.png, musteri_1..3.png,
        musteri_katalog.pdf
Kullanım: python3 scripts/dk_mobilya_anahtarlik.py [kontrol | sayfa]
"""
import os
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import dk_mobilya_logo as L  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
import kilic_oto_anahtarlik as Ko  # noqa: E402
import uzar_anahtarlik as U  # noqa: E402

OUT_DIR = os.path.join(A.ROOT, "anahtarlik", "dk_mobilya")
ILK = 1
TEL = "0500 000 00 00"                                  # ÖRNEK: müşterinin numarası gelince değişecek
TEL_2 = (TEL[:8], TEL[9:])
BLK, WHT, GLD = (24, 24, 26), (255, 255, 253), (212, 168, 88)
Ko.K.FILAMENT.update({BLK: "siyah – PLA Basic Black", WHT: "beyaz – PLA Basic White", GLD: "altın – PLA Basic Gold"})
R_, of = Ko.HOLE_R, L.of
# gövde, D&K, MOBİLYA, çizgi, arka üst, arka telefon
V = {"sia": (BLK, GLD, WHT, GLD, GLD, WHT, "siyah", "siyah"), "alt": (GLD, BLK, BLK, BLK, BLK, BLK, "altın", "altin"),
     "bey": (WHT, GLD, BLK, GLD, GLD, BLK, "beyaz", "beyaz")}


# ---------------------------------------------------------------- yazı

def soz(t, cap, tr, x=0.0, y=0.0):
    """Geniş aralıklı söz (logodaki MOBİLYA gibi); ortası (x, y)."""
    s = Ko.kalin(A.Font("Montserrat_700Bold.ttf").text(t, cap, 0, 0, tracking=cap * tr), cap)
    b = s.bounds()
    return s.translate((x - (b[0] + b[2]) / 2, y))


def mobilya(w, y, v, cizgi=True, cap_max=4.2, x=0.0):
    """— MOBİLYA —; toplam genişlik w. Çizgili hâlde söz ortada, iki yanında kısa çizgi."""
    c = V[v]
    ws = w - 2 * 5.0 if cizgi else w
    cap = cap_max
    while True:
        s = soz("MOBİLYA", cap, 0.28, x, y)
        b = s.bounds()
        if b[2] - b[0] <= ws or cap <= 3.0:
            break
        cap -= 0.05
    out = [(s, c[2])]
    if cizgi:
        for a0, a1 in ((x - w / 2, b[0] - 1.2), (b[2] + 1.2, x + w / 2)):
            if a1 - a0 > 1.4:
                out.append((A.rect(a0, y - 0.4, a1, y + 0.4), c[3]))
    return out


def dk(H, x, y, v, ayrinti=None):
    return [(L.logo(H, ayrinti).translate((x, y)), V[v][1])]


def blok(H, w, x, y, v, cizgi=True, cap=4.2, ayrinti=None, ara=1.8):
    """D&K üstte, MOBİLYA altta; blok (x, y)'de ortalı."""
    it = dk(H, x, 0.0, v, ayrinti)
    m = mobilya(w, 0.0, v, cizgi, cap, x)
    ust = G.bounds(m)[3]
    it += [(s.translate((0, -H / 2 - ara - ust)), k) for s, k in m]
    return G.place(it, x, y)


def arka(c, v, x, y, w, iki=False, tel_cap=4.4, cap=3.0, tr=0.14):
    """Arka yüz (arka görünüş): TASARIM VE / UYGULAMA, kısa çizgi, telefon."""
    p = V[v]
    f = Ko.font_alt()
    cap = max(3.0, min(cap, f.fit_cap("TASARIM VE", cap, w, cap * tr)))
    a = [Ko.kalin(f.text(t, cap, x, -i * (cap + 1.6), tracking=cap * tr), cap) for i, t in
         enumerate(("TASARIM VE", "UYGULAMA"))]
    y0 = a[1].bounds()[1] - 1.8
    parts = [(A.union(*a), p[4]), (A.rect(x - 5, y0 - 0.8, x + 5, y0), p[3])]
    o = G.outfit()
    rows = TEL_2 if iki else (TEL,)
    tc = c.min_tel = min(o.fit_cap(t, tel_cap, w, 0.3) for t in rows)
    yy = y0 - 0.8 - 1.8
    tl = []
    for t in rows:
        tl.append(o.text(t, tc, x, yy - tc / 2, tracking=0.3))
        yy -= tc + 1.6
    parts.append((A.union(*tl), p[5]))
    c.back += G.place(parts, x, y)


def card(key, title, desc, outline, hole, v):
    return Ko.card(key, title, desc, outline, hole, body=V[v][0])


# ---------------------------------------------------------------- modeller

def rozet(v):
    r, h = 25.0, (0.0, 18.4)
    c = card("rozet", "Rozet", "Logonun kendisi: altın halka içinde D&K ve MOBİLYA.", A.circle(r), h, v)
    ring = (A.circle(23.4) - A.circle(22.5)) - A.circle(R_ + 2.6, *h)
    ring = of(of(ring, -0.35), 0.35)
    c.front += [(ring, V[v][3])] + blok(14.0, 36.0, 0.0, -1.8, v, cap=3.8)
    c.back += [(ring, V[v][3])]
    arka(c, v, 0.0, -1.0, 38.6)
    return c


def kart(v):
    W, H = 50.0, 32.0
    c = card("kart", "Kart", "Yatay kart; büyük D&K ve altında çizgili MOBİLYA.", A.rrect(W, H, 4.0),
             (-W / 2 + 5.2, H / 2 - 5.2), v)
    c.front += blok(14.0, 40.0, 1.6, -1.6, v)
    arka(c, v, 0.0, -1.0, 40.0)
    return c


def cerceve(v):
    W, H = 50.0, 34.0
    s, h = A.rrect(W, H, 4.0), (0.0, H / 2 - 5.6)
    c = card("cerceveli_kart", "Çerçeveli kart", "İnce altın çerçeve; ortada D&K ve MOBİLYA.", s, h, v)
    fr = A.outline(s, 0.8, inset=1.6) - A.circle(R_ + 2.8, *h)
    fr = of(of(fr, -0.32), 0.32)
    c.front += [(fr, V[v][3])] + blok(12.0, 38.0, 0.0, -4.2, v, cap=3.6)
    c.back += [(fr, V[v][3])]
    arka(c, v, 0.0, -3.8, 39.0, tel_cap=4.0)
    return c


def bar(v):
    W, H = 50.0, 17.0
    c = card("bar", "Bar", "İnce uzun bar; yalnız D&K.", A.rrect(W, H, 3.0), (-W / 2 + 5.4, 0.0), v)
    c.front += dk(12.4, 4.4, 0.0, v, 1)
    f, p = Ko.font_alt(), V[v]
    x, w = -3.6, 38.4
    o = G.outfit()
    tc = c.min_tel = o.fit_cap(TEL, 4.4, w, 0.3)
    c.back += G.place([(soz("D&K MOBİLYA", 3.4, 0.08, x, 0.0), p[4]),
                       (o.text(TEL, tc, x, -5.6, tracking=0.3), p[5])], x, 0.0)
    return c


def kare(v):
    S = 42.0
    c = card("kare", "Kare", "Kare; ortada D&K, altında MOBİLYA.", A.rrect(S, S, 5.0), (0.0, S / 2 - 5.6), v)
    c.front += blok(13.4, 35.0, 0.0, -3.0, v, cap=3.8)
    arka(c, v, 0.0, -3.4, 38.6)
    return c


def kunye(v):
    W, H = 31.0, 50.0
    c = card("kunye", "Künye", "Dikey künye; çatılı, lambalı büyük D ve altında D&K MOBİLYA.", A.rrect(W, H, 6.0),
             (0.0, H / 2 - 5.8), v)
    d = L.d_tek(19.0).translate((0, 3.4))
    it = [(d, V[v][1]), (soz("D&K", 4.0, 0.16, 0.0, -11.6), V[v][1])] + \
         [(s, k) for s, k in mobilya(22.4, -17.8, v, False, 3.4)]
    c.front += it
    arka(c, v, 0.0, -3.6, 27.4, iki=True, tr=0.05)
    return c


def harf(v):
    r, h = 20.0, (0.0, 14.4)
    c = card("d_harfi", "D harfi", "Yuvarlak; içinde çatı, lamba ve dolap olan tek D.", A.circle(r), h, v)
    c.front += [(L.d_tek(21.0).translate((0.4, -2.6)), V[v][1])]
    arka(c, v, 0.0, -2.8, 27.0, iki=True)
    return c


def ev(v):
    W, H, dy = 48.0, 46.0, 24.0
    s = A.polygon([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, -H / 2 + dy), (0, H / 2 + 3), (-W / 2, -H / 2 + dy)])
    s = of(of(s, -2.6), 2.6)
    c = card("ev", "Ev", "Çatılı ev biçimi; içinde D&K ve MOBİLYA.", s, (0.0, 14.6), v)
    c.front += blok(14.6, 40.0, 0.0, -8.6, v)
    arka(c, v, 0.0, -8.0, 41.0)
    return c


def lamba(v):
    # sarkıt lamba: üstte duy (halka deliği), altta yarım küre başlık ve ince taban
    r, y0 = 24.6, -15.0
    ku = A.circle(r, 0, y0) ^ A.rect(-r, y0, r, y0 + r)
    s = A.union(ku, A.rrect(2 * r, 5.0, 1.6, 0, y0 - 0.9), A.rrect(12.6, 17.0, 4.0, 0, y0 + r + 3.2))
    s = of(of(s, 2.0), -2.0)
    s = of(of(s, -1.0), 1.0)
    c = card("lamba", "Sarkıt lamba", "Logodaki lamba biçimi; başlıkta D&K ve MOBİLYA.", s, (0.0, y0 + r + 6.2), v)
    c.front += blok(11.4, 40.0, 0.0, y0 + 8.6, v, cap=3.8, ayrinti=0, ara=1.6)
    arka(c, v, 0.0, y0 + 8.4, 40.0, tel_cap=4.0)
    return c


def koltuk(v):
    # koltuk: geniş sırt, iki yanda kol, altta iki ayak
    s = A.union(A.rrect(40.0, 34.0, 7.0, 0, 3.0), A.rrect(12.0, 21.0, 5.0, -18.6, -6.0), A.rrect(12.0, 21.0, 5.0, 18.6, -6.0),
                A.rrect(40.0, 12.0, 2.0, 0, -10.0), A.rrect(4.4, 6.0, 1.2, -17.0, -17.6), A.rrect(4.4, 6.0, 1.2, 17.0, -17.6))
    s = of(of(s, 0.8), -0.8)
    c = card("koltuk", "Koltuk", "Koltuk biçimi; sırtta D&K, oturakta MOBİLYA.", s, (0.0, 14.4), v)
    c.front += dk(12.4, 0.0, 3.4, v, 1)
    c.front += [(A.rect(-12.4, -5.6, 12.4, -4.8), V[v][3])] + mobilya(24.4, -10.2, v, False, 3.6)
    arka(c, v, 0.0, -3.4, 40.0, tel_cap=4.0)
    return c


def dolap(v):
    # dolap: iki ayak, çerçeveli kapak, altta çekmece
    W, H = 34.0, 45.0
    s = A.union(A.rrect(W, H, 2.4, 0, 2.0), A.rrect(5.0, 7.0, 1.2, -W / 2 + 4.6, -H / 2 + 0.5),
                A.rrect(5.0, 7.0, 1.2, W / 2 - 4.6, -H / 2 + 0.5))
    ust = H / 2 + 2.0
    c = card("dolap", "Dolap", "Ayaklı dolap biçimi; çerçeveli kapakta D&K, altta çekmecede MOBİLYA.", s,
             (0.0, ust - 5.6), v)
    p = V[v]
    fr = A.outline(A.rrect(W, H, 2.4, 0, 2.0), 0.8, inset=1.6)
    alt = -10.4                                                  # çekmece üst çizgisi
    c.front += [(fr + A.rect(-W / 2 + 1.7, alt - 0.4, W / 2 - 1.7, alt + 0.4), p[3])]
    c.front += dk(9.6, 0.0, 2.2, v, 0) + mobilya(26.6, (alt - H / 2 + 2.0 + 1.6) / 2 - 0.4, v, False, 3.3)
    arka(c, v, 0.0, -1.0, 27.0, iki=True)
    return c


SIRA = [(rozet, "sia alt bey"), (kart, "sia alt bey"), (ev, "sia alt bey"), (lamba, "sia alt"), (koltuk, "sia alt"),
        (dolap, "sia bey"), (harf, "sia alt"), (cerceve, "sia bey"), (kare, "sia alt"), (kunye, "sia bey"),
        (bar, "sia alt")]
LISTE = [(fn, v) for fn, vs in SIRA for v in vs.split()]


def kur(i):
    fn, v = LISTE[i]
    c = fn(v)
    c.key = f"{ILK + i:02d}_{c.key}_{V[v][7]}"
    c.title = f"{c.title} · {V[v][6]}"
    b = c.outline.bounds()                                       # biçim ortalanır
    d = (-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    c.outline, c.holes = c.outline.translate(d), c.holes.translate(d)
    c.front = [(s.translate(d), k) for s, k in c.front]
    c.back = [(s.translate((-d[0], d[1])), k) for s, k in c.back]
    c.front, c.back = U.resolve(c.front), U.resolve(c.back)
    return ILK + i, c


def kontrol(i):
    n, c = kur(i)
    issues, wall = G.check(c)
    if c.min_tel < 3.0:
        issues.append(f"telefon {c.min_tel:.2f} mm")
    w, h = c.size()
    return f"{c.key:28s} {w:4.1f} × {h:4.1f}  renk {len(c.colours())}  delik eti {wall}  tel {c.min_tel:.1f}  " \
           f"{'; '.join(issues) or 'tamam'}", bool(issues)


# ---------------------------------------------------------------- sayfalar

def is_yap(a):
    tur, i = a
    if tur == "model":
        n, c = kur(i)
        G.sheet(c, os.path.join(OUT_DIR, c.key + ".png"), n)
    elif tur == "genel":
        U.overview([kur(j)[1] for j in range(len(LISTE))], os.path.join(OUT_DIR, "hepsi.png"), start=ILK,
                   title="D&K MOBİLYA – ANAHTARLIK ÖNERİLERİ (25 model)")
    else:
        G.header = Ko.header
        G.ORANGE, G.OUT_DIR = Ko.B_ORANGE, OUT_DIR
        items = [kur(j) for j in range(i * 10, min(i * 10 + 10, len(LISTE)))]
        p, = G.customer_pages(items, 10, i + 1, ILK + len(LISTE) - 1, kart_bg=(226, 228, 233))
        im = Image.open(p)
        dr = ImageDraw.Draw(im)
        dr.rectangle((60, 280, 1640, 334), fill=(244, 244, 242))
        ornek = TEL.startswith("0500 000")
        dr.text((70, 307), "D&K MOBİLYA için · siyah, altın ve beyaz gövde · en çok 50 × 50 mm"
                + (" · telefon örnektir, sizin numaranız yazılır" if ornek else ""),
                font=Ko.bfont(24, 500), fill=(40, 40, 44), anchor="lm")
        Ko.footer(im)
        im.save(p, optimize=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    n = len(LISTE)
    assert n == 25, n
    with Pool(4) as pool:
        rows = pool.map(kontrol, range(n))
        print("\n".join(r for r, _ in rows))
        print("sorunlu:", sum(b for _, b in rows))
        if sys.argv[1:] == ["kontrol"]:
            return
        jobs = [("genel", 0)] + [("sayfa", k) for k in range((n + 9) // 10)]
        if sys.argv[1:] != ["sayfa"]:
            jobs += [("model", i) for i in range(n)]
        pool.map(is_yap, jobs, chunksize=1)
    pages = [Ko.kapak(os.path.join(OUT_DIR, "musteri_0_kapak.png"), os.path.join(OUT_DIR, "hepsi.png"),
                      "D&K MOBİLYA için 25 tasarım · 3D baskı, kendi atölyemizde")]
    pages += [os.path.join(OUT_DIR, f"musteri_{k + 1}.png") for k in range((n + 9) // 10)]
    ims = [Image.open(p).convert("RGB") for p in pages]
    ims[0].save(os.path.join(OUT_DIR, "musteri_katalog.pdf"), save_all=True, append_images=ims[1:], resolution=200)


if __name__ == "__main__":
    main()
