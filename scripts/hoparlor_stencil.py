"""Hoparlör kapağı portreleri: STENCIL silüet (kullanıcı: "basit silüet çizimi, Atatürk'e yapılanlar gibi, dış hatlar
belli olsun"). Örnekteki metal duvar süsleri gibi: yuvarlak halka içinde, koyu bölgeler (saç, gölgeli yüz yarısı,
göz, kaş, bıyık, takım) SİYAH, ışık alan yüz ve gömlek BEYAZ; kişinin dış hattı siyah çizgiyle belli.

Parça (iki renk, tek parça): beyaz yuvarlak plaka (1,2 mm) ve üstünde siyah stencil + halka (1,0 mm kabartma).
Kalın, yuvarlak hatlar: en ince siyah/beyaz 0,6 mm, 1,5 mm²'den küçük kırıntı yok (X2D 0,4 mm nozul rahat basar).

  python3 scripts/hoparlor_stencil.py [--cap 64]       # önizleme: stencil_onizleme.png, stencil_kapakta.jpg
  python3 scripts/hoparlor_stencil.py --baski           # stencil_x2d.3mf
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import hoparlor_portre as P  # noqa: E402
import hoparlor_portre_boyama as B  # noqa: E402

OUT = P.OUT
PX = 0.1                     # mm/piksel
CAP = 64.0                   # plaka çapı (mm)
HALKA = 1.8                  # halka genişliği (mm)
TABAN, KABARTMA = 1.2, 1.0   # beyaz plaka, siyah kabartma
EN_INCE = 0.6
# kişi başına koyuluk eşiği (kişinin içindeki parlaklık yüzdeliği: altı siyah)
ESIK = {"1_bergen": 0.36, "2_muslum_gurses": 0.34, "3_azer_bulbul": 0.32, "4_yildiz_tilbe": 0.36}


def stencil(ad, cap=CAP):
    """Döner: bool SİYAH haritası (cap × cap mm, PX), daire dışı False."""
    D = cap - 2 * HALKA
    rgb, alfa, foto, yk = B.kirp(ad, en=D, boy=D, yuz_don=True)   # kare, baş-omuz kadrajı (yüze göre)
    olc = (D / PX) / rgb.shape[0]
    n = int(round(cap / PX))
    ic = int(round(D / PX))
    rgb = cv2.resize(rgb, (ic, ic), interpolation=cv2.INTER_CUBIC)
    a = cv2.resize(alfa, (ic, ic), interpolation=cv2.INTER_LINEAR)
    foto = cv2.resize(foto, (ic, ic), interpolation=cv2.INTER_NEAREST)
    kisi = (a > 0.5) & (foto > 0)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    g = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(4, 4)).apply(g)
    for _ in range(3):
        g = cv2.bilateralFilter(g, 9, 30, 9)
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 0.45 / PX)
    # eşik YÜZE göre: yüzün ESIK kadarı siyah (gölgeli yarı, göz, kaş, bıyık); saç ve koyu giysi zaten altında kalır
    yuz = tuple(int(round(v * olc)) for v in yk)
    if yuz is not None:
        x, y, w, h = yuz
        bolge = np.zeros_like(kisi)
        bolge[y + h // 6:y + h - h // 12, x + w // 6:x + w - w // 6] = True
        bolge &= kisi
    else:
        bolge = kisi.copy()
        bolge[int(ic * 0.55):] = False
    t = np.percentile(g[bolge], 100 * ESIK.get(ad, 0.45))
    siyah = (g < t) & kisi
    # dış hat: kişinin sınırı ~1 mm siyah çizgi (dış hatlar belli olsun)
    r = int(round(0.5 / PX))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    ku = kisi.astype(np.uint8)
    sinir = (cv2.dilate(ku, k) - cv2.erode(ku, k)) > 0
    siyah |= sinir
    # temizlik: en ince 0,6 mm, kırıntı yok, yuvarlak hatlar
    r = int(round(EN_INCE / 2 / PX))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    s = cv2.morphologyEx(siyah.astype(np.uint8), cv2.MORPH_CLOSE, k)
    s = cv2.morphologyEx(s, cv2.MORPH_OPEN, k)
    for deger in (1, 0):
        lab, m = ndi.label(s == deger)
        if m:
            boy = ndi.sum(np.ones_like(lab), lab, range(1, m + 1)) * PX * PX
            for i in np.nonzero(boy < 1.5)[0]:
                s[lab == i + 1] = 1 - deger
    s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 0.3 / PX) > 0.5
    out = np.zeros((n, n), bool)
    o = (n - ic) // 2
    out[o:o + ic, o:o + ic] = s
    yy, xx = np.mgrid[0:n, 0:n]
    rr = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) * PX
    out &= rr < cap / 2 - HALKA
    out |= (rr >= cap / 2 - HALKA) & (rr < cap / 2)            # halka
    return out


def resim(siyah, beyaz=(244, 244, 240), kara=(20, 20, 22)):
    n = siyah.shape[0]
    im = np.zeros((n, n, 4), np.uint8)
    yy, xx = np.mgrid[0:n, 0:n]
    disk = np.hypot(xx - n / 2 + 0.5, yy - n / 2 + 0.5) * PX < CAP / 2
    im[disk] = (*beyaz, 255)
    im[siyah] = (*kara, 255)
    return Image.fromarray(im)


def onizleme(cap=CAP):
    import hoparlor_soz_baski as HS
    ims = [resim(stencil(ad, cap)) for ad, _ in P.PORTRELER]
    sheet = Image.new("RGB", (4 * 420 + 50, 440), (236, 239, 244))
    for i, im in enumerate(ims):
        im = im.resize((400, 400), Image.LANCZOS)
        sheet.paste(im, (10 + i * 420, 20), im)
    sheet.save(os.path.join(OUT, "stencil_onizleme.png"))
    # kapak üstünde
    S, D = 5, 160
    yazilar = {isim: s for isim, s in HS.YAZILAR}
    out = []
    for (ad, isim), im in zip(P.PORTRELER, ims):
        Wc = int(D * S + 80)
        c, R = Wc / 2, D * S / 2
        cv = Image.new("RGB", (Wc, Wc), (58, 44, 34))
        d = ImageDraw.Draw(cv)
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
        p = im.resize((int(cap * S), int(cap * S)), Image.LANCZOS)
        px, py = int(c - p.width / 2), int(c - R + 8 * S)
        sh = Image.new("L", cv.size, 0)
        sh.paste(p.split()[3], (px + 5, py + 8))
        cv.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)).point(lambda q: q * 0.6))
        cv.paste(p, (px, py), p)
        parca = HS.Parca(isim, yazilar[isim])
        oy = c + R * (0.45 if len(parca.satirlar) == 1 else 0.50)
        for cs, col in ((parca.taban, (24, 24, 27)), (parca.harf, (248, 248, 244))):
            m = Image.new("L", cv.size, 0)
            md = ImageDraw.Draw(m)
            for poly in cs.to_polygons():
                md.polygon([(c + u * S, oy - v * S) for u, v in poly], fill=255 if HS._alan(poly) > 0 else 0)
            cv.paste(col, (0, 0), m)
        out.append(cv)
    w = out[0].width
    sheet = Image.new("RGB", (2 * w + 60, 2 * w + 60), (30, 24, 20))
    for i, im in enumerate(out):
        sheet.paste(im, (20 + (i % 2) * (w + 20), 20 + (i // 2) * (w + 20)))
    sheet.thumbnail((1800, 1800))
    sheet.save(os.path.join(OUT, "stencil_kapakta.jpg"), quality=92)


def katilar(siyah, cap=CAP):
    """Beyaz yuvarlak plaka (TABAN) ve üstünde siyah stencil + halka (KABARTMA). Merkez (0, 0)."""
    import manifold3d as m3
    n = siyah.shape[0]
    disk = m3.CrossSection.circle(cap / 2, 256)
    m = cv2.resize(siyah.astype(np.float32), (n * 2, n * 2), interpolation=cv2.INTER_LINEAR) > 0.5
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    polys = [np.c_[(c[:, 0, 0] + 0.5) * PX / 2 - cap / 2, cap / 2 - (c[:, 0, 1] + 0.5) * PX / 2]
             for c in cs if len(c) >= 3]
    kesit = m3.CrossSection(polys, m3.FillRule.EvenOdd).simplify(0.02) ^ disk
    return disk.extrude(TABAN), kesit.extrude(KABARTMA).translate((0, 0, TABAN))


class Tabla:
    def __init__(self, plakalar, cap=CAP, merkez=(96.0, 128.0), ara=6.0):
        import manifold3d as m3
        from anahtarlik_kurumsal_kucuk import tower_size
        self.key, self.title = "stencil_x2d", "HOPARLÖR KAPAĞI STENCIL PORTRELER · 4 ADET · X2D"
        dx = dy = cap / 2 + ara / 2
        yer = [(-dx, dy), (dx, dy), (-dx, -dy), (dx, -dy)]
        beyaz = [b.translate((x, y, 0)) for (b, _), (x, y) in zip(plakalar, yer)]
        siyah = [k.translate((x, y, 0)) for (_, k), (x, y) in zip(plakalar, yer)]
        self.parts = [("siyah stencil", m3.Manifold.batch_boolean(siyah, m3.OpType.Add), A.BLACK),
                      ("beyaz plaka", m3.Manifold.batch_boolean(beyaz, m3.OpType.Add), A.WHITE)]
        self.height = TABAN + KABARTMA
        self.tower, self.brim = tower_size(n_fil=2, prime=45.0, change_len=10.0, height=self.height)
        bb = [m.bounding_box() for _, m, _ in self.parts]
        b = (min(q[0] for q in bb), min(q[1] for q in bb), max(q[3] for q in bb), max(q[4] for q in bb))
        self.kutu = b
        self.instances = [(*merkez, 0)]
        self.tower_xy = (merkez[0] + b[2] + 10.0 + self.brim, merkez[1] - self.tower / 2)
        self.nozzle_map = {A.BLACK: 1, A.WHITE: 2}
        self.filament_profiles = {A.BLACK: A.GENERIC_PLA, A.WHITE: A.GENERIC_PLA}
        self.object_settings = {"enable_support": "0", "ironing_type": "no ironing"}
        self.project_overrides = {"curr_bed_type": "Textured PEI Plate",
                                  "wipe_tower_x": [f"{self.tower_xy[0]:g}"], "wipe_tower_y": [f"{self.tower_xy[1]:g}"]}

    def solids(self):
        return self.parts

    def kontrol(self):
        from anahtarlik_kurumsal_kucuk import TOWER_MARGIN, X_AUX
        x, y, _ = self.instances[0]
        b = self.kutu
        box = (b[0] + x, b[1] + y, b[2] + x, b[3] + y)
        icerde = box[0] >= X_AUX and box[1] >= 0 and box[2] <= 256 and box[3] <= 256
        tx, ty = self.tower_xy
        lim = 256 - self.tower - TOWER_MARGIN - self.brim
        kule = TOWER_MARGIN <= tx <= lim and TOWER_MARGIN <= ty <= lim
        saglam = all(str(m.status()).endswith("NoError") for _, m, _ in self.parts)
        return icerde and kule and saglam, (f"nesne x {box[0]:.0f}..{box[2]:.0f}, y {box[1]:.0f}..{box[3]:.0f} "
                                            f"(ortak alanda: {icerde}); kule ({tx:.0f}, {ty:.0f}) sınırda: {kule}; "
                                            f"sağlam: {saglam}")


def baski(cap=CAP):
    import zipfile
    t = Tabla([katilar(stencil(ad, cap), cap) for ad, _ in P.PORTRELER], cap)
    ok, msg = t.kontrol()
    print(msg, "->", "TAMAM" if ok else "SORUN")
    template = zipfile.ZipFile(A.TEMPLATE)
    path, _, _ = A.write_design(t, {n: template.read(n) for n in template.namelist()}, OUT)
    print(os.path.relpath(path, A.ROOT))


if __name__ == "__main__":
    a = sys.argv[1:]
    cap = float(a[a.index("--cap") + 1]) if "--cap" in a else CAP
    baski(cap) if "--baski" in a else onizleme(cap)
