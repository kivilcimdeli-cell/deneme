"""Hoparlör kapağı üstüne yapıştırılacak şarkı sözü yazıları: önizleme (4 kapak, kavisli el yazısı; portre yeri
fotoğraf gelince). Kapak çapı varsayım (D). Kullanım: python3 scripts/hoparlor_soz_onizleme.py <çıktı.jpg>"""
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/home/user/deneme/scripts/fonts/"
OUT = sys.argv[1]
S = 4                      # px/mm
D = 160                    # kapak çapı (varsayım, mm)
KAPAKLAR = [("Bergen", ["Sen Affetsen Ben Affetmem"]),
            ("Müslüm Gürses", ["Hatırası Olan", "Müzikleri Çalmıyoruz"]),
            ("Azer Bülbül", ["Duygularım Darmadağın", "Anlayamazsın"]),
            ("Yıldız Tilbe", ["Geceyi Güneş Siler"])]

def kapak(ad, satirlar, font="KaushanScript-Regular.ttf"):
    W = D * S + 80
    im = Image.new("RGB", (W, W), (58, 44, 34))
    d = ImageDraw.Draw(im)
    c = W / 2; R = D * S / 2
    # kapak (mevcut, yalnız görünüm için): siyah, petek delikli, mavi LED halka
    d.ellipse([c - R - 10, c - R - 10, c + R + 10, c + R + 10], fill=(70, 80, 255))
    d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 16))
    hx = 9 * S
    for j in range(-12, 13):
        for i in range(-12, 13):
            x = c + i * hx * 1.75 + (j % 2) * hx * 0.875; y = c + j * hx * 1.52
            if math.hypot(x - c, y - c) < R - 7 * S:
                pts = [(x + hx * 0.78 * math.cos(math.radians(60 * k + 30)), y + hx * 0.78 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
                d.polygon(pts, fill=(52, 40, 32))
    # portre yeri (fotoğraf gelince silüet)
    pw, ph = 52 * S, 58 * S
    px, py = c - pw / 2, c - R + 14 * S
    d.rounded_rectangle([px, py, px + pw, py + ph], 6 * S, fill=(236, 234, 228), outline=(255, 255, 255), width=S)
    # basit insan silüeti yer tutucu
    d.ellipse([c - 11 * S, py + 10 * S, c + 11 * S, py + 34 * S], fill=(150, 150, 150))
    d.pieslice([c - 22 * S, py + 36 * S, c + 22 * S, py + 80 * S], 180, 360, fill=(150, 150, 150))
    fs = ImageFont.truetype(F + "Montserrat_700Bold.ttf", 4 * S)
    tw = d.textlength(ad, font=fs); d.text((c - tw / 2, py + ph - 9 * S), ad, font=fs, fill=(90, 90, 90))
    # kavisli yazı: geniş, yumuşak yay (merkez kapağın yukarısında), satır satır; harf bağları bozulmaz
    import numpy as np
    boy = 12.5 if len(satirlar) == 1 else 11.0              # büyük harf yüksekliği ~ (mm)
    rc = R * 1e4                                            # yay yarıçapı: çok büyük = düz satır (kullanıcı: "kavis verme")
    ycx, ycy = c, c - rc + R * (0.36 if len(satirlar) == 1 else 0.28)   # ilk satırın yüksekliği
    for k, s in enumerate(satirlar):
        f = ImageFont.truetype(F + font, int(boy * S * 1.45))
        L = d.textlength(s, font=f)
        r = rc + k * boy * S * 1.35
        lim = 2 * math.sqrt(max(R ** 2 - (ycy + r - c + boy * S) ** 2, 1)) * 0.86   # o yükseklikteki kiriş
        if L > lim:
            f = ImageFont.truetype(F + font, int(f.size * lim / L)); L = d.textlength(s, font=f)
        hh = int(f.size * 1.6)
        t = Image.new("L", (int(L) + 20, hh), 0)
        ImageDraw.Draw(t).text((10, int(f.size * 0.1)), s, font=f, fill=255, stroke_width=int(0.2 * S), stroke_fill=255)
        T = np.asarray(t).astype(float)
        H_, W_ = T.shape
        # hedef: yay üzerinde; t'nin satır taban çizgisi ~ 0.8*f.size
        yy, xx = np.mgrid[0:im.height, 0:im.width]
        rr = np.hypot(xx - ycx, yy - ycy)
        th = np.arctan2(xx - ycx, yy - ycy)                  # 0 = aşağı
        u = th * r + W_ / 2                                   # yay boyunca
        v = (rr - r) + f.size * 0.85                          # yarıçap yönünde (dışarı = aşağı)
        ok = (u >= 0) & (u < W_ - 1) & (v >= 0) & (v < H_ - 1)
        a = np.zeros(im.size[::-1])
        a[ok] = T[v[ok].astype(int), u[ok].astype(int)]
        A = Image.fromarray(a.astype(np.uint8))
        sh = A.filter(ImageFilter.GaussianBlur(5)).point(lambda q: q * 0.55)
        im.paste((0, 0, 0), (4, 6), sh)
        im.paste((245, 245, 240), (0, 0), A)
    return im

ims = [kapak(a, s) for a, s in KAPAKLAR]
w = ims[0].width
sheet = Image.new("RGB", (2 * w + 60, 2 * w + 60), (30, 24, 20))
for i, im in enumerate(ims):
    sheet.paste(im, (20 + (i % 2) * (w + 20), 20 + (i // 2) * (w + 20)))
sheet.thumbnail((1600, 1600))
sheet.save(OUT, quality=92)
