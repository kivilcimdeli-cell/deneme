"""SAVAŞ KANLIADA – seçilen 22 numara (Künye · antrasit, dikey): baskıya hazır Bambu Lab X2D 3MF.

Müşteri: 22'yi beğendi; logo ve ad ortalansın, ön yüze hafif kabartma, ölçüyü detaylar kaybolmayacak biçimde ayarla;
arkada iki telefon: 0506 101 68 98 ve 0544 664 07 54.

  * Ölçü 28,75 × 49,5 × 3,8 mm: Fırat Tuygun anahtarlığıyla aynı (gövde 2,6 mm, ön kabartma 1,2 mm, arka gömme
    0,6 mm; müşteri: 36 × 54 × 4,2 çok büyük ve kalındı). Ø4,4 delik üstte, köşe yarıçapı 6 mm.
  * Ön yüz: ince beyaz çerçeve; SK işareti ve altında SAVAŞ / KANLIADA (Bebas Neue, iç ene sığan en büyük boy,
    ~4,5 mm: ilk baskıda Poppins 2,9 mm okunmuyordu). Harfler dıştan 0,13 mm kalın (çizgi ~1 mm, içler aynı),
    aralar en az 0,6 mm; pencere tek parça ve çatıya bağlı (ayrı küçük kareler 1,2 mm kabartmada kopuyordu). İşaret ve yazı birlikte yukarı alınır: deliğin altındaki
    boşluk ile alttaki boşluk eşit (ilk baskıda logo aşağıda kalmıştı). Çatının sol bacağı düz.
  * Arka yüz (tablaya bakan): iki telefon, her biri iki satır büyük rakam (Bebas Neue: dar ama içleri açık, geniş aralık), arada düz
    çizgi; çerçeve ve logo yok (rakamlar büyük kalsın). Beyaz, ilk 3 katmanda gömme. İlk katman ince hat (0,42)
    ve yavaş: rakamlar net (varsayılan 0,5 hat rakam içlerini kapatıp bulanık gösteriyordu).
  * Gövde antrasit (PLA Basic Dark Gray), beyaz (PLA Basic White), kırmızı (Elas PLA). Nozullar en az filament
    değişimi verecek biçimde seçilir. Bambu 0,20 mm Standard + net yazı ayarları (NET_X2D; ütüleme yok), Textured PEI.

Çıktı : anahtarlik/savas_kanliada/baski/kunye_x2d.3mf (tek), kunye_x2d_tabla.3mf (dolu tabla, Fırat'ınki gibi 27 adet),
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
W, H = 28.75, 49.5                                         # Fırat Tuygun kartıyla aynı ayak izi (dikey)
KOSE, DELIK_Y = 6.0, 5.6                                   # köşe yarıçapı; deliğin üst kenardan uzaklığı
C_IC, C_EN = 1.6, 0.8                                      # çerçeve: kenardan içeri, çizgi eni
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
# Net yazı (X2D, 0,20 mm Standard üstüne; ilk baskıda ön yazıların üstü bozuk ve kenarları bulanıktı):
#  * Arachne duvar: ince harf çizgilerini değişken enli duvarla doldurur; classic'te kalan boşluğu zikzak
#    "gap fill" ile dolduruyordu (harf üstündeki bozukluk).
#  * Dış duvar 60, üst yüz 80, boşluk dolgusu 60 mm/s, düşük ivme (Bambu'da 200 mm/s idi); hassas dış duvar.
#  * Üst kabuk 6 katman: 1,2 mm kabartmanın tamamı dolu katman. Ütüleme YOK (müşteri istemiyor).
#  * Duvar üstünden geçmeyen hareket (yüzde ip çekmesi azalır); kademeli dikiş.
#  * Arka yüz rakamları ilk katmanda: ince hat (0,42) ve yavaş ilk katman.
# küçük kabartma katmanları çabuk biter: katman en az 12 s sürsün (profilde 8), plastik soğuyup oturarak basılsın
PLA = dict(A.GENERIC_PLA, slow_down_layer_time="12")
NET_X2D = {
    "wall_generator": "arachne", "precise_outer_wall": "1", "reduce_crossing_wall": "1",
    "outer_wall_speed": ["60", "60", "60", "60"], "outer_wall_acceleration": ["2000", "2000", "1000", "1000"],
    "inner_wall_speed": ["120", "120", "120", "120"], "gap_infill_speed": ["60", "60", "60", "60"],
    "top_surface_speed": ["80", "80", "80", "80"], "top_surface_acceleration": ["1000", "1000", "1000", "1000"],
    "top_shell_layers": "6", "top_shell_thickness": "1.2", "seam_slope_type": "external",
    "ironing_type": "no ironing",
    **{k: KK.NET_YAZI[k] for k in ("initial_layer_line_width", "initial_layer_speed", "initial_layer_infill_speed",
                                   "elefant_foot_compensation", "curr_bed_type")},
}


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
    pencere = A.empty()
    if len(parca) > 1:                                          # pencere: 4 ayrı küçük kare yerine tek parça (beyaz
        wb = A.union(*parca[1:]).bounds()                       # çerçeve + artı, camlar gri). 0,9 mm'lik kareler
        wx, wy = (wb[0] + wb[2]) / 2, (wb[1] + wb[3]) / 2      # 1,2 mm kabartmada tek tek kopuyordu (müşteri)
        t, g = PENCERE
        w = 3 * t + 2 * g
        pencere = A.rect(wx - w / 2, wy - w / 2, wx + w / 2, wy + w / 2)
        for i in (0, 1):
            for j in (0, 1):
                x, y = wx - w / 2 + t + i * (t + g), wy - w / 2 + t + j * (t + g)
                pencere = pencere - A.rect(x, y, x + g, y + g)
    beyaz = A.union(cati, pencere)
    k = (k - beyaz.offset(max(0.7, 0.02 * h), J)).offset(-0.31, J).offset(0.31, J)
    return [(k, kc), (beyaz, bc)]


PENCERE = (0.6, 0.7)                                       # pencere çizgisi ve cam eni (mm)
KALIN = 0.13                                               # ad yazısı dıştan kalınlaştırma (her yanda, mm)


def dis_kalin(cs, d):
    """Harfi yalnız dış kenarından `d` kalınlaştırır; iç boşluklar (A, D, Ş içleri) aynı boyda kalır. Bebas'ın
    0,74–0,8 mm'lik çizgileri ~1,0 mm olur: 1,2 mm kabartmada kopmaz, iki duvarla düzgün basılır."""
    b = cs.bounds()
    kutu = A.rect(b[0] - 1.0, b[1] - 1.0, b[2] + 1.0, b[3] + 1.0)
    icler = [q for q in (kutu - cs).decompose() if q.bounds()[0] > b[0] - 0.5 and q.bounds()[2] < b[2] + 0.5
             and q.bounds()[1] > b[1] - 0.5 and q.bounds()[3] < b[3] + 0.5]
    return cs.offset(d, J) - A.union(*icler) if icler else cs.offset(d, J)


