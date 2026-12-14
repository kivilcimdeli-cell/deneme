"""Hoparlör (midrange) kapaklarının ÜSTÜNE yapıştırılacak şarkı sözü yazıları: baskıya hazır Bambu Lab X2D 3MF.

Kullanıcı: kapak yapılmayacak, yalnız üstüne yapışacak parçalar; yazılar el yazısı gibi, düz satır (kavis yok), en uzun
satır 15 cm. Yazı tipi Kaushan Script (OFL; önizlemede beğenildi).

Parça: beyaz harfler (üstte 1,0 mm, 5 katman) ve altında yazının hattını izleyen siyah taban (1,2 mm). Taban harflerin
çevresinden 1,6 mm taşar ve kelimeler, satırlar arasını kapatır: her yazı TEK PARÇA, arkası düz (yapıştırmaya uygun).
Siyah kapak üstünde taban görünmez, beyaz harfler kabarık durur. Yüzü yukarı, destek yok.
Nozullar: siyah ana nozul, beyaz yardımcı nozul (katman başı temizleme yok); prime kulesi yazıların sağında.

Portreler (silüetler) ayrı: kullanıcının göndereceği fotoğraflardan çizilecek.

Çıktı : hoparlor_kapagi/sarki_sozleri/yazilar_x2d.3mf, yazilar_onizleme.png (tabla ve perspektif),
        yazilar_kapakta.jpg (kapak üstünde nasıl duracağı)
Kullanım: python3 scripts/hoparlor_soz_baski.py [--onizleme]    (--onizleme: 3MF yazmadan yalnız görseller)
"""
import os
import re
import sys
import zipfile

import manifold3d as m3
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_konsept as K  # noqa: E402
from anahtarlik_kurumsal_kucuk import TOWER_MARGIN, X_AUX, tower_size  # noqa: E402
from cift_tarafli_isimlik import render, rotation  # noqa: E402

OUT = os.path.join(A.ROOT, "hoparlor_kapagi", "sarki_sozleri")
YAZILAR = [("Bergen", ["Sen Affetsen", "Ben Affetmem"]),
           ("Müslüm Gürses", ["Hatırası Olan", "Müzikleri Çalmıyoruz"]),
           ("Azer Bülbül", ["Duygularım Darmadağın", "Anlayamazsın"]),
           ("Yıldız Tilbe", ["Geceyi Güneş Siler"])]
UZUN = 150.0                      # parçanın en çok boyu (mm; kullanıcı: "15 cm"), taban dahil
CAP_EN = 14.0                     # harf yüksekliği sınırı: kısa satırlar dev olmasın (kullanıcı: "küçült biraz")
TABAN_H, HARF_H = 1.2, 1.0        # siyah taban, beyaz harf kalınlığı
TASMA = 1.6                       # tabanın harf çevresinden taşması
SATIR = 1.18                      # satır aralığı (büyük harf yüksekliğinin katı)
GAP = 8.0                         # nesne ile kule arası
FONT = A.Font("KaushanScript-Regular.ttf")


def yazi(satirlar):
    """Döner: (harfler CrossSection, taban CrossSection, büyük harf yüksekliği). Merkez (0, 0)."""
    gen = UZUN - 2 * TASMA - 0.6                                   # harflerin eni: taban dahil 150 mm
    cap = min(FONT.fit_cap(s, 40.0, gen) for s in satirlar)
    cap = min(cap, CAP_EN)
    harfler = [FONT.text(s, cap, 0.0, -i * cap * SATIR * 1.45) for i, s in enumerate(satirlar)]
    h = A.union(*harfler)
    b = h.bounds()
    h = h.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2))
    # taban: harflerin dış hattı, aralar kapanır (tek parça); r büyüdükçe kelime/satır arası kapanır. İç delikler
    # (o, a gibi harflerin içi) ve kelime aralarında dar boğazla kapanan cepler (önizlemede nokta gibi görünüyordu)
    # doldurulur: yalnız dış konturlar kalır.
    for r in (3.0, 4.5, 6.0, 8.0):
        t = _doldur(h.offset(TASMA + r, m3.JoinType.Round).offset(-r, m3.JoinType.Round))
        if len(t.decompose()) == 1:
            break
    b = t.bounds()
    k = min(1.0, UZUN / (b[2] - b[0])) if cap >= CAP_EN else UZUN / (b[2] - b[0])   # 150 mm'yi geçmez
    tb = t.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)).scale((k, k))
    hb = h.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)).scale((k, k))
    return hb, tb, cap * k


