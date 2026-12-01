"""SAVAŞ KANLIADA – seçilen 22 numara (Künye · antrasit, dikey): baskıya hazır Bambu Lab X2D 3MF.

Müşteri: 22'yi beğendi; logo ve ad ortalansın, ön yüze hafif kabartma, ölçüyü detaylar kaybolmayacak biçimde ayarla;
arkada iki telefon: 0506 101 68 98 ve 0544 664 07 54.

  * Ölçü 36 × 54 mm (katalogda 32 × 48; ilk baskı dosyası 40 × 60 idi, müşteri bir tık küçülttü): SK işaretinin pencere ızgarası, çatı ile harfler arası boşluk ve SAVAŞ /
    KANLIADA yazısı 0,4 nozulla net basılsın diye büyütüldü (yeniden çizildi, ölçeklenmedi).
  * Ön yüz: ince beyaz çerçeve; altta SAVAŞ / KANLIADA (Poppins Bold, sık harf aralığı: A, D, Ş içleri açık) iç ene sığan en büyük
    boyda; çatının sol bacağı düz (logodan kalan uç basamağı yok); üstte SK işareti çerçeveye 1 mm,
    deliğe 2,6 mm kalana kadar büyütülür (çatının tepesi sağda: deliğin yanındaki boşluk kullanılır), yatayda
    ortalı. Hepsi 1,0 mm (5 katman) kabartma.
  * Arka yüz (tablaya bakan): çerçeve ve iki telefon, her biri iki satır büyük rakam, arada düz çizgi; logo yok
    (küçük logo baskıda seçilmez). Hepsi beyaz, ilk 3 katmanda gömme (düz, keskin). Tek renk: filament değişimi az.
  * Gövde 3,2 mm antrasit (PLA Basic Dark Gray), kenarlarda 3 katmanlık pah. Beyaz (PLA Basic White) ve kırmızı (Elas
    PLA). Nozullar en az filament değişimi verecek biçimde seçilir. Bambu standart 0,20 mm, Textured PEI.

Çıktı : anahtarlik/savas_kanliada/baski/kunye_x2d.3mf (tek), kunye_x2d_tabla.3mf (dolu tabla, 22 adet),
        onizleme.png, tabla_onizleme.png
Kullanım: python3 scripts/savas_kanliada_baski.py
"""
import os
import sys
import zipfile

import manifold3d as m3
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_kurumsal as P  # noqa: E402
import anahtarlik_kurumsal_kucuk as KK  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
import savas_kanliada_anahtarlik as S  # noqa: E402

OUT_DIR = os.path.join(S.OUT_DIR, "baski")
W, H = 36.0, 54.0
TELEFON = ("0506 101 68 98", "0544 664 07 54")
ANT = 10                                                   # renk kimliği: antrasit
A.COLOURS[ANT] = "#545454"                                 # Bambu PLA Basic Dark Gray
A.COLOUR_NAMES[ANT] = "antrasit"
A.SHOW[ANT] = S.ANT
A.COLOURS[A.RED] = "#E8101A"                               # Elas kırmızı (canlı)
A.SHOW[A.RED] = S.RED
for _row in A.FLUSH:                                       # yıkama hacimleri: antrasit siyah gibi
    _row.extend([0] * (ANT - len(_row)))
A.FLUSH.extend([[0] * ANT for _ in range(ANT - len(A.FLUSH))])
for _i in range(ANT):
    A.FLUSH[ANT - 1][_i] = A.FLUSH[A.BLACK - 1][_i] if _i < 7 else 150
    A.FLUSH[_i][ANT - 1] = A.FLUSH[_i][A.BLACK - 1] if _i < 7 else 150
A.FLUSH[ANT - 1][ANT - 1] = 0
P.COL.update({S.ANT: ANT, S.WHITE: A.WHITE, S.RED: A.RED})
J = m3.JoinType.Round


