"""Hoparlör kapağı portreleri için iki seçeneğin önizlemesi: 1) 3D baskı çerçeve + fotoğraf baskı, 2) beyaz çizgi
portre. Kullanım: python3 scripts/hoparlor_portre_secenek.py <çıktı.jpg>"""
import sys, math, os
sys.path.insert(0, '/home/user/deneme/scripts')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import hoparlor_portre as P
OUT = sys.argv[1]
S = 5; D = 160

def kapak():
    W = int(D * S + 80); im = Image.new("RGB", (W, W), (58, 44, 34)); d = ImageDraw.Draw(im)
    c, R = W / 2, D * S / 2
    d.ellipse([c - R - 10, c - R - 10, c + R + 10, c + R + 10], fill=(70, 80, 255))
    d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 16))
    hx = 9 * S
    for j in range(-12, 13):
        for i in range(-12, 13):
            x0 = c + i * hx * 1.75 + (j % 2) * hx * 0.875; y0 = c + j * hx * 1.52
            if math.hypot(x0 - c, y0 - c) < R - 7 * S:
                d.polygon([(x0 + hx * .78 * math.cos(math.radians(60 * k + 30)), y0 + hx * .78 * math.sin(math.radians(60 * k + 30))) for k in range(6)], fill=(52, 40, 32))
    return im, c, R

def kirp(ad):
    im = Image.open(os.path.join(P.FOTO, ad + ".png")).convert("RGB"); w, h = im.size
    im = im.crop((3, 3, w - 3, h - 3)); rgb = np.asarray(im)
    yuz = P.YUZ.get(ad) or P.yuz_bul(rgb)
    fx, fy, fw, fh = yuz; cx = fx + fw / 2
    x0, x1 = int(max(0, cx - 1.3 * fw)), int(min(rgb.shape[1], cx + 1.3 * fw))
    y0, y1 = int(max(0, fy - 0.7 * fh)), int(min(rgb.shape[0], fy + 1.9 * fh))
    return np.ascontiguousarray(rgb[y0:y1, x0:x1])

def cerceve(ad, yazi):
    im, c, R = kapak()
    rgb = kirp(ad)
    ph = 62 * S; pw = int(rgb.shape[1] * ph / rgb.shape[0])
    foto = Image.fromarray(rgb).resize((pw, ph), Image.LANCZOS)
    foto = ImageOps.autocontrast(foto, 1)
    b = 3 * S   # çerçeve kalınlığı (3D baskı, beyaz)
    fx, fy = int(c - pw / 2), int(c - R + 10 * S)
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rounded_rectangle([fx - b + 6, fy - b + 8, fx + pw + b + 6, fy + ph + b + 8], 4 * S, fill=150)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rounded_rectangle([fx - b, fy - b, fx + pw + b, fy + ph + b], 4 * S, fill=(244, 244, 240))
    im.paste(foto, (fx, fy))
    yazi_ciz(im, c, R, yazi)
    return im

def cizgi(ad, yazi):
    im, c, R = kapak()
    rgb = kirp(ad)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    k = (62 * S) / g.shape[0]
    g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    mask = P.ayir(cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC))
    # XDoG çizgileri
    s1 = 1.6; g1 = cv2.GaussianBlur(g, (0, 0), s1); g2 = cv2.GaussianBlur(g, (0, 0), s1 * 1.6)
    dog = g1 - 0.98 * g2
    line = dog < -0.012
    koyu = cv2.GaussianBlur(g, (0, 0), 2) < np.percentile(g[mask], 14)
    ink = (line | koyu) & ndi_dilate(mask)
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    pr = Image.new("RGBA", (g.shape[1], g.shape[0]), (0, 0, 0, 0))
    a = np.zeros(g.shape + (4,), np.uint8); a[ink] = (246, 246, 240, 255)
    pr = Image.fromarray(a)
    px, py = int(c - pr.width / 2), int(c - R + 10 * S)
    im.paste(pr, (px, py), pr)
    yazi_ciz(im, c, R, yazi)
    return im

def ndi_dilate(m):
    from scipy import ndimage as ndi
    return ndi.binary_erosion(m, iterations=2)

def yazi_ciz(im, c, R, yazi):
    import hoparlor_soz_baski as H
    p = H.Parca("x", yazi)
    oy = c + R * (0.30 if len(yazi) == 1 else 0.36)
    for cs, col in ((p.taban, (24, 24, 27)), (p.harf, (248, 248, 244))):
        m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
        for poly in cs.to_polygons():
            md.polygon([(c + u * S, oy - v * S) for u, v in poly], fill=255 if H._alan(poly) > 0 else 0)
        im.paste(col, (0, 0), m)

ims = []
for (ad, isim), yazi in zip(P.PORTRELER, [["Sen Affetsen", "Ben Affetmem"], ["Hatırası Olan", "Müzikleri Çalmıyoruz"], ["Duygularım Darmadağın", "Anlayamazsın"], ["Geceyi Güneş Siler"]]):
    ims.append((cerceve(ad, yazi), cizgi(ad, yazi)))
w = ims[0][0].width
sheet = Image.new("RGB", (4 * w + 100, 2 * w + 140), (30, 24, 20))
d = ImageDraw.Draw(sheet)
from PIL import ImageFont
f = ImageFont.truetype('/home/user/deneme/scripts/fonts/Montserrat_700Bold.ttf', 60)
d.text((20, 10), "1) ÇERÇEVE + FOTOĞRAF BASKI", font=f, fill=(255, 200, 120))
d.text((20, w + 75), "2) BEYAZ ÇİZGİ PORTRE (3D BASKI)", font=f, fill=(255, 200, 120))
for i, (a, b) in enumerate(ims):
    sheet.paste(a, (20 + i * (w + 20), 75)); sheet.paste(b, (20 + i * (w + 20), w + 140))
sheet.thumbnail((2000, 2000)); sheet.save(OUT, quality=90)
