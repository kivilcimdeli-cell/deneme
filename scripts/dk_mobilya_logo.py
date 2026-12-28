"""D&K MOBİLYA logosu, anahtarlık boyunda basılabilecek sadelikte (kullanıcı: "detayları azaltabilirsin").

D ve K kaynak görselden ölçülen noktalarla elle çizildi; & görselden potrace ile alınır (logo/ve.json). D'nin içinden
çıtalar, kulplar ve sol duvar çizgisi atıldı; çatı kirişi, lamba ve iki kapaklı dolap kaldı. ayrinti: 2 çatı + lamba +
dolap, 1 yalnız lamba, 0 düz D. Koordinatlar: görselin (110,205)-(690,440) kırpığı, 3 kat büyütülmüş (piksel, y aşağı).
Kullanım: python3 scripts/dk_mobilya_logo.py   (ve.json'u yeniler)
"""
import json
import os
import sys

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402

DIR = os.path.join(A.ROOT, "anahtarlik", "dk_mobilya", "logo")
J = m3.JoinType.Round


def of(cs, d):
    return cs.offset(d, J, 2.0, 48)


CX, CY, HP = 861.0, 358.5, 607.0                                # logonun ortası ve yüksekliği (piksel)


def yol(*seg):
    """(x, y) doğru; (x1, y1, x2, y2, x, y) kübik Bézier."""
    p = [np.array(seg[0], float)]
    for s in seg[1:]:
        if len(s) == 2:
            p.append(np.array(s, float))
        else:
            a, b, c, d = p[-1], *np.array(s, float).reshape(3, 2)
            for t in np.linspace(0, 1, 25)[1:]:
                p.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d)
    return m3.CrossSection([[((x - CX) / HP, (CY - y) / HP) for x, y in p]], m3.FillRule.EvenOdd)


def kutu(x0, y0, x1, y1):
    return yol((x0, y0), (x1, y0), (x1, y1), (x0, y1))


K_ = yol((985, 55), (1258, 55), (1205, 65, 1183, 90, 1183, 135), (1183, 372), (1440, 118), (1466, 90, 1452, 62, 1400, 55),
         (1648, 55), (1590, 64, 1545, 92, 1500, 132), (1308, 288), (1590, 590), (1625, 628, 1655, 652, 1685, 662),
         (1455, 662), (1205, 380), (1183, 402), (1183, 585), (1183, 630, 1205, 652, 1258, 662), (975, 662),
         (1035, 652, 1055, 632, 1055, 590), (1055, 130), (1055, 90, 1035, 65, 985, 55))
D_DIS = yol((45, 55), (440, 55), (640, 60, 757, 190, 757, 360), (757, 540, 650, 662, 470, 662), (38, 662),
            (110, 652, 142, 632, 142, 590), (142, 130), (142, 90, 115, 65, 45, 55))
D_IC = yol((262, 76), (405, 76), (540, 80, 617, 200, 617, 365), (617, 530, 545, 636, 430, 636), (300, 636),
           (272, 636, 262, 620, 262, 598))


def ve_kontur():
    with open(os.path.join(DIR, "ve.json")) as f:
        return json.load(f)


