"""KILIÇ OTO sade anahtarlık önerileri: logosuz, yalnız yazı; 25 model, ayrı katalog (1–25).

Kullanıcı: "logoyu silip daha sade tasarımlar da yap 25 adet", "ayrı katalog yap". Dişli, somun gibi süs yok; önde yalnız KILIÇ OTO (en çok
bir çizgi, çerçeve ya da düz renk alanı), arkada yalnız ADİL KILIÇ ve telefon. Renkler kırmızı, beyaz, siyah.
Yazı, renk, sayfa düzeni ve kontroller scripts/kilic_oto_anahtarlik.py'den.

Çıktı : anahtarlik/kilic_oto_sade/<nn>_<model>_<renk>.png, hepsi.png, musteri_0_kapak.png, musteri_1..3.png,
        musteri_katalog.pdf
Kullanım: python3 scripts/kilic_oto_sade.py [kontrol | sayfa]
"""
import os
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
import kilic_oto_anahtarlik as Ko  # noqa: E402
import uzar_anahtarlik as U  # noqa: E402

OUT_DIR = os.path.join(A.ROOT, "anahtarlik", "kilic_oto_sade")
ILK = 1                                               # ayrı katalog: numaralar 1–25
BLK, RED, WHT = Ko.BLK, Ko.RED, Ko.WHT
R_ = Ko.HOLE_R
# gövde, KILIÇ, OTO, çizgi / alan, arka yazı
V = {"sia": (BLK, WHT, RED, RED, WHT, "siyah", "siyah"), "kir": (RED, WHT, WHT, WHT, WHT, "kırmızı", "kirmizi"),
     "bey": (WHT, BLK, RED, RED, BLK, "beyaz", "beyaz")}


# ---------------------------------------------------------------- yazı

def soz(t, cap, tr=0.08):
    """Tek söz; x'te ortalı, büyük harf ortası y = 0."""
    s = Ko.kalin(Ko.font_ad().text(t, cap, 0, 0, tracking=cap * tr), cap)
    b = s.bounds()
    return s.translate((-(b[0] + b[2]) / 2, 0))


def tek(cap, k, o, tr=0.08):
    """KILIÇ OTO tek satır."""
    a, b = soz("KILIÇ", cap, tr), soz("OTO", cap, tr)
    ab, bb = a.bounds(), b.bounds()
    return [(a, k), (b.translate((ab[2] + cap * (0.45 + tr) - bb[0], 0)), o)]


def cift(cap, k, o, align="c", esit=False):
    """KILIÇ / OTO iki satır; esit: OTO'nun harf aralığı KILIÇ genişliğine açılır."""
    a, b = soz("KILIÇ", cap), soz("OTO", cap)
    if esit:
        w = a.bounds()[2] - a.bounds()[0]
        b = soz("OTO", cap, 0.08 + (w - (b.bounds()[2] - b.bounds()[0])) / (2 * cap))
    ab, bb = a.bounds(), b.bounds()
    dx = {"c": 0.0, "l": ab[0] - bb[0]}[align]
    return [(a, k), (b.translate((dx, -1.68 * cap)), o)]


def koy(make, box, cap_max, align="c"):
    """make(cap) öğelerini kutuya sığan en büyük boyda, gerçek sınırlarıyla (Ç çengeli dahil) ortalar."""
    x0, y0, x1, y1 = box
    c = cap_max
    for _ in range(5):
        b = G.bounds(make(c))
        c = min(cap_max, c * min((x1 - x0) / (b[2] - b[0]), (y1 - y0) / (b[3] - b[1])))
    it = make(c * 0.995)
    return G.place(it, {"c": (x0 + x1) / 2, "l": x0}[align], (y0 + y1) / 2, align=align)


def arka(c, v, box, isim_cap=3.6, tel_cap=4.4, iki=False):
    """Arka yüz (arka görünüş koordinatları): ADİL KILIÇ ve altında telefon; kutuda ortalı, süs yok."""
    x0, y0, x1, y1 = box
    cx, w = (x0 + x1) / 2, x1 - x0
    ad, _ = Ko.isim(isim_cap, cx, 0.0, w)
    f = G.outfit()
    rows = list(Ko.PHONE_2) if iki else [Ko.PHONE]
    tc = min(f.fit_cap(t, tel_cap, w, 0.3) for t in rows)
    c.min_tel = tc
    parts, y = [ad], ad.bounds()[1] - 1.7
    for t in rows:
        s = f.text(t, tc, cx, y - tc / 2, tracking=0.3)
        parts.append(s)
        y -= tc + 1.7
    c.back += G.place([(A.union(*parts), V[v][4])], cx, (y0 + y1) / 2)


def card(key, title, desc, outline, hole, v):
    return Ko.card(key, title, desc, outline, hole, body=V[v][0])


# ---------------------------------------------------------------- modeller

