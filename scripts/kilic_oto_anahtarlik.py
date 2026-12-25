"""KILIÇ OTO (oto tamirhanesi) kurumsal anahtarlık önerileri: 25 model, SAVAŞ KANLIADA kataloğunun yapısında (ön ve arka
yüz, müşteri sayfaları ve PDF); en çok 50 × 50 mm.

Logo: dişli çark içinde K (tamirhane), yanında / altında KILIÇ OTO (Poppins ExtraBold; KILIÇ gövdeye zıt renkte, OTO
kırmızı). Renkler: siyah gövde (kırmızı dişli, beyaz yazı), kırmızı gövde (siyah dişli, beyaz yazı), beyaz gövde
(kırmızı dişli, siyah yazı). Biçimler: kartlar, dişli rozet, yıldız anahtarı ve somun.
Arka yüz: ADİL KILIÇ, ortasında somun olan çizgi ve telefon 0546 624 02 47.

Baskı kontrolleri GALERİ IŞIK'takilerle aynı (galeri_isik_anahtarlik.check).
Müşteri sayfaları ve kapak BOYDE LABS kimliğiyle: logo, "Katman katman, size özel.", telefon/WhatsApp, Instagram
@boydelabs ve shopier.com/boyde.
Çıktı : anahtarlik/kilic_oto/<nn>_<model>_<renk>.png, hepsi.png, logo.png, musteri_0_kapak.png, musteri_1..3.png,
        musteri_katalog.pdf (kapak + 3 sayfa)
Kullanım: python3 scripts/kilic_oto_anahtarlik.py [anahtar ...]   |   ... sayfa (yalnız sayfalar ve PDF)
"""
import math
import os
import sys

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_konsept as K  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
import uzar_anahtarlik as U  # noqa: E402

OUT_DIR = os.path.join(A.ROOT, "anahtarlik", "kilic_oto")
PHONE = "0546 624 02 47"
PHONE_2 = ("0546 624", "02 47")                     # sığmazsa iki satır
ISIM = "ADİL KILIÇ"
BLK = (34, 34, 36)                                  # siyah gövde
RED = (220, 24, 30)                                 # kırmızı (PLA Basic Red)
WHT = (255, 255, 253)                               # beyaz
K.FILAMENT.update({BLK: "siyah – PLA Basic Black", RED: "kırmızı – PLA Basic Red", WHT: "beyaz – PLA Basic White"})
J = m3.JoinType.Round
_render = K.render


def duz_render(parts, size, R, **kw):
    """Ön ve arka görünüş düz ışıkla (beyaz gri görünmesin); perspektif değişmez."""
    if "light" not in kw and "flat" not in kw and any(np.allclose(R, K.rotation(*a)) for a in ((0, 0), (180, 180))):
        kw["flat"] = 0.72
    return _render(parts, size, R, **kw)


K.render = G.render = duz_render
HOLE_R = G.HOLE_R

V = {
    "sia": dict(body=BLK, disli=RED, k=WHT, ad=WHT, oto=RED, txt=WHT, acc=RED, cizgi=WHT, ad_="siyah", dosya="siyah"),
    "kir": dict(body=RED, disli=BLK, k=WHT, ad=WHT, oto=BLK, txt=WHT, acc=BLK, cizgi=WHT, ad_="kırmızı",
                dosya="kirmizi"),
    "bey": dict(body=WHT, disli=RED, k=BLK, ad=BLK, oto=RED, txt=BLK, acc=RED, cizgi=BLK, ad_="beyaz", dosya="beyaz"),
}


# ---------------------------------------------------------------- logo

def gear(R, n=10, depth=None, cx=0.0, cy=0.0, top=0.34, base=0.52, phase=0.0):
    """Dişli çark dış hattı: dış yarıçap R, n diş, diş yüksekliği depth (varsayılan 0,2R)."""
    depth = 0.2 * R if depth is None else depth
    r = R - depth
    p = 2 * math.pi / n
    pts = []
    for i in range(n):
        a = phase + i * p
        for f, rad in ((-base / 2, r), (-top / 2, R), (top / 2, R), (base / 2, r)):
            pts.append((cx + rad * math.cos(a + f * p), cy + rad * math.sin(a + f * p)))
        for f in np.linspace(base / 2, 1 - base / 2, 5)[1:-1]:          # dişler arası taban yayı
            pts.append((cx + r * math.cos(a + f * p), cy + r * math.sin(a + f * p)))
    return A.polygon(pts).offset(-0.25, J).offset(0.25, J)


def font_ad():
    return A.Font("Poppins-ExtraBold.ttf")


def font_alt():
    return A.Font("Poppins-Bold.ttf")


