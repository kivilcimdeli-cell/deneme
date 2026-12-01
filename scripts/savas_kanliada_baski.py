"""SAVAŞ KANLIADA – seçilen 22 numara (Künye · antrasit, dikey): baskıya hazır Bambu Lab X2D 3MF.

Müşteri: 22'yi beğendi; logo ve ad ortalansın, ön yüze hafif kabartma, ölçüyü detaylar kaybolmayacak biçimde ayarla;
arkada iki telefon: 0506 101 68 98 ve 0544 664 07 54.

  * Ölçü 40 × 60 mm (katalogda 32 × 48): SK işaretinin pencere ızgarası, çatı ile harfler arası boşluk ve SAVAŞ /
    KANLIADA yazısı 0,4 nozulla net basılsın diye büyütüldü (yeniden çizildi, ölçeklenmedi).
  * Ön yüz: ince beyaz çerçeve, ortada SK işareti ve iki satır SAVAŞ / KANLIADA; deliğin altındaki alanın tam
    ortasında. Hepsi 0,6 mm (3 katman) hafif kabartma.
  * Arka yüz (tablaya bakan): çerçeve ve iki telefon, her biri iki satır büyük rakam, arada çatılı çizgi; logo yok
    (küçük logo baskıda seçilmez). Hepsi beyaz, ilk 3 katmanda gömme (düz, keskin). Tek renk: filament değişimi az.
  * Gövde 3,2 mm antrasit (PLA Basic Dark Gray), kenarlarda 3 katmanlık pah. Beyaz (PLA Basic White) ve kırmızı (Elas
    PLA). Nozullar en az filament değişimi verecek biçimde seçilir. Bambu standart 0,20 mm, Textured PEI.

Çıktı : anahtarlik/savas_kanliada/baski/kunye_x2d.3mf (tek), kunye_x2d_tabla.3mf (dolu tabla, 12 adet),
        onizleme.png, tabla_onizleme.png
Kullanım: python3 scripts/savas_kanliada_baski.py
"""
import os
import sys
import zipfile

import manifold3d as m3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import anahtarlik_kurumsal as P  # noqa: E402
import anahtarlik_kurumsal_kucuk as KK  # noqa: E402
import galeri_isik_anahtarlik as G  # noqa: E402
import savas_kanliada_anahtarlik as S  # noqa: E402

OUT_DIR = os.path.join(S.OUT_DIR, "baski")
W, H = 40.0, 60.0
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


def kunye():
    tag = A.rrect(W, H, 8.5)
    hole = (0.0, H / 2 - 7.6)
    c = S.card("22_kunye", "Künye", "Künye; ince beyaz çerçeve, ortada SK ve SAVAŞ / KANLIADA. Arkada iki telefon.",
               tag, hole, body=S.ANT)
    cerceve = (A.outline(tag, 1.0, inset=2.0) - A.circle(S.HOLE_R + 3.6, *hole)).offset(-0.35, J).offset(0.35, J)
    c.front += [(cerceve, S.WHITE)]
    alan = (-W / 2 + 5.0, -H / 2 + 5.0, W / 2 - 5.0, hole[1] - S.HOLE_R - 4.2)     # deliğin altı, çerçevenin içi
    c.front += G.fit(lambda R: S.stack(R, S.DARK, iki=True), alan)[0]               # kutunun tam ortasında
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
            blok.append((S.rule(-12.0, 12.0, y + cap / 2 - kural / 2 - 0.4), S.WHITE))
            y -= kural
    alan_arka = (-W / 2 + 5.0, -H / 2 + 5.0, W / 2 - 5.0, hole[1] - S.HOLE_R - 4.2)
    c.back += [(cerceve, S.WHITE)] + G.place(blok, 0.0, (alan_arka[1] + alan_arka[3]) / 2)
    c.arka_cap = cap
    return c


def anahtarlik(dolu=False):
    kc = P.Keychain(kunye(), keep_back_colours=True, raise_h=0.6)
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
    if dolu:                                               # 3 sıra × 4 sütun, iki nozulun ortak alanında; kule sağda
        gap = 4.0
        x0 = KK.X_AUX + 2.0
        kc.instances = [(round(x0 + W / 2 + i * (W + gap), 2), round(10.0 + H / 2 + j * (H + gap), 2), 0)
                        for j in range(3) for i in range(4)]
        kc.tower_xy = (x0 + 4 * W + 3 * gap + 6.0, 10.0 + 1.5 * H + gap - 20.0)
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
                      title="SAVAŞ KANLIADA · 22 KÜNYE · ANTRASİT · 40 × 60 mm – BASKIYA HAZIR")
            from PIL import Image, ImageDraw                   # alt satır: dosyadaki nozul ataması
            im = Image.open(yol)
            dr = ImageDraw.Draw(im)
            dr.rectangle((30, 628, im.width - 10, 668), fill=im.getpixel((5, 5)))
            dr.text((40, 634), f"Nozul 1 (ana): antrasit + kırmızı · nozul 2: beyaz · filament değişimi: {degisim} · "
                    f"arka rakam {kc.concept.arka_cap:.0f} mm · destek yok", font=P.K.fnt(20), fill=(60, 64, 72))
            im.save(yol)


if __name__ == "__main__":
    main()