def s01(v):
    W, H = 50.0, 24.0
    c = card("duz_kart", "Düz kart", "Yalnız KILIÇ OTO, tek satır ve tek renk. İki renk filament yeter.",
             A.rrect(W, H, 3.0), (-W / 2 + 5.4, 0.0), v)
    c.front += koy(lambda k: tek(k, V[v][1], V[v][1]), (-W / 2 + 10.0, -8, W / 2 - 3.0, 8), 5.4)
    arka(c, v, (-W / 2 + 3.0, -9, W / 2 - 10.4, 9))
    return c


def s02(v):
    W, H = 44.0, 28.0
    c = card("iki_satir", "İki satır", "Büyük harflerle KILIÇ / OTO, sola yaslı.", A.rrect(W, H, 3.0),
             (W / 2 - 5.4, H / 2 - 5.4), v)
    c.front += koy(lambda k: cift(k, V[v][1], V[v][2], "l"), (-W / 2 + 4.0, -H / 2 + 3.4, W / 2 - 10.0, H / 2 - 3.4), 8.6,
                   "l")
    arka(c, v, (-W / 2 + 3.4, -H / 2 + 3.0, W / 2 - 3.4, H / 2 - 9.0))
    return c


def s03(v):
    W, H = 50.0, 14.0
    c = card("ince_bar", "İnce bar", "İnce uzun çubuk; tek satır KILIÇ OTO.", A.rrect(W, H, 2.6),
             (-W / 2 + 5.4, 0.0), v)
    c.front += koy(lambda k: tek(k, V[v][1], V[v][2]), (-W / 2 + 10.0, -5, W / 2 - 2.8, 5), 5.4)
    arka(c, v, (-W / 2 + 2.4, -5.9, W / 2 - 9.4, 5.9), isim_cap=3.0, tel_cap=3.8)
    return c


def s04(v):
    W, H = 50.0, 18.0
    c = card("kapsul", "Kapsül", "Uçları yuvarlak kapsül; tek satır KILIÇ OTO.", A.rrect(W, H, H / 2 - 0.01),
             (-W / 2 + 6.4, 0.0), v)
    c.front += koy(lambda k: tek(k, V[v][1], V[v][2]), (-W / 2 + 11.0, -6, W / 2 - 4.2, 6), 5.4)
    arka(c, v, (-W / 2 + 4.4, -6.6, W / 2 - 10.2, 6.6), isim_cap=3.2, tel_cap=3.8)
    return c


def s05(v):
    r = 21.0
    c = card("yuvarlak", "Yuvarlak", "Düz yuvarlak; ortada KILIÇ / OTO, aynı genişlikte iki satır.", A.circle(r),
             (0.0, r - 5.6), v)
    c.front += koy(lambda k: cift(k, V[v][1], V[v][2], esit=True), (-14.0, -11.6, 14.0, 9.0), 7.6)
    arka(c, v, (-14.6, -11.0, 14.6, 9.4), iki=True)
    return c


def s06(v):
    S = 40.0
    c = card("kare", "Kare", "Köşesi az yuvarlak kare; altta sola yaslı KILIÇ / OTO, üstü boş.", A.rrect(S, S, 3.0),
             (S / 2 - 5.6, S / 2 - 5.6), v)
    it = koy(lambda k: cift(k, V[v][1], V[v][2], "l"), (-S / 2 + 4.0, -S / 2 + 4.0, S / 2 - 4.0, 5.0), 7.4, "l")
    c.front += G.place(it, -S / 2 + 4.0, -S / 2 + 4.0, align="l", valign="bb")
    arka(c, v, (-S / 2 + 2.4, -S / 2 + 4.0, S / 2 - 2.4, S / 2 - 10.0))
    return c


def s07(v):
    W, H = 22.0, 50.0
    c = card("dikey", "Dikey", "Dar dikey kart; KILIÇ OTO aşağıdan yukarı okunur.", A.rrect(W, H, 3.0),
             (0.0, H / 2 - 5.4), v)
    it = koy(lambda k: tek(k, V[v][1], V[v][2]), (-18.0, -6, 18.0, 6), 6.4)
    it = G.place([(s.rotate(90), k) for s, k in it], 0.0, -4.0)
    c.front += it
    x = Ko.K.Concept("t", "", "", c.outline, c.holes)              # arka yazı da dikey: yatay kurulup döndürülür
    arka(x, v, (-18.0, -8, 18.0, 8))
    c.min_tel = x.min_tel
    c.back += G.place([(s.rotate(90), k) for s, k in x.back], 0.0, -4.0)
    return c


def s08(v):
    W, H = 50.0, 26.0
    c = card("tek_cizgi", "Tek çizgi", "KILIÇ OTO ve altında kısa, ince bir çizgi.", A.rrect(W, H, 3.0),
             (W / 2 - 5.4, H / 2 - 5.4), v)
    it = koy(lambda k: tek(k, V[v][1], V[v][1]), (-W / 2 + 4.4, -5, W / 2 - 10.0, 5), 5.4, "l")
    it = G.place(it, -W / 2 + 4.4, 0.6, align="l")
    b = G.bounds(it)
    c.front += it + [(A.rect(b[0], b[1] - 2.8, b[0] + 14.0, b[1] - 1.8), V[v][3])]
    arka(c, v, (-W / 2 + 10.0, -9, W / 2 - 3.4, 9))
    return c


