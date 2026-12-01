"""Hoparlör rozetleri – müşterinin istediği ölçülerde baskıya hazır Bambu Lab X2D 3MF dosyaları.

Müşteri: Y ve K harfi 10 × 10 cm; SOYLU üstte 8 cm uzunluk, 3 cm en; OTO LASTİK altta 13 cm uzunluk, 2,5 cm en;
mantar 10 × 10 cm. SOYLU OTO LASTİK'ten 2 adet (tek tablaya sığarsa), mantardan 2 adet.

  * Y ve K: zeminsiz, yalnız harf ve ona yapışık kırmızı swoosh; 10 × 10 cm kutuya sığar. Gövde 3,4 mm + 0,6 mm pah
    (4 mm). Gümüş (Silk Silver) ve kırmızı. İkisi tek tablada.
  * SOYLU OTO LASTİK: iki satır; SOYLU (gümüş) 80 × 30 mm, altında OTO (kırmızı) LASTİK (gümüş) 130 × 25 mm. Ölçüye
    yakın oran için yoğun (condensed) kalın yazı (Saira Condensed Black, eğik). Harfler yan yana, satırlar üst üste
    yapışık: tek parça, zemin yok. 4 mm. İki adet tek tablada.
  * Mantar: temiz çizim, kendi biçiminde kesik; boyu 10 cm (en ~8,6 cm). Siyah gövde 3 mm, renkler üstte
    0,6–1,6 mm kabartma. Siyah, gri, krem (latte), kırmızı, beyaz. İki adet tek tablada.
  * Hepsi yüzü yukarı düz basılır, destek yok. Bambu standart 0,20 mm, Textured PEI, Generic PLA (her marka PLA).
    Nesneler yardımcı nozulun ulaştığı alanda (x ≥ 20,5 mm); prime kulesi nesnelerin arkasında.

Çıktı : hoparlor_rozet/baski/{yk,soylu_oto_lastik,mantar}_x2d.3mf ve <ad>_onizleme.png
Kullanım: python3 scripts/hoparlor_rozet_baski.py
"""
import os
import sys
import zipfile

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_konsept as K  # noqa: E402
import hoparlor_rozet as H  # noqa: E402
import hoparlor_rozet_ornek as O  # noqa: E402
from anahtarlik_kurumsal_kucuk import TOWER_MARGIN, X_AUX, tower_size  # noqa: E402
from cift_tarafli_isimlik import render, rotation  # noqa: E402

OUT_DIR = os.path.join(H.OUT, "baski")
GRAY, SILVER = 8, 9                                     # ek renk kimlikleri
A.COLOURS.update({GRAY: "#8E9089", SILVER: "#C9CCD1"})   # Bambu PLA Basic Gray, PLA Silk Silver
A.COLOUR_NAMES.update({GRAY: "gri", SILVER: "gümüş (Silk Silver)"})
A.SHOW.update({GRAY: O.GRAY, SILVER: O.SILVER})
for _yeni, _benzer in ((GRAY, A.WHITE), (SILVER, A.WHITE)):   # yıkama hacimleri: beyaza benzer
    for _row in A.FLUSH:
        _row.extend([0] * (_yeni - len(_row)))
    A.FLUSH.extend([[0] * _yeni for _ in range(_yeni - len(A.FLUSH))])
    for _i in range(len(A.FLUSH)):
        A.FLUSH[_yeni - 1][_i] = A.FLUSH[_benzer - 1][_i] if _i < 7 else 150
        A.FLUSH[_i][_yeni - 1] = A.FLUSH[_i][_benzer - 1] if _i < 7 else 150
    A.FLUSH[_yeni - 1][_yeni - 1] = 0
RENK = {H.BLACK: A.BLACK, H.WHITE: A.WHITE, H.RED: A.RED, O.SILVER: SILVER, O.GRAY: GRAY, O.KREM: A.SKIN}
ANA_NOZUL = {A.BLACK, GRAY, SILVER}                      # ana nozul (1); ötekiler yardımcı nozul (2)
GAP = 8.0                                               # nesne ile kule arası