def d_harfi(H, ayrinti, cizgi=0.8):
    """D; ince ögeler mm'ye göre kalınlaşır (çizgi ≥ 0,75, boşluk ≥ 0,7 mm)."""
    mm = HP / H                                                  # 1 mm kaç piksel
    ic = of(D_IC, -max(0.0, 0.72 * mm - 21) / HP)              # üst ve alt ince kol en az 0,72 mm
    d = D_DIS - ic
    if ayrinti == 0:
        return d
    t, g = max(26, cizgi * mm), max(26, 0.75 * mm)
    lx = 440.0 if ayrinti == 1 else 425.0                        # lambanın yeri
    r = max(62, 1.75 * mm)
    ust = 70.0 if ayrinti == 1 else 150.0
    ly = 330.0 if ayrinti == 1 else 372.0
    if ayrinti == 2:
        # çatı kirişi: sol alttan lambanın tepesine; üstünde gövdeyi kesen boşluk
        p, q = np.array([60.0, 372.0]), np.array([lx, 168.0])
        u = (q - p) / np.linalg.norm(q - p)
        n = np.array([u[1], -u[0]])                              # yukarı bakan dik
        s = p - u * 80
        d = d - (yol(s + n * t / 2, q + n * t / 2 + u * t, q + n * (t / 2 + g) + u * t, s + n * (t / 2 + g)) - ic)
        kiris = yol(p - n * t / 2, q - n * t / 2, q + n * t / 2, p + n * t / 2)
        d = d + (kiris - kutu(0, 0, 100, 700))
        ust = 176.0
    x0, x1 = lx - r, lx + r
    k = r * 0.5523
    d = d + kutu(lx - t / 2, ust, lx + t / 2, ly - r + 6)
    d = d + yol((x0, ly), (x0, ly - k, lx - k, ly - r, lx, ly - r), (lx + k, ly - r, x1, ly - k, x1, ly))
    if ayrinti == 2:                                             # iki kapaklı dolap
        a, b = 262 + g, 560.0
        y0, y1 = 478.0, 636 - g
        orta = (a + b) / 2
        govde = kutu(a, y0, orta - g / 2, y1) + kutu(orta + g / 2, y0, b, y1) if H >= 13 else kutu(a, y0, b, y1)
        d = d + (govde ^ of(ic, -g / HP))                        # küçük boyda tek parça: ufak kapaklar kopmasın
    return d


def logo(H, ayrinti=None, cizgi=0.8):
    """D&K, yükseklik H mm, ortada; cizgi: en ince çizgi (mm; baskıda kabartma için 1,0)."""
    if ayrinti is None:
        ayrinti = 2 if H >= 13.0 else 1 if H >= 9.5 else 0
    d = d_harfi(H, ayrinti, cizgi).scale((H, H))
    w = max(44, cizgi * HP / H) / 2 * 0.7071                       # K'nin ince kolu en az 0,8 mm
    kol = yol((1150 - w, 428 - w), (1455 - w, 125 - w), (1455 + w, 125 + w), (1150 + w, 428 + w))
    ara = max(0.0, 14.0 - H) * 0.07                              # küçük boyda harf araları açılır
    k = (K_ + kol).scale((H, H)).translate((2 * ara, 0))
    v = of(m3.CrossSection(ve_kontur(), m3.FillRule.EvenOdd).scale((H, H)), max(0.1, (cizgi - 0.04 - 17 / HP * H) / 2)).translate((ara, 0))
    v = v - of(k, 0.7) - of(D_DIS.scale((H, H)), 0.7)
    r = 0.31                                                     # 0,6 mm'den ince sivri uçlar yuvarlanır
    hepsi = [of(of(q, -r), r) for q in (d, v, k)]
    parca = [p for q in hepsi for p in q.decompose() if p.area() > 0.5]
    b = A.union(*parca).bounds()
    return A.union(*parca).translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))


def d_tek(H, ayrinti=2):
    d = d_harfi(H, ayrinti).scale((H, H))
    d = of(of(d, -0.31), 0.31)
    b = d.bounds()
    return A.union(*[p for p in d.decompose() if p.area() > 0.5]).translate((-(b[0] + b[2]) / 2, 0))


def main():
    import paloma_logo as PL
    im = Image.open(os.path.join(DIR, "kaynak_logo.jpg")).convert("RGB").crop((110, 205, 690, 440))
    a = np.asarray(im.resize((1740, 705), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(float)
    m = a[..., 0] > 105
    kap = Image.new("1", (1740, 705), 0)                         # yalnız & bölgesi (K'nin gövdesi dışarıda)
    ImageDraw.Draw(kap).polygon([(742, 250), (985, 250), (985, 400), (1062, 400), (1062, 640), (742, 640)], fill=1)
    m = m & np.asarray(kap)
    cs = [p for _, p in PL.trace(m) if len(p) > 8]
    cs = [p for p in cs if abs(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])) > 800]
    cs = [p for p in cs if p[:, 0].min() > 20 and p[:, 1].min() > 20]              # görsel çerçevesi atılır
    out = [[[(float(x) - CX) / HP, (CY - float(y)) / HP] for x, y in p] for p in cs]
    with open(os.path.join(DIR, "ve.json"), "w") as f:
        json.dump(out, f)
    print("& kontur:", len(out))


if __name__ == "__main__":
    main()