def _dis(t):
    """Yalnız dış konturlar (delik yok); sıfır alanlı kırıntılar atılır."""
    return m3.CrossSection([q for q in t.to_polygons() if _alan(q) > 1.0])


def _doldur(t, e=0.6):
    """İç delikleri ve dar boğazlı cepleri kapatır; hiçbir yerden malzeme eksiltmez."""
    d = _dis(_dis(t.offset(e, m3.JoinType.Round)).offset(-e, m3.JoinType.Round))
    return _dis(t + d)


def _alan(q):
    q = np.asarray(q)
    return 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])


YAZI_RENK = A.WHITE   # harfler (kullanıcı: "yazılar siyah beyaz kalacak")
KIRMIZI = (193, 46, 31)   # Bambu PLA Basic Red: portre çerçevesi (kullanıcı: "beyazın üstüne kırmızı detaylar")
SIYAH = (24, 24, 27)
PORTRE_CIZGI = KIRMIZI   # kullanıcı: "kırmızıyla siyahın yerini değiştir": çizgiler kırmızı, gölge siyah
GOLGE_RENK = SIYAH
GOLGE_MM = (1.0, 1.0)    # kullanıcı: "siyahların üzerinden kırmızıyı gölge gibi geç": siyahın sağ-altına kaymış kırmızı gölge (mm), None = yok
CERCEVE_KIRMIZI = False  # kullanıcı kırmızıyı istemedi: portreler kendi 3MF'indeki gibi siyah-beyaz
KAPAK_D = 160.0     # kapak çapı (mm)
KENAR = 4.0         # yazı ve portre mavi halkadan en az bu kadar içeride
PORTRE_MM = 70.0    # kapakta portre boyu (mm); kullanıcının 3MF'i 55 mm, baskıda %127 ölçeklenir
ARA = 4.0           # portre ile yazı arası (mm)


def sigdir(taban):
    """Yazı tabanı ölçeği (≤1): portre (üstte) + yazı (altta) kapakta ortalıyken her nokta halkanın içinde kalsın."""
    pts = np.vstack([np.asarray(q) for q in taban.to_polygons()])
    y0, y1 = pts[:, 1].min(), pts[:, 1].max()
    R = KAPAK_D / 2 - KENAR
    for f in np.arange(1.0, 0.5, -0.005):
        ust = -(PORTRE_MM + ARA + (y1 - y0) * f) / 2              # grubun üstü (merkeze göre, aşağı +)
        yy = ust + PORTRE_MM + ARA + (y1 - pts[:, 1]) * f
        if np.hypot(pts[:, 0] * f, yy).max() <= R:
            return float(f)
    return 0.5


class Parca:
    def __init__(self, ad, satirlar):
        self.ad, self.satirlar = ad, satirlar
        self.harf, self.taban, self.cap = yazi(satirlar)
        f = sigdir(self.taban)                     # portreyle birlikte kapağın içine sığsın
        if f < 1:
            self.harf, self.taban, self.cap = self.harf.scale((f, f)), self.taban.scale((f, f)), self.cap * f

    def katilar(self):
        siyah = self.taban.extrude(TABAN_H)
        beyaz = self.harf.extrude(HARF_H).translate((0, 0, TABAN_H))
        return [(siyah, A.BLACK), (beyaz, YAZI_RENK)]

    def olcu(self):
        b = self.taban.bounds()
        hb = self.harf.bounds()
        return b[2] - b[0], b[3] - b[1], hb[2] - hb[0]


