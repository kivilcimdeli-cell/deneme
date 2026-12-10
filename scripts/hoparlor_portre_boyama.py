"""Hoparlör kapağı portreleri: "filament boyama" (HueForge tekniği), tamamen 3D baskı.

Kullanıcı: ürünler 3D baskıdan çıkacak; ton ton bölünmüş stencil ve çizgi portre beğenilmedi. Burada siyah tabanın
üstüne kalınlığı değişen BEYAZ katman basılır: beyaz PLA ince olduğunda alttaki siyahı geçirir (gri), kalınlaştıkça
örter (beyaz). Kalınlık fotoğrafın parlaklığından hesaplanır: siyah-beyaz fotoğraf gibi yumuşak geçişler.

  * Plaka: yuvarlatılmış dikdörtgen, siyah taban 0,6 mm; çevresinde 1,6 mm beyaz çerçeve (videodaki portreler gibi
    çerçeveli). Kişi arka plandan ayrılır; arka plan siyah kalır (siyah kapakla bütünleşir).
  * Beyaz katman 0 .. 1,6 mm (0,08 mm katmanla 20 kademe). Görünen parlaklık: siyah + (beyaz − siyah) ·
    (1 − exp(−t / TD)), TD = beyaz PLA'nın geçirgenlik mesafesi (~0,55 mm, Bambu PLA Basic White yaklaşık).
  * Tek filament değişimi (siyah -> beyaz), destek yok. Katman 0,08 mm önerilir.

  python3 scripts/hoparlor_portre_boyama.py           # önizleme: portre_boyama.jpg (kapak üstünde, simülasyon)
  python3 scripts/hoparlor_portre_boyama.py --baski   # portreler_x2d.3mf ve portreler_onizleme.png
"""
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402
import hoparlor_portre as P  # noqa: E402

OUT = P.OUT
PX = 0.2                    # ızgara (mm/piksel)
EN, BOY = 48.0, 60.0        # plaka (mm)
CERCEVE = 2.2               # çerçeve genişliği (mm)
TABAN = 0.6                 # siyah taban (mm)
TMAX = 1.6                  # beyaz en kalın (mm)
KATMAN = 0.08
TD = 0.55                   # beyazın geçirgenlik mesafesi (mm, yaklaşık)
SIYAH, BEYAZ = np.array([22, 22, 24.0]), np.array([246, 246, 240.0])


# saçın tepesi (ekran görüntüsünde y, kenar kırpılmadan önce): arka plan ayırma kıvırcık saçın üstünü kaçırıyor
SAC_UST = {"2_muslum_gurses": 16}
TAMAMLA = False   # fotoğrafın kestiği saçı kubbe ile tamamlama: yapay duruyordu (gri takke); onun yerine kenar siyaha erir
BAS_TAMAMLA = set()   # eski Azer Bülbül fotoğrafı tepeden kesikti (tamamlanıyordu); yeni fotoğrafta baş tam


