"""D&K MOBİLYA – seçilen 01 numara (Rozet · siyah): baskıya hazır Bambu Lab X2D 3MF.

Müşteri: 01 rozet siyah, telefon 0534 971 67 76.
  * Ø40 mm (ilk baskı Ø50 idi; kullanıcı: "4'e 4'e düşürelim"), gövde 2,6 mm siyah, ön kabartma 1,0 mm, arka yazı ilk
    3 katmanda gömme; Ø4,4 delik.
  * MOBİLYA ilk baskıda karıştı (kalınlaştırılmış Montserrat: A, B içleri 0,5 mm, İ noktası yapışık). Şimdi harfler
    baskı için çizildi (mobilya()): 5 mm boy, 0,88 mm çizgi, içler ve aralar açık; yan çizgiler yer açmak için kalktı.
  * Logo: en ince çizgi 0,95 mm; dolap bu boyda tek parça (ufak kapaklar kopmasın).
  * Arka yüz: TASARIM VE / UYGULAMA altın 4,2 mm, telefon beyaz, iki satır 6 mm; Bebas Neue.
  * Ayarlar NET_X2D (Arachne, yavaş dış duvar ve üst yüz, ütüleme yok). Siyah gövde ana nozulda.

Çıktı : anahtarlik/dk_mobilya/baski/rozet_siyah_40mm_x2d.3mf (tek), rozet_siyah_40mm_x2d_tabla.3mf (dolu tabla), önizlemeler
Kullanım: python3 scripts/dk_mobilya_baski.py
"""
import math
import os
import sys
import zipfile

import manifold3d as m3
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_kurumsal as P  # noqa: E402
import anahtarlik_kurumsal_kucuk as KK  # noqa: E402
import dk_mobilya_anahtarlik as D  # noqa: E402
import dk_mobilya_logo as L  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402

_altin, _kirmizi = A.COLOURS[A.GOLD], (A.COLOURS[A.RED], A.SHOW[A.RED])
import savas_kanliada_baski as SB  # noqa: E402  (net yazı ayarları)
A.COLOURS[A.RED], A.SHOW[A.RED] = _kirmizi

OUT_DIR = os.path.join(D.OUT_DIR, "baski")
TEL = "0534 971 67 76"
R, DELIK = 20.0, (0.0, 14.4)                             # Ø40 (kullanıcı: "4'e 4'e düşürelim, 5'e 5 olmasın")
KABARTMA = 1.0                                           # ön kabartma (mm)
ARALIK = 4.0                                            # tablada iki rozet arası (mm)
A.SHOW[A.GOLD] = D.GLD
P.COL.update({D.BLK: A.BLACK, D.WHT: A.WHITE, D.GLD: A.GOLD})
J = m3.JoinType.Round


def mobilya(cap=5.0, c=0.88, ara=1.0):
    """MOBİLYA, baskı için çizilmiş harfler: her çizgi c mm, harf içleri ve araları en az ~0,9 mm. Hazır fontu
    kalınlaştırınca A, B içleri 0,5 mm'ye iniyor, İ noktası gövdeye yapışıyordu (ilk baskıda karıştı)."""
    h, k = c / 2, cap - c / 2                              # çizgi ortaları: alt h, üst k

    def ciz(w, *yollar):                                  # uçlar üstte ve altta düz kesilir
        u = A.union(*[A.stroke(y, c) for y in yollar])
        return u ^ A.rect(-1.0, 0.0, w + 1.0, cap), w

    def d_yay(x0, x1, y0, y1, r):                          # B'nin bir karnı
        yay = [(x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)) for a in [math.pi / 2 * (1 - t / 8) for t in range(9)]]
        yay += [(x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)) for a in [-math.pi / 2 * t / 8 for t in range(9)]]
        return [(x0, y1)] + yay + [(x0, y0)]
    w = 4.4
    M = ciz(w, [(h, -1), (h, cap + 1)], [(w - h, -1), (w - h, cap + 1)], [(h + 0.05, k), (w / 2, 1.9), (w - h - 0.05, k)])
    w, n = 3.9, 48
    O = (A.union(A.stroke([(w / 2 + (w / 2 - h) * math.cos(2 * math.pi * t / n), cap / 2 + (cap / 2 - h)
                            * math.sin(2 * math.pi * t / n)) for t in range(n + 1)], c)), w)
    w, o = 3.1, cap * 0.52
    B = ciz(w, [(h, -1), (h, cap + 1)], d_yay(h, w - h - 0.12, o, k, (k - o) / 2 * 0.98),
            d_yay(h, w - h, h, o, (o - h) / 2 * 0.98))
    I = (A.rect(0, 0, c, cap) + A.circle(0.58, h, cap + 0.75 + 0.58), c)
    w = 2.6
    L_ = (A.rect(0, 0, c, cap) + A.rect(0, 0, w, c), w)
    w = 3.9
    e = 0.55                                               # eğik kolun üst / alt kenardaki yarı eni
    Y = ciz(w, [(e - 0.55, cap + 1.0), (w / 2, cap * 0.44), (w - e + 0.55, cap + 1.0)], [(w / 2, cap * 0.44), (w / 2, -1)])
    w = 4.1
    A_ = ciz(w, [(e - 0.33, -1.0), (w / 2, cap - 0.25), (w - e + 0.33, -1.0)], [(1.0, 1.15), (w - 1.0, 1.15)])
    x, out = 0.0, []
    for (q, _), pay in zip((M, O, B, I, L_, Y, A_), (0, -0.05, 0, 0, 0, -0.45, -0.45)):
        b = q.bounds()
        out.append(q.translate((x + pay - b[0], 0.0)))
        x = out[-1].bounds()[2] + ara
    u = A.union(*out)
    b = u.bounds()
    return u.translate((-(b[0] + b[2]) / 2, 0.0))