class Tabla:
    def __init__(self, parcalar, merkez=(103.0, 128.0), ara=5.0):
        self.key, self.title = "yazilar_x2d", "HOPARLÖR KAPAĞI YAZILARI · 4 ADET · X2D"
        hs = [p.olcu()[1] for p in parcalar]
        y = sum(hs) / 2 + ara * (len(parcalar) - 1) / 2
        self.ofsetler = []
        for h in hs:
            self.ofsetler.append((0.0, y - h / 2))
            y -= h + ara
        self.parcalar = parcalar
        renk = {}
        for p, (dx, dy) in zip(parcalar, self.ofsetler):
            for m, c in p.katilar():
                renk.setdefault(c, []).append(m.translate((dx, dy, 0)))
        ad = {A.BLACK: "siyah taban", YAZI_RENK: "beyaz yazı"}
        self.parts = [(ad[c], m3.Manifold.batch_boolean(ms, m3.OpType.Add), c) for c, ms in sorted(renk.items())]
        self.height = TABAN_H + HARF_H
        self.tower, self.brim = tower_size(n_fil=2, prime=45.0, change_len=10.0, height=self.height)
        b = self.kutu()
        self.instances = [(*merkez, 0)]
        self.tower_xy = (merkez[0] + b[2] + GAP + self.brim, merkez[1] - self.tower / 2)   # kule sağda, ortada
        self.nozzle_map = {A.BLACK: 1, YAZI_RENK: 2}
        self.filament_profiles = {A.BLACK: A.GENERIC_PLA, YAZI_RENK: A.GENERIC_PLA}
        self.object_settings = {"enable_support": "0", "ironing_type": "no ironing"}
        self.project_overrides = {"curr_bed_type": "Textured PEI Plate",
                                  "wipe_tower_x": [f"{self.tower_xy[0]:g}"], "wipe_tower_y": [f"{self.tower_xy[1]:g}"]}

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
        tek = all(len(p.taban.decompose()) == 1 for p in self.parcalar)
        ok = icerde and kule_ok and tek
        return ok, (f"nesne x {box[0]:.0f}..{box[2]:.0f}, y {box[1]:.0f}..{box[3]:.0f} (ortak alanda: {icerde}); kule "
                    f"{self.tower:.0f} mm ({tx:.0f}, {ty:.0f}) sınırda: {kule_ok}; her yazı tek parça: {tek}")


class TekBeyaz:
    """Tek yazı, tek renk beyaz (kullanıcı: "sadece beyaz renk olsun ama çok ince olmasın 3 mm olsun",
    "arka tarafını yapma sadece yazı kalsın"): tabansız, yalnız harfler 3,0 mm; kule yok."""
    KALIN = 3.0

    def __init__(self, parca, merkez=(128.0, 128.0), font=None, key="duygularim_beyaz_3mm", satirlar=None):
        self.key = key
        self.title = "HOPARLÖR YAZISI · " + " / ".join(parca.satirlar).upper() + " · BEYAZ 3 MM · X2D"
        self.parca = parca
        harf = parca.harf
        if font is not None:                                 # bitişik el yazısı: her kelime tek parça
            F = A.Font(font)
            cap = 10.0
            satir = [F.text(t, cap, 0.0, -i * cap * SATIR * 1.45) for i, t in enumerate(parca.satirlar)]
            h = A.union(*satir)
            b, hb = h.bounds(), harf.bounds()
            k = (hb[2] - hb[0]) / (b[2] - b[0])              # Kaushan'lı yazıyla aynı en
            harf = h.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)).scale((k, k))
            if satirlar:                                     # aynı harf boyuyla başka satır düzeni (alt alta)
                h = A.union(*[F.text(t, cap, 0.0, -i * cap * SATIR * 1.45) for i, t in enumerate(satirlar)])
                b = h.bounds()
                harf = h.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)).scale((k, k))
                self.title = "HOPARLÖR YAZISI · " + " / ".join(satirlar).upper() + " · BEYAZ 3 MM · X2D"
        self.harf_kesit = harf
        self.cap = cap * k if font is not None else parca.cap
        m = harf.extrude(self.KALIN)
        self.parts = [("beyaz yazı", m, A.WHITE)]
        self.height = self.KALIN
        self.instances = [(*merkez, 0)]
        self.nozzle_map = {A.WHITE: 1}
        self.filament_profiles = {A.WHITE: A.GENERIC_PLA}
        self.object_settings = {"enable_support": "0", "ironing_type": "no ironing"}
        self.project_overrides = {"curr_bed_type": "Textured PEI Plate", "enable_prime_tower": "0"}

    def solids(self):
        return self.parts