def bas_tepesi(rgb, maske, fh, big, mb, gb, pad):
    """Fotoğrafın üstten kestiği başa tepe çizer (yerinde değiştirir: big, mb, gb; pad'li koordinat). Kesik hat:
    üstten ilk satır, maskenin en uzun parçası yüz yüksekliğinin %30'undan geniş. Üstüne o genişlikte yarım elips
    (derinlik genişliğin %30'u). Doku: kesik hattın hemen altındaki saç şeridi (yüzün %18'i), satır satır kubbenin
    genişliğine sıkıştırılıp yukarı uzatılır (aynalama yok); tepeye doğru %25 koyulaşır; kenarı yumuşak."""
    H, W = maske.shape
    r0 = None
    for y in range(0, int(0.12 * H)):
        v = np.r_[maske[y].astype(np.int8), 0]
        d = np.diff(np.r_[0, v])
        bas, son = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
        if len(bas):
            i = int(np.argmax(son - bas))
            if son[i] - bas[i] >= 0.3 * fh:
                r0, a0, a1 = y, int(bas[i]), int(son[i])
                break
    if r0 is None:
        return
    # genişlik ve orta: kesik hattın biraz altındaki gerçek baş genişliği (hat üstte daralıyor, topuz gibi duruyordu)
    rr = min(H - 1, r0 + int(0.15 * fh))
    v = np.r_[maske[rr].astype(np.int8), 0]
    d = np.diff(np.r_[0, v])
    bas, son = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    i = int(np.argmax(son - bas))
    a0, a1 = int(bas[i] + 0.04 * (son[i] - bas[i])), int(son[i] - 0.04 * (son[i] - bas[i]))
    L = a1 - a0
    derin = 0.22 * L
    hb = max(6, int(0.18 * fh))
    serit = rgb[r0:r0 + hb, a0:a1].astype(np.float32)
    orta = (a0 + a1) / 2
    kap = np.zeros(mb.shape, np.float32)
    ust = int(np.floor(r0 - derin))
    for y in range(ust, r0 + 1):
        dd = (r0 - y) / derin                               # 0 kesik hat, 1 tepe
        if dd > 1:
            continue
        yari = (L / 2) * math.sqrt(max(0.0, 1 - dd * dd))
        wy = int(round(2 * yari))
        if wy < 2:
            continue
        satir = serit[min(hb - 1, int(dd * (hb - 1)))]
        satir = cv2.resize(satir[None], (wy, 1), interpolation=cv2.INTER_AREA)[0] * (1 - 0.25 * dd)
        x0 = int(round(orta - wy / 2))
        big[y + pad, x0 + pad:x0 + pad + wy] = np.clip(satir, 0, 255).astype(np.uint8)
        kap[y + pad, x0 + pad:x0 + pad + wy] = 1.0
    # kesik hattın altında birkaç satır geçiş (dikiş görünmesin) ve yumuşak kenar
    y0, y1 = ust + pad - 3, r0 + pad + 4
    x0b, x1b = a0 + pad - 6, a1 + pad + 6
    parca = big[y0:y1, x0b:x1b].astype(np.float32)
    big[y0:y1, x0b:x1b] = cv2.GaussianBlur(parca, (0, 0), 0.8).astype(np.uint8)
    kap = cv2.GaussianBlur(kap, (0, 0), 1.2)
    mb[:] = np.maximum(mb, kap)
    gb[:] = np.maximum(gb, (kap > 0.05).astype(np.uint8))


def sac_tamamla(maske, fy, fh, pad):
    """Saç fotoğrafın kenarında (üst, sol, sağ) kesiliyorsa (kullanıcı: "saçları eksik, tamamla") baş ve saçın
    dış hattına bir elips oturtulur; elipsin fotoğraf dışında kalan kısmı (kenardan en çok yüzün %40'ı kadar) saç
    sayılır. Doku: fotoğrafın aynalanmış kenarı. Bu kısım fotoğrafta YOK, tamamlamadır. Döner: pad'li maske (uint8)."""
    H, W = maske.shape
    bas = int(min(H, fy + 0.9 * fh))                 # baş ve saç bölgesi (çene hizasına kadar)
    m = maske[:bas].astype(np.uint8)
    b = max(4, int(min(H, W) * 0.03)) + 2           # ayir() kenar şeridini hep arka plan sayar: şerit + 2 px
    deger = m[:b].any() or m[:, :b].any() or m[:, -b:].any()
    out = np.zeros((H + 2 * pad, W + 2 * pad), np.uint8)
    if not deger:
        return out
    # her kenarda (üst, sol, sağ): şeridin hemen içindeki çizgide maskenin en uzun kesintisiz parçası = kesik hat;
    # üstüne o genişlikte yarım elips (kubbe, derinliği genişliğin %32'si) eklenir
    def en_uzun(v):
        best, cur, s0 = (0, 0, 0), 0, 0
        for i, x in enumerate(np.r_[v, 0]):
            if x:
                if cur == 0:
                    s0 = i
                cur += 1
            else:
                if cur > best[0]:
                    best = (cur, s0, i)
                cur = 0
        return best
    ara = int(0.06 * max(H, W))                     # kesik hat kenardan en çok bu kadar içeride aranır
    for kenar in ("ust", "sol", "sag"):
        bulundu = None
        for d in range(b, b + ara):
            v = m[d] if kenar == "ust" else (m[:, d] if kenar == "sol" else m[:, W - 1 - d])
            L, a0, a1 = en_uzun(v)
            if L >= 0.3 * fh:
                bulundu = (d, L, a0, a1)
                break
        if bulundu is None:
            continue
        d, L, a0, a1 = bulundu
        b_ = d                                      # kubbe bu çizgiden dışarı
        if kenar == "ust":
            m[:d, a0:a1] = 1                        # çizgi ile kenar arası da dolu (aşağıda kubbe ile)
        orta, yari, derin = (a0 + a1) / 2, L / 2, 0.32 * L
        k = np.zeros_like(out)
        if kenar == "ust":
            cv2.ellipse(k, ((orta + pad, b_ + pad), (2 * yari, 2 * derin), 0), 1, -1)
            k[b_ + pad:] = 0
        elif kenar == "sol":
            cv2.ellipse(k, ((b_ + pad, orta + pad), (2 * derin, 2 * yari), 0), 1, -1)
            k[:, b_ + pad:] = 0
        else:
            cv2.ellipse(k, ((W - 1 - b_ + pad, orta + pad), (2 * derin, 2 * yari), 0), 1, -1)
            k[:, :W - 1 - b_ + pad] = 0
        out |= k
    return out