def duz_cati(items, h):
    """Çatının sol alt ucundaki basamak (logodan çizerken kalan) düzeltilir: çatı açılıp kapanır (küçük çıkıntı ve
    girintiler gider), pencere aynı kalır; kırmızı harfler yeni çatıdan aynı boşlukla yeniden kesilir."""
    (k, kc), (b, bc) = items
    parca = sorted(b.decompose(), key=lambda q: -q.area())
    cati = parca[0]
    P_ = np.vstack([np.asarray(q) for q in cati.to_polygons()])
    tepe_x = P_[P_[:, 1].argmax(), 0]                           # çatının tepesi
    b_ = cati.bounds()
    sol = A.rect(b_[0] - 1.0, b_[1] - 1.0, tepe_x - 0.6, b_[3] + 1.0)
    cati = cati + ((cati ^ sol).hull() ^ sol)                 # sol bacak düz bant: uçtaki basamak dolar
    r = max(0.35, 0.018 * h)
    cati = cati.offset(r, J).offset(-2 * r, J).offset(r, J)
    beyaz = A.union(cati, *parca[1:])
    k = (k - beyaz.offset(max(0.7, 0.02 * h), J)).offset(-0.31, J).offset(0.31, J)
    return [(k, kc), (beyaz, bc)]


def buyuk_logo(tag, hole, kenar=1.0, delik_payi=2.6):
    """Ön yüz: altta SAVAŞ / KANLIADA çerçevenin iç enine sığan en büyük boyda; üstte SK işareti, kalan boşluğa
    (deliğe `delik_payi`, çerçeveye `kenar` mm kalana kadar) sığan en büyük boyda. Çatının tepesi sağda olduğundan
    işaret deliğin yanlarına kadar çıkar. Hepsi yatayda ortalı."""
    ic = tag.offset(-(2.0 + 1.0 + kenar), J)                   # çerçevenin iç kenarından kenar kadar içeride
    yasak = A.circle(S.HOLE_R + delik_payi, *hole)
    gen = W - 2 * (3.0 + kenar) - 0.6
    alt = -H / 2 + 3.0 + kenar + 2.0                           # çerçevenin yuvarlak köşelerinden uzak
    f = A.Font("Poppins-Bold.ttf")                          # A, D, Ş içleri açık kalsın (ExtraBold + kalınlaştırmada
    iz = 0.12                                               # A'nın içi ~0,2 mm idi; Bold'da ~0,65 mm, çizgi ~0,85)
    c = f.fit_cap("KANLIADA", 6.0, gen, iz)                 # harfler sık (müşteri: birbirine yaklaşsın)
    a1 = f.text("SAVAŞ", c, 0.0, 0.0, align="c", valign="m", tracking=iz)
    a2 = f.text("KANLIADA", c, 0.0, 0.0, align="c", valign="m", tracking=iz)
    a2 = a2.translate((0.0, alt - a2.bounds()[1]))
    a1 = a1.translate((0.0, a2.bounds()[3] + 0.45 * c - a1.bounds()[1]))     # satırlar da yakın
    adlar = [(a1, S.DARK["ad"]), (a2, S.DARK["ad"])]
    taban = a1.bounds()[3] + max(1.0, 0.3 * c)                  # işaretin alt sınırı

    def isaret(h):
        it = duz_cati(S.sk_mark(h, 0.0, 0.0, S.DARK), h)
        b = A.union(*[cs for cs, _ in it]).bounds()
        it = [(cs.translate((-(b[0] + b[2]) / 2, taban - b[1])), col) for cs, col in it]
        u = A.union(*[cs for cs, _ in it])
        return it if (u - ic).area() < 1e-3 and (u ^ yasak).area() < 1e-3 else None

    lo, hi = 6.0, 40.0
    for _ in range(24):                                         # sığan en büyük işaret
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if isaret(mid) else (lo, mid)
    return isaret(lo) + adlar