def egik(cs, k):
    return m3.CrossSection([np.asarray(p) @ np.array([[1.0, 0.0], [k, 1.0]]) for p in cs.to_polygons()],
                           m3.FillRule.EvenOdd)


def olcekle(r, sx, sy=None):
    sy = sx if sy is None else sy
    r.ogeler = [(cs.scale((sx, sy)), col, h) for cs, col, h in r.ogeler]
    if r.taban is not None:
        r.taban = r.taban.scale((sx, sy))
    return r


def ortala(r):
    b = (r.taban if r.taban is not None else A.union(*[cs for cs, _, _ in r.ogeler])).bounds()
    d = (-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    r.ogeler = [(cs.translate(d), col, h) for cs, col, h in r.ogeler]
    if r.taban is not None:
        r.taban = r.taban.translate(d)
    return r


def kutuya(r, w, h):
    """Rozeti w × h kutusuna sığacak biçimde orantılı büyütür."""
    b = (r.taban if r.taban is not None else A.union(*[cs for cs, _, _ in r.ogeler])).bounds()
    return ortala(olcekle(r, min(w / (b[2] - b[0]), h / (b[3] - b[1]))))


def harf(ch):
    r = kutuya(O.harf(ch), 100.0, 100.0)
    r.key, r.ad = f"harf_{ch.lower()}", f"{ch} harfi"
    return r


def soylu_iki_satir():
    """SOYLU 80 × 30 mm üstte; OTO LASTİK 130 × 25 mm altta; satırlar birbirine yapışık, tek parça."""
    r = H.Rozet("soylu_oto_lastik", "SOYLU OTO LASTİK", "İki satır: SOYLU 80 × 30, OTO LASTİK 130 × 25 mm.")
    r.serbest = True
    f = A.Font("SairaCondensed-Black.ttf")
    cap, ek = 20.0, 0.16                                        # çizim boyu; eğiklik
    ust = egik(O.yapisik_kelime(f, "SOYLU", cap, esik=1.0), ek)
    oto = egik(O.yapisik_kelime(f, "OTO", cap, esik=1.0), ek)
    las = egik(O.yapisik_kelime(f, "LASTİK", cap, esik=1.0), ek)
    bo, bl = oto.bounds(), las.bounds()
    las = las.translate((bo[2] + 0.34 * cap - bl[0], 0.0))      # kelime arası boşluk
    alt = oto + las

    def kutu(cs, w, h):
        b = cs.bounds()
        cs = cs.scale((w / (b[2] - b[0]), h / (b[3] - b[1])))
        b = cs.bounds()
        return cs.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)), (w / (b[2] - b[0]), h / (b[3] - b[1]))

    ust, _ = kutu(ust, 80.0, 30.0)
    b0 = alt.bounds()
    sx, sy = 130.0 / (b0[2] - b0[0]), 25.0 / (b0[3] - b0[1])
    oto = oto.scale((sx, sy))
    las = las.scale((sx, sy))
    b1 = (oto + las).bounds()
    d = (-(b1[0] + b1[2]) / 2, -(b1[1] + b1[3]) / 2)
    oto, las = oto.translate(d), las.translate(d)
    alt = oto + las
    dy = O._ust_uste(ust, alt, 6.0).bounds()[1] - alt.bounds()[1]   # alt satır üste değene kadar yukarı
    oto, las = oto.translate((0.0, dy)), las.translate((0.0, dy))
    r.ekle(ust, O.SILVER, 1.4)
    r.ekle(las, O.SILVER, 1.4)
    r.ekle(oto, H.RED, 1.4)
    return ortala(r)


def mantar():
    r = kutuya(O.mantar(), 100.0, 100.0)
    r.key = "mantar"
    return r