def kalin(cs, cap):
    """Poppins ExtraBold küçük boyda (Ç çengeli) 0,6 mm'nin altına iner: hafif kalınlaştırılır."""
    return cs.offset(float(np.clip(0.34 - 0.045 * cap, 0.0, 0.2)), J)


def k_mark(H, cx=0.0, cy=0.0, v="sia"):
    """Dişli içinde K: dişli halka (dış çap H) ve ortasında K. Döner [(halka), (K)]."""
    v = V[v]
    R = H / 2
    ring = gear(R, n=10, cx=cx, cy=cy, phase=math.pi / 2) - A.circle(0.6 * R, cx, cy)
    cap = 0.68 * R
    for _ in range(12):                                    # K ile halka arası en az 0,7 mm (küçük boyda K küçülür)
        k = kalin(font_ad().text("K", cap, cx + 0.03 * R, cy), cap)
        if (k.offset(0.7, J) ^ ring).area() < 1e-4:
            break
        cap *= 0.94
    return [(ring, v["disli"]), (k, v["k"])]


def wordmark(cap, x=0.0, y=0.0, v="sia", align="c", tracking=None):
    """KILIÇ OTO tek satır: KILIÇ yazı renginde, OTO kırmızı (kırmızı gövdede siyah). (x, y): büyük harf ortası."""
    v = V[v]
    f = font_ad()
    tr = cap * 0.08 if tracking is None else tracking
    w1 = f.width("KILIÇ", cap, tr)
    sp = cap * 0.42
    w = w1 + sp + f.width("OTO", cap, tr)
    x0 = {"l": x, "c": x - w / 2, "r": x - w}[align]
    a = kalin(f.text("KILIÇ", cap, x0, y, align="l", tracking=tr), cap)
    b = kalin(f.text("OTO", cap, x0 + w1 + sp, y, align="l", tracking=tr), cap)
    return [(a, v["ad"]), (b, v["oto"])]


def wordmark_fit(cap, w, x=0.0, y=0.0, v="sia", align="c"):
    """Genişliğe (w) sığan en büyük KILIÇ OTO (en çok cap). Döner (öğeler, cap)."""
    c = cap
    for _ in range(3):
        b = G.bounds(wordmark(c, 0, 0, v))
        c = min(cap, c * w / (b[2] - b[0]))
    return wordmark(c * 0.995, x, y, v, align), c * 0.995


def stack(R, v="sia"):
    """Dişli üstte (çap 2R), altında KILIÇ OTO (dişlinin 1,75 katı genişlikte: dişli belirgin)."""
    items = k_mark(2 * R, 0, 0, v)
    b = G.bounds(items)
    wm, c = wordmark_fit(0.5 * R, (b[2] - b[0]) * 1.75, v=v)
    gap = max(0.16 * R, 1.0)
    return items + G.place(wm, 0, b[1] - gap, valign="t")


def line(R, v="sia"):
    """Yan yana: dişli solda (çap 2R), sağında iki satır KILIÇ / OTO."""
    vv = V[v]
    items = k_mark(2 * R, 0, 0, v)
    b = G.bounds(items)
    cap = 0.62 * R
    x0 = b[2] + max(0.2 * R, 1.2)
    f = font_ad()
    a = kalin(f.text("KILIÇ", cap, x0, 0.52 * R, align="l", tracking=cap * 0.08), cap)
    o = kalin(f.text("OTO", cap, x0, -0.52 * R, align="l", tracking=cap * 0.08), cap)
    return items + [(a, vv["ad"]), (o, vv["oto"])]