def buyuk_logo(tag, hole, kenar=0.6, delik_payi=2.1, yukari=0.5):
    """Ön yüz: SK işareti ve altında SAVAŞ / KANLIADA. Yazı çerçevenin iç enine sığan en büyük boyda; işaret
    yazının üstünde, çerçeveye `kenar` mm kalana kadar büyük. Sonra ikisi birlikte yukarı kaydırılır: kayabileceği
    yolun `yukari` kadarı (0,5: üstteki ve alttaki boşluk eşit; deliğe `delik_payi` mm kalır). Hepsi yatayda ortalı.
    Yazı Bebas Neue (dar, uzun harf): aynı ene Poppins Bold 2,9 mm, Bebas 4,7 mm sığar; baskıda okunmuyordu
    (müşteri). A'nın içi 0,55 mm (Poppins'te 0,5), D'nin içi 0,75 mm."""
    ic = tag.offset(-(C_IC + C_EN + kenar), J)                   # çerçevenin iç kenarından kenar kadar içeride
    yasak = A.circle(S.HOLE_R + delik_payi, *hole)
    gen = W - 2 * (C_IC + C_EN + kenar) - 0.6
    alt = -H / 2 + C_IC + C_EN + kenar + 1.6                           # çerçevenin yuvarlak köşelerinden uzak
    f = A.Font("BebasNeue-Regular.ttf")
    iz = 0.2                                                    # kalınlaştırmadan sonra harf arası

    def yaz(t, c, en_az=0.6):                                   # harfler arası en az `en_az` mm (K-A gibi çiftler
        harf = sorted(dis_kalin(f.text(t, c, 0.0, 0.0, align="c", valign="m", tracking=iz + 2 * KALIN),
                                KALIN).decompose(), key=lambda q: q.bounds()[0])     # yaklaşmasın: baskıda yapışır)
        out, kay = [harf[0]], 0.0
        for onceki, h in zip(harf, harf[1:]):
            lo, hi = 0.0, 3.0
            for _ in range(16):
                m = (lo + hi) / 2
                lo, hi = (lo, m) if not (onceki.offset(m / 2, J) ^ h.offset(m / 2, J)).is_empty() else (m, hi)
            kay += max(0.0, en_az - lo)
            out.append(h.translate((kay, 0.0)))
        u = A.union(*out)
        b = u.bounds()
        return u.translate((-(b[0] + b[2]) / 2, 0.0))

    c = f.fit_cap("KANLIADA", 8.0, gen - 2 * KALIN, iz + 2 * KALIN)
    for _ in range(5):                                          # aralık açılınca ene yeniden sığdır
        b = yaz("KANLIADA", c).bounds()
        c *= min(1.0, gen / (b[2] - b[0]))
    a1, a2 = yaz("SAVAŞ", c), yaz("KANLIADA", c)
    a2 = a2.translate((0.0, alt - a2.bounds()[1]))
    a1 = a1.translate((0.0, a2.bounds()[3] + 0.3 * c - a1.bounds()[1]))
    taban = a1.bounds()[3] + max(1.2, 0.3 * c)                  # işaretin alt sınırı

    def isaret(h, dy=0.0):
        it = duz_cati(S.sk_mark(h, 0.0, 0.0, S.DARK), h)
        b = A.union(*[cs for cs, _ in it]).bounds()
        it = [(cs.translate((-(b[0] + b[2]) / 2, taban + dy - b[1])), col) for cs, col in it]
        u = A.union(*[cs for cs, _ in it])
        return it if (u - ic).area() < 1e-3 and (u ^ yasak).area() < 1e-3 else None

    lo, hi = 6.0, 40.0
    for _ in range(24):                                         # sığan en büyük işaret (yazının hemen üstünde)
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if isaret(mid) else (lo, mid)
    h = lo
    lo, hi = 0.0, 20.0
    for _ in range(20):                                         # işaret ve yazı en fazla ne kadar yukarı kayar
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if isaret(h, mid) else (lo, mid)
    dy = yukari * lo
    adlar = [(a1.translate((0.0, dy)), S.DARK["ad"]), (a2.translate((0.0, dy)), S.DARK["ad"])]
    return isaret(h, dy) + adlar


