"""Hoparlör kapağının ortasına yapıştırılan 3D baskı rozetler: örnek öneriler (SOYLU OTO LASTİK renkleriyle).

Kullanıcı: hoparlör kapağının üstüne (RGB halkalı ızgaranın ortasına) mantar karakterli, Y ve K harfli örneklerdeki
gibi tasarımlar yapıp yapıştıracağız; 3D için örnek görseller.

Yapı: Ø70 mm yuvarlak rozet (ölçüye göre büyütülür ya da küçültülür), siyah gövde 3 mm, kenarda 0,6 mm siyah
çerçeve; beyaz ve kırmızı öğeler 0,8–1,2 mm kabartma (rozete derinlik ve parlak bir rozet görünümü verir). Yüzü yukarı
düz basılır, destek gerekmez; renk değişimi yalnız üstteki ~1 mm'de. Arkası düz: 3M VHB çift taraflı bantla ızgaraya
yapıştırılır.

Kontroller: her öğede 0,6 mm'den ince yer yok (0,4 nozul), öğeler rozetin içinde.
Çıktı : hoparlor_rozet/<nn>_<ad>.png (perspektif + hoparlörde), musteri.png, musteri_katalog.pdf
Kullanım: python3 scripts/hoparlor_rozet.py
"""
import colorsys
import math
import os
import sys

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_konsept as K  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
from cift_tarafli_isimlik import render, rotation  # noqa: E402

OUT = os.path.join(A.ROOT, "hoparlor_rozet")
J = m3.JoinType.Round
BLACK, WHITE, RED = (32, 33, 36), (242, 242, 238), (214, 32, 42)
AD = {BLACK: "siyah", WHITE: "beyaz", RED: "kırmızı"}
D = 70.0
R0 = D / 2
GOVDE, CERCEVE = 3.0, 0.6
SERBEST_H = 3.4                                     # zeminsiz yazı: gövde yüksekliği (+0,6 mm pah = 4 mm)
KOPRU_H = 1.2                                       # zeminsiz yazıda harfleri birleştiren alçak köprü
KOPRU_RENK = BLACK                                  # siyah: hoparlörün siyah ızgarasında görünmez, yalnız yazı görünür
ICI = R0 - 2.6                                      # öğeler bu çemberin içinde (çerçeve 1,6 mm + pay)


def disk(r, cx=0.0, cy=0.0, n=160):
    return A.circle(r, cx, cy, n)


def halka(r1, r2, n=200):
    return disk(r2, n=n) - disk(r1, n=n)


def italik():
    return A.Font("SairaCondensed-Black.ttf")


def yazi(s, cap, x=0.0, y=0.0, font=None, tracking=0.0, w=None, egik=0.0):
    f = font or italik()
    if w:
        cap = f.fit_cap(s, cap, w, tracking)
    cs = f.text(s, cap, x, y, align="c", valign="m", tracking=tracking)
    if egik:                                         # eğik yazı (italik etkisi)
        cs = m3.CrossSection([np.asarray(p) @ np.array([[1, 0], [egik, 1.0]]) + np.array([-egik * y, 0])
                              for p in cs.to_polygons()], m3.FillRule.EvenOdd)
    return cs


def kucuk(s, cap, x=0.0, y=0.0, w=None, tracking=0.5):
    f = A.Font("Outfit-ExtraBold.ttf")
    if w:
        cap = f.fit_cap(s, cap, w, tracking)
    return f.text(s, cap, x, y, align="c", valign="m", tracking=tracking)


def serit(pts, w0, w1):
    """Uçlara doğru incelen/kalınlaşan şerit (swoosh): pts boyunca genişlik w0'dan w1'e."""
    pts = np.asarray(pts, float)
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    w = np.linspace(w0, w1, len(pts))[:, None] / 2
    return m3.CrossSection([np.vstack([pts + n * w, (pts - n * w)[::-1]])], m3.FillRule.NonZero)


def swoosh(x0=-27.0, x1=27.0, y0=-17.0, y1=-6.0, w0=5.0, w1=1.3, n=60):
    x = np.linspace(x0, x1, n)
    u = (x - x0) / (x1 - x0)
    y = y0 + (y1 - y0) * u ** 1.6
    return serit(np.c_[x, y], w0, w1)