class Tabla:
    def __init__(self, key, baslik, rozetler, ofsetler, merkez=(138.0, 96.0)):
        self.key, self.title = key, baslik
        self.rozetler, self.ofsetler = rozetler, ofsetler
        self.parts = self._parcalar()
        renkler = sorted({c for _, _, c in self.parts})
        self.height = max(m.bounding_box()[5] for _, m, _ in self.parts)
        self.tower, self.brim = tower_size(n_fil=len(renkler), prime=45.0, change_len=10.0, height=self.height)
        b = self.kutu()
        self.instances = [(*merkez, 0)]
        self.tower_xy = (merkez[0] - self.tower / 2, merkez[1] + b[3] + GAP + self.brim)
        self.nozzle_map = {c: (1 if c in ANA_NOZUL else 2) for c in renkler}
        self.filament_profiles = {c: A.GENERIC_PLA for c in renkler}
        self.object_settings = {"enable_support": "0", "ironing_type": "no ironing"}
        self.project_overrides = {"curr_bed_type": "Textured PEI Plate",
                                  "wipe_tower_x": [f"{self.tower_xy[0]:g}"], "wipe_tower_y": [f"{self.tower_xy[1]:g}"]}

    def _parcalar(self):
        renk_kati = {}
        for r, (dx, dy) in zip(self.rozetler, self.ofsetler):
            for m, col in r.katilar():
                renk_kati.setdefault(RENK[col], []).append(m.translate((dx, dy, 0)))
        ad = {A.BLACK: "siyah", A.WHITE: "beyaz", A.RED: "kırmızı", A.SKIN: "krem", GRAY: "gri", SILVER: "gümüş"}
        return [(ad[c], m3.Manifold.batch_boolean(ms, m3.OpType.Add), c) for c, ms in sorted(renk_kati.items())]

    def solids(self):
        return self.parts

    def kutu(self):
        bb = [m.bounding_box() for _, m, _ in self.parts]
        return (min(b[0] for b in bb), min(b[1] for b in bb), max(b[3] for b in bb), max(b[4] for b in bb))

    def kontrol(self):
        x, y, _ = self.instances[0]
        b = self.kutu()
        box = (b[0] + x, b[1] + y, b[2] + x, b[3] + y)
        icerde = box[0] >= X_AUX and box[1] >= 0 and box[2] <= 256 and box[3] <= 256
        tx, ty = self.tower_xy
        lim = 256 - self.tower - TOWER_MARGIN - self.brim
        kule_ok = TOWER_MARGIN <= tx <= lim and TOWER_MARGIN <= ty <= lim and tx - self.brim >= X_AUX
        mans = [m for _, m, _ in self.parts]
        ortusme = max([(mans[i] ^ mans[j]).volume() for i in range(len(mans)) for j in range(i + 1, len(mans))] or [0])
        saglam = all(str(m.status()).endswith("NoError") for m in mans)
        ok = icerde and kule_ok and ortusme < 0.01 and saglam
        return ok, (f"nesne x {box[0]:.0f}..{box[2]:.0f}, y {box[1]:.0f}..{box[3]:.0f} (ortak alanda: {icerde}); kule "
                    f"{self.tower:.0f} mm ({tx:.0f}, {ty:.0f}) sınırda: {kule_ok}; örtüşme {ortusme:.3f} mm³; "
                    f"sağlam: {saglam}")