class AltAltaSiyahTaban(Tabla):
    """Bitişik yazı alt alta, arkasında siyah taban (kullanıcı: "arkasına siyah parçayı tekrar koy", toplam 3 mm):
    siyah taban 2,0 mm + beyaz harfler 1,0 mm kabarık. Her satır ayrı parça."""
    TABAN, HARF = 2.0, 1.0

    def __init__(self, harf, satirlar, key, cap=0.0):
        class _P:
            pass
        p = _P()
        p.ad, p.satirlar, p.harf = "Azer Bülbül", satirlar, harf
        # kullanıcı: "yazıları birleştirme, sadece yazıların arkasına gelecek şekilde siyah ekle": taban yalnız
        # harflerin 1,6 mm çevresi; satırlar birbirine bağlanmaz (her satır kendi siyahıyla ayrı parça)
        p.taban = _doldur(harf.offset(TASMA, m3.JoinType.Round))
        p.cap = cap
        p.katilar = lambda: [(p.taban.extrude(self.TABAN), A.BLACK),
                             (p.harf.extrude(self.HARF).translate((0, 0, self.TABAN)), A.WHITE)]
        p.olcu = lambda: Parca.olcu(p)
        super().__init__([p], merkez=(110.0, 128.0))
        self.key = key
        self.title = "DUYGULARIM DARMADAĞIN · ALT ALTA · SİYAH TABAN + BEYAZ · 3 MM · X2D"
        self.height = self.TABAN + self.HARF
        self.tower, self.brim = tower_size(n_fil=2, prime=45.0, change_len=10.0, height=self.height)
        b = self.kutu()
        x, y, _ = self.instances[0]
        self.tower_xy = (x + b[2] + GAP + self.brim, y - self.tower / 2)
        self.project_overrides["wipe_tower_x"] = [f"{self.tower_xy[0]:g}"]
        self.project_overrides["wipe_tower_y"] = [f"{self.tower_xy[1]:g}"]

    def kontrol(self):
        ok, msg = super().kontrol()
        p = self.parcalar[0]
        n = len(p.taban.decompose())
        satir_ok = n == len(p.satirlar)                      # her satır tek parça, satırlar ayrı
        harf_ok = all(len((h ^ p.taban).decompose()) and (h - p.taban).area() < 1e-3 for h in p.harf.decompose())
        msg = msg.split("; her yazı")[0] + f"; siyah parça {n} (satır {len(p.satirlar)}), harfler siyahın üstünde: {harf_ok}"
        return ok or (satir_ok and harf_ok and "ortak alanda: True" in msg and "sınırda: True" in msg), msg


def onizleme(t, path):
    W, Hh = 1600, 960
    cv = Image.new("RGB", (W, Hh), (236, 239, 244))
    dr = ImageDraw.Draw(cv)
    dr.text((40, 26), t.title, font=K.fnt(34), fill=(24, 26, 30))
    satir = [f"{p.ad}: {' / '.join(p.satirlar)} · {p.olcu()[0]:.0f} × {p.olcu()[1]:.0f} mm, harf {p.cap:.1f} mm"
             for p in t.parcalar]
    for i, s in enumerate(satir):
        dr.text((40, 78 + 28 * i), s, font=K.fnt(20), fill=(80, 84, 94))
    x, y, _ = t.instances[0]
    tx, ty = t.tower_xy
    kule = m3.Manifold.cube((t.tower, t.tower, t.height)).translate((tx - x, ty - y, 0))
    tabla = m3.Manifold.cube((256, 256, 0.4)).translate((-x, -y, -0.4))
    ps = [(*A.mesh_arrays(m), A.SHOW[c]) for _, m, c in t.parts]
    ust = render(ps + [(*A.mesh_arrays(kule), (175, 178, 186)), (*A.mesh_arrays(tabla), (214, 217, 224))], 900,
                 rotation(0, 0), margin=0.02, flat=0.75)
    per = render(ps, 1000, rotation(-25, -50), margin=0.04)
    for k, (lab, im) in enumerate((("TABLA (ÜSTTEN, 256 × 256 mm, kule gri)", ust), ("PERSPEKTİF", per))):
        box = (40 + k * 780, 210, 40 + k * 780 + 740, 930)
        K.panel(dr, box)
        K.paste_center(cv, A.fit_into(im, 700, 660), (box[0], box[1] + 36, box[2], box[3]))
        dr.text((box[0] + 22, box[1] + 14), lab, font=K.fnt(17), fill=(120, 124, 134))
    cv.save(path)