def dondur(cs, deg):
    a = math.radians(deg)
    M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return m3.CrossSection([np.asarray(p) @ M.T for p in cs.to_polygons()], m3.FillRule.EvenOdd)


class Rozet:
    def __init__(self, key, ad, aciklama):
        self.key, self.ad, self.aciklama = key, ad, aciklama
        self.ogeler = []                             # [(şekil, renk, kabartma mm)]; sonraki öncekinin üstüne
        self.taban = None                            # None: Ø70 yuvarlak; yoksa figürün kendi silueti (kesik rozet)
        self.serbest = False                         # True: zemin yok, yalnız yazı ve şekiller (tek parça, pahlı üst)

    def ekle(self, cs, col, h=1.0):
        self.ogeler.append((cs, col, h))

    def cozumle(self):
        out, alinan = [], A.empty()
        for cs, col, h in reversed(self.ogeler):
            parca = (cs - alinan).offset(-0.31, J).offset(0.31, J)   # 0,6 mm'den ince uç ve kıymıklar basılamaz
            if self.serbest and not alinan.is_empty():   # zeminsiz: üstteki öğelerle sınırı birebir aynı kalsın
                parca = (parca.offset(0.4, J) ^ cs) - alinan             # (açma sınırı yuvarlayıp araya boşluk açmasın)
            parca = A.union(*[q for q in parca.decompose() if q.area() > 2.0] or [A.empty()])   # kırıntılar
            alinan = alinan + cs
            if parca.area() > 0.05:
                out.append((parca, col, h))
        return out[::-1]

    def kontrol(self):
        sorun = []
        ic = disk(ICI + 0.4) if self.taban is None else self.taban.offset(-0.9, J)
        if self.serbest:                             # zeminsiz: köprülerle tek parça olmalı
            ic = disk(1000.0)                        # zeminsiz: ölçü serbest (rozet çemberi yok)
            _, g = self.kopru()
            if g is None:
                sorun.append("köprülerle tek parça olmuyor")
        for i, (cs, col, h) in enumerate(self.cozumle()):
            if (cs - ic).area() > 0.05:
                sorun.append(f"öğe {i} rozetten taşıyor")
            ince = cs - cs.offset(-0.3, J).offset(0.3, J)
            alan = sum(p.area() for p in ince.decompose() if p.area() > 0.2)
            if alan:
                sorun.append(f"öğe {i} ({AD[col]}) 0,6 mm'den ince {alan:.1f} mm²")
        return sorun

    def kopru(self):
        """Zeminsiz yazıda harfler ve satırlar arasındaki boşlukları dolduran alçak bağlantı (kapama: dış hat değişmez,
        yalnız aradaki dar boşluklar dolar). En küçük yeterli genişlikle; döner (köprü şekli, g mm)."""
        U = A.union(*[cs for cs, _, _ in self.cozumle()])
        if len([q for q in U.decompose() if q.area() > 1.0]) == 1:
            return A.empty(), 0.0                    # harfler zaten birbirine yapışık: köprü yok
        for g in np.arange(0.6, 4.01, 0.2):
            Kp = U.offset(g, J).offset(-g, J) + U
            if len([q for q in Kp.decompose() if q.area() > 1.0]) == 1:
                return Kp - U, round(float(g), 1)
        return A.empty(), None

    def katilar(self):
        if self.serbest:                             # zeminsiz yazı: 3,2 mm gövde + iki basamak pah (kabartma görünüşü)
            kp, _ = self.kopru()
            out = [(m3.Manifold.extrude(kp, KOPRU_H), KOPRU_RENK)] if kp.area() > 0.05 else []
            for cs, col, h in self.cozumle():
                m = m3.Manifold.extrude(cs, SERBEST_H)
                kat = cs.offset(-0.4, J)                                   # tek basamak pah
                if kat.area() > 0.5:
                    m = m + m3.Manifold.extrude(kat, 0.6).translate((0, 0, SERBEST_H))
                out.append((m, col))
            return out
        if self.taban is not None:                   # kesik rozet: siluet, kenarda ince siyah çerçeve
            out = [(m3.Manifold.extrude(self.taban, GOVDE), BLACK)]
            ic = self.taban.offset(-0.9, J)
        else:
            govde = m3.Manifold.extrude(disk(R0), GOVDE)
            cer = m3.Manifold.extrude(halka(R0 - 1.6, R0), CERCEVE).translate((0, 0, GOVDE))
            out = [(govde + cer, BLACK)]
            ic = disk(ICI + 0.4)
        for cs, col, h in self.cozumle():
            out.append((m3.Manifold.extrude(cs ^ ic, h).translate((0, 0, GOVDE)), col))
        return out

    def renkler(self):
        renk = {col for _, col, _ in self.ogeler} | {BLACK}
        return sorted(renk, key=lambda c: list(AD).index(c))


