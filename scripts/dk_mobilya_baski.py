"""D&K MOBİLYA – seçilen 01 numara (Rozet · siyah): baskıya hazır Bambu Lab X2D 3MF.

Müşteri: 01 rozet siyah, telefon 0534 971 67 76.
  * Ø50 mm; gövde 2,6 mm siyah, ön kabartma 1,2 mm, arka yazı ilk 3 katmanda gömme (SAVAŞ KANLIADA ve Fırat Tuygun
    anahtarlıklarında denenmiş yapı); Ø4,4 delik.
  * Ön yüz katalogla aynı düzen; o baskılardan öğrenilenler: en ince çizgi 1,0 mm (0,6-0,9 mm'lik küçük parçalar
    1,2 mm kabartmada kopuyordu), logo 14 -> 15 mm, MOBİLYA 3,8 -> 4,2 mm.
  * Arka yüz: TASARIM VE UYGULAMA altın, telefon beyaz, iki satır 7 mm, slogan 4,7 mm; Bebas Neue (Outfit 3 mm okunmuyordu).
  * Ayarlar NET_X2D (Arachne, yavaş dış duvar ve üst yüz, ütüleme yok). Siyah gövde ana nozulda.

Çıktı : anahtarlik/dk_mobilya/baski/rozet_siyah_x2d.3mf (tek), rozet_siyah_x2d_tabla.3mf (dolu tabla), önizlemeler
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
R, DELIK = 25.0, (0.0, 18.4)
ARALIK = 4.0                                            # tablada iki rozet arası (mm)
A.SHOW[A.GOLD] = D.GLD
P.COL.update({D.BLK: A.BLACK, D.WHT: A.WHITE, D.GLD: A.GOLD})
J = m3.JoinType.Round


def rozet():
    c = D.card("rozet_siyah", "Rozet", "Altın halka içinde D&K ve MOBİLYA; arkada telefon.", A.circle(R), DELIK, "sia")
    halka = (A.circle(23.5) - A.circle(22.5)) - A.circle(D.R_ + 2.6, *DELIK)
    halka = L.of(L.of(halka, -0.4), 0.4)
    it = [(L.logo(15.0, 2, cizgi=1.0), D.GLD)]
    m = D.mobilya(36.0, 0.0, "sia", True, 4.2)
    m = [(s, k) if k != D.GLD else (L.of(s, 0.1), k) for s, k in m]          # yan çizgiler 1,0 mm
    ust = G.bounds(m)[3]
    it += [(s.translate((0, -7.5 - 1.7 - ust)), k) for s, k in m]
    c.front += [(halka, D.GLD)] + G.place(it, 0.0, -1.6)
    f = A.Font("BebasNeue-Regular.ttf")

    def yaz(t, cap, y, kay=-0.05, ara=0.45):               # rakam içleri ilk katmanda kapanmasın diye 0,05 ince
        return f.text(t, cap, 0.0, y - cap / 2, tracking=ara).offset(kay, J)
    c.tel_cap, bc = tc, bc = 7.0, 4.7
    a, b = TEL[:8], TEL[9:]                                 # iki satır büyük rakam: tek satır 4,8 mm kalıyordu
    y = -2 * bc - 1.6 - 1.7
    blok = [(yaz("TASARIM VE", bc, 0.0, 0.0, 0.55) + yaz("UYGULAMA", bc, -bc - 1.6, 0.0, 0.55), D.GLD),
            (A.rect(-7, y - 1.0, 7, y), D.GLD),
            (yaz(a, tc, y - 2.9), D.WHT), (yaz(b, tc, y - 2.9 - tc - 2.2), D.WHT)]
    blok = G.place(blok, 0.0, -2.2)
    assert all((q.offset(1.0, J) ^ halka).is_empty() for q, _ in blok), "arka yazı halkaya değiyor"
    c.back += [(halka, D.GLD)] + blok
    return c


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
    kc = P.Keychain(rozet(), keep_back_colours=True, raise_h=1.2, body_h=2.6)
    kc.key = "rozet_siyah_x2d" + ("_tabla" if dolu else "")
    kc.title = "DK_MOBILYA_rozet_siyah" + ("_tabla" if dolu else "")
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
        P.preview(kc, parts, filaments, yol, title="D&K MOBİLYA · 01 ROZET · SİYAH · Ø50 mm – BASKIYA HAZIR")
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
