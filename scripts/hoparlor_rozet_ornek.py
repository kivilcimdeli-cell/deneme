"""Hoparlör rozetleri: kullanıcının gönderdiği örneklerin 3D baskı hâli (birebir çizim).

Örnekler: RGB halkalı hoparlörün ortasında (1) güneş gözlüklü, ağzı açık gülen mantar (kırmızı şapka, beyaz benekler,
gri alt yüz, krem gövde); (2) gümüş eğik Y ve altında kırmızı çift kanatlı swoosh; (3) aynı tarzda K.

Yapı hoparlor_rozet.py ile aynı: Ø70 mm siyah gövde (3 mm, ızgaranın siyahında kaybolur), renkli öğeler 0,6–1,6 mm
kabartma, yüzü yukarı düz basılır, arkası düz (3M VHB bant). Harfler gümüş (PLA Silk Silver) – örnekteki krom görünüm.
Kontroller: öğelerde 0,6 mm'den ince yer yok, öğeler rozetin içinde.

Çıktı : hoparlor_rozet/ornek_<ad>.png (ön, perspektif, hoparlörde), ornek_musteri.png
Kullanım: python3 scripts/hoparlor_rozet_ornek.py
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
import hoparlor_rozet as H  # noqa: E402
from cift_tarafli_isimlik import render, rotation  # noqa: E402

BLACK, WHITE, RED = H.BLACK, H.WHITE, H.RED
SILVER = (196, 200, 206)
GRAY = (150, 150, 154)
KREM = (236, 228, 210)
H.AD.update({SILVER: "gümüş (Silk Silver)", GRAY: "gri", KREM: "krem"})


def dondur(cs, deg, cx=0.0, cy=0.0):
    return H.dondur(cs.translate((-cx, -cy)), deg).translate((cx, cy))


def elips(a, b, cx=0.0, cy=0.0, t0=0.0, t1=2 * math.pi, n=120, kapali=True):
    t = np.linspace(t0, t1, n)
    return np.c_[cx + a * np.cos(t), cy + b * np.sin(t)]


def poly(pts):
    return A.polygon([tuple(p) for p in pts])


def serit(pts, w):
    """Genişliği nokta nokta değişen şerit (w: dizi)."""
    pts = np.asarray(pts, float)
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.c_[-t[:, 1], t[:, 0]]
    w = np.asarray(w)[:, None] / 2
    return m3.CrossSection([np.vstack([pts + n * w, (pts - n * w)[::-1]])], m3.FillRule.NonZero)


def kanat(x0, x1, y0, y1, wmax, tepe=0.35, us=1.4, n=80):
    """Swoosh kanadı: soldan sağa yükselen yay; ince başlar, tepe noktasında wmax, sağ uçta incelir."""
    u = np.linspace(0, 1, n)
    x = x0 + (x1 - x0) * u
    y = y0 + (y1 - y0) * u ** us
    w = np.where(u < tepe, 0.7 + (wmax - 0.7) * (u / tepe) ** 0.8, 0.5 + (wmax - 0.5) * ((1 - u) / (1 - tepe)) ** 1.3)
    return serit(np.c_[x, y], w)


KAYNAK = os.path.join(H.OUT, "kaynak", "mantar_ornek.png")      # kullanıcının gönderdiği örnek (122 × 126 px)
BOY_MM = 58.0                                                   # mantarın boyu (rozet hoparlörün ortasına)


def _maskeler(k=8):
    """Örnek görselden bölgeler (kırpım x 25–88, y 33–100 piksel; k kat büyütülmüş). Şapka, benekler, alt yüz ve baş
    renkten; gözlük ve ağız örnekten ölçülerek (renk ayrımı bu küçük görselde yetmiyor)."""
    from scipy import ndimage as ndi
    X0, Y0 = 25, 33
    im = Image.open(KAYNAK).convert("RGB").crop((X0, Y0, 88, 100))
    a = np.asarray(im.resize((im.width * k, im.height * k), Image.BICUBIC)).astype(float)
    Rc, Gc = a[..., 0], a[..., 1]
    L = a.mean(2)
    sat = a.max(2) - a.min(2)
    yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    x, y = xx / k + X0, yy / k + Y0

    def yumus(m, s=3.0):
        return ndi.gaussian_filter(m.astype(float), s) > 0.5

    def buyuk(m, oran=0.04):
        lab, n = ndi.label(m)
        sz = ndi.sum(m, lab, range(1, n + 1))
        return np.isin(lab, [i + 1 for i in range(n) if sz[i] > oran * sz.max()])

    def elp(cx, cy, ax, ay, deg, p=3.0):
        t = math.radians(deg)
        u = (x - cx) * math.cos(t) + (y - cy) * math.sin(t)
        v = -(x - cx) * math.sin(t) + (y - cy) * math.cos(t)
        return (np.abs(u) / ax) ** p + (np.abs(v) / ay) ** p < 1

    red = (Rc > 120) & (Rc - Gc > 60)
    govde = buyuk(yumus(ndi.binary_fill_holes(ndi.binary_opening(L >= 58, iterations=3)), 4))
    gozluk = elp(61.5, 69.5, 6.6, 4.8, -8) | elp(76.5, 66.2, 5.6, 4.4, -14) | ((x > 66) & (x < 72) & (y > 65.6)
                                                                              & (y < 68.4))
    boyun = y > 64 - (x - 52) * (4 / 22)
    sapka = buyuk(ndi.binary_fill_holes(ndi.binary_closing(red & (y < 80), iterations=12)), 0.5)
    sapka = yumus(ndi.binary_opening(sapka, iterations=3), 5.0)               # parlama lekeleri: alt kenar düzgün
    kafa = ndi.binary_fill_holes(yumus((govde & boyun & (x > 48) & ~sapka) | (gozluk & (x < 72)), 3))
    benek = yumus((L > 165) & (sat < 70) & ndi.binary_erosion(sapka, iterations=6), 2.0)
    alt = yumus(govde & ~sapka & ~kafa, 2.5)
    agiz = elp(65.4, 79.6, 6.4, 7.6, -4, p=2.4) & (y > 77.0 - (x - 59) * 0.08)       # üst kenarı düz, altı yuvarlak
    dil = elp(64.8, 86.0, 3.8, 2.6, -4, p=2.0) & agiz
    dis = agiz & (y < 79.4 - (x - 59) * 0.08)
    return dict(alt=alt, kafa=kafa, sapka=sapka, benek=benek, gozluk=gozluk, agiz=agiz, dil=dil, dis=dis), (X0, Y0, k)


def _kesit(mask, donus):
    import paloma_logo as PL
    H_, W_ = mask.shape
    egriler = [p for _, p in PL.trace(mask) if len(p) > 2 and p[:, 0].min() > 2 and p[:, 1].min() > 2
               and p[:, 0].max() < W_ - 2 and p[:, 1].max() < H_ - 2]       # görüntü kenarındaki çerçeve eğrisi atılır
    polys = [donus(pts) for pts in egriler]
    return A.empty() if not polys else m3.CrossSection(polys, m3.FillRule.EvenOdd)


def mantar():
    r = H.Rozet("ornek_mantar", "Gözlüklü mantar", "Örnekteki mantar: kırmızı şapka, beyaz benekler, gri alt yüz; güneş "
                "gözlüklü, ağzı açık gülen krem baş. Rozet mantarın kendi biçiminde kesik.")
    M, (X0, Y0, k) = _maskeler()
    hepsi = np.zeros_like(M["kafa"])
    for m in M.values():
        hepsi |= m
    ys, xs = np.nonzero(hepsi)
    s = BOY_MM / ((ys.max() - ys.min()) / k)                   # mm / kaynak piksel
    cx, cy = (xs.min() + xs.max()) / 2 / k, (ys.min() + ys.max()) / 2 / k

    def donus(pts):
        p = np.asarray(pts, float)
        return np.c_[(p[:, 0] / k - cx) * s, -(p[:, 1] / k - cy) * s]

    cs = {ad: _kesit(m, donus) for ad, m in M.items()}
    for ad, col, h in (("alt", GRAY, 0.6), ("kafa", KREM, 1.0), ("sapka", RED, 1.2), ("benek", WHITE, 1.4),
                       ("gozluk", BLACK, 1.6), ("agiz", BLACK, 1.2), ("dil", RED, 1.4), ("dis", WHITE, 1.4)):
        r.ekle(cs[ad], col, h)
    siluet = A.union(*[c for c in cs.values()])
    r.taban = siluet.offset(1.6, H.J).offset(-1.0, H.J).offset(1.0, H.J)    # 1,6 mm siyah kenar, girintiler dolu
    return r


def onizle(r, path, k=14):
    """2B renkli önizleme (çözümlenmiş öğeler, rozet zemini siyah)."""
    from galeri_isik_anahtarlik import paint
    items = [(H.disk(H.R0), BLACK)] + [(cs, col) for cs, col, _ in r.cozumle()]
    paint(items, (230, 230, 232), k, pad=2).save(path)


def harf(ch):
    r = H.Rozet(f"ornek_{ch.lower()}", f"{ch} harfi", f"Gümüş, eğik, kalın {ch}; altında kırmızı çift kanatlı swoosh "
                "(örnekteki gibi).")
    sw = A.union(kanat(-26.0, 25.0, -19.0, -9.0, 6.4), kanat(-17.0, 7.0, -23.5, -16.5, 4.4, tepe=0.45))
    r.ekle(sw, RED, 0.8)
    f = A.Font("Archivo-ExpandedBold.ttf")
    r.ekle(H.yazi(ch, 31, 0.5, 6.5, font=f, egik=0.24), SILVER, 1.4)
    return r


ORNEKLER = [mantar, lambda: harf("Y"), lambda: harf("K")]


def main():
    os.makedirs(H.OUT, exist_ok=True)
    hepsi = [fn() for fn in ORNEKLER]
    ust = []
    for i, r in enumerate(hepsi, 1):
        print(f"{r.key:16s} {'; '.join(r.kontrol()) or 'kontroller tamam'}")
        H.sayfa(r, i)
        ust.append(render(H.parcalar(r), 1000, rotation(0, 0), margin=0.0))
    # müşteri sayfası: örneklerle yan yana
    W = 1654
    im = Image.new("RGB", (W, 1500), (14, 14, 16))
    dr = ImageDraw.Draw(im)
    dr.text((60, 40), "HOPARLÖR ROZETLERİ · ÖRNEKLERİN 3D BASKI HÂLİ", font=K.fnt(44), fill=(245, 245, 245))
    dr.text((62, 104), "Ø70 mm · siyah gövde, renkli kabartma · ızgaranın ortasına çift taraflı bantla yapıştırılır",
            font=K.fnt(24), fill=(190, 190, 196))
    for k, (r, u) in enumerate(zip(hepsi, ust)):
        hp = H.hoparlor(u, 500)
        x = 52 + k * 520
        im.paste(hp, (x, 170))
        dr.text((x + 250 - dr.textlength(r.ad, font=K.fnt(30)) / 2, 690), r.ad, font=K.fnt(30), fill=(245, 245, 245))
        pr = A.fit_into(render(H.parcalar(r), 900, rotation(-20, -48), margin=0.02), 460, 420)
        K.paste_center(im, pr, (x + 20, 760, x + 480, 1200))
        renk = " · ".join(H.AD[c] for c in r.renkler())
        dr.text((x + 250 - dr.textlength(renk, font=K.fnt(19)) / 2, 1215), renk, font=K.fnt(19), fill=(170, 170, 176))
    foot = "Ölçü hoparlöre göre ayarlanır; harfler istenen harfle değiştirilebilir."
    dr.text((W / 2 - dr.textlength(foot, font=K.fnt(26)) / 2, 1400), foot, font=K.fnt(26), fill=(245, 245, 245))
    im.save(os.path.join(H.OUT, "ornek_musteri.png"))


if __name__ == "__main__":
    main()
