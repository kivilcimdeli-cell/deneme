"""Hoparlör kapağı portreleri: kullanıcının gönderdiği fotoğraflardan çok renkli kabartma portre (yapıştırılacak).

Adımlar (her fotoğraf):
  1. Kişi arka plandan ayrılır (OpenCV GrabCut, dikdörtgenle başlatılır); maske yumuşatılır, delikleri kapanır.
  2. Stencil: parlaklığa göre 4 ton (siyah, gri, latte, beyaz; eşikler yüzün parlaklığından); küçük lekeler komşu tona katılır
     (0,6 mm²'den küçük ada kalmaz, nozul 0,4 mm). (Renkleri tek tek eşlemek yüzleri kırmızıya kaçırıyordu.)
  3. Her renk bölgesi çizgiye çevrilir (potrace). Parça: kişinin hattını 1,2 mm taşan siyah taban (1,2 mm) ve
     üstte renk katmanı (0,6 mm, 3 katman); renk değişimi yalnız son 3 katmanda. Arkası düz.

Fotoğraflar: hoparlor_kapagi/sarki_sozleri/foto/<sıra>_<ad>.png (kullanıcı gönderdi; hakları ve kullanım riski
kullanıcıda, bkz. sohbet).
  python3 scripts/hoparlor_portre.py [--boy 60]      # 2B önizleme: portre_renkler.png
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anahtarlik as A  # noqa: E402

OUT = os.path.join(A.ROOT, "hoparlor_kapagi", "sarki_sozleri")
FOTO = os.path.join(OUT, "foto")
PORTRELER = [("1_bergen", "Bergen"), ("2_muslum_gurses", "Müslüm Gürses"), ("3_azer_bulbul", "Azer Bülbül"),
             ("4_yildiz_tilbe", "Yıldız Tilbe")]
PX_MM = 0.25                       # işleme çözünürlüğü (mm/piksel)
PALET = {A.BLACK: (24, 24, 26), A.WHITE: (246, 246, 242), A.SKIN: (226, 196, 168), A.RED: (193, 46, 31),
         A.GOLD: (214, 172, 92)}
GRAY = 8                                                    # Bambu PLA Basic Gray (hoparlor_rozet_baski ile aynı)
if GRAY not in A.COLOURS:
    A.COLOURS[GRAY], A.COLOUR_NAMES[GRAY], A.SHOW[GRAY] = "#8E9089", "gri", (142, 144, 137)
    for _row in A.FLUSH:
        _row.extend([0] * (GRAY - len(_row)))
    A.FLUSH.extend([[0] * GRAY for _ in range(GRAY - len(A.FLUSH))])
    for _i in range(len(A.FLUSH)):
        A.FLUSH[GRAY - 1][_i] = A.FLUSH[A.WHITE - 1][_i] if _i < 7 else 150
        A.FLUSH[_i][GRAY - 1] = A.FLUSH[_i][A.WHITE - 1] if _i < 7 else 150
    A.FLUSH[GRAY - 1][GRAY - 1] = 0
PALET[GRAY] = (142, 144, 137)
TONLAR = (A.BLACK, GRAY, A.SKIN, A.WHITE)                  # koyudan açığa
# yüz kutusu (x, y, w, h; ekran görüntüsünde): otomatik bulunamayanlar (baş yana eğik)
YUZ = {"1_bergen": (72, 68, 86, 104), "2_muslum_gurses": (82, 66, 76, 98)}


def ayir(rgb, sac_kurtar=False):
    """Kişi maskesi (bool). GrabCut maskeyle başlar: kenar şeridi kesin arka plan; kenar renklerine benzeyen pikseller
    muhtemel arka plan; ortası muhtemel kişi. En büyük parça, delikler dolu."""
    h, w = rgb.shape[:2]
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    b = max(4, int(min(h, w) * 0.03))
    # arka plan örneği: üst ve yan kenarlar (alt kenar değil: büst fotoğraflarında kişi alttan çıkar, ceket arka plan
    # sanılıp siliniyordu)
    kenar = np.concatenate([lab[:b].reshape(-1, 3), lab[:int(h * 0.6), :b].reshape(-1, 3),
                            lab[:int(h * 0.6), -b:].reshape(-1, 3)])
    _, _, merk = cv2.kmeans(kenar, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 3,
                            cv2.KMEANS_PP_CENTERS)
    uzak = np.min(np.linalg.norm(lab[:, :, None, :] - merk[None, None], axis=-1), -1)
    mask = np.full((h, w), cv2.GC_PR_FGD, np.uint8)
    mask[uzak < 14] = cv2.GC_PR_BGD
    mask[:b], mask[:int(h * 0.6), :b], mask[:int(h * 0.6), -b:] = cv2.GC_BGD, cv2.GC_BGD, cv2.GC_BGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, None, bg, fg, 12, cv2.GC_INIT_WITH_MASK)
    m = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
    m = ndi.binary_opening(m, iterations=2)
    # sac_kurtar: GrabCut saç uçlarını (ince, dağınık) arka plana atabiliyor: arka plan renklerinden belirgin farklı
    # ve kişiye bitişik pikseller geri eklenir (kenar şeridi hariç). Düz, açık arka planlı fotoğraflar için (Yıldız
    # Tilbe); renkli arka planda (çiçekler) arka planı da alır.
    koyu = lab[:, :, 0] < np.percentile(lab[:, :, 0], 40)                 # saç çoğunlukla koyu
    belirgin = (uzak > 26) & (mask != cv2.GC_BGD) & (koyu | sac_kurtar)
    lab2, n2 = ndi.label(belirgin | m)
    if n2:
        tut = np.unique(lab2[m])
        m = np.isin(lab2, tut[tut > 0])
    lab_, n = ndi.label(m)
    if n:
        m = lab_ == (np.argmax(ndi.sum(m, lab_, range(1, n + 1))) + 1)
    return ndi.binary_fill_holes(m)


def yuz_bul(rgb):
    """En büyük yüz (x, y, w, h) ya da None (OpenCV Haar)."""
    cc = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
    g = cv2.equalizeHist(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    yuzler = cc.detectMultiScale(g, 1.08, 4, minSize=(30, 30))
    return None if len(yuzler) == 0 else tuple(max(yuzler, key=lambda r: r[2] * r[3]))


def alfa(rgb):
    """Kişinin yumuşak maskesi (0..1): GrabCut kaba maskesinden üçlü harita (kesin kişi / bilinmeyen şerit / kesin
    arka plan) ve kapalı biçimli alfa matlama (pymatting). Saç tellerinin arka plandan ayrılması için; bilinmeyen şerit
    üst yarıda (saç) geniş, altta dar."""
    from pymatting import estimate_alpha_cf
    h, w = rgb.shape[:2]
    m = ayir(rgb).astype(np.uint8)
    k = max(3, int(min(h, w) * 0.035))
    cekirdek = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    gen = np.zeros_like(m)
    ust_k = max(5, int(min(h, w) * 0.12))                       # saç bölgesinde geniş şerit
    alt_k = max(3, int(min(h, w) * 0.04))
    gen_ust = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ust_k + 1, 2 * ust_k + 1)))
    gen_alt = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * alt_k + 1, 2 * alt_k + 1)))
    yy = np.arange(h)[:, None]
    gen = np.where(yy < h * 0.6, gen_ust, gen_alt)
    tri = np.full((h, w), 0.5)
    tri[gen == 0] = 0.0
    tri[cekirdek > 0] = 1.0
    a = estimate_alpha_cf(rgb.astype(np.float64) / 255, tri)
    return np.clip(a, 0, 1)


def on_plan(rgb, a):
    """Kişinin arka plandan arındırılmış rengi (pymatting): saç tellerine sızan arka plan rengi (ör. beyaz fon) hale
    gibi görünmesin."""
    from pymatting import estimate_foreground_ml
    F = estimate_foreground_ml(rgb.astype(np.float64) / 255, a)
    return np.clip(F * 255, 0, 255).astype(np.uint8)


def tonla(rgb, mask, yuz=None, oranlar=(0.16, 0.42, 0.84)):
    """Stencil: parlaklık (CLAHE ile) len(oranlar)+1 ton (0 en koyu). Eşikler yüz bölgesinin yüzdeliklerinden (yüz
    okunur kalsın: gözler, kaşlar, bıyık koyu; cilt orta; ışık alan yerler açık)."""
    L = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[:, :, 0]
    L = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(L).astype(np.float32)
    L = cv2.GaussianBlur(L, (0, 0), 0.35 / PX_MM)
    bolge = mask
    if yuz is not None:
        x, y, w, h = yuz
        bolge = np.zeros_like(mask)
        bolge[y + h // 8:y + h - h // 10, x + w // 8:x + w - w // 8] = True
        bolge &= mask
    esik = np.percentile(L[bolge], [100 * o for o in oranlar])
    lbl = np.searchsorted(esik, L)
    return np.where(mask, lbl, -1)


def temizle(lbl, n, min_px):
    """Küçük adaları çevresindeki en sık renge katar; kenarları yumuşatır (renk başına bulanıklaştırıp en büyük)."""
    for _ in range(2):
        prob = np.stack([cv2.GaussianBlur((lbl == k).astype(np.float32), (0, 0), 0.9) for k in range(n)], -1)
        yeni = np.argmax(prob, -1)
        lbl = np.where(lbl >= 0, yeni, -1)
        for k in range(n):
            lab, m = ndi.label(lbl == k)
            if not m:
                continue
            boy = ndi.sum(np.ones_like(lab), lab, range(1, m + 1))
            for i in np.nonzero(boy < min_px)[0]:
                ada = lab == i + 1
                cev = ndi.binary_dilation(ada, iterations=2) & ~ada & (lbl >= 0)
                if cev.any():
                    lbl[ada] = np.bincount(lbl[cev], minlength=n).argmax()
    return lbl


def portre(ad, boy_mm=60.0, renkler=TONLAR):
    """Döner: (etiket dizisi (−1 dış), renk listesi, mm/piksel)."""
    im = Image.open(os.path.join(FOTO, ad + ".png")).convert("RGB")
    w, h = im.size
    im = im.crop((3, 3, w - 3, h - 3))                    # telefon ekran görüntüsünün kenarı
    rgb = np.asarray(im)
    yuz = YUZ.get(ad) or yuz_bul(rgb)
    if yuz is not None:                                     # baş-omuz kadrajı (videodaki portreler gibi)
        fx, fy, fw, fh = yuz
        cx = fx + fw / 2
        x0, x1 = int(max(0, cx - 1.35 * fw)), int(min(rgb.shape[1], cx + 1.35 * fw))
        y0, y1 = int(max(0, fy - 0.75 * fh)), int(min(rgb.shape[0], fy + 2.1 * fh))
        rgb = np.ascontiguousarray(rgb[y0:y1, x0:x1])
        yuz = (fx - x0, fy - y0, fw, fh)
    mask = ayir(rgb)
    ys, xs = np.nonzero(mask)
    k = (boy_mm / PX_MM) / (ys.max() - ys.min() + 1)
    big = cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    big = cv2.bilateralFilter(big, 9, 40, 5)
    m = cv2.resize(mask.astype(np.uint8) * 255, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 2.0) > 127
    yk = None if yuz is None else tuple(int(v * k) for v in yuz)
    lbl = tonla(big, m, yk)
    lbl = temizle(lbl, len(renkler), min_px=int(0.45 / PX_MM ** 2))
    ys, xs = np.nonzero(lbl >= 0)
    lbl = lbl[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return lbl, list(renkler)


def boya(lbl, renkler, arka=(120, 140, 170)):
    out = np.zeros(lbl.shape + (3,), np.uint8) + np.array(arka, np.uint8)
    for i, c in enumerate(renkler):
        out[lbl == i] = PALET[c]
    return Image.fromarray(out)


def main(args):
    boy = float(args[args.index("--boy") + 1]) if "--boy" in args else 60.0
    ims = []
    for ad, isim in PORTRELER:
        lbl, renkler = portre(ad, boy)
        sayi = {A.COLOUR_NAMES[c]: f"%{100 * (lbl == i).sum() / (lbl >= 0).sum():.0f}" for i, c in enumerate(renkler)}
        print(isim, lbl.shape[1] * PX_MM, "×", lbl.shape[0] * PX_MM, "mm", sayi)
        org = Image.open(os.path.join(FOTO, ad + ".png")).convert("RGB")
        p = boya(lbl, renkler)
        org = org.resize((int(org.width * p.height / org.height), p.height))
        s = Image.new("RGB", (org.width + p.width + 20, p.height), (255, 255, 255))
        s.paste(org, (0, 0))
        s.paste(p, (org.width + 20, 0))
        ims.append(s)
    W = max(i.width for i in ims)
    sheet = Image.new("RGB", (2 * W + 30, 2 * max(i.height for i in ims) + 30), (255, 255, 255))
    for i, s in enumerate(ims):
        sheet.paste(s, (10 + (i % 2) * (W + 10), 10 + (i // 2) * (s.height + 10)))
    sheet.save(os.path.join(OUT, "portre_renkler.png"))


if __name__ == "__main__":
    main(sys.argv[1:])