# ---------------------------------------------------------------- 10 öneri

def r01():
    r = Rozet("01_s_swoosh", "S ve swoosh", "Büyük eğik beyaz S, altından geçen kırmızı swoosh (örnekteki Y / K tarzı).")
    r.ekle(swoosh(-24, 25, -18.0, -3.0, 7.5, 2.0), RED, 0.8)
    r.ekle(yazi("S", 40, 1.0, 2.0, egik=0.18), WHITE, 1.2)
    return r


def r02():
    r = Rozet("02_soylu_yazi", "SOYLU yazısı", "Eğik SOYLU, altında kırmızı çizgi ve OTO LASTİK; kenarda ince beyaz halka.")
    r.ekle(halka(ICI - 1.2, ICI), WHITE, 0.8)
    r.ekle(yazi("SOYLU", 20, 0, 5.0, w=50, tracking=0.6, egik=0.18), WHITE, 1.2)
    r.ekle(A.polygon([(-22, -6.2), (24, -6.2), (22.6, -9.0), (-23.4, -9.0)]), RED, 0.8)
    r.ekle(kucuk("OTO LASTİK", 4.6, 0, -15.5, w=34), WHITE, 1.0)
    return r


def r03():
    r = Rozet("03_lastik_izi", "Lastik halkası", "Beyaz lastik dişleri halka olur, ortada kırmızı eğik S.")
    dis = []
    for k in range(20):
        blok = A.polygon([(-2.4, ICI - 7.0), (2.0, ICI - 7.0), (3.4, ICI - 0.4), (-1.0, ICI - 0.4)])
        dis.append(dondur(blok, k * 18))
    r.ekle(A.union(*dis), WHITE, 1.0)
    r.ekle(halka(ICI - 10.0, ICI - 8.6), WHITE, 0.8)
    r.ekle(yazi("S", 26, 0.8, 0.4, egik=0.18), RED, 1.2)
    return r


def r04():
    r = Rozet("04_lastik_maskot", "Lastik maskot", "Gözlüklü, gülen lastik karakter (örnekteki mantar gibi), lastikçiye özel.")
    dis = [dondur(A.rect(-1.6, ICI - 4.0, 1.6, ICI - 0.4), k * 15) for k in range(24)]
    r.ekle(A.union(*dis), WHITE, 0.8)
    r.ekle(halka(ICI - 9.4, ICI - 7.8), RED, 0.8)
    r.ekle(disk(ICI - 10.4), WHITE, 1.0)
    gozluk = A.union(A.rrect(10.4, 7.6, 2.6, -6.6, 4.6), A.rrect(10.4, 7.6, 2.6, 6.6, 4.6), A.rect(-1.8, 5.6, 1.8, 7.2))
    r.ekle(gozluk, BLACK, 1.6)
    t = np.linspace(math.radians(210), math.radians(330), 40)
    r.ekle(A.stroke(np.c_[9.0 * np.cos(t), 1.0 + 9.0 * np.sin(t)], 2.0), RED, 1.6)
    return r


def r05():
    r = Rozet("05_07_antalya", "07", "Eğik büyük 07, kırmızı swoosh, altında ANTALYA.")
    r.ekle(swoosh(-25, 25, -13.0, -2.0, 6.5, 1.6), RED, 0.8)
    r.ekle(yazi("07", 32, 0, 6.0, egik=0.18), WHITE, 1.2)
    r.ekle(kucuk("ANTALYA", 4.4, 0, -19.0, w=30), WHITE, 1.0)
    return r