def kart_logo(box, v, cap_max=5.0, gap=1.6):
    """Kartlar için: KILIÇ OTO tek satır kutunun genişliğinde (en çok cap_max), üstünde kalan yüksekliği dolduran
    dişli."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    wm, cap = wordmark_fit(cap_max, x1 - x0, cx, 0.0, v)
    wm = G.place(wm, cx, y0 + 0.4, valign="bb")
    top = G.bounds(wm)[3] + gap
    H = min(y1 - top, x1 - x0)
    return k_mark(H, cx, (y1 + top) / 2, v) + wm


def logo_sheet(path):
    W, H = 1500, 560
    canvas = Image.new("RGB", (W, H), (244, 245, 247))
    dr = ImageDraw.Draw(canvas)
    dr.text((40, 26), "LOGO", fill=(24, 26, 30), font=K.fnt(34))
    dr.text((40, 72), "Dişli çark içinde K ve KILIÇ OTO: siyah, kırmızı ve beyaz gövde üstünde (anahtarlık ölçüsünde "
                      "basılabilir kalınlıklar).", fill=(96, 100, 110), font=K.fnt(20))
    for k, v in enumerate(("sia", "kir", "bey")):
        for j, fn in enumerate((lambda: stack(10.0, v), lambda: line(8.0, v))):
            bg = V[v]["body"]
            im = A.fit_into(G.paint(fn(), bg, 10.0, pad=3).convert("RGBA"), 200, 180)
            x0 = 40 + (k * 2 + j) * 240
            dr.rounded_rectangle((x0, 130, x0 + 220, 520), 24, fill=bg, outline=(220, 222, 226))
            canvas.paste(im, (x0 + 110 - im.width // 2, 325 - im.height // 2))
    canvas.save(path)


# ---------------------------------------------------------------- arka yüz

def small(text, cap, x, y, align="c", tracking=0.3, max_w=None):
    return G.small(text, cap, x, y, align, tracking, max_w)


def phone_lines(cx, top, w, cap=4.4, min_cap=3.2, lead=1.7):
    """Telefon: sığarsa tek satır (en az 3,2 mm), sığmazsa iki satır. top: üst kenar. Döner (şekil, alt kenar)."""
    f = G.outfit()
    c1 = f.fit_cap(PHONE, cap, w, 0.3)
    if c1 >= min_cap:
        return small(PHONE, c1, cx, top - c1 / 2), top - c1
    c2 = min(cap, f.fit_cap(PHONE_2[0], cap, w, 0.3))
    return (small(PHONE_2[0], c2, cx, top - c2 / 2) + small(PHONE_2[1], c2, cx, top - c2 * 1.5 - lead),
            top - 2 * c2 - lead)


def isim(cap, x, y, w=None):
    """ADİL KILIÇ (Poppins Bold, geniş aralıklı); w verilirse sığdırılır."""
    f = font_alt()
    tr = cap * 0.16
    if w:
        cap = min(cap, f.fit_cap(ISIM, cap, w, tr))
    return kalin(f.text(ISIM, cap, x, y, tracking=cap * 0.16), cap), cap


def somun(cx, cy, r=1.7):
    """Altıgen somun (ortası delik)."""
    hexa = A.polygon([(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3))
                      for k in range(6)])
    return hexa - A.circle(0.62, cx, cy)


def rule(x0, x1, y, t=0.8):
    """Ortasında somun olan ince çizgi."""
    cx = (x0 + x1) / 2
    return A.rect(x0, y - t / 2, cx - 2.7, y + t / 2) + A.rect(cx + 2.7, y - t / 2, x1, y + t / 2) + somun(cx, y)


def arka(c, v, cx, cy, w, isim_cap=3.6, phone_cap=4.4, min_cap=3.2):
    """Arka yüz (arka görünüş koordinatlarında): ADİL KILIÇ, somunlu çizgi, telefon. Blok dikeyde cy'ye ortalanır."""
    vv = V[v]
    ad, ic = isim(isim_cap, cx, -isim_cap / 2, w)
    ry = -ic - 3.0
    ph, bot = phone_lines(cx, ry - 3.0, w, phone_cap, min_cap)
    parts = [(ad, vv["txt"]), (rule(cx - min(w, 30) / 2, cx + min(w, 30) / 2, ry), vv["acc"]), (ph, vv["txt"])]
    dy = cy - bot / 2
    c.back += [(cs.translate((0, dy)), col) for cs, col in parts]


# ---------------------------------------------------------------- modeller

def card(key, title, desc, outline, hole_xy, body=BLK, holes=None):
    return K.Concept(key, title, desc, outline, holes if holes is not None else A.circle(HOLE_R, *hole_xy), body)


rounded, fit, place = G.rounded, G.fit, G.place


def model(n, fn, v):
    def make():
        c = fn(v)
        c.key = f"{n:02d}_{c.key}_{V[v]['dosya']}"
        c.title = f"{c.title} · {V[v]['ad_']}"
        return c
    return make


def m01(v):
    W, H = 50.0, 30.0
    c = card("klasik_kart", "Klasik kart", "Yatay kart; ortada dişli logo, altında KILIÇ OTO. Arkada ADİL KILIÇ ve "
             "telefon.", A.rrect(W, H, 4.0), (-W / 2 + 5.5, H / 2 - 5.5), body=V[v]["body"])
    c.front += kart_logo((-W / 2 + 3.6, -H / 2 + 2.2, W / 2 - 3.6, H / 2 - 2.2), v)
    arka(c, v, 0.0, -1.6, 38.0)
    return c