def kunye():
    tag = A.rrect(W, H, KOSE)
    hole = (0.0, H / 2 - DELIK_Y)
    c = S.card("22_kunye", "Künye", "Künye; ince beyaz çerçeve, ortada SK ve SAVAŞ / KANLIADA. Arkada iki telefon.",
               tag, hole, body=S.ANT)
    cerceve = (A.outline(tag, C_EN, inset=C_IC) - A.circle(S.HOLE_R + 2.9, *hole)).offset(-0.3, J).offset(0.3, J)
    c.front += [(cerceve, S.WHITE)]
    c.front += buyuk_logo(tag, hole)
    # arka yüz (arkadan bakınca okunur hâli): yalnız iki telefon, her biri iki satır (büyük rakam), arada düz çizgi.
    # Logo yok: bu boyda arkadaki küçük logo baskıda seçilmez (müşteri).
    f = A.Font("BebasNeue-Regular.ttf")                   # dar, kalın, içleri açık rakam (Oswald Bold içleri 0,5 mm: baskıda kapanıyordu)
    satir = [t.rsplit(" ", 2) for t in TELEFON]                                  # "0506 101" / "68 98"
    satir = [(a_, b_ + " " + c_) for a_, b_, c_ in satir]
    gen = W - 4.4                                          # kenardan 2,2 mm içeride
    cap = min(7.0, min(f.fit_cap(t, 7.0, gen, 0.45) for ab in satir for t in ab))
    yaz = lambda t, y: f.text(t, cap, 0.0, y, align="c", valign="m", tracking=0.45).offset(-0.05, J)  # noqa: E731
    # 0,05 mm incelt: rakam içleri ~0,9 mm, çizgi ~1,0 mm (0,42 hatla iki tur duvar) -> ilk katmanda kapanmaz
    ara, kural = 0.55 * cap, 2.4 * cap / 2 + 1.6                                  # satır arası, çizgi payı
    blok, y = [], 0.0
    for k, (ust, alt_) in enumerate(satir):
        blok += [(yaz(ust, y), S.WHITE), (yaz(alt_, y - cap - ara), S.WHITE)]
        y -= 2 * cap + ara
        if k == 0:
            yc = y + cap / 2 - kural / 2 - 0.4                                  # düz çizgi (çatısız)
            blok.append((A.rect(-(W / 2 - 7.0), yc - 0.4, W / 2 - 7.0, yc + 0.4), S.WHITE))
            y -= kural
    alan_arka = (-W / 2 + 2.2, -H / 2 + 2.5, W / 2 - 2.2, hole[1] - S.HOLE_R - 2.0)
    c.back += G.place(blok, 0.0, (alan_arka[1] + alan_arka[3]) / 2)        # arkada çerçeve yok: rakamlar büyük
    c.arka_cap = cap
    return c