def rozet():
    c = D.card("rozet_siyah", "Rozet", "Altın halka içinde D&K ve MOBİLYA; arkada telefon.", A.circle(R), DELIK, "sia")
    halka = (A.circle(18.9) - A.circle(18.0)) - A.circle(D.R_ + 2.4, *DELIK)
    halka = L.of(L.of(halka, -0.4), 0.4)
    logo = L.logo(LOGO_H, AYRINTI, cizgi=0.95).translate((0, 8.6 - LOGO_H / 2))
    c.front += [(halka, D.GLD), (logo, D.GLD), (mobilya().translate((0, 8.6 - LOGO_H - 2.1 - 5.0)), D.WHT)]
    f = A.Font("BebasNeue-Regular.ttf")

    def yaz(t, cap, y, kay, ara):
        return f.text(t, cap, 0.0, y - cap / 2, tracking=ara).offset(kay, J)
    c.tel_cap, bc = tc, bc = 6.0, 4.2
    a, b = TEL[:8], TEL[9:]
    y = -2 * bc - 1.4 - 2.0
    blok = [(yaz("TASARIM VE", bc, 0.0, 0.0, 0.55) + yaz("UYGULAMA", bc, -bc - 1.4, 0.0, 0.55), D.GLD),
            (yaz(a, tc, y, -0.04, 0.45), D.WHT), (yaz(b, tc, y - tc - 1.7, -0.04, 0.45), D.WHT)]
    blok = G.place(blok, 0.0, -2.2)
    pay = [round(18.0 - max(math.hypot(x, y) for p in q.to_polygons() for x, y in p), 2) for q, _ in c.front[1:] + blok]
    assert min(pay) >= 0.7, f"yazı halkaya yakın: {pay}"
    c.back += [(halka, D.GLD)] + blok
    return c


LOGO_H, AYRINTI = 11.6, 2


def tabla_dizilis():
    """Yuvarlaklar petek dizilir; kule (Bambu sınırları içinde) en az rozet götüren yere konur."""
    d = 2 * R + ARALIK
    dy = d * math.sqrt(3) / 2
    kule, pay = KK.TOWER, 5.0 + KK.TOWER_BRIM
    x_lo, x_hi = KK.X_AUX + R + 0.5, 256 - R - 1.0
    y_lo, y_hi = R + 2.0, 256 - R - 2.0
    en = None
    lim = 256 - kule - KK.TOWER_MARGIN - KK.TOWER_BRIM
    for ters in (0, 1):
        for sx in range(0, 25, 4):
            for sy in range(0, 20, 4):
                pts, j = [], 0
                while y_lo + sy + j * dy <= y_hi:
                    x = x_lo + sx + (d / 2 if (j + ters) % 2 else 0)
                    while x - d >= x_lo:
                        x -= d
                    while x <= x_hi:
                        pts.append((x, y_lo + sy + j * dy))
                        x += d
                    j += 1
                for tx in range(24, int(lim) + 1, 4):
                    for ty in range(15, int(lim) + 1, 4):
                        k = [(x, y) for x, y in pts
                             if math.hypot(max(tx - x, 0, x - tx - kule), max(ty - y, 0, y - ty - kule)) >= R + pay]
                        if en is None or len(k) > len(en[0]):
                            en = (k, (float(tx), float(ty)))
    return [(round(x, 2), round(y, 2), 0) for x, y in en[0]], en[1]