def kirp(ad, en=EN - 2 * CERCEVE, boy=BOY - 2 * CERCEVE, yuz_don=False):
    """Fotoğraftan plaka oranında baş-omuz kadrajı. Başın üstünde pay bırakılır (kullanıcı: "kafa ve saçlar kesik
    görünüyor"): kişinin maskesindeki en üst nokta yüz yüksekliğinin %12'si kadar aşağıda kalır; kadraj fotoğrafın
    dışına taşarsa (üst ve yanlar) orası siyah arka plandır. Alt kenar fotoğrafın içinde kalır (büst gibi kesilir).
    Döner: (rgb, kişi maskesi, fotoğrafın içi (1) / dışı (0))."""
    im = Image.open(os.path.join(P.FOTO, ad + ".png")).convert("RGB")
    w, h = im.size
    rgb = np.asarray(im.crop((3, 3, w - 3, h - 3)))
    fx, fy, fw, fh = P.YUZ.get(ad) or P.yuz_bul(rgb)
    alfa = P.alfa(rgb)                              # yumuşak maske (saç telleri; pymatting)
    rgb = P.on_plan(rgb, alfa)                       # arka plan rengi saçtan arındırılır (hale olmasın)
    maske = alfa > 0.5
    H_, W_ = rgb.shape[:2]
    sut = maske[:, max(0, int(fx)):int(fx + fw)]
    ust = int(np.argmax(sut.any(1))) if sut.any() else int(fy - 0.5 * fh)
    oran = en / boy
    ust = min(ust, SAC_UST.get(ad, ust))
    y0 = ust - 0.2 * fh                             # başın üstünde pay
    y1 = min(H_, fy + 2.0 * fh)                     # göğüs hizası (fotoğraf daha kısaysa alt kenarı)
    ph = y1 - y0
    pw = ph * oran
    cx = fx + fw / 2
    x0 = cx - pw / 2
    y0, x0, ph, pw = int(round(y0)), int(round(x0)), int(round(ph)), int(round(pw))
    pad = 400
    # fotoğraf dışı siyah; tamamlanan saç (kapak) komşu saçtan inpaint ile dolar
    big = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0))
    mb = cv2.copyMakeBorder(alfa.astype(np.float32), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    gb = cv2.copyMakeBorder(np.ones((H_, W_), np.uint8), pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    kapak = sac_tamamla(maske, fy, fh, pad) if TAMAMLA else np.zeros_like(gb)
    mb = np.maximum(mb, kapak.astype(np.float32))
    if kapak.any():                                 # tamamlanan saç: komşu saçtan yumuşak dolgu (aynalama çizgi yapıyordu)
        ys, xs = np.nonzero(kapak)
        y0k, y1k = max(0, ys.min() - 40), ys.max() + 40
        x0k, x1k = max(0, xs.min() - 40), xs.max() + 40
        parca = np.ascontiguousarray(big[y0k:y1k, x0k:x1k])
        bos = ((gb[y0k:y1k, x0k:x1k] == 0) | (kapak[y0k:y1k, x0k:x1k] > 0)).astype(np.uint8)
        big[y0k:y1k, x0k:x1k] = cv2.inpaint(parca, bos, 9, cv2.INPAINT_TELEA)
    gb = gb | kapak
    if ad in BAS_TAMAMLA:
        bas_tepesi(rgb, maske, fh, big, mb, gb, pad)
    sl = (slice(y0 + pad, y0 + pad + ph), slice(x0 + pad, x0 + pad + pw))
    if yuz_don:                                     # yüz kutusu kırpılmış görüntüde
        return (np.ascontiguousarray(big[sl]), np.ascontiguousarray(mb[sl]), np.ascontiguousarray(gb[sl]),
                (fx - x0, fy - y0, fw, fh))
    return np.ascontiguousarray(big[sl]), np.ascontiguousarray(mb[sl]), np.ascontiguousarray(gb[sl])


def kalinlik(ad):
    """Beyaz kalınlık haritası (mm), plaka ızgarasında; çerçeve TMAX, arka plan 0."""
    rgb, mask, foto = kirp(ad)
    iw, ih = int(round((EN - 2 * CERCEVE) / PX)), int(round((BOY - 2 * CERCEVE) / PX))
    rgb = cv2.resize(rgb, (iw, ih), interpolation=cv2.INTER_CUBIC)
    mask = cv2.resize(mask, (iw, ih), interpolation=cv2.INTER_LINEAR)              # alfa 0..1
    mask = np.clip((mask - 0.12) / 0.76, 0, 1)                # zayıf alfa (arka plandan kalan buğu) atılır
    foto = cv2.resize(foto, (iw, ih), interpolation=cv2.INTER_NEAREST)
    # fotoğrafın bittiği kenar (ör. başın tepesi fotoğraftan taşıyorsa) 3 mm'de siyaha erir: kesik çizgi olmasın
    uzak = cv2.distanceTransform(foto, cv2.DIST_L2, 5) * PX
    eri = np.clip(uzak / 3.0, 0, 1)
    eri = eri * eri * (3 - 2 * eri)
    mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    g = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(6, 6)).apply(g).astype(np.float32) / 255
    bl = cv2.GaussianBlur(g, (0, 0), 1.5)
    g = np.clip(g + 0.6 * (g - bl), 0, 1)                   # hafif keskinleştirme
    lo, hi = np.percentile(g[mask > 0.5], [2, 98])
    g = np.clip((g - lo) / (hi - lo), 0, 1)
    g = g * mask * eri                                      # arka plan siyah
    # istenen görünen parlaklık g (0..1) -> beyaz kalınlığı: 1 - exp(-t/TD) = g * (1 - exp(-TMAX/TD))
    fmax = 1 - math.exp(-TMAX / TD)
    t = -TD * np.log(1 - np.clip(g, 0, 1) * fmax)
    t = np.round(t / KATMAN) * KATMAN
    W, H = int(round(EN / PX)), int(round(BOY / PX))
    T = np.full((H, W), TMAX, np.float32)                    # çerçeve
    c = int(round(CERCEVE / PX))
    T[c:c + ih, c:c + iw] = t[:H - 2 * c, :W - 2 * c]
    return T


def gorunus(T):
    """Simülasyon: görünen renk (RGB)."""
    f = (1 - np.exp(-T / TD))[..., None]
    return (SIYAH + (BEYAZ - SIYAH) * f).astype(np.uint8)


def plaka_maskesi(W, H, r_mm=4.0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], int(r_mm / PX), fill=255)
    return m