def anahtarlik(dolu=False):
    kc = P.Keychain(kunye(), keep_back_colours=True, raise_h=1.2, body_h=2.6)   # Fırat Tuygun ile aynı
    kc.key = "kunye_x2d" + ("_tabla" if dolu else "")
    kc.title = "SAVAS_KANLIADA_kunye" + ("_tabla" if dolu else "")
    grup = kc.colour_changes()[0]                          # en az değişimli nozul gruplaması
    if grup[ANT] != 1:                                     # gövde (antrasit) ana nozulda: yardımcı Bowden ipliklenir
        grup = {f: 3 - n for f, n in grup.items()}
    kc.nozzle_map = grup
    kc.filament_profiles = {c: PLA for c in (ANT, A.WHITE, A.RED)}
    kc.object_settings = {"enable_support": "0"}
    kc.project_overrides = dict(NET_X2D)
    kc.instances = None
    if dolu:                                               # Fırat Tuygun tablasıyla aynı diziliş (27 adet):
        # onun kartı yatık, bizimki dik: açılar 90° kaydırılır (onun 90° dik kartı bizde 0°)
        kc.instances = [(x, y, 0 if a == 90 else 90) for x, y, a in KK.PLATE]
        kc.tower_xy = KK.TOWER_XY
        kc.project_overrides = dict(KK.TABLA, **NET_X2D)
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
                      title="SAVAŞ KANLIADA · 22 KÜNYE · ANTRASİT · 28,75 × 49,5 mm – BASKIYA HAZIR")
            from PIL import Image, ImageDraw                   # alt satır: dosyadaki nozul ataması
            im = Image.open(yol)
            dr = ImageDraw.Draw(im)
            dr.rectangle((30, 628, im.width - 10, 668), fill=im.getpixel((5, 5)))
            dr.text((40, 634), f"Nozul 1 (ana): antrasit + kırmızı · nozul 2: beyaz · filament değişimi: {degisim} · "
                    f"arka rakam {kc.concept.arka_cap:.0f} mm · destek yok", font=P.K.fnt(20), fill=(60, 64, 72))
            im.save(yol)


if __name__ == "__main__":
    main()
