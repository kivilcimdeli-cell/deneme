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
# Temiz çizim: her biçim, örnek görselden okunan geçiş noktalarından (kaynak piksel) geçen kapalı düzgün eğri.
SAPKA = [(30.6, 70.0), (29.2, 60.0), (32.6, 49.0), (39.0, 41.4), (47.0, 37.0), (56.0, 36.2), (64.5, 38.6),
         (72.5, 42.0), (79.0, 46.0), (82.6, 50.6), (82.0, 54.4), (78.0, 53.4), (70.0, 51.2), (60.0, 51.6),
         (50.6, 54.4), (42.6, 58.8), (37.0, 64.4), (34.0, 70.6), (32.2, 72.4)]
ALT = [(31.5, 66.0), (40.0, 50.0), (60.0, 46.0), (79.0, 48.0), (80.4, 56.0), (79.0, 60.2), (70.0, 61.4),
       (60.0, 62.2), (54.0, 64.0), (50.4, 68.6), (48.0, 74.4), (43.0, 77.6), (37.0, 77.4), (32.8, 74.4)]
KAFA = [(56.5, 60.5), (63.0, 59.6), (70.0, 60.0), (73.4, 66.0), (75.0, 75.0), (75.4, 85.0), (73.6, 93.4),
        (67.4, 98.4), (60.4, 98.2), (53.4, 95.2), (49.4, 89.0), (50.0, 81.6), (52.2, 73.8), (54.6, 66.0)]
AGIZ = [(59.4, 77.8), (65.6, 77.4), (72.2, 76.6), (71.6, 82.2), (69.4, 86.8), (65.8, 89.4), (62.0, 88.6),
        (59.6, 84.6), (59.0, 80.6)]
# beyaz benekler: (x, y, yarı en, yarı boy, açı) – şapkanın kubbesinde, kenara doğru basık
BENEK = [(37.6, 44.6, 2.4, 1.9, 35), (34.0, 52.0, 1.5, 1.9, 60), (44.6, 39.8, 1.7, 1.3, 20),
         (55.4, 41.6, 3.6, 2.1, 5), (64.8, 40.4, 1.6, 1.2, -10), (71.0, 45.0, 2.6, 1.7, -25),
         (78.0, 49.4, 1.5, 1.3, -40), (48.6, 46.6, 2.0, 1.6, 10), (60.8, 47.0, 2.0, 1.3, -5),
         (40.6, 51.4, 1.6, 1.3, 30), (68.4, 49.0, 1.3, 0.9, -15), (53.0, 49.8, 1.2, 0.9, 0),
         (32.6, 60.6, 1.0, 1.5, 75)]
MERKEZ = (56.4, 67.4)                                           # kaynak piksel; rozetin ortası


def _egri(noktalar, n=240):
    """Geçiş noktalarından kapalı, düzgün (periyodik kübik) eğri."""
    from scipy.interpolate import splev, splprep
    p = np.asarray(noktalar, float)
    tck, _ = splprep([np.r_[p[:, 0], p[0, 0]], np.r_[p[:, 1], p[0, 1]]], s=0, per=1)
    x, y = splev(np.linspace(0, 1, n, endpoint=False), tck)
    return np.c_[x, y]


def _kapali(pts):
    return m3.CrossSection([np.asarray(pts)], m3.FillRule.NonZero)


def mantar():
    r = H.Rozet("ornek_mantar", "Gözlüklü mantar", "Örnekteki mantar, temiz çizim: kırmızı şapka, 13 beyaz benek, gri "
                "alt yüz; güneş gözlüklü, ağzı açık gülen krem baş. Rozet mantarın kendi biçiminde kesik.")
    s = BOY_MM / (98.4 - 36.2)                                  # mm / kaynak piksel

    def mm(pts):
        p = np.asarray(pts, float)
        return np.c_[(p[:, 0] - MERKEZ[0]) * s, -(p[:, 1] - MERKEZ[1]) * s]

    def kp(x, y):
        return mm([(x, y)])[0]

    sapka = _kapali(mm(_egri(SAPKA)))
    alt = _kapali(mm(_egri(ALT)))
    kafa = _kapali(mm(_egri(KAFA)))
    t = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    benek = A.union(*[H.dondur(_kapali(np.c_[a * s * np.cos(t), b * s * np.sin(t)]), -aci).translate(tuple(kp(x, y)))
                      for x, y, a, b, aci in BENEK]) ^ sapka.offset(-0.9, H.J)

    def cam(x, y, w, h, deg, p=3.2):                          # wayfarer: köşeleri yuvarlak, üstü daha düz
        c, sn = np.cos(t), np.sin(t)
        e = np.c_[w / 2 * np.sign(c) * np.abs(c) ** (2 / p), h / 2 * np.sign(sn) * np.abs(sn) ** (2 / p)]
        e[:, 1] = np.where(e[:, 1] > 0, e[:, 1] * 0.86, e[:, 1])
        return H.dondur(_kapali(e), deg).translate(tuple(kp(x, y)))
    # iki cam aynı boyda, aynı hizada, düz; köprü yatay (yamuk durmasın)
    gy, gw, gh = 68.8, 12.6 * s, 9.6 * s                      # yüzün ortasında, iki yana biraz taşar
    kopru = A.stroke([kp(62.4, gy - 2.0), kp(65.4, gy - 2.0)], 1.6 * s)
    gozluk = A.union(cam(57.0, gy, gw, gh, 0), cam(70.8, gy, gw, gh, 0), kopru)
    agiz = _kapali(mm(_egri(AGIZ)))
    ic = agiz.offset(-0.7, H.J)
    dis = A.rect(-30, kp(0, 79.2)[1], 30, 30) ^ ic                         # üstte diş bandı
    dil = _kapali(np.c_[3.6 * s * np.cos(t), 2.5 * s * np.sin(t)]).translate(tuple(kp(64.8, 86.2))) ^ ic
    # sıra: baş, gri alt yüz (başın tepesi altından çıkar), şapka, benekler, gözlük, ağız
    for cs, col, h in ((kafa, KREM, 1.0), (alt, GRAY, 0.6), (sapka, RED, 1.2), (benek, WHITE, 1.4),
                       (gozluk, BLACK, 1.6), (agiz, BLACK, 1.2), (dil, RED, 1.4), (dis, WHITE, 1.4)):
        r.ekle(cs, col, h)
    siluet = A.union(alt, kafa, sapka, gozluk)
    r.taban = siluet.offset(1.6, H.J).offset(-2.0, H.J).offset(2.0, H.J)    # 1,6 mm siyah kenar, girintiler dolu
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