def r06():
    r = Rozet("06_jant", "Jant", "Beyaz beş kollu jant, göbekte kırmızı S.")
    kol = A.polygon([(-2.0, 8.0), (2.0, 8.0), (4.6, ICI - 2.6), (-4.6, ICI - 2.6)])
    jant = A.union(halka(ICI - 3.0, ICI), halka(7.0, 9.2), *[dondur(kol, k * 72) for k in range(5)])
    r.ekle(jant.offset(0.8, J).offset(-0.8, J) ^ disk(ICI), WHITE, 1.0)          # kol dipleri yuvarlak
    r.ekle(yazi("S", 11, 0.4, 0, egik=0.18), RED, 1.2)
    return r


def r07():
    r = Rozet("07_cember_yazi", "Çember yazı", "Üst yayda SOYLU, alt yayda OTO LASTİK, ortada kırmızı S; kırmızı ara halka.")
    f = italik()
    ust = f.text("SOYLU", 7.0, 0, 0, align="c", valign="b", tracking=1.4)
    alt = A.Font("Outfit-ExtraBold.ttf").text("OTO LASTİK", 4.8, 0, 0, align="c", valign="b", tracking=0.9)
    r.ekle(G.bend(ust.translate((0, -3.5)), 0, 0, ICI - 4.4, 90, top=True), WHITE, 1.0)
    r.ekle(G.bend(alt.translate((0, -2.4)), 0, 0, ICI - 4.4, -90, top=False), WHITE, 1.0)
    r.ekle(halka(ICI - 10.6, ICI - 9.2), RED, 0.8)
    r.ekle(yazi("S", 24, 0.6, 0, egik=0.18), RED, 1.2)
    return r


def r08():
    r = Rozet("08_7_24", "7/24", "Kırmızı şimşek üstünde beyaz 7/24, altında SOYLU.")
    simsek = A.polygon([(3.0, 24.0), (-9.0, 1.0), (-1.0, 1.0), (-5.0, -24.0), (9.0, 3.0), (1.0, 3.0)])
    r.ekle(simsek, RED, 0.8)
    r.ekle(yazi("7/24", 15, 0, 2.0, w=48, tracking=0.6, egik=0.18), WHITE, 1.4)
    r.ekle(kucuk("SOYLU", 4.6, 0, -16.5, w=26, tracking=1.2), WHITE, 1.0)
    return r


def r09():
    r = Rozet("09_hiz", "Hız çizgileri", "Eğik beyaz S, solunda kırmızı hız çizgileri.")
    for k, (y, L) in enumerate(((7.0, 15.0), (0.0, 19.0), (-7.0, 13.0))):
        r.ekle(A.polygon([(-9.0 - L, y - 1.3), (-9.0, y - 1.3), (-8.0, y + 1.3), (-8.0 - L, y + 1.3)]), RED, 0.8)
    r.ekle(yazi("S", 38, 5.0, 0.0, egik=0.2), WHITE, 1.2)
    return r


def r10():
    r = Rozet("10_lastik_bandi", "Lastik bandı", "Üst yarıda beyaz lastik izi (çapraz dişler), ortada kırmızı SOYLU şeridi.")
    dis = []
    for x in np.arange(-36.0, 36.0, 6.0):
        dis.append(A.polygon([(x, 6.0), (x + 2.4, 6.0), (x + 5.4, 18.0), (x + 3.0, 18.0)]))
        dis.append(A.polygon([(x + 3.0, 18.0), (x + 5.4, 18.0), (x + 2.4, 30.0), (x, 30.0)]))
    r.ekle(A.union(*dis) ^ (disk(ICI - 0.2)), WHITE, 0.8)
    r.ekle(A.rect(-ICI, -6.0, ICI, 3.6) ^ (disk(ICI - 0.2)), RED, 0.8)
    r.ekle(yazi("SOYLU", 7.0, 0, -1.2, w=40, tracking=0.8, egik=0.18), WHITE, 1.2)
    r.ekle(kucuk("OTO LASTİK", 4.4, 0, -14.0, w=30), WHITE, 1.0)
    return r


ROZETLER = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10]


# ---------------------------------------------------------------- görseller

def parcalar(r):
    return [(*A.mesh_arrays(m), col) for m, col in r.katilar()]