def s09(v):
    W, H = 50.0, 28.0
    c = card("alt_serit", "Alt şerit", "Üstte KILIÇ OTO, altta boydan boya düz renk şerit.", A.rrect(W, H, 3.0),
             (-W / 2 + 5.4, H / 2 - 5.4), v)
    c.front += [(A.rrect(W - 2.8, 5.0, 1.6, 0.0, -H / 2 + 1.4 + 2.5), V[v][3])]
    c.front += koy(lambda k: tek(k, V[v][1], V[v][1]), (-W / 2 + 4.0, -6.4, W / 2 - 4.0, 4.4), 6.2)
    arka(c, v, (-W / 2 + 3.4, -H / 2 + 3.0, W / 2 - 10.4, H / 2 - 3.0))
    return c


def s10(v):
    W, H = 50.0, 24.0
    c = card("iki_renk", "İki renk", "Ortadan iki renge bölünmüş kart: bir yanda KILIÇ, bir yanda OTO.",
             A.rrect(W, H, 3.0), (-W / 2 + 5.2, H / 2 - 5.2), v)
    cap = 6.0                                                  # iki söz aynı boyda, aynı satırda
    while True:
        a, b = soz("KILIÇ", cap), soz("OTO", cap)
        wa, wb = (q.bounds()[2] - q.bounds()[0] for q in (a, b))
        if 3.4 + wa + 1.8 + 1.8 + wb + 3.2 <= W:
            break
        cap -= 0.05
    x = W / 2 - 3.2 - wb - 1.8
    y = -1.4
    c.front += [(A.rrect(W - 2.8, H - 2.8, 1.8) ^ A.rect(x, -H, W, H), V[v][3]),
                (a.translate((-W / 2 + 3.4 + wa / 2, y)), V[v][1]), (b.translate((W / 2 - 3.2 - wb / 2, y)), WHT)]
    arka(c, v, (-W / 2 + 3.4, -9.4, W / 2 - 10.0, 9.4))
    return c


def s11(v):
    W, H = 50.0, 24.0
    shape, hole = A.rrect(W, H, 3.0), (-W / 2 + 6.0, 0.0)
    c = card("ince_cerceve", "İnce çerçeve", "Tek ince çerçeve içinde KILIÇ OTO.", shape, hole, v)
    fr = A.outline(shape, 0.8, inset=1.6)
    c.front += [(fr, V[v][1])]
    c.front += koy(lambda k: tek(k, V[v][1], V[v][1]), (-W / 2 + 10.0, -7, W / 2 - 5.0, 7), 5.4)
    arka(c, v, (-W / 2 + 3.4, -8.6, W / 2 - 10.6, 8.6))
    return c


SIRA = [(s01, "sia kir bey"), (s02, "sia kir bey"), (s03, "sia kir bey"), (s05, "sia kir bey"), (s04, "sia bey"),
        (s06, "sia bey"), (s07, "sia kir"), (s08, "sia bey"), (s09, "sia bey"), (s11, "sia bey"), (s10, "sia")]
LISTE = [(fn, v) for fn, vs in SIRA for v in vs.split()]


def kur(i):
    """i: sıra (0'dan). Döner (numara, konsept)."""
    fn, v = LISTE[i]
    c = fn(v)
    c.key = f"{ILK + i:02d}_{c.key}_{V[v][6]}"
    c.title = f"{c.title} · {V[v][5]}"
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
                   title="KILIÇ OTO – SADE ANAHTARLIKLAR (logosuz, 25 model)")
    else:
        G.header = lambda dr, im, W, title, sub: Ko.header(dr, im, W, "Sade anahtarlıklar", sub)
        G.ORANGE, G.OUT_DIR = Ko.B_ORANGE, OUT_DIR
        items = [kur(j) for j in range(i * 10, min(i * 10 + 10, len(LISTE)))]
        p, = G.customer_pages(items, 10, i + 1, ILK + len(LISTE) - 1, kart_bg=(232, 234, 238))
        im = Image.open(p)
        dr = ImageDraw.Draw(im)
        dr.rectangle((60, 280, 1640, 334), fill=(244, 244, 242))
        dr.text((70, 307), "KILIÇ OTO için · logosuz, yalnız yazı · siyah, kırmızı ve beyaz gövde · en çok 50 × 50 mm",
                font=Ko.bfont(24, 500), fill=(40, 40, 44), anchor="lm")
        Ko.footer(im, "Beğendiğiniz modelin numarasını \"sade katalog\" diye belirterek yazmanız yeterli.")
        im.save(p, optimize=True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    n = len(LISTE)
    assert n == 25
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
                      "KILIÇ OTO için 25 logosuz tasarım · 3D baskı, kendi atölyemizde", "Sade anahtarlıklar")]
    pages += [os.path.join(OUT_DIR, f"musteri_{k + 1}.png") for k in range((n + 9) // 10)]
    ims = [Image.open(p).convert("RGB") for p in pages]
    ims[0].save(os.path.join(OUT_DIR, "musteri_katalog.pdf"), save_all=True, append_images=ims[1:], resolution=200)


if __name__ == "__main__":
    main()