KULLANICI_3MF = os.path.join(os.path.dirname(__file__), "..", "hoparlor_kapagi", "sarki_sozleri", "foto",
                             "portreler_4lu.3mf")
# kullanıcının 3MF'inde (2×2) hangi karede kim var: (sütun, satır), üstten bakış
KARE = {"Bergen": (0, 0), "Azer Bülbül": (1, 0), "Yıldız Tilbe": (0, 1), "Müslüm Gürses": (1, 1)}
_KARELER = {}


def _kullanici_kareleri(S):
    """Kullanıcının 4'lü portre 3MF'i: siyah ve beyaz parçanın üstten görünüşü, 4 kareye bölünmüş (RGBA, S px/mm)."""
    if S in _KARELER:
        return _KARELER[S]
    import zipfile
    if not os.path.exists(KULLANICI_3MF):
        return None
    with zipfile.ZipFile(KULLANICI_3MF) as z:
        veri = z.read("3D/Objects/object_1.model")
    V_ = re.compile(rb'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"')
    T_ = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"')
    bas = [(m.start(), int(m.group(1))) for m in re.finditer(rb'<object id="(\d+)"', veri)] + [(len(veri), None)]
    Q = 10                                                   # işleme çözünürlüğü (px/mm)
    parcalar = []
    for (s0, _), (s1, _) in sorted(zip(bas[:-1], bas[1:]), key=lambda q: q[0][1]):   # id sırası: 1 siyah, 2 beyaz
        V = np.array(V_.findall(veri[s0:s1]), float)
        F = np.array(T_.findall(veri[s0:s1]), int)
        if len(V) and len(F):
            parcalar.append((V, F))
    allv = np.vstack([V for V, _ in parcalar])
    x0, y0 = allv[:, 0].min(), allv[:, 1].min()
    w, h = allv[:, 0].max() - x0, allv[:, 1].max() - y0
    N = (int(w * Q) + 2, int(h * Q) + 2)
    ust = []
    for V, F in parcalar:                                    # her parçanın üst yüzü yüksekliği (üstten, mm)
        t = V[F]
        z = t[:, :, 2].mean(1)
        m = Image.new("I", N, 0)
        d = ImageDraw.Draw(m)
        for i in np.argsort(z):
            d.polygon([((p[0] - x0) * Q, (y0 + h - p[1]) * Q) for p in t[i]], fill=int(z[i] * 1000) + 1)
        ust.append(np.asarray(m) / 1000.0)
    # siyah parça (id 1): tam boy çerçeve + 0,6 mm çizgiler; beyaz parça (id 2) zemin
    rgba = np.zeros((N[1], N[0], 4), np.uint8)
    rgba[ust[1] > 0] = (246, 246, 242, 255)
    siyah = ust[0] > 0
    if GOLGE_MM:                                             # kırmızı gölge: siyahın kaydırılmış kopyası, yalnız beyaz üstünde
        dx, dy = int(round(GOLGE_MM[0] * Q)), int(round(GOLGE_MM[1] * Q))
        g = np.zeros_like(siyah)
        cizgi = siyah & (ust[0] < 0.8 * ust[0].max())          # çerçeve (tam boy) gölge vermez
        g[dy:, dx:] = cizgi[:-dy or None, :-dx or None]
        rgba[g & (ust[1] > 0) & ~siyah] = (*GOLGE_RENK, 255)
    rgba[siyah] = (*PORTRE_CIZGI, 255)
    if CERCEVE_KIRMIZI:
        rgba[ust[0] > 0.8 * ust[0].max()] = (*KIRMIZI, 255)   # tam boy siyah = çerçeve
    im = Image.fromarray(rgba)
    k = {}
    for ad, (i, j) in KARE.items():
        kare = im.crop((int(i * N[0] / 2), int(j * N[1] / 2), int((i + 1) * N[0] / 2), int((j + 1) * N[1] / 2)))
        kare = kare.crop(kare.getbbox())
        if DETAY_ACIK:
            kare = portre_detay(kare, PORTRE_DETAY.get(ad, ()), Q)
        k[ad] = kare.resize((round(kare.width * S / Q), round(kare.height * S / Q)), Image.LANCZOS)
    _KARELER[S] = k
    return k