# ------------------------------------------------------------------ baskı (X2D 3MF)

def katilar(T):
    """Plaka: siyah taban (yuvarlatılmış dikdörtgen, TABAN) ve üstte beyaz; beyaz, 0,08 mm'lik katmanlar hâlinde
    (k. katman: kalınlığı k·0,08 mm'yi geçen yerler). Merkez (0, 0), z 0 tabla."""
    import manifold3d as m3
    dis = A.rrect(EN, BOY, 4.0)
    taban = dis.extrude(TABAN)
    H, W = T.shape
    katlar = []
    for k in range(1, int(round(TMAX / KATMAN)) + 1):
        m = (T >= k * KATMAN - 1e-4).astype(np.float32)
        if m.sum() < 4:
            continue
        m = cv2.resize(m, (W * 2, H * 2), interpolation=cv2.INTER_LINEAR) > 0.5      # kenarlar daha yumuşak
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        polys = [np.c_[(c[:, 0, 0] + 0.5) * PX / 2 - EN / 2, BOY / 2 - (c[:, 0, 1] + 0.5) * PX / 2]
                 for c in cs if len(c) >= 3]
        if not polys:
            continue
        kesit = (m3.CrossSection(polys, m3.FillRule.EvenOdd).simplify(0.015) ^ dis)
        katlar.append(kesit.extrude(KATMAN).translate((0, 0, TABAN + (k - 1) * KATMAN)))
    beyaz = m3.Manifold.batch_boolean(katlar, m3.OpType.Add)
    return taban, beyaz