def onizleme(t, path, satirlar):
    W, Hh = 1600, 900
    cv = Image.new("RGB", (W, Hh), (236, 239, 244))
    dr = ImageDraw.Draw(cv)
    dr.text((40, 26), t.title, font=K.fnt(34), fill=(24, 26, 30))
    for i, s in enumerate(satirlar):
        dr.text((40, 78 + 30 * i), s, font=K.fnt(21), fill=(80, 84, 94))
    x, y, _ = t.instances[0]
    tx, ty = t.tower_xy
    kule = m3.Manifold.cube((t.tower, t.tower, t.height)).translate((tx - x, ty - y, 0))
    tabla = m3.Manifold.cube((256, 256, 0.4)).translate((-x, -y, -0.4))
    ps = [(*A.mesh_arrays(m), A.SHOW[c]) for _, m, c in t.parts]
    ust = render(ps + [(*A.mesh_arrays(kule), (175, 178, 186)), (*A.mesh_arrays(tabla), (214, 217, 224))], 900,
                 rotation(0, 0), margin=0.02, flat=0.75)
    per = render(ps, 1000, rotation(-25, -50), margin=0.04)
    for k, (lab, im) in enumerate((("TABLA (ÜSTTEN, 256 × 256 mm, kule gri)", ust), ("PERSPEKTİF", per))):
        box = (40 + k * 780, 200, 40 + k * 780 + 740, 870)
        K.panel(dr, box)
        K.paste_center(cv, A.fit_into(im, 700, 620), (box[0], box[1] + 36, box[2], box[3]))
        dr.text((box[0] + 22, box[1] + 14), lab, font=K.fnt(17), fill=(120, 124, 134))
    cv.save(path)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    template = zipfile.ZipFile(A.TEMPLATE)
    tfiles = {n: template.read(n) for n in template.namelist()}
    y, k = harf("Y"), harf("K")
    s1, s2 = soylu_iki_satir(), soylu_iki_satir()
    m1, m2 = mantar(), mantar()
    for r in (y, k, s1, m1):
        b = (r.taban if r.taban is not None else A.union(*[cs for cs, _, _ in r.cozumle()])).bounds()
        print(f"{r.key:18s} {b[2] - b[0]:5.1f} × {b[3] - b[1]:5.1f} mm  {'; '.join(r.kontrol()) or 'kontroller tamam'}")
    sb = A.union(*[cs for cs, _, _ in s1.cozumle()])
    us, al = s1.ogeler[0][0].bounds(), A.union(s1.ogeler[1][0], s1.ogeler[2][0]).bounds()
    print(f"  SOYLU {us[2] - us[0]:.1f} × {us[3] - us[1]:.1f} mm, OTO LASTİK {al[2] - al[0]:.1f} × {al[3] - al[1]:.1f} mm")
    h_s = sb.bounds()[3] - sb.bounds()[1]
    tablalar = [
        ("yk_x2d", "HOPARLÖR ROZETİ · Y VE K · 10 × 10 cm · X2D", [y, k], [(-56.0, 0.0), (56.0, 0.0)]),
        ("soylu_oto_lastik_x2d", "HOPARLÖR ROZETİ · SOYLU OTO LASTİK × 2 · X2D", [s1, s2],
         [(0.0, h_s / 2 + 4.0), (0.0, -h_s / 2 - 4.0)]),
        ("mantar_x2d", "HOPARLÖR ROZETİ · GÖZLÜKLÜ MANTAR × 2 · 10 cm · X2D", [m1, m2], [(-48.0, 0.0), (48.0, 0.0)]),
    ]
    for key, baslik, rs, of in tablalar:
        t = Tabla(key, baslik, rs, of)
        path, _, fils = A.write_design(t, tfiles, OUT_DIR)
        ok, msg = t.kontrol()
        renk = ", ".join(f"{A.COLOUR_NAMES[c]} (nozul {t.nozzle_map[c]})" for c in fils)
        print(f"{os.path.relpath(path, A.ROOT)}  {renk}\n  {msg} -> {'TAMAM' if ok else 'SORUN'}")
        b = t.kutu()
        onizleme(t, os.path.join(OUT_DIR, key.replace("_x2d", "") + "_onizleme.png"),
                 [f"{len(rs)} adet · nesneler {b[2] - b[0]:.0f} × {b[3] - b[1]:.0f} mm · yükseklik {t.height:.1f} mm · "
                  f"AMS: {renk}",
                  "Yüzü yukarı, destek yok · Bambu standart 0,20 mm · Textured PEI · Generic PLA · "
                  f"yerleşim {'tamam' if ok else 'SORUN'}"])


if __name__ == "__main__":
    main()