def kunye():
    tag = A.rrect(W, H, 7.6)
    hole = (0.0, H / 2 - 7.0)
    c = S.card("22_kunye", "Künye", "Künye; ince beyaz çerçeve, ortada SK ve SAVAŞ / KANLIADA. Arkada iki telefon.",
               tag, hole, body=S.ANT)
    cerceve = (A.outline(tag, 1.0, inset=2.0) - A.circle(S.HOLE_R + 3.6, *hole)).offset(-0.35, J).offset(0.35, J)
    c.front += [(cerceve, S.WHITE)]
    c.front += buyuk_logo(tag, hole)
    # arka yüz (arkadan bakınca okunur hâli): yalnız iki telefon, her biri iki satır (büyük rakam), arada çatılı çizgi.
    # Logo yok: bu boyda arkadaki küçük logo baskıda seçilmez (müşteri).
    f = A.Font("Oswald-Bold.ttf")                         # dar ve kalın rakam: aynı enle daha büyük (6 mm)
    satir = [t.rsplit(" ", 2) for t in TELEFON]                                  # "0506 101" / "68 98"
    satir = [(a_, b_ + " " + c_) for a_, b_, c_ in satir]
    gen = W - 8.5
    cap = min(7.0, min(f.fit_cap(t, 7.0, gen, 0.3) for ab in satir for t in ab))
    yaz = lambda t, y: f.text(t, cap, 0.0, y, align="c", valign="m", tracking=0.3)  # noqa: E731
    ara, kural = 0.55 * cap, 2.4 * cap / 2 + 1.6                                  # satır arası, çizgi payı
    blok, y = [], 0.0
    for k, (ust, alt_) in enumerate(satir):
        blok += [(yaz(ust, y), S.WHITE), (yaz(alt_, y - cap - ara), S.WHITE)]
        y -= 2 * cap + ara
        if k == 0:
            yc = y + cap / 2 - kural / 2 - 0.4                                  # düz çizgi (çatısız)
            blok.append((A.rect(-11.0, yc - 0.45, 11.0, yc + 0.45), S.WHITE))
            y -= kural
    alan_arka = (-W / 2 + 5.0, -H / 2 + 5.0, W / 2 - 5.0, hole[1] - S.HOLE_R - 4.2)
    c.back += [(cerceve, S.WHITE)] + G.place(blok, 0.0, (alan_arka[1] + alan_arka[3]) / 2)
    c.arka_cap = cap
    return c