def hoparlor(rozet_ust, size=900):
    """Örnekteki gibi RGB halkalı hoparlör ızgarası; ortada rozet (üstten)."""
    s = 2
    W = size * s
    im = Image.new("RGB", (W, W), (10, 10, 12))
    dr = ImageDraw.Draw(im)
    c = W / 2
    Rg = 0.40 * W
    for y in np.arange(-Rg, Rg, 16 * s):                    # petek ızgara
        for k, x in enumerate(np.arange(-Rg, Rg, 18 * s)):
            xx = x + (8 * s if int(y / (16 * s)) % 2 else 0)
            if xx * xx + y * y < (Rg - 6 * s) ** 2:
                dr.regular_polygon((c + xx, c + y, 7 * s), 6, fill=(44, 45, 50))
    halo = Image.new("RGB", (W, W), (0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for a in range(360):                                    # gökkuşağı halka
        r_, g_, b_ = colorsys.hsv_to_rgb(a / 360, 1, 1)
        col = (int(r_ * 255), int(g_ * 255), int(b_ * 255))
        hd.arc((c - Rg - 18 * s, c - Rg - 18 * s, c + Rg + 18 * s, c + Rg + 18 * s), a, a + 1.5, fill=col, width=14 * s)
    im = Image.composite(Image.blend(im, halo, 1.0), im, halo.convert("L").point(lambda v: 255 if v > 10 else 0))
    glow = halo.filter(ImageFilter.GaussianBlur(14 * s))
    im = Image.fromarray(np.clip(np.asarray(im).astype(int) + (np.asarray(glow) * 0.9).astype(int), 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for a in np.arange(0, 360, 30):                         # halkadaki küçük vida noktaları
        x, y = c + (Rg + 18 * s) * math.cos(math.radians(a)), c + (Rg + 18 * s) * math.sin(math.radians(a))
        dr.ellipse((x - 3 * s, y - 3 * s, x + 3 * s, y + 3 * s), fill=(250, 250, 250))
    rz = A.fit_into(rozet_ust, int(1.45 * Rg), int(1.45 * Rg))
    gol = Image.new("L", (W, W), 0)                         # gölge rozetin kendi biçiminde (yuvarlak değil)
    gol.paste(rz.getchannel("A").point(lambda v: 150 if v > 20 else 0),
              (int(c - rz.width / 2 + 8 * s), int(c - rz.height / 2 + 12 * s)))
    gol = gol.filter(ImageFilter.GaussianBlur(8 * s))
    im = Image.composite(Image.new("RGB", (W, W), (0, 0, 0)), im, gol)
    im.paste(rz, (int(c - rz.width / 2), int(c - rz.height / 2)), rz)
    return im.resize((size, size), Image.LANCZOS)


def sayfa(r, i):
    p = parcalar(r)
    W, H = 1500, 700
    cv = Image.new("RGB", (W, H), (244, 245, 247))
    dr = ImageDraw.Draw(cv)
    dr.text((40, 26), f"{i:02d}  {r.ad.upper()}", fill=(24, 26, 30), font=K.fnt(34))
    dr.text((40, 72), r.aciklama, fill=(96, 100, 110), font=K.fnt(20))
    if r.serbest:
        b_ = A.union(*[cs for cs, _, _ in r.cozumle()]).bounds()
        olcu = f"{b_[2] - b_[0]:.0f} × {b_[3] - b_[1]:.0f} × {SERBEST_H + 0.6:.1f} mm"
    elif r.taban is None:
        olcu = f"Ø{D:.0f} × {GOVDE + 1.2:.1f} mm"
    else:
        b_ = r.taban.bounds()
        olcu = f"{b_[2] - b_[0]:.0f} × {b_[3] - b_[1]:.0f} × {GOVDE + 1.6:.1f} mm"
    dr.text((W - 40 - dr.textlength(olcu, font=K.fnt(20)), 34), olcu, fill=(96, 100, 110), font=K.fnt(20))
    for k, (lab, R) in enumerate((("ÖNDEN", rotation(0, 0)), ("PERSPEKTİF", rotation(-20, -48)))):
        box = (40 + k * 480, 120, 40 + k * 480 + 460, 120 + 500)
        K.panel(dr, box)
        im = A.fit_into(render(p, 1000, R, margin=0.02, **({"flat": 0.72} if k == 0 else {})), 380, 400)
        K.paste_center(cv, im, (box[0], box[1] + 40, box[2], box[3]))
        dr.text((box[0] + 22, box[1] + 18), lab, fill=(120, 124, 134), font=K.fnt(17))
    box = (1000, 120, 1460, 620)
    K.panel(dr, box, fill=(12, 12, 14))
    hp = hoparlor(render(p, 1000, rotation(0, 0), margin=0.0, flat=0.72), 440)
    cv.paste(hp, (box[0] + 10, box[1] + 30))
    dr.text((box[0] + 22, box[1] + 10), "HOPARLÖRDE", fill=(200, 200, 206), font=K.fnt(17))
    x = 40
    for col in r.renkler():
        dr.rounded_rectangle((x, 646, x + 22, 668), 5, fill=col, outline=(180, 180, 186))
        t = f"{AD[col]} – PLA"
        dr.text((x + 32, 645), t, fill=(60, 62, 70), font=K.fnt(19))
        x += 60 + dr.textlength(t, font=K.fnt(19))
    path = os.path.join(OUT, f"{r.key}.png")
    cv.save(path)
    return path


def musteri(rozetler):
    W, H = 1654, 2339
    im = Image.new("RGB", (W, H), (244, 244, 242))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 230), fill=(18, 18, 20))
    dr.text((70, 50), "HOPARLÖR ROZETLERİ", font=K.fnt(56), fill=(245, 245, 245))
    dr.text((72, 132), "Hoparlör kapağının ortasına yapıştırılan 3D baskı rozet · Ø70 mm (ölçüye göre) · siyah, beyaz, "
                       "kırmızı", font=K.fnt(26), fill=(200, 200, 206))
    dr.rectangle((0, 226, W, 232), fill=RED)
    cw, ch = (W - 3 * 50) // 2, 356
    for k, (i, r) in enumerate(rozetler):
        x0, y0 = 50 + (k % 2) * (cw + 50), 262 + (k // 2) * (ch + 20)
        dr.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), 26, fill=(255, 255, 255), outline=(222, 222, 226))
        dr.ellipse((x0 + 22, y0 + 20, x0 + 78, y0 + 76), fill=(16, 16, 18))
        dr.text((x0 + 50 - dr.textlength(str(i), font=K.fnt(28)) / 2, y0 + 30), str(i), font=K.fnt(28), fill=RED)
        dr.text((x0 + 94, y0 + 26), r.ad, font=K.fnt(32), fill=(20, 20, 22))
        p = parcalar(r)
        a = A.fit_into(render(p, 900, rotation(-20, -48), margin=0.02), cw // 2 - 50, ch - 110)
        K.paste_center(im, a, (x0 + 20, y0 + 90, x0 + cw // 2, y0 + ch - 16))
        hp = hoparlor(render(p, 900, rotation(0, 0), margin=0.0, flat=0.72), min(cw // 2 - 40, ch - 110))
        im.paste(hp, (x0 + cw // 2 + 10, y0 + 96))
    foot = "Beğendiğiniz rozetin numarasını yazmanız yeterli. Yazı ve renkler değiştirilebilir."
    dr.rounded_rectangle((50, H - 130, W - 50, H - 50), 22, fill=(10, 10, 11))
    dr.text((W / 2 - dr.textlength(foot, font=K.fnt(28)) / 2, H - 106), foot, font=K.fnt(28), fill=(245, 245, 245))
    path = os.path.join(OUT, "musteri.png")
    im.save(path)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    hepsi = [(i, fn()) for i, fn in enumerate(ROZETLER, 1)]
    for i, r in hepsi:
        if only and not any(o in r.key for o in only):
            continue
        sorun = r.kontrol()
        sayfa(r, i)
        print(f"{r.key:20s} {'; '.join(sorun) or 'kontroller tamam'}")
    if not only:
        p = musteri(hepsi)
        Image.open(p).convert("RGB").save(os.path.join(OUT, "musteri_katalog.pdf"), resolution=200)


if __name__ == "__main__":
    main()