# portrelerin içine kırmızı detaylar (kare içi koordinat, mm; sol üstten): dudak = o noktadaki siyah leke kırmızı;
# nota/kalp yalnız beyaz zemin üstüne düşer (siyah çizgiler bozulmaz)
DETAY_ACIK = False   # kullanıcı kırmızı detayları istemedi
PORTRE_DETAY = {
    "Bergen": [("dudak", (32, 31.5)), ("nota", "\u266a", (50, 6), 8)],
    "Azer Bülbül": [("nota", "\u266b", (8, 17), 11), ("nota", "\u266a", (49.5, 18), 9), ("kalp", (8, 30), 3.5)],
    "Yıldız Tilbe": [("dudak", (27.5, 22.5)), ("nota", "\u266b", (6, 13), 10), ("nota", "\u266a", (49, 13), 9),
                     ("kalp", (5, 29), 3.2)],
    "Müslüm Gürses": [("nota", "\u266b", (6, 9), 9), ("kalp", (50, 8), 3.2)],
}


def portre_detay(kare, detaylar, Q):
    """Kullanıcının portre karesine kırmızı detaylar ekler (RGBA, Q px/mm)."""
    import cv2
    a = np.array(kare)
    beyaz = (a[..., 0] > 200) & (a[..., 3] > 0)
    siyah = (a[..., 0] < 60) & (a[..., 3] > 0)
    kirmizi = np.zeros(beyaz.shape, bool)
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for d in detaylar:
        if d[0] == "dudak":
            n, lbl = cv2.connectedComponents(siyah.astype(np.uint8))
            x, y = int(d[1][0] * Q), int(d[1][1] * Q)
            yak = lbl[max(0, y - 15):y + 15, max(0, x - 15):x + 15]
            ids = [v for v in np.unique(yak) if v]
            for v in ids:
                if (lbl == v).sum() < (12 * Q) ** 2 * 0.5:          # küçük leke ise (yüz hattına bağlı değil)
                    kirmizi |= lbl == v
            continue
        m = Image.new("L", kare.size, 0)
        dr = ImageDraw.Draw(m)
        if d[0] == "kalp":
            dr.polygon(kalp(d[1][0] * Q, d[1][1] * Q, d[2] * Q), fill=255)
        else:
            dr.text((d[2][0] * Q, d[2][1] * Q), d[1], font=ImageFont.truetype(font, int(d[3] * Q * 1.25)),
                    fill=255, anchor="mm")
        kirmizi |= (np.asarray(m) > 127) & beyaz
    a[kirmizi] = (*KIRMIZI, 255)
    return Image.fromarray(a)