class Tabla:
    """Dört portre tek tablada (2 × 2), kule sağda. 0,08 mm katman, %100 dolgu (dolgu deseni beyazdan görünmesin)."""

    def __init__(self, plakalar, merkez=(92.0, 128.0), ara=6.0):
        import manifold3d as m3
        from anahtarlik_kurumsal_kucuk import tower_size
        self.key, self.title = "portreler_x2d", "HOPARLÖR KAPAĞI PORTRELERİ · 4 ADET · FİLAMENT BOYAMA · X2D"
        dx, dy = EN / 2 + ara / 2, BOY / 2 + ara / 2
        yer = [(-dx, dy), (dx, dy), (-dx, -dy), (dx, -dy)]
        siyah, beyaz = [], []
        for (t, b), (x, y) in zip(plakalar, yer):
            siyah.append(t.translate((x, y, 0)))
            beyaz.append(b.translate((x, y, 0)))
        self.parts = [("siyah taban", m3.Manifold.batch_boolean(siyah, m3.OpType.Add), A.BLACK),
                      ("beyaz (boyama)", m3.Manifold.batch_boolean(beyaz, m3.OpType.Add), A.WHITE)]
        self.height = TABAN + TMAX
        self.tower, self.brim = tower_size(n_fil=2, prime=45.0, change_len=10.0, height=self.height)
        b = self.kutu()
        self.instances = [(*merkez, 0)]
        self.tower_xy = (merkez[0] + b[2] + 10.0 + self.brim, merkez[1] - self.tower / 2)
        self.nozzle_map = {A.BLACK: 1, A.WHITE: 2}
        self.filament_profiles = {A.BLACK: A.GENERIC_PLA, A.WHITE: A.GENERIC_PLA}
        self.object_settings = {"enable_support": "0", "ironing_type": "no ironing"}
        self.project_overrides = {"curr_bed_type": "Textured PEI Plate", "layer_height": "0.08",
                                  "sparse_infill_density": "100%",
                                  "wipe_tower_x": [f"{self.tower_xy[0]:g}"], "wipe_tower_y": [f"{self.tower_xy[1]:g}"]}

    def solids(self):
        return self.parts

    def kutu(self):
        bb = [m.bounding_box() for _, m, _ in self.parts]
        return (min(b[0] for b in bb), min(b[1] for b in bb), max(b[3] for b in bb), max(b[4] for b in bb))

    def kontrol(self):
        from anahtarlik_kurumsal_kucuk import TOWER_MARGIN, X_AUX
        x, y, _ = self.instances[0]
        b = self.kutu()
        box = (b[0] + x, b[1] + y, b[2] + x, b[3] + y)
        icerde = box[0] >= X_AUX and box[1] >= 0 and box[2] <= 256 and box[3] <= 256
        tx, ty = self.tower_xy
        lim = 256 - self.tower - TOWER_MARGIN - self.brim
        kule_ok = TOWER_MARGIN <= tx <= lim and TOWER_MARGIN <= ty <= lim and tx - self.brim >= X_AUX
        saglam = all(str(m.status()).endswith("NoError") for _, m, _ in self.parts)
        return icerde and kule_ok and saglam, (f"nesne x {box[0]:.0f}..{box[2]:.0f}, y {box[1]:.0f}..{box[3]:.0f} "
                                               f"(ortak alanda: {icerde}); kule {self.tower:.0f} mm ({tx:.0f}, "
                                               f"{ty:.0f}) sınırda: {kule_ok}; sağlam: {saglam}")


