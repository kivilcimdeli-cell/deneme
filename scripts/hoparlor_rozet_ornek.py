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
    import manifold3d as m3
    return m3.CrossSection([np.vstack([pts + n * w, (pts - n * w)[::-1]])], m3.FillRule.NonZero)


def kanat(x0, x1, y0, y1, wmax, tepe=0.35, us=1.4, n=80):
    """Swoosh kanadı: soldan sağa yükselen yay; ince başlar, tepe noktasında wmax, sağ uçta incelir."""
    u = np.linspace(0, 1, n)
    x = x0 + (x1 - x0) * u
    y = y0 + (y1 - y0) * u ** us
    w = np.where(u < tepe, 0.7 + (wmax - 0.7) * (u / tepe) ** 0.8, 0.5 + (wmax - 0.5) * ((1 - u) / (1 - tepe)) ** 1.3)
    return serit(np.c_[x, y], w)


def mantar():
    r = H.Rozet("ornek_mantar", "Gözlüklü mantar", "Kırmızı şapka, beyaz benekler, gri alt yüz; güneş gözlüklü, ağzı "
                "açık gülen krem gövde (örnekteki gibi).")
    tilt, merkez = -15.0, (-2.0, 7.0)
    # gri alt yüz (lameller): şapkanın altında, eğik
    alt = poly(elips(21.5, 8.0, 0, 0)).translate(merkez)
    # krem baş: armut biçimi, alta doğru genişler; üstü şapkanın altına girer
    t = np.linspace(0, 2 * math.pi, 160)
    gx = 4.0 + (10.6 + 2.6 * (1 - np.sin(t)) / 2) * np.cos(t)
    gy = -9.5 + 15.5 * np.sin(t)
    bas = poly(np.c_[gx, gy])
    # kırmızı şapka: üstte kubbe, altı hafif bombeli
    kubbe = elips(23.0, 18.5, 0, 0, 0, math.pi, 90)
    alt_kenar = elips(23.0, 3.2, 0, 0, math.pi, 2 * math.pi, 60)[1:-1]
    sapka = poly(np.vstack([kubbe, alt_kenar])).translate((merkez[0], merkez[1] + 2.0))
    benek = A.union(*[H.disk(rr, merkez[0] + x, merkez[1] + y) for x, y, rr in
                      ((-8, 14, 3.0), (1, 17.5, 2.4), (9, 14.5, 2.8), (-16, 7.5, 2.4), (16, 8.0, 2.2),
                       (-3, 8.5, 1.9), (20.5, 3.0, 1.5), (-20, 1.8, 1.4), (3.5, 3.2, 1.4))])
    r.ekle(dondur(alt, tilt, *merkez), GRAY, 0.6)
    r.ekle(bas, KREM, 1.0)
    r.ekle(dondur(sapka, tilt, *merkez), RED, 1.2)
    r.ekle(dondur(benek ^ sapka.offset(-0.8, H.J), tilt, *merkez), WHITE, 1.4)
    # güneş gözlüğü: iki cam ve köprü (yüzün sağına taşar, örnekteki gibi), hafif eğik
    cam = lambda cx, cy: poly([(cx - 4.4, cy + 2.4), (cx + 4.4, cy + 2.4), (cx + 3.6, cy - 2.6),  # noqa: E731
                               (cx - 3.4, cy - 2.6)]).offset(0.8, H.J)
    gozluk = A.union(cam(-0.2, -1.6), cam(10.2, -1.4), A.rect(3.4, -0.4, 6.4, 1.6))
    r.ekle(dondur(gozluk, -6, 5, -3), BLACK, 1.6)
    # açık ağız: üstte dişler, içi koyu, altta dil
    t = np.linspace(math.radians(190), math.radians(350), 60)
    agiz = poly(np.vstack([[(-0.8, -9.6), (11.6, -9.0)],
                           np.c_[5.4 + 6.4 * np.cos(t[::-1]), -9.6 + 9.4 * np.sin(t[::-1])]]))
    r.ekle(agiz, BLACK, 1.2)
    r.ekle(poly(elips(3.8, 2.4, 6.0, -16.0)) ^ agiz.offset(-0.7, H.J), RED, 1.4)
    r.ekle(A.rect(-1.0, -11.6, 12.0, -9.0) ^ agiz.offset(-0.7, H.J), WHITE, 1.4)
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