def portre_resmi(ad, S, boy=60.0):
    """Portre parçasının üstten görünüşü (RGBA, S piksel/mm). Kullanıcının 4'lü portre 3MF'i varsa ondan."""
    k = _kullanici_kareleri(S)
    if k and ad in k:
        im = k[ad]
        return im.resize((round(boy * S), round(boy * S * im.height / im.width)), Image.LANCZOS)
    import cv2
    import hoparlor_portre as P
    anahtar = {isim: a for a, isim in P.PORTRELER}.get(ad)
    if anahtar is None or not os.path.exists(os.path.join(P.FOTO, anahtar + ".png")):
        return None
    lbl, ren = P.portre(anahtar, boy)
    k = S * P.PX_MM
    pad = int(2 / P.PX_MM)
    lbl = np.pad(lbl, pad, constant_values=-1)
    taban = cv2.dilate((lbl >= 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    rgba = np.zeros(lbl.shape + (4,), np.uint8)
    rgba[taban > 0] = (24, 24, 27, 255)
    for i, cc in enumerate(ren):
        rgba[lbl == i] = (*P.PALET[cc], 255)
    im = Image.fromarray(rgba)
    return im.resize((int(im.width * k), int(im.height * k)), Image.NEAREST)


KIRMIZI_DETAY = False    # kapakta (portre dışında) kırmızı süsler: iç halka, notalar, kalp — kullanıcı portrelerin içine istedi


def kalp(cx, cy, boy):
    """Kalp çokgeni (piksel), boy = yükseklik."""
    import math
    k = boy / 17.0
    return [(cx + 16 * math.sin(t) ** 3 * k,
             cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * k - 1.5 * k)
            for t in np.linspace(0, 2 * np.pi, 80)]


def kirmizi_detay(im, c, R, S, ust, ph, yh):
    """Kırmızı süsler (ayrı yapıştırılan kırmızı parçalar): iç halka, portrenin iki yanında nota, yazının altında kalp."""
    r1 = R - 1.0 * S                                         # iç halka: mavi LED'in hemen içi, 2 mm
    nota = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(22 * S))
    py = ust + ph * S / 2                                    # portrenin ortası
    alt = ust + (ph + ARA + yh) * S                          # grubun altı
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([c - r1, c - r1, c + r1, c + r1], outline=255, width=int(2 * S))
    for x, ch in ((c - (PORTRE_MM / 2 + 14) * S, "\u266b"), (c + (PORTRE_MM / 2 + 14) * S, "\u266a")):
        d.text((x, py), ch, font=nota, fill=255, anchor="mm")
    d.polygon(kalp(c, alt + (R - 3 * S - (alt - c)) * 0.45, 9 * S), fill=255)
    im.paste((0, 0, 0), (3, 5), m.filter(ImageFilter.GaussianBlur(5)).point(lambda q: q * 0.5))
    im.paste(KIRMIZI, (0, 0), m)


def kapakta(parcalar, path, D=KAPAK_D, S=5):
    """Her yazı kapak üstünde (kapak görünüm içindir, basılmaz): siyah petek kapak, mavi LED, portre yeri."""
    import math
    out = []
    for p in parcalar:
        W = int(D * S + 80)
        im = Image.new("RGB", (W, W), (58, 44, 34))
        d = ImageDraw.Draw(im)
        c, R = W / 2, D * S / 2
        d.ellipse([c - R - 10, c - R - 10, c + R + 10, c + R + 10], fill=(70, 80, 255))
        d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 16))
        hx = 9 * S
        for j in range(-12, 13):
            for i in range(-12, 13):
                x0 = c + i * hx * 1.75 + (j % 2) * hx * 0.875
                y0 = c + j * hx * 1.52
                if math.hypot(x0 - c, y0 - c) < R - 7 * S:
                    d.polygon([(x0 + hx * 0.78 * math.cos(math.radians(60 * k + 30)),
                                y0 + hx * 0.78 * math.sin(math.radians(60 * k + 30))) for k in range(6)],
                              fill=(52, 40, 32))
        pr = portre_resmi(p.ad, S, PORTRE_MM)
        _, y0, _, y1 = p.taban.bounds()
        yh = y1 - y0                                         # yazı tabanının yüksekliği (mm)
        ph = pr.height / S if pr is not None else 0
        ust = c - (ph + ARA * (pr is not None) + yh) * S / 2   # portre + yazı birlikte kapakta ortalı
        if pr is not None:                                   # portre gölgeli
            px, py = int(c - pr.width / 2), int(ust)
            sh = pr.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda q: q * 0.6)
            im.paste((0, 0, 0), (px + 4, py + 6), sh)
            im.paste(pr, (px, py), pr)
        if KIRMIZI_DETAY:
            kirmizi_detay(im, c, R, S, ust, ph, yh)
        # yazı: taban (siyah) ve harfler (beyaz) gerçek ölçüyle, gölgeli
        oy = ust + (ph + ARA * (pr is not None)) * S + y1 * S

        def ciz(cs, renk, kay=(0, 0)):
            m = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(m)
            for poly in cs.to_polygons():
                q = [(c + kay[0] + u * S, oy + kay[1] - v * S) for u, v in poly]
                md.polygon(q, fill=255 if _alan(poly) > 0 else 0)
            return m
        tm = ciz(p.taban, 0)
        im.paste((0, 0, 0), (0, 0), tm.filter(ImageFilter.GaussianBlur(6)).point(lambda q: q * 0.6))
        im.paste((24, 24, 27), (0, 0), tm)
        im.paste((248, 248, 244), (0, 0), ciz(p.harf, 0))
        out.append(im)
    w = out[0].width
    sheet = Image.new("RGB", (2 * w + 60, 2 * w + 60), (30, 24, 20))
    for i, im in enumerate(out):
        sheet.paste(im, (20 + (i % 2) * (w + 20), 20 + (i // 2) * (w + 20)))
    sheet.thumbnail((1600, 1600))
    sheet.save(path, quality=92)


def main(args):
    os.makedirs(OUT, exist_ok=True)
    parcalar = [Parca(a, s) for a, s in YAZILAR]
    for p in parcalar:
        w, h, hw = p.olcu()
        print(f"{p.ad:14s} {' / '.join(p.satirlar):40s} taban {w:5.1f} × {h:4.1f} mm, yazı {hw:5.1f} mm, "
              f"harf {p.cap:.1f} mm, parça {len(p.taban.decompose())}")
    kapakta(parcalar, os.path.join(OUT, "yazilar_kapakta.jpg"))
    t = Tabla(parcalar)
    onizleme(t, os.path.join(OUT, "yazilar_onizleme.png"))
    ok, msg = t.kontrol()
    print(msg, "->", "TAMAM" if ok else "SORUN")
    if "--tek-beyaz" in args:                                # yalnız "Duygularım Darmadağın" beyaz, 3 mm
        p = next(p for p in parcalar if p.ad == "Azer Bülbül")
        template = zipfile.ZipFile(A.TEMPLATE)
        for t in (TekBeyaz(p), TekBeyaz(p, font="DancingScript-Bold.ttf", key="duygularim_beyaz_3mm_bitisik"),
                  TekBeyaz(p, font="DancingScript-Bold.ttf", key="duygularim_beyaz_3mm_bitisik_alt_alta",
                           satirlar=["Duygularım", "Darmadağın", "Anlayamazsın"])):
            m = t.parts[0][1]
            b = m.bounding_box()
            print(f"{t.key}: {b[3] - b[0]:.1f} × {b[4] - b[1]:.1f} × {b[5] - b[2]:.1f} mm, "
                  f"parça sayısı: {len(m.decompose())}, en küçük: {min(q.volume() for q in m.decompose()):.2f} mm³")
            path, _, _ = A.write_design(t, {n: template.read(n) for n in template.namelist()}, OUT)
            print(os.path.relpath(path, A.ROOT))
        alt = ["Duygularım", "Darmadağın", "Anlayamazsın"]
        tb = TekBeyaz(p, font="DancingScript-Bold.ttf", satirlar=alt)
        t = AltAltaSiyahTaban(tb.harf_kesit, alt, "duygularim_alt_alta_siyah_taban_3mm", tb.cap)
        ok, msg = t.kontrol()
        b = t.kutu()
        print(f"{t.key}: {b[2] - b[0]:.1f} × {b[3] - b[1]:.1f} × {t.height:.1f} mm; {msg} ->", "TAMAM" if ok else "SORUN")
        path, _, _ = A.write_design(t, {n: template.read(n) for n in template.namelist()}, OUT)
        print(os.path.relpath(path, A.ROOT))
        onizleme(t, os.path.join(OUT, "duygularim_alt_alta_siyah_taban_onizleme.png"))
        return
    if "--onizleme" not in args:
        template = zipfile.ZipFile(A.TEMPLATE)
        path, _, _ = A.write_design(t, {n: template.read(n) for n in template.namelist()}, OUT)
        print(os.path.relpath(path, A.ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