def m02(v):
    W, H = 50.0, 26.0
    c = card("yatay_logo", "Yatay logo", "İnce yatay kart; solda delik, dişli ve iki satır KILIÇ / OTO yan yana.",
             A.rrect(W, H, 4.0), (-W / 2 + 5.5, 0.0), body=V[v]["body"])
    c.front += fit(lambda R: line(R, v), (-W / 2 + 10.6, -H / 2 + 2.6, W / 2 - 3.0, H / 2 - 2.6))[0]
    arka(c, v, -3.6, 0.0, 36.0, isim_cap=3.4, phone_cap=4.2, min_cap=3.0)
    return c


def m03(v):
    W, H = 50.0, 30.0
    shape = A.rrect(W, H, 4.0)
    hole = (W / 2 - 5.4, H / 2 - 5.4)
    c = card("cerceveli_kart", "Çerçeveli kart", "Yatay kart; iki yüzde de ince çerçeve, ortada logo.",
             shape, hole, body=V[v]["body"])
    frame = A.outline(shape, 0.9, inset=1.8)
    c.front += [(frame - A.circle(HOLE_R + 3.2, *hole), V[v]["cizgi"])]
    c.front += kart_logo((-W / 2 + 4.8, -H / 2 + 3.6, W / 2 - 4.8, H / 2 - 3.6), v, cap_max=4.6)
    c.back += [(frame - A.circle(HOLE_R + 3.2, -hole[0], hole[1]), V[v]["cizgi"])]
    arka(c, v, 0.0, -1.0, 39.0, isim_cap=3.6, phone_cap=4.2, min_cap=3.0)
    return c


def m04(v):
    R = 23.0
    shape = gear(R, n=12, depth=2.6, phase=math.pi / 2).offset(-0.6, J).offset(0.6, J)
    hole = (0.0, 14.4)
    c = card("disli_rozet", "Dişli rozet", "Dişli çark biçimi; içte halka, ortada logo. Arkada ADİL KILIÇ ve telefon.",
             shape, hole, body=V[v]["body"])
    ring = rounded((A.circle(19.3) - A.circle(18.5)) - A.circle(HOLE_R + 3.0, *hole), 0.38)
    c.front += [(ring, V[v]["cizgi"])]
    c.front += fit(lambda r: stack(r, v), (-13.4, -12.0, 13.4, 10.0))[0]
    c.back += [(ring, V[v]["cizgi"])]
    arka(c, v, 0.0, -2.4, 31.0, isim_cap=3.6, phone_cap=4.0, min_cap=3.0)
    return c


def m05(v):
    hx, hr = -25.0 + 8.2, 8.2                     # halka ağzı (yıldız uç) merkezi ve yarıçapı
    hw = 7.0                                      # sap yarı genişliği (iki satır yazı sığsın)
    ex = 25.0 - hw
    shape = rounded(A.union(A.circle(hr, hx, 0.0), A.rect(hx, -hw, ex, hw), A.circle(hw, ex, 0.0))
                    .offset(1.4, J).offset(-1.4, J), 0.4)
    rr = 3.7
    hexa = A.polygon([(hx + rr * math.cos(k * math.pi / 3), rr * math.sin(k * math.pi / 3)) for k in range(6)])
    c = card("anahtar", "Yıldız anahtar", "Anahtar (yıldız uç) biçimi; altıgen ağız halka deliği olur. Sapta KILIÇ "
             "OTO ve ADİL KILIÇ, arkada telefon.", shape, None, body=V[v]["body"], holes=hexa)
    x0, x1 = hx + hr + 0.8, ex + 1.2                      # yuvarlak uçta yazı kırpılmasın
    wm, wc = wordmark_fit(3.6, x1 - x0, (x0 + x1) / 2, 0.0, v)
    ad, ic = isim(3.0, (x0 + x1) / 2, 0.0, x1 - x0)
    wb, ab = G.bounds(wm), ad.bounds()                   # Ç çengeli dahil gerçek sınırlarla
    gap = 1.0
    tot = (wb[3] - wb[1]) + gap + (ab[3] - ab[1])
    c.front += G.place(wm, (x0 + x1) / 2, tot / 2, valign="t")
    c.front += [(ad.translate((0, -tot / 2 - ab[1])), V[v]["txt"])]
    ring = A.circle(rr + 2.2, hx, 0.0) - A.circle(rr + 1.4, hx, 0.0)
    c.front += [(ring, V[v]["acc"])]
    bx0, bx1 = -(ex + 5.2), -(hx + rr + 1.6)                # arka görünüşte sap solda; tek satır telefon (baş da kullanılır)
    f = G.outfit()
    pc = f.fit_cap(PHONE, 4.0, bx1 - bx0, 0.15)
    c.back += [(f.text(PHONE, pc, (bx0 + bx1) / 2, 0.0, tracking=0.15), V[v]["txt"])]
    c.back += [(A.rrect(bx1 - bx0 - 4.0, 0.8, 0.4, (bx0 + bx1) / 2, -pc / 2 - 1.6), V[v]["acc"])]
    c.min_phone = pc
    return c