def anahtarlik(dolu=False):
    kc = P.Keychain(kunye(), keep_back_colours=True, raise_h=1.0)
    kc.key = "kunye_x2d" + ("_tabla" if dolu else "")
    kc.title = "SAVAS_KANLIADA_kunye" + ("_tabla" if dolu else "")
    grup = kc.colour_changes()[0]                          # en az değişimli nozul gruplaması
    if grup[ANT] != 1:                                     # gövde (antrasit) ana nozulda: yardımcı Bowden ipliklenir
        grup = {f: 3 - n for f, n in grup.items()}
    kc.nozzle_map = grup
    kc.filament_profiles = {c: A.GENERIC_PLA for c in (ANT, A.WHITE, A.RED)}
    kc.object_settings = {"enable_support": "0"}
    kc.project_overrides = {"curr_bed_type": "Textured PEI Plate"}
    kc.instances = None
    if dolu:                                               # yan yatık (54 × 36), 4 sütun × 6 sıra, aralar 4 mm;
        gap = 4.0                                          # prime kulesi sol arkada 2 yerin yerine
        x0, y0 = KK.X_AUX + 1.0, 2.0
        kc.tower_xy = (x0 + 7.0, y0 + 4 * (W + gap) + 11.0)
        kule = (kc.tower_xy[0] - 5.0, kc.tower_xy[1] - 5.0, kc.tower_xy[0] + KK.TOWER + 5.0,
                kc.tower_xy[1] + KK.TOWER + 5.0)
        yerler = []
        for j in range(6):
            for i in range(4):
                x, y = x0 + H / 2 + i * (H + gap), y0 + W / 2 + j * (W + gap)
                kutu = (x - H / 2, y - W / 2, x + H / 2, y + W / 2)
                if kutu[0] < kule[2] and kutu[2] > kule[0] and kutu[1] < kule[3] and kutu[3] > kule[1]:
                    continue                                           # kulenin yeri
                yerler.append((round(x, 2), round(y, 2), 90))
        kc.instances = yerler
        kc.project_overrides = {"curr_bed_type": "Textured PEI Plate",
                                "wipe_tower_x": [f"{kc.tower_xy[0]:g}"], "wipe_tower_y": [f"{kc.tower_xy[1]:g}"]}
    return kc


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    template = zipfile.ZipFile(A.TEMPLATE)
    tfiles = {n: template.read(n) for n in template.namelist()}
    for dolu in (False, True):
        kc = anahtarlik(dolu)
        path, _, filaments = A.write_design(kc, tfiles, OUT_DIR)
        parts = kc.solids()
        mans = [m for _, m, _ in parts]
        ortusme = max((mans[i] ^ mans[j]).volume() for i in range(len(mans)) for j in range(i + 1, len(mans)))
        birlesik = m3.Manifold.batch_boolean(mans, m3.OpType.Add)
        _, degisim, yikama = kc.colour_changes(kc.nozzle_map)
        print(f"{os.path.relpath(path, A.ROOT)}  {kc.size()[0]:.0f}×{kc.size()[1]:.0f} mm  "
              f"AMS: {', '.join(f'{A.COLOUR_NAMES[f]} (nozul {kc.nozzle_map[f]})' for f in filaments)}"
              + (f"  {len(kc.instances)} adet" if kc.instances else ""))
        print(f"  arka rakam boyu: {kc.concept.arka_cap:.1f} mm")
        print("  " + "  ".join(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}"
                               for k, v in KK.small_checks(kc).items()))
        print(f"  sağlam: {all(str(m.status()).endswith('NoError') for m in mans)}  örtüşme: {ortusme:.4f} mm³  "
              f"tek gövde: {len(birlesik.decompose()) == 1}  filament değişimi: {degisim} (~{yikama} mm³)")
        if dolu:
            KK.TOWER_XY = kc.tower_xy
            print("  " + KK.plate_checks(kc, parts))
            yol = os.path.join(OUT_DIR, "tabla_onizleme.png")
            KK.plate_preview(kc, parts, yol)
            from PIL import Image, ImageDraw                   # alt başlık bu işe göre
            im = Image.open(yol)
            dr = ImageDraw.Draw(im)
            dr.rectangle((30, 58, im.width - 10, 92), fill=im.getpixel((5, 5)))
            dr.text((40, 62), "antrasit + kırmızı: ana nozul · beyaz: yardımcı nozul · gri: prime kulesi (~40 mm)",
                    font=P.K.fnt(22) if hasattr(P, "K") else None, fill=(70, 74, 84))
            im.save(yol)
        else:
            yol = os.path.join(OUT_DIR, "onizleme.png")
            P.preview(kc, parts, filaments, yol,
                      title="SAVAŞ KANLIADA · 22 KÜNYE · ANTRASİT · 36 × 54 mm – BASKIYA HAZIR")
            from PIL import Image, ImageDraw                   # alt satır: dosyadaki nozul ataması
            im = Image.open(yol)
            dr = ImageDraw.Draw(im)
            dr.rectangle((30, 628, im.width - 10, 668), fill=im.getpixel((5, 5)))
            dr.text((40, 634), f"Nozul 1 (ana): antrasit + kırmızı · nozul 2: beyaz · filament değişimi: {degisim} · "
                    f"arka rakam {kc.concept.arka_cap:.0f} mm · destek yok", font=P.K.fnt(20), fill=(60, 64, 72))
            im.save(yol)


if __name__ == "__main__":
    main()