def baski():
    import zipfile
    from PIL import ImageFont  # noqa: F401
    plakalar = [katilar(kalinlik(ad)) for ad, _ in P.PORTRELER]
    t = Tabla(plakalar)
    ok, msg = t.kontrol()
    print(msg, "->", "TAMAM" if ok else "SORUN")
    template = zipfile.ZipFile(A.TEMPLATE)
    path, _, _ = A.write_design(t, {n: template.read(n) for n in template.namelist()}, OUT)
    print(os.path.relpath(path, A.ROOT))
    # tabla önizlemesi (üstten, simülasyon renkleriyle) ve perspektif
    from cift_tarafli_isimlik import render, rotation
    import anahtarlik_konsept as K
    ust = Image.new("RGB", (1200, 760), (236, 239, 244))
    dr = ImageDraw.Draw(ust)
    dr.text((30, 20), t.title, font=K.fnt(28), fill=(24, 26, 30))
    dr.text((30, 60), f"{len(plakalar)} plaka {EN:.0f} × {BOY:.0f} mm · siyah taban {TABAN} mm + beyaz 0–{TMAX} mm · "
            f"0,08 mm katman, %100 dolgu · AMS: siyah (nozul 1), beyaz (nozul 2)", font=K.fnt(17), fill=(80, 84, 94))
    for i, (ad, isim) in enumerate(P.PORTRELER):
        g = Image.fromarray(gorunus(kalinlik(ad))).resize((250, int(250 * BOY / EN)), Image.LANCZOS)
        ust.paste(g, (30 + i * 290, 110))
        dr.text((30 + i * 290, 110 + g.height + 8), isim, font=K.fnt(18), fill=(60, 64, 72))
    per = render([(*A.mesh_arrays(m), A.SHOW[c]) for _, m, c in t.parts], 900, rotation(-30, -40), margin=0.04)
    per = A.fit_into(per, 1100, 300)
    ust.paste(per, ((1200 - per.width) // 2, 450), per if per.mode == "RGBA" else None)
    ust.save(os.path.join(OUT, "portreler_onizleme.png"))


def main():
    import hoparlor_soz_baski as HS
    S = 5
    ims = []
    yazilar = {isim: s for isim, s in HS.YAZILAR}
    for ad, isim in P.PORTRELER:
        T = kalinlik(ad)
        g = Image.fromarray(gorunus(T))
        k = S * PX
        g = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS)
        mk = plaka_maskesi(T.shape[1], T.shape[0]).resize(g.size, Image.LANCZOS)
        # kapak
        D = 160
        Wc = int(D * S + 80)
        im = Image.new("RGB", (Wc, Wc), (58, 44, 34))
        d = ImageDraw.Draw(im)
        c, R = Wc / 2, D * S / 2
        d.ellipse([c - R - 10, c - R - 10, c + R + 10, c + R + 10], fill=(70, 80, 255))
        d.ellipse([c - R, c - R, c + R, c + R], fill=(14, 14, 16))
        hx = 9 * S
        for j in range(-12, 13):
            for i in range(-12, 13):
                x0 = c + i * hx * 1.75 + (j % 2) * hx * 0.875
                y0 = c + j * hx * 1.52
                if math.hypot(x0 - c, y0 - c) < R - 7 * S:
                    d.polygon([(x0 + hx * .78 * math.cos(math.radians(60 * q + 30)),
                                y0 + hx * .78 * math.sin(math.radians(60 * q + 30))) for q in range(6)],
                              fill=(52, 40, 32))
        px, py = int(c - g.width / 2), int(c - R + 9 * S)
        sh = Image.new("L", im.size, 0)
        sh.paste(mk, (px + 5, py + 8))
        im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)).point(lambda q: q * 0.6))
        im.paste(g, (px, py), mk)
        p = HS.Parca(isim, yazilar[isim])
        oy = c + R * (0.40 if len(p.satirlar) == 1 else 0.44)
        for cs, col in ((p.taban, (24, 24, 27)), (p.harf, (248, 248, 244))):
            m = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(m)
            for poly in cs.to_polygons():
                md.polygon([(c + u * S, oy - v * S) for u, v in poly], fill=255 if HS._alan(poly) > 0 else 0)
            im.paste(col, (0, 0), m)
        ims.append(im)
    w = ims[0].width
    sheet = Image.new("RGB", (2 * w + 60, 2 * w + 60), (30, 24, 20))
    for i, im in enumerate(ims):
        sheet.paste(im, (20 + (i % 2) * (w + 20), 20 + (i // 2) * (w + 20)))
    sheet.thumbnail((1800, 1800))
    sheet.save(os.path.join(OUT, "portre_boyama.jpg"), quality=92)


if __name__ == "__main__":
    baski() if "--baski" in sys.argv else main()


# ------------------------------------------------------------------ basit çizim (iki ton: siyah zemin, beyaz)

def cizim(ad, esik=0.42, px=0.1, en_ince=0.8):
    """İki tonlu temiz çizim (kullanıcı: "silüetleri basit çizim olarak yapsak baskıda daha iyi olmaz mı"): yüz ve saç
    parlaklığa göre beyaz/siyah; kenar koruyan yumuşatma, en_ince mm'den ince çizgi ve 0,8 mm²'den küçük kırıntı
    yok, kenarlar yuvarlatılır. Döner: bool beyaz haritası (plaka ızgarası, px mm), çerçeve dahil."""
    rgb, mask, foto = kirp(ad)
    iw, ih = int(round((EN - 2 * CERCEVE) / px)), int(round((BOY - 2 * CERCEVE) / px))
    rgb = cv2.resize(rgb, (iw, ih), interpolation=cv2.INTER_CUBIC)
    mask = cv2.resize(mask, (iw, ih), interpolation=cv2.INTER_LINEAR)
    foto = cv2.resize(foto, (iw, ih), interpolation=cv2.INTER_NEAREST)
    uzak = cv2.distanceTransform(foto, cv2.DIST_L2, 5) * px
    eri = np.clip(uzak / 3.0, 0, 1)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    for _ in range(3):
        g = cv2.bilateralFilter(g, 9, 30, 9)
    g = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(6, 6)).apply(g).astype(np.float32) / 255
    g = cv2.GaussianBlur(g, (0, 0), 0.35 / px)
    ic = mask > 0.5
    t = np.percentile(g[ic], 100 * esik)
    beyaz = (g > t) & (mask * eri > 0.5)
    r = max(1, int(round(en_ince / 2 / px)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    b = cv2.morphologyEx(beyaz.astype(np.uint8), cv2.MORPH_OPEN, k)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, k)
    from scipy import ndimage as ndi
    for deger in (1, 0):                                  # küçük adalar ve delikler
        lab, n = ndi.label(b == deger)
        if n:
            boy = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)) * px * px
            for i in np.nonzero(boy < 0.8)[0]:
                b[lab == i + 1] = 1 - deger
    b = cv2.GaussianBlur(b.astype(np.float32), (0, 0), 0.25 / px) > 0.5     # yuvarlak kenar
    W, H = int(round(EN / px)), int(round(BOY / px))
    out = np.ones((H, W), bool)                                            # çerçeve beyaz
    c = int(round(CERCEVE / px))
    out[c:c + ih, c:c + iw] = b[:H - 2 * c, :W - 2 * c]
    return out


def cizim_onizleme(path, esikler=(0.42,)):
    ims = []
    for esik in esikler:
        for ad, isim in P.PORTRELER:
            b = cizim(ad, esik)
            im = np.where(b[..., None], np.array([246, 246, 240], np.uint8), np.array([22, 22, 24], np.uint8))
            ims.append(Image.fromarray(im.astype(np.uint8)).resize((360, 450), Image.LANCZOS))
    n = len(P.PORTRELER)
    out = Image.new("RGB", (n * 370, len(esikler) * 460), (255, 255, 255))
    for i, im in enumerate(ims):
        out.paste(im, ((i % n) * 370, (i // n) * 460))
    out.save(path)


def murekkep(ad, px=0.1, cizgi=0.55, koyu_oran=0.14, xdog_s=0.55, xdog_e=0.018):
    """Basit çizim, beyaz kart üstüne siyah mürekkep: kişinin dış hattı (alfa sınırı, cizgi mm), yüz hatları (XDoG,
    kenar koruyan yumuşatmadan sonra) ve en koyu bölgeler (saç gölgesi, göz bebeği, bıyık: koyu_oran) siyah; gerisi
    beyaz. En ince çizgi cizgi mm; 0,4 mm²'den küçük kırıntı yok. Döner: bool BEYAZ haritası (çerçeve dahil)."""
    from scipy import ndimage as ndi
    rgb, mask, foto = kirp(ad)
    iw, ih = int(round((EN - 2 * CERCEVE) / px)), int(round((BOY - 2 * CERCEVE) / px))
    rgb = cv2.resize(rgb, (iw, ih), interpolation=cv2.INTER_CUBIC)
    a = cv2.resize(mask, (iw, ih), interpolation=cv2.INTER_LINEAR)
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    for _ in range(4):
        g = cv2.bilateralFilter(g, 9, 25, 7)
    g = g.astype(np.float32) / 255
    ic = a > 0.5
    # XDoG çizgileri
    s1 = xdog_s / px
    d = cv2.GaussianBlur(g, (0, 0), s1) - 0.985 * cv2.GaussianBlur(g, (0, 0), s1 * 1.6)
    hat = (d < -xdog_e) & ic
    koyu = (cv2.GaussianBlur(g, (0, 0), 0.4 / px) < np.percentile(g[ic], 100 * koyu_oran)) & ic
    # dış hat
    sinir = ic.astype(np.uint8)
    r = max(1, int(round(cizgi / 2 / px)))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    dis = cv2.morphologyEx(sinir, cv2.MORPH_GRADIENT, k) > 0
    siyah = hat | koyu | dis | ~ic                       # kişi dışı da siyah (kart değil, siluet beyaz kalır)
    # temizlik: çok ince çizgi kalmasın (en az cizgi mm), kırıntılar
    s = cv2.morphologyEx(siyah.astype(np.uint8), cv2.MORPH_CLOSE, k)
    for deger in (1, 0):
        lab, n = ndi.label(s == deger)
        if n:
            boy = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)) * px * px
            for i in np.nonzero(boy < 0.4)[0]:
                s[lab == i + 1] = 1 - deger
    beyaz = cv2.GaussianBlur((s == 0).astype(np.float32), (0, 0), 0.2 / px) > 0.5
    beyaz = cv2.morphologyEx(beyaz.astype(np.uint8), cv2.MORPH_OPEN, k) > 0   # beyaz da en az cizgi mm
    W, H = int(round(EN / px)), int(round(BOY / px))
    out = np.ones((H, W), bool)
    c = int(round(CERCEVE / px))
    out[c:c + ih, c:c + iw] = beyaz[:H - 2 * c, :W - 2 * c]
    return out