def m06(v):
    W, H = 50.0, 32.0
    c = card("seritli_kart", "Şeritli kart", "Yatay kart; üstte dişli, altta renkli şerit içinde KILIÇ OTO. Arkada "
             "ADİL KILIÇ ve telefon.", A.rrect(W, H, 4.0), (W / 2 - 5.5, H / 2 - 5.5), body=V[v]["body"])
    by = -H / 2 + 1.4 + 4.6
    band = A.rrect(W - 2.8, 9.2, 2.6, 0.0, by)
    f = font_ad()
    cap = min(5.0, f.fit_cap("KILIÇ OTO", 5.0, W - 12, 0.4))
    yz = kalin(f.text("KILIÇ OTO", cap, 0.0, by + 0.5, tracking=0.4), cap)
    kalan = band - yz
    ince = kalan - kalan.offset(-0.31, J).offset(0.31, J)       # şeritte 0,6 mm'den ince kalan çentikler doldurulur
    yz = A.union(yz, *[q for q in ince.decompose() if q.area() > 0.2]).offset(0.02, J)
    band_col = RED if v != "kir" else BLK
    c.front += [(band, band_col), (yz, WHT)]
    top = by + 4.6 + 1.6
    H_d = H / 2 - 2.0 - top
    c.front += k_mark(H_d, 0.0, top + H_d / 2, v)
    arka(c, v, 0.0, -1.6, 38.0)
    return c


def m07(v):
    W, H = 50.0, 28.0
    hole = (-W / 2 + 6.9, H / 2 - 6.6)
    c = card("yan_seritli_kart", "Yan şeritli kart", "Yatay kart; solda delikli renkli şerit, sağda logo. Arkada ADİL "
             "KILIÇ ve telefon.", A.rrect(W, H, 4.0), hole, body=V[v]["body"])
    band_col = RED if v != "kir" else BLK
    band = A.rrect(11.0, H - 2.8, 2.6, -W / 2 + 6.9, 0.0) - A.circle(HOLE_R + 1.4, *hole)
    c.front += [(band, band_col)]
    c.front += kart_logo((-W / 2 + 14.6, -H / 2 + 2.2, W / 2 - 2.6, H / 2 - 2.2), v, cap_max=4.4)
    arka(c, v, -4.6, 0.0, 36.0, isim_cap=3.6, phone_cap=4.2, min_cap=3.0)
    return c


def m08(v):
    W, H = 30.0, 48.0
    c = card("dikey_kart", "Dikey kart", "Dikey kart; üstte delik, büyük dişli ve KILIÇ OTO. Arkada ADİL KILIÇ ve "
             "telefon.", A.rrect(W, H, 4.0), (0.0, H / 2 - 5.6), body=V[v]["body"])
    c.front += kart_logo((-W / 2 + 2.6, -H / 2 + 3.0, W / 2 - 2.6, H / 2 - 11.0), v, cap_max=4.6)
    arka(c, v, 0.0, -3.0, W - 5.0, isim_cap=3.6, phone_cap=4.6)
    return c


def m09(v):
    W, H = 32.0, 48.0
    tag = A.rrect(W, H, 7.0)
    hole = (0, H / 2 - 6.4)
    c = card("kunye", "Künye", "Künye biçimi; iki yüzde de ince çerçeve, önde dişli ve iki satır KILIÇ / OTO, arkada "
             "ADİL KILIÇ ve telefon.",
             tag, hole, body=V[v]["body"])
    frame = A.outline(tag, 0.9, inset=1.7) - A.circle(HOLE_R + 3.4, *hole)
    c.front += [(frame, V[v]["cizgi"])]

    def dik(R):
        items = k_mark(2 * R, 0, 0, v)
        b = G.bounds(items)
        f, cap = font_ad(), 0.58 * R
        a = kalin(f.text("KILIÇ", cap, 0, b[1] - 0.2 * R - cap / 2, tracking=cap * 0.08), cap)
        o = kalin(f.text("OTO", cap, 0, b[1] - 0.2 * R - cap * 2.3, tracking=cap * 0.2), cap)
        return items + [(a, V[v]["ad"]), (o, V[v]["oto"])]
    c.front += fit(dik, (-W / 2 + 4.6, -H / 2 + 4.2, W / 2 - 4.6, H / 2 - 12.6))[0]
    c.back += [(frame, V[v]["cizgi"])]
    arka(c, v, 0.0, -3.4, W - 8.0, isim_cap=3.4, phone_cap=4.6)
    return c


