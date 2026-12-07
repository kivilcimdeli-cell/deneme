"""Ağaç süsleri: hareket görseli için ikinci poz. Kesik görselde (boyde_labs/agac_susu/kesik/<anahtar>.png) oynayan
parçalar (kol, bacak; çam ağacında katlar) kendi ekleminin çevresinde birkaç derece döndürülür; figürün geri kalanı,
rengi, yüzü ve oranları olduğu gibi kalır (detay eklenmez, silinmez).

Her parça: (bölge, dış bölge, eklem (x, y) px, açı °). bölge: parçanın tamamı (gövdeye giren eklem ucu dahil); dış bölge:
gövdenin dışında kalan kısmı (yerinden kalkar, arkasında zemin görünür). Eklem ucu gövdenin üstünde döner; altındaki
gövde olduğu gibi durur. Açı: ekranda saat yönünün tersi pozitif (PIL).

  python3 scripts/agac_susu_poz.py        # poz görselleri ve karşılaştırma (scratchpad'e değil, _poz/ klasörüne)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_model as M  # noqa: E402

KESIK = os.path.join(M.KOK, "boyde_labs", "agac_susu", "kesik")
PAY = 40                                                   # dönen parçalar taşmasın diye kenar payı (px)


def _poly(pts, size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return np.asarray(m) > 0


def _disk(c, r, size):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
    return np.asarray(m) > 0


def _ayna(pts, cx):
    return [(2 * cx - x, y) for x, y in pts]


def parcalar(key, size):
    """Oynayan parçalar (piksel koordinatları kesik görselde)."""
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W]
    if key == "kutup_ayisi":
        cx = 114.0                                         # simetri ekseni (eklem yayları 70 / 159, 86 / 142)
        # kol: eldiven (sol altta) ve gövdeye giren omuz topuzu; iç kenarı gövdeyle arasındaki boşluk çizgisi
        kol = [(40, 149), (50, 147), (62, 151), (76, 153), (85, 159), (84, 168), (72, 176), (61, 181), (60, 196),
               (57, 220), (36, 220), (30, 226), (0, 226), (0, 165), (28, 152)]
        # bacak: kalçadaki yay (77–95, 195), iki yan çizgi ve ayak
        bacak = [(76, 200), (80, 195), (86, 193), (93, 195), (97, 200), (99, 225), (106, 226), (107, H), (36, H),
                 (36, 222), (69, 222), (72, 212)]
        sol_kol, sag_kol = _poly(kol, size), _poly(_ayna(kol, cx), size)
        sol_bacak, sag_bacak = _poly(bacak, size), _poly(_ayna(bacak, cx), size)
        return [
            (sol_bacak, sol_bacak, (86, 206), -8.0),
            (sag_bacak, sag_bacak, (2 * cx - 86, 206), 6.0),
            (sol_kol, sol_kol, (70, 166), -16.0),
            (sag_kol, sag_kol, (2 * cx - 70, 166), -7.0),
        ]
    if key == "cam_agaci":
        c1, c2 = (106, 116), (106, 157)
        ust = (yy < 122) | _disk(c1, 17, size)
        orta = (((yy >= 122) & (yy < 171)) | _disk(c2, 17, size)) & ~ust
        return [(orta, orta, c2, -3.5), (ust, ust, c1, 4.0)]
    raise KeyError(key)


def poz(key):
    """Döner: (RGBA görsel, PAY eklenmiş; eklemler px (PAY dahil), parçaların açıları)."""
    im = Image.open(os.path.join(KESIK, f"{key}.png")).convert("RGBA")
    a = np.asarray(im).copy()
    size = im.size
    alfa = a[..., 3] > 0
    gov = a.copy()
    pl = parcalar(key, size)
    from scipy import ndimage as ndi
    for bolge, dis, _, _ in pl:                              # 2 px pay: kesik çizgisinde gövdeden kıl payı kalmasın
        gov[ndi.binary_dilation(dis, iterations=2), 3] = 0
    W, H = size
    out = Image.new("RGBA", (W + 2 * PAY, H + 2 * PAY), (0, 0, 0, 0))
    out.alpha_composite(Image.fromarray(gov), (PAY, PAY))
    eklemler = []
    for bolge, _, c, aci in pl:
        p = a.copy()
        p[~bolge, 3] = 0
        kat = Image.new("RGBA", out.size, (0, 0, 0, 0))
        kat.alpha_composite(Image.fromarray(p), (PAY, PAY))
        kat = kat.rotate(aci, resample=Image.BILINEAR, center=(c[0] + PAY, c[1] + PAY))
        out.alpha_composite(kat)
        eklemler.append(((c[0] + PAY, c[1] + PAY), aci))
    return dikis(out, alfa), eklemler


def dikis(out, alfa0, r=3):
    """Parçaların kesik kenarları arasında kalan ince yarıklar (eski siluetin içinde, 2r px'ten dar) en yakın rengiyle
    doldurulur; geniş açılan boşluklar (kol kalkınca altında kalan yer) zemin olarak kalır."""
    from scipy import ndimage as ndi
    a = np.asarray(out).copy()
    A = a[..., 3] > 127
    eski = np.zeros_like(A)
    eski[PAY:PAY + alfa0.shape[0], PAY:PAY + alfa0.shape[1]] = alfa0
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    k = xx ** 2 + yy ** 2 <= r * r
    kapali = ndi.binary_erosion(ndi.binary_dilation(A, k), k)
    dol = kapali & ~A & eski
    _, (iy, ix) = ndi.distance_transform_edt(~A, return_indices=True)
    a[dol, :3] = a[iy[dol], ix[dol], :3]
    a[dol, 3] = 255
    yari = (a[..., 3] > 0) & (a[..., 3] < 255) & kapali & eski     # içerideki yarı saydam kenarlar
    a[yari, 3] = 255
    return Image.fromarray(a)


def kaydet(key, klasor):
    """<klasor>/<key>_poz2.png ve kesik.json biçiminde bilgi (boyut, delik PAY kadar kaydırılmış)."""
    os.makedirs(klasor, exist_ok=True)
    out, ek = poz(key)
    yol = os.path.join(klasor, f"{key}_poz2.png")
    out.save(yol)
    info = json.load(open(os.path.join(KESIK, "kesik.json")))[key]
    hx, hy, hr = info["delik"]
    info = dict(info, boyut=list(out.size), delik=[hx + PAY, hy + PAY, hr])
    return yol, info, ek


if __name__ == "__main__":
    klasor = os.path.join(M.KOK, "boyde_labs", "agac_susu", "trendyol_paket", "_kesik")
    ims = []
    for k in ("kutup_ayisi", "cam_agaci"):
        yol, info, _ = kaydet(k, klasor)
        a = Image.open(os.path.join(KESIK, f"{k}.png")).convert("RGBA")
        b = Image.open(yol)
        for im, dx in ((a, PAY), (b, 0)):
            bg = Image.new("RGB", (b.width, b.height), (235, 235, 232))
            bg.paste(im, (dx, dx), im)
            ims.append(bg.resize((bg.width * 3, bg.height * 3), Image.LANCZOS))
    W = sum(i.width for i in ims)
    s = Image.new("RGB", (W, max(i.height for i in ims)), (255, 255, 255))
    x = 0
    for i in ims:
        s.paste(i, (x, 0))
        x += i.width
    s.save(os.path.join(klasor, "karsilastirma.png"))
    print(klasor)
