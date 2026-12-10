"""Hoparlör kapağı portreleri: "filament boyama" (HueForge tekniği), tamamen 3D baskı.

Kullanıcı: ürünler 3D baskıdan çıkacak; ton ton bölünmüş stencil ve çizgi portre beğenilmedi. Burada siyah tabanın
üstüne kalınlığı değişen BEYAZ katman basılır: beyaz PLA ince olduğunda alttaki siyahı geçirir (gri), kalınlaştıkça
örter (beyaz). Kalınlık fotoğrafın parlaklığından hesaplanır: siyah-beyaz fotoğraf gibi yumuşak geçişler.

  * Plaka: yuvarlatılmış dikdörtgen, siyah taban 0,6 mm; çevresinde 1,6 mm beyaz çerçeve (videodaki portreler gibi
    çerçeveli). Kişi arka plandan ayrılır; arka plan siyah kalır (siyah kapakla bütünleşir).
  * Beyaz katman 0 .. 1,6 mm (0,08 mm katmanla 20 kademe). Görünen parlaklık: siyah + (beyaz − siyah) ·
    (1 − exp(−t / TD)), TD = beyaz PLA'nın geçirgenlik mesafesi (~0,55 mm, Bambu PLA Basic White yaklaşık).
  * Tek filament değişimi (siyah -> beyaz), destek yok. Katman 0,08 mm önerilir.

  python3 scripts/hoparlor_portre_boyama.py      # önizleme: portre_boyama.jpg (kapak üstünde, simülasyon)
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import hoparlor_portre as P  # noqa: E402

OUT = P.OUT
PX = 0.2                    # ızgara (mm/piksel)
EN, BOY = 48.0, 60.0        # plaka (mm)
CERCEVE = 2.2               # çerçeve genişliği (mm)
TABAN = 0.6                 # siyah taban (mm)
TMAX = 1.6                  # beyaz en kalın (mm)
KATMAN = 0.08
TD = 0.55                   # beyazın geçirgenlik mesafesi (mm, yaklaşık)
SIYAH, BEYAZ = np.array([22, 22, 24.0]), np.array([246, 246, 240.0])


def kirp(ad, en=EN - 2 * CERCEVE, boy=BOY - 2 * CERCEVE):
    """Fotoğraftan plaka oranında baş-omuz kadrajı (yüze göre)."""
    im = Image.open(os.path.join(P.FOTO, ad + ".png")).convert("RGB")
    w, h = im.size
    rgb = np.asarray(im.crop((3, 3, w - 3, h - 3)))
    fx, fy, fw, fh = P.YUZ.get(ad) or P.yuz_bul(rgb)
    oran = en / boy
    ph = 2.55 * fh                                  # yüz yüksekliğinin 2,55 katı: saçtan omuza
    pw = ph * oran
    H_, W_ = rgb.shape[:2]
    if ph > H_:                                     # kadraj fotoğrafın içinde kalsın (boş kenar olmasın)
        ph, pw = H_, H_ * oran
    if pw > W_:
        pw, ph = W_, W_ / oran
    cx, cy = fx + fw / 2, fy + fh * 0.62
    x0 = int(round(min(max(cx - pw / 2, 0), W_ - pw)))
    y0 = int(round(min(max(cy - ph * 0.42, 0), H_ - ph)))
    pad = 200
    big = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    gecerli = cv2.copyMakeBorder(np.ones(rgb.shape[:2], np.uint8), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    sl = (slice(y0 + pad, y0 + pad + int(ph)), slice(x0 + pad, x0 + pad + int(pw)))
    return np.ascontiguousarray(big[sl]), np.ascontiguousarray(gecerli[sl])     # fotoğraf dışı: siyah


def kalinlik(ad):
    """Beyaz kalınlık haritası (mm), plaka ızgarasında; çerçeve TMAX, arka plan 0."""
    rgb, gecerli = kirp(ad)
    iw, ih = int(round((EN - 2 * CERCEVE) / PX)), int(round((BOY - 2 * CERCEVE) / PX))
    rgb = cv2.resize(rgb, (iw, ih), interpolation=cv2.INTER_CUBIC)
    gecerli = cv2.resize(gecerli, (iw, ih), interpolation=cv2.INTER_NEAREST) > 0
    gecerli = cv2.erode(gecerli.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    mask = P.ayir(rgb) & gecerli
    mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    g = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(6, 6)).apply(g).astype(np.float32) / 255
    bl = cv2.GaussianBlur(g, (0, 0), 1.5)
    g = np.clip(g + 0.6 * (g - bl), 0, 1)                   # hafif keskinleştirme
    lo, hi = np.percentile(g[mask > 0.5], [2, 98])
    g = np.clip((g - lo) / (hi - lo), 0, 1)
    g = g * mask                                            # arka plan siyah
    # istenen görünen parlaklık g (0..1) -> beyaz kalınlığı: 1 - exp(-t/TD) = g * (1 - exp(-TMAX/TD))
    fmax = 1 - math.exp(-TMAX / TD)
    t = -TD * np.log(1 - np.clip(g, 0, 1) * fmax)
    t = np.round(t / KATMAN) * KATMAN
    W, H = int(round(EN / PX)), int(round(BOY / PX))
    T = np.full((H, W), TMAX, np.float32)                    # çerçeve
    c = int(round(CERCEVE / PX))
    T[c:c + ih, c:c + iw] = t[:H - 2 * c, :W - 2 * c]
    return T


def gorunus(T):
    """Simülasyon: görünen renk (RGB)."""
    f = (1 - np.exp(-T / TD))[..., None]
    return (SIYAH + (BEYAZ - SIYAH) * f).astype(np.uint8)


def plaka_maskesi(W, H, r_mm=4.0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], int(r_mm / PX), fill=255)
    return m


def main():
    import hoparlor_soz_baski as HS
    S = 5
    ims = []
    yazilar = {isim: s for isim, s in HS.YAZILAR}
    for ad, isim in P.PORTRELER:
        T = kalinlik(ad)
        g = Image.fromarray(gorunus(T))
        k = S * PX
        g = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS)
        mk = plaka_maskesi(T.shape[1], T.shape[0]).resize(g.size, Image.LANCZOS)
        # kapak
        D = 160
        Wc = int(D * S + 80)
        im = Image.new("RGB", (Wc, Wc), (58, 44, 34))
        d = ImageDraw.Draw(im)
        c, R = Wc / 2, D * S / 2
        d.ellipse([c - R - 10, c - R - 10, c + R + 10, c + R + 10], fill=(70, 80, 255))
        d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 16))
        hx = 9 * S
        for j in range(-12, 13):
            for i in range(-12, 13):
                x0 = c + i * hx * 1.75 + (j % 2) * hx * 0.875
                y0 = c + j * hx * 1.52
                if math.hypot(x0 - c, y0 - c) < R - 7 * S:
                    d.polygon([(x0 + hx * .78 * math.cos(math.radians(60 * q + 30)),
                                y0 + hx * .78 * math.sin(math.radians(60 * q + 30))) for q in range(6)],
                              fill=(52, 40, 32))
        px, py = int(c - g.width / 2), int(c - R + 9 * S)
        sh = Image.new("L", im.size, 0)
        sh.paste(mk, (px + 5, py + 8))
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)).point(lambda q: q * 0.6))
        im.paste(g, (px, py), mk)
        p = HS.Parca(isim, yazilar[isim])
        oy = c + R * (0.40 if len(p.satirlar) == 1 else 0.44)
        for cs, col in ((p.taban, (24, 24, 27)), (p.harf, (248, 248, 244))):
            m = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(m)
            for poly in cs.to_polygons():
                md.polygon([(c + u * S, oy - v * S) for u, v in poly], fill=255 if HS._alan(poly) > 0 else 0)
            im.paste(col, (0, 0), m)
        ims.append(im)
    w = ims[0].width
    sheet = Image.new("RGB", (2 * w + 60, 2 * w + 60), (30, 24, 20))
    for i, im in enumerate(ims):
        sheet.paste(im, (20 + (i % 2) * (w + 20), 20 + (i // 2) * (w + 20)))
    sheet.thumbnail((1800, 1800))
    sheet.save(os.path.join(OUT, "portre_boyama.jpg"), quality=92)


if __name__ == "__main__":
    main()