def anahtarlik(dolu):
    kc = P.Keychain(rozet(), keep_back_colours=True, raise_h=KABARTMA, body_h=2.6)
    kc.key = "rozet_siyah_40mm_x2d" + ("_tabla" if dolu else "")
    kc.title = "DK_MOBILYA_rozet_siyah_40mm" + ("_tabla" if dolu else "")
    grup = kc.colour_changes()[0]
    if grup[A.BLACK] != 1:
        grup = {f: 3 - n for f, n in grup.items()}
    kc.nozzle_map = grup
    kc.filament_profiles = {c: SB.PLA for c in (A.BLACK, A.WHITE, A.GOLD)}
    kc.object_settings = {"enable_support": "0"}
    kc.project_overrides = dict(SB.NET_X2D)
    kc.instances = None
    if dolu:
        kc.instances, kc.tower_xy = tabla_dizilis()
        kc.project_overrides.update(wipe_tower_x=[f"{kc.tower_xy[0]:g}"], wipe_tower_y=[f"{kc.tower_xy[1]:g}"])
    return kc


def tabla_kontrol(kc):
    P_ = kc.instances
    ara = min(math.dist(a[:2], b[:2]) for i, a in enumerate(P_) for b in P_[i + 1:]) - 2 * R
    tx, ty = kc.tower_xy
    t, br, m = KK.TOWER, KK.TOWER_BRIM, KK.TOWER_MARGIN
    kule = min(math.hypot(max(tx - x, 0, x - tx - t), max(ty - y, 0, y - ty - t)) for x, y, _ in P_) - R - br
    icte = all(x - R >= KK.X_AUX and x + R <= 256 and y - R >= 0 and y + R <= 256 for x, y, _ in P_)
    lim = 256 - t - m - br
    izin = m <= tx <= lim and m <= ty <= lim and tx - br >= KK.X_AUX
    ok = icte and izin and ara >= ARALIK - 0.05 and kule >= 4.9
    return (f"tabla: {len(P_)} adet, iki nozulun ortak alanında: {icte}, rozet arası {ara:.1f} mm, kule ({tx:g}, {ty:g}) "
            f"sınırda: {izin}, rozetlere {kule:.1f} mm -> {'TAMAM' if ok else 'SORUN'}")


def yazi_degistir(yol, kutu, yazi, xy, boy):
    im = Image.open(yol)
    dr = ImageDraw.Draw(im)
    dr.rectangle((kutu[0], kutu[1], im.width - 10, kutu[2]), fill=im.getpixel((5, 5)))
    dr.text(xy, yazi, font=P.K.fnt(boy), fill=(60, 64, 72))
    im.save(yol)


def uret(dolu):
    template = zipfile.ZipFile(A.TEMPLATE)
    tfiles = {n: template.read(n) for n in template.namelist()}
    satir = []
    print = lambda *a: satir.append(" ".join(map(str, a)))  # noqa: A001,E731  (iki süreç çıktısı karışmasın)
    kc = anahtarlik(dolu)
    path, _, filaments = A.write_design(kc, tfiles, OUT_DIR)
    parts = kc.solids()
    mans = [m for _, m, _ in parts]
    ortusme = max((mans[i] ^ mans[j]).volume() for i in range(len(mans)) for j in range(i + 1, len(mans)))
    birlesik = m3.Manifold.batch_boolean(mans, m3.OpType.Add)
    _, degisim, yikama = kc.colour_changes(kc.nozzle_map)
    ad = {n: " + ".join(A.COLOUR_NAMES[f] for f in filaments if kc.nozzle_map[f] == n) for n in (1, 2)}
    nozul = f"ana nozul: {ad[1]} · yardımcı nozul: {ad[2]}"
    print(os.path.relpath(path, A.ROOT), "|", nozul)
    print("  " + "  ".join(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}"
                           for k, v in KK.small_checks(kc).items()), f" telefon {kc.concept.tel_cap:.1f} mm")
    print(f"  sağlam: {all(str(m.status()).endswith('NoError') for m in mans)}  örtüşme: {ortusme:.4f} mm³  "
          f"tek gövde: {sum(q.volume() > 1e-3 for q in birlesik.decompose()) == 1}  filament değişimi: {degisim} (~{yikama} mm³)")
    if dolu:
        print("  " + tabla_kontrol(kc))
        KK.TOWER_XY = kc.tower_xy
        yol = os.path.join(OUT_DIR, "tabla_onizleme.png")
        KK.plate_preview(kc, parts, yol)
        yazi_degistir(yol, (30, 56, 88), nozul + " · gri: prime kulesi", (40, 60), 22)
    else:
        yol = os.path.join(OUT_DIR, "onizleme.png")
        P.preview(kc, parts, filaments, yol, title="D&K MOBİLYA · 01 ROZET · SİYAH · 40 × 40 mm – BASKIYA HAZIR")
        yazi_degistir(yol, (30, 628, 668), f"{nozul} · filament değişimi: {degisim} · destek yok", (40, 634), 20)

    return "\n".join(satir)


def main():
    from multiprocessing import Pool
    os.makedirs(OUT_DIR, exist_ok=True)
    with Pool(2) as pool:
        for t in pool.map(uret, (False, True)):
            print(t)


if __name__ == "__main__":
    main()