def m10(v):
    Rh = 24.0
    shape = rounded(A.polygon([(Rh * math.cos(k * math.pi / 3), Rh * math.sin(k * math.pi / 3)) for k in range(6)]),
                    3.0)
    hole = (-Rh + 6.8, 0.0)
    c = card("somun", "Somun", "Altıgen somun biçimi; içte altıgen çizgi, büyük dişli ve KILIÇ OTO. Arkada "
             "ADİL KILIÇ ve telefon.", shape, hole, body=V[v]["body"])
    inner = A.outline(shape, 0.9, inset=1.8) - A.circle(HOLE_R + 3.0, *hole)
    c.front += [(inner, V[v]["cizgi"])]
    c.front += fit(lambda R: stack(R, v), (-10.6, -12.4, 13.6, 12.4))[0]
    c.back += [(A.outline(shape, 0.9, inset=1.8) - A.circle(HOLE_R + 3.0, -hole[0], hole[1]), V[v]["cizgi"])]
    arka(c, v, -1.8, -0.6, 27.0, isim_cap=3.4, phone_cap=4.2, min_cap=3.0)
    return c


MODELS = [(m01, ("sia", "kir", "bey")), (m02, ("sia", "kir", "bey")), (m04, ("sia", "kir", "bey")),
          (m05, ("sia", "kir", "bey")), (m10, ("sia", "kir", "bey")), (m03, ("sia", "bey")), (m06, ("sia", "bey")),
          (m07, ("sia", "bey")), (m08, ("sia", "kir")), (m09, ("sia", "bey"))]
CONCEPTS = []
for _fn, _rs in MODELS:
    for _v in _rs:
        CONCEPTS.append(model(len(CONCEPTS) + 1, _fn, _v))


# ---------------------------------------------------------------- sayfalar

# BOYDE LABS kimliği (boyde_labs/README.md): mürekkep zemin, BOYDE turuncusu yalnız vurgu, Space Grotesk
B_INK, B_PAPER, B_ORANGE, B_SAND, B_GRAY = (18, 19, 22), (244, 241, 234), (255, 90, 31), (230, 224, 212), (139, 142, 148)
B_TEL, B_INSTA, B_WEB = "0546 475 45 08", "@boydelabs", "shopier.com/boyde"
B_SOZ = "Katman katman, size özel."
B_LOGO = os.path.join(A.ROOT, "boyde_labs", "logo")


def bfont(size, w=700):
    from PIL import ImageFont
    fn = {400: "SpaceGrotesk_400Regular.ttf", 500: "SpaceGrotesk_500Medium.ttf", 600: "SpaceGrotesk_600SemiBold.ttf",
          700: "SpaceGrotesk_700Bold.ttf"}[w]
    return ImageFont.truetype(os.path.join(A.FONT_DIR, fn), size)


def boyde_logo(kind, w, h):
    im = Image.open(os.path.join(B_LOGO, f"boyde_{kind}.png")).convert("RGBA")
    return A.fit_into(im, w, h)


