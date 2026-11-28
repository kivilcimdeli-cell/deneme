"""Ağaç süslerini kullanıcının görselinden keser (3MF'leri gelmeyen figürler için).

Kaynaklar (gri zeminde yatık, ışık sol üstten, gölge sağ alta):
  boyde_labs/agac_susu/kaynak_set.webp   kullanıcının 7 figürlük çizimi (2. sürüm, 2000 × 381)
  boyde_labs/agac_susu/kaynak_set_2.webp sete sonradan eklenen 4 figür (penguen, yılbaşı topu, yıldız, hediye kutusu;
                                         2000 × 731, daha büyük ölçekte). Set 11 figür.
Ölçek: her figür ~40,2 mm boyda (kullanıcının ayıcık 3MF'i; kaynak çizimlerde bütün figürler aynı boyda); her figürün
mm başına pikseli (ppm) ve kaynağın zemin rengi kesik.json'a yazılır. Zemin (#AEACA8 civarı) ve gölgeler (aynı renk tonunda, daha koyu) atılır: renkli ya da
zeminden belirgin açık ya da çok koyu pikseller figür. Figürün içindeki boşluklar (eklem araları) doldurulur; tepedeki
asma deliği açık kalır. Kenar 1 piksel yumuşatılır.

Çıktı: boyde_labs/agac_susu/kesik/<anahtar>.png (RGBA) ve kesik.json (her figürün deliği: merkez, yarıçap; piksel)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_model as M  # noqa: E402

D = os.path.join(M.KOK, "boyde_labs", "agac_susu")
OUT = os.path.join(D, "kesik")
BOY_MM = 40.2                                                    # figür boyu (ayıcık 3MF'inden)
# (kaynak, soldan sağa figürler, asma deliği: kesikte merkez x, y, yarıçap; gözle büyütülüp okundu)
KAYNAKLAR = [
    (os.path.join(D, "kaynak_set.webp"),
     ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi", "atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye"],
     {"noel_baba": (89.8, 20.7, 6.5), "kardan_adam": (102.8, 20.7, 5.5), "cam_agaci": (111.2, 19.3, 6.0),
      "ren_geyigi": (115.0, 24.0, 7.5), "atkili_ayicik": (118.3, 24.0, 7.5), "kutup_ayisi": (113.3, 24.0, 6.0),
      "zencefilli_kurabiye": (130.0, 21.7, 7.0)}),
    (os.path.join(D, "kaynak_set_2.webp"),
     ["penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"],
     {"penguen": (147.8, 34.5, 15.5), "yilbasi_topu": (229.5, 35.5, 18.0), "yildiz": (207.5, 38.5, 17.5),
      "hediye_kutusu": (214.0, 36.8, 18.5)}),
]
SIRA = [k for _, keys, _ in KAYNAKLAR for k in keys]
CEVRE_MM = 9.2                                                   # gölge için çevre payı (mm; eski 60 piksel)


def maske(a):
    bg = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)], 0)
    l = a.mean(2)
    lb = bg.mean()
    chroma = np.abs((a - a.mean(2, keepdims=True)) - (bg - lb)).max(2)      # zeminin tonundan sapma
    m = (chroma > 16) | (l > lb + 14) | (l < lb - 62)
    m = ndi.binary_opening(m, iterations=1)
    m = ndi.binary_closing(m, iterations=2)
    return m, bg


def main():
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for kaynak, sira, delik in KAYNAKLAR:
        isle(kaynak, sira, delik, info)
    info["_zemin"] = info[SIRA[0]]["zemin"]
    json.dump(info, open(os.path.join(OUT, "kesik.json"), "w"), indent=1)
    denetim()


def isle(kaynak, sira, DELIK, info):
    a = np.asarray(Image.open(kaynak).convert("RGB"), float)
    m, bg = maske(a)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    big = [i + 1 for i in np.argsort(sizes)[::-1][:len(sira)]]
    sls = ndi.find_objects(lab)
    objs = sorted(((sls[i - 1], i) for i in big), key=lambda t: t[0][1].start)
    boylar = [sl[0].stop - sl[0].start for sl, _ in objs]
    ppm = (boylar[sira.index("atkili_ayicik")] if "atkili_ayicik" in sira else float(np.mean(boylar))) / BOY_MM
    CEVRE = int(round(CEVRE_MM * ppm))
    for key, (sl, i) in zip(sira, objs):
        fm = lab == i
        dolu = ndi.binary_fill_holes(fm)
        ys, xs = np.nonzero(dolu)
        fy0, fy1, fx0, fx1 = ys.min(), ys.max(), xs.min(), xs.max()
        lb = bg.mean()
        l = a.mean(2)
        chroma = np.abs((a - a.mean(2, keepdims=True)) - (bg - lb)).max(2)
        aday = dolu & (chroma < 14) & (l < lb + 8)              # deliğin içi: zemin ya da gölgesi (gri)
        bolge = np.zeros_like(dolu)
        cx = (fx0 + fx1) / 2
        bolge[fy0:fy0 + int(0.22 * (fy1 - fy0)), int(cx - 0.22 * (fx1 - fx0)):int(cx + 0.22 * (fx1 - fx0))] = True
        aday &= bolge
        aday = ndi.binary_opening(aday, iterations=1)
        hl, k = ndi.label(aday)
        hole, best = None, None
        for j in range(1, k + 1):
            h = hl == j
            if h.sum() < 12:
                continue
            yy, xx = np.nonzero(h)
            sk = abs(xx.mean() - cx) + 0.5 * (yy.mean() - fy0)
            if best is None or sk < best:
                best, hole = sk, (xx.mean(), yy.mean(), np.sqrt(h.sum() / np.pi), h)
        if hole is not None:
            dolu &= ~ndi.binary_dilation(hole[3], iterations=1)
            hole = hole[:3]
        y0, y1, x0, x1 = sl[0].start - 3, sl[0].stop + 3, sl[1].start - 3, sl[1].stop + 3
        hx, hy, hr = DELIK.get(key, (0.0, -100.0, 1.0))          # delik saydam: ip içinden görünür
        yy, xx = np.mgrid[0:dolu.shape[0], 0:dolu.shape[1]]
        dolu &= np.hypot(xx - (hx + x0), yy - (hy + y0)) > hr * 0.85
        hole = (hx + x0, hy + y0, hr)
        alpha = Image.fromarray((dolu[y0:y1, x0:x1] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
        rgb = Image.fromarray(a[y0:y1, x0:x1].astype(np.uint8))
        rgb.putalpha(alpha)
        rgb.save(os.path.join(OUT, f"{key}.png"))
        p_ = CEVRE                                                # çevresiyle (gölgesi dahil) kırpım: masaüstü çekimi
        ya, yb_ = max(0, y0 - p_), min(a.shape[0], y1 + p_)
        xa, xb_ = max(0, x0 - p_), min(a.shape[1], x1 + p_)
        # çevrede yalnız bu süsün kendi gölgesi kalsın: komşu süslere daha yakın pikseller zemin rengine
        kend = ndi.distance_transform_edt(~fm[ya:yb_, xa:xb_])
        diger = (lab[ya:yb_, xa:xb_] > 0) & ~fm[ya:yb_, xa:xb_]
        dg = ndi.distance_transform_edt(~diger) if diger.any() else np.full(kend.shape, 1e9)
        parca = a[ya:yb_, xa:xb_].copy()
        parca[(dg <= kend) | ndi.binary_dilation(diger, iterations=3)] = bg
        cev = Image.fromarray(np.clip(parca, 0, 255).astype(np.uint8))
        cev.putalpha(Image.fromarray((dolu[ya:yb_, xa:xb_] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)))
        os.makedirs(os.path.join(OUT, "cevre"), exist_ok=True)
        cev.save(os.path.join(OUT, "cevre", f"{key}.png"))
        info[key] = {"boyut": [x1 - x0, y1 - y0], "cevre": [x0 - xa, y0 - ya],
                     "delik": None if hole is None else [float(hole[0] - x0), float(hole[1] - y0), float(hole[2])],
                     "ppm": ppm, "zemin": [float(v) for v in bg]}
        print(key, info[key])


def denetim():
    """Beyaz ve koyu zeminde yan yana, hepsi aynı ölçekte (mm)."""
    info = json.load(open(os.path.join(OUT, "kesik.json")))
    k0 = 6.5
    ims = []
    for k in SIRA:
        im = Image.open(os.path.join(OUT, f"{k}.png"))
        s = k0 / info[k]["ppm"]
        ims.append(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS))
    W = sum(im.width + 10 for im in ims) + 10
    sheet = Image.new("RGB", (W, 2 * 300), (255, 255, 255))
    sheet.paste((40, 60, 45), (0, 300, W, 600))
    x = 10
    for im in ims:
        sheet.paste(im, (x, 10), im)
        sheet.paste(im, (x, 310), im)
        x += im.width + 10
    sheet.save(os.path.join(OUT, "_denetim.png"))


if __name__ == "__main__":
    main()