def ikon(dr, kind, x, y, s, col):
    """Basit çizgi ikonlar (s piksel kare, sol üst x, y): telefon, kamera (Instagram), çanta (mağaza)."""
    t = max(2, s // 11)
    if kind == "tel":
        dr.rounded_rectangle((x + s * 0.24, y, x + s * 0.76, y + s), s * 0.12, outline=col, width=t)
        dr.ellipse((x + s * 0.45, y + s * 0.8, x + s * 0.55, y + s * 0.9), fill=col)
    elif kind == "insta":
        dr.rounded_rectangle((x, y, x + s, y + s), s * 0.28, outline=col, width=t)
        dr.ellipse((x + s * 0.27, y + s * 0.27, x + s * 0.73, y + s * 0.73), outline=col, width=t)
        dr.ellipse((x + s * 0.7, y + s * 0.16, x + s * 0.82, y + s * 0.28), fill=col)
    else:
        dr.rounded_rectangle((x + s * 0.08, y + s * 0.32, x + s * 0.92, y + s), s * 0.1, outline=col, width=t)
        dr.arc((x + s * 0.3, y + s * 0.02, x + s * 0.7, y + s * 0.6), 180, 360, fill=col, width=t)


def iletisim(dr, cx, y, size=26, col=B_PAPER, ikon_col=B_ORANGE):
    """Tek satır iletişim: telefon/WhatsApp · Instagram · Shopier (ortası cx)."""
    f = bfont(size, 600)
    items = [("tel", f"{B_TEL}  WhatsApp"), ("insta", B_INSTA), ("magaza", B_WEB)]
    s, g, sep = int(size * 1.05), int(size * 0.45), int(size * 1.6)
    widths = [s + g + dr.textlength(t, font=f) for _, t in items]
    x = cx - (sum(widths) + sep * (len(items) - 1)) / 2
    for (k, t), w in zip(items, widths):
        ikon(dr, k, int(x), int(y - s / 2), s, ikon_col)
        dr.text((x + s + g, y), t, font=f, fill=col, anchor="lm")
        x += w + sep


def header(dr, im, W, title, sub):
    """BOYDE LABS başlığı: solda BOYDE logosu ve sözü, sağda müşteri (KILIÇ OTO logosu), altta turuncu çizgi."""
    dr.rectangle((0, 0, W, 262), fill=B_INK)
    for k in range(5):                                          # katman çizgileri (logodaki katmanlara gönderme)
        y = 70 + k * 26
        dr.rounded_rectangle((W - 700 + k * 40, y, W - 40, y + 12), 6, fill=(28, 29, 33))
    lg = boyde_logo("yatay_koyu", 420, 96)
    im.paste(lg, (70, 38), lg)
    dr.text((72, 150), B_SOZ, font=bfont(22, 500), fill=B_GRAY)
    dr.text((72, 214), title, font=bfont(36, 700), fill=B_PAPER, anchor="lm")
    dr.text((72 + dr.textlength(title, font=bfont(36, 700)) + 20, 216), sub, font=bfont(26, 600), fill=B_ORANGE,
            anchor="lm")
    bx0, by0, bx1, by1 = W - 600, 34, W - 70, 228                # müşteri kutusu
    dr.rounded_rectangle((bx0, by0, bx1, by1), 26, fill=(30, 31, 35), outline=(46, 47, 52), width=2)
    dr.text((bx0 + 28, by0 + 22), "MÜŞTERİ", font=bfont(18, 600), fill=B_GRAY)
    kl = A.fit_into(G.paint(line(10.0), (30, 31, 35), 14.0, pad=0.6).convert("RGBA"), bx1 - bx0 - 70, by1 - by0 - 74)
    im.paste(kl, (bx0 + 28, by0 + 58))
    dr.rectangle((0, 256, W, 262), fill=B_ORANGE)


def footer(im, page_txt=None):
    """BOYDE iletişim şeridi: seçim notu, telefon/WhatsApp, Instagram, Shopier ve BOYDE simgesi."""
    W, H = im.size
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, H - 150, W, H), fill=(244, 244, 242))
    dr.rounded_rectangle((50, H - 140, W - 50, H - 24), 24, fill=B_INK)
    sm = boyde_logo("simge_koyu", 70, 70)
    im.paste(sm, (84, H - 82 - sm.height // 2), sm)
    dr.text((W / 2 + 30, H - 108), page_txt or "Beğendiğiniz modelin numarasını bize yazmanız yeterli.",
            font=bfont(28, 700), fill=B_ORANGE, anchor="mm")
    iletisim(dr, W / 2 + 30, H - 58, 25)


def kapak(path):
    """Kapak: BOYDE logosu, KILIÇ OTO için 25 öneri, hepsi bir arada görünüm, iletişim."""
    W, H = 1654, 2339
    im = Image.new("RGB", (W, H), B_INK)
    dr = ImageDraw.Draw(im)
    for k in range(7):                                          # katman şeritleri
        y = 120 + k * 34
        dr.rounded_rectangle((W - 820 + k * 46, y, W - 60, y + 16), 8, fill=(28, 29, 33) if k else B_ORANGE)
    lg = boyde_logo("yatay_koyu", 620, 150)
    im.paste(lg, (90, 90), lg)
    dr.text((94, 270), B_SOZ, font=bfont(30, 500), fill=B_GRAY)
    dr.text((90, 420), "Anahtarlık önerileri", font=bfont(78, 700), fill=B_PAPER)
    dr.text((94, 520), "Size özel 25 tasarım · 3D baskı, kendi atölyemizde", font=bfont(34, 500), fill=B_SAND)
    kb = (90, 610, W - 90, 860)                                 # müşteri logosu açık kartta
    dr.rounded_rectangle(kb, 34, fill=B_PAPER)
    dr.text((kb[0] + 40, kb[1] + 30), "MÜŞTERİ", font=bfont(22, 600), fill=B_GRAY)
    kl = A.fit_into(G.paint(line(10.0, "bey"), B_PAPER, 16.0, pad=0.6).convert("RGBA"), 900, 150)
    im.paste(kl, (kb[0] + 40, kb[1] + 72))
    dr.text((kb[2] - 40, kb[1] + 112), "ADİL KILIÇ", font=bfont(34, 700), fill=B_INK, anchor="rm")
    dr.text((kb[2] - 40, kb[1] + 160), PHONE, font=bfont(30, 500), fill=(90, 92, 98), anchor="rm")
    ov = Image.open(os.path.join(OUT_DIR, "hepsi.png")).convert("RGB")
    ov = ov.crop((0, 80, ov.width, ov.height))                  # üst başlık satırı atılır
    ov = A.fit_into(ov, W - 180, H - 900 - 260)
    oy, ox = 920, (W - ov.width) // 2
    dr.rounded_rectangle((ox - 14, oy - 14, ox + ov.width + 14, oy + ov.height + 14), 30, fill=(244, 245, 247))
    im.paste(ov, (ox, oy))
    dr.rounded_rectangle((90, H - 220, W - 90, H - 80), 30, fill=(30, 31, 35))
    dr.text((W / 2, H - 182), "Modeller, ön ve arka yüzleriyle sonraki sayfalarda. Beğendiğinizin numarasını yazın.",
            font=bfont(28, 600), fill=B_ORANGE, anchor="mm")
    iletisim(dr, W / 2, H - 122, 27)
    im.save(path, optimize=True)
    return path


def customer_pages(concepts, per_page=10, start_page=1, total=None):
    total = total or len(CONCEPTS)
    G.header = header
    G.ORANGE = B_ORANGE
    G.OUT_DIR = OUT_DIR
    paths = G.customer_pages(concepts, per_page, start_page, total, kart_bg=(232, 234, 238))
    for p in paths:
        im = Image.open(p)
        dr = ImageDraw.Draw(im)
        dr.rectangle((60, 280, 1640, 334), fill=(244, 244, 242))
        dr.text((70, 307), "KILIÇ OTO için · siyah, kırmızı ve beyaz gövde · en çok 50 × 50 mm · arka yüzde ADİL "
                           "KILIÇ ve telefon", font=bfont(24, 500), fill=(40, 40, 44), anchor="lm")
        footer(im)
        im.save(p, optimize=True)
    return paths


def build(i):
    c = CONCEPTS[i - 1]()
    c.front, c.back = U.resolve(c.front), U.resolve(c.back)
    issues, wall = G.check(c)
    G.sheet(c, os.path.join(OUT_DIR, c.key + ".png"), i)
    w, h = c.size()
    return (f"{c.key:26s} {w:4.1f} × {h:4.1f} mm  renk {len(c.colours())}  delik eti {wall}  "
            f"{'; '.join(issues) or 'kontroller tamam'}", bool(issues))


def build_pages(args):
    kind, items = args
    concepts = []
    for i in items:
        c = CONCEPTS[i - 1]()
        c.front, c.back = U.resolve(c.front), U.resolve(c.back)
        concepts.append((i, c))
    if kind == "genel":
        U.overview([c for _, c in concepts], os.path.join(OUT_DIR, "hepsi.png"),
                   title="KILIÇ OTO – ANAHTARLIK ÖNERİLERİ (25 model)")
        return [os.path.join(OUT_DIR, "hepsi.png")]
    return customer_pages(concepts, start_page=kind)


def main():
    from multiprocessing import Pool
    os.makedirs(OUT_DIR, exist_ok=True)
    only = sys.argv[1:]
    if only == ["logo"]:
        logo_sheet(os.path.join(OUT_DIR, "logo.png"))
        return
    if only == ["sayfa"]:                                     # yalnız müşteri sayfaları, kapak ve PDF
        sayfalar(list(range(1, len(CONCEPTS) + 1)))
        return
    todo = [i for i, fn in enumerate(CONCEPTS, 1) if not only or any(o in fn().key for o in only)]
    with Pool(3) as pool:
        rows = pool.map(build, todo)
        for ln, _ in rows:
            print(ln)
        bad = sum(b for _, b in rows)
        if not only:
            logo_sheet(os.path.join(OUT_DIR, "logo.png"))
    if not only:
        sayfalar(todo)
    print("sorunlu:", bad)


def sayfalar(todo):
    from multiprocessing import Pool
    for eski in os.listdir(OUT_DIR):
        if eski.startswith("musteri_") and eski.endswith(".png"):
            os.remove(os.path.join(OUT_DIR, eski))
    jobs = [("genel", todo)] + [(k // 10 + 1, todo[k:k + 10]) for k in range(0, len(todo), 10)]
    with Pool(3) as pool:
        pages = pool.map(build_pages, jobs)
    kp = kapak(os.path.join(OUT_DIR, "musteri_0_kapak.png"))
    pdf = [Image.open(kp).convert("RGB")] + [Image.open(p).convert("RGB") for ps in pages[1:] for p in ps]
    pdf[0].save(os.path.join(OUT_DIR, "musteri_katalog.pdf"), save_all=True, append_images=pdf[1:], resolution=200)


if __name__ == "__main__":
    main()
