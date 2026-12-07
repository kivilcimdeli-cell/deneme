"""BOYDE LABS – Yılbaşı ağaç süsleri: Trendyol paket görselleri (kullanıcının 4 ürünlük isteği).

Ürünler (paket = figür listesi):
  A  karışık 4'lü: Noel Baba, Kutup Ayısı, Kurabiye Adam, Çam Ağacı
  B  3'lü Noel Baba · C  3'lü Kutup Ayısı · D  3'lü Çam Ağacı
Her ürüne 4 görsel (1200 × 1800, JPG):
  1_ana     beyaz/açık gri zemin, yalnız paketteki figürler, önden (üstten çekim), üst üste binmeden, kadrajın ~%75'i;
            yazı, logo, dekor yok. 4'lü 2 × 2; 3'lü üstte 1, altta 2.
  2_olcu    aynı zemin; figür(ler) ölçü oklarıyla (boy halka dahil, ip hariç; en). 4'lüde dördü.
  3_agacta  figürler iplerinden gerçek boyutlu bir çam ağacının dallarında asılı; başka süs yok, arkada flu sıcak ışıklar.
  4_hareket figürün iki pozu yan yana, küçük hareket oklarıyla (4'lüde Kutup Ayısı ve Çam Ağacı).
Logo yalnız 2, 3, 4'te, köşede küçük. Bütün görsellerde aynı ışık, zemin tonu ve yazı tipi (Unbounded).
Figürler kesik görsellerden (kesik/) gerçek ölçüde 3B parça (agac_susu_gercek); ikinci poz agac_susu_poz'dan.
Askı ipi: ince, düz kırmızı (kullanıcı: "ince kırmızı asma ipi").

  python3 scripts/agac_susu_trendyol.py A [--ornek 64] [--sadece 1_ana,3_agacta]
Çıktı: boyde_labs/agac_susu/trendyol_paket/<ürün>/{1_ana,2_olcu,3_agacta,4_hareket}.jpg
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_gercek as G  # noqa: E402
import agac_susu_foto as S  # noqa: E402
import agac_susu_model as M  # noqa: E402
import agac_susu_poz as PZ  # noqa: E402

KOK = os.path.join(M.KOK, "boyde_labs", "agac_susu", "trendyol_paket")
FONT = os.path.join(M.KOK, "scripts", "fonts")
LOGO = os.path.join(M.KOK, "boyde_labs", "logo", "boyde_yatay_koyu.png")
BOY = (1200, 1800)
INK, GRI, TURUNCU = (18, 19, 22), (110, 112, 118), (255, 90, 31)

URUNLER = {
    "A": ("A_karisik_4lu", ["noel_baba", "kutup_ayisi", "zencefilli_kurabiye", "cam_agaci"]),
    "B": ("B_3lu_noel_baba", ["noel_baba"] * 3),
    "C": ("C_3lu_kutup_ayisi", ["kutup_ayisi"] * 3),
    "D": ("D_3lu_cam_agaci", ["cam_agaci"] * 3),
}
AD = {"noel_baba": "Noel Baba", "kutup_ayisi": "Kutup Ayısı", "zencefilli_kurabiye": "Kurabiye Adam",
      "cam_agaci": "Çam Ağacı"}
OLCU = {"noel_baba": "3,2 cm", "kutup_ayisi": "3,5 cm", "zencefilli_kurabiye": "4 cm", "cam_agaci": "3,4 cm"}
HAREKET = {"noel_baba": "Kolları ve bacakları oynar", "kutup_ayisi": "Kolları ve bacakları oynar",
           "zencefilli_kurabiye": "Kolları ve bacakları oynar", "cam_agaci": "3 katı hareket eder"}

# ------------------------------------------------------------------ figürler ve ip

IPR = 0.42                                                  # ince askı ipi yarıçapı (mm): ~0,85 mm çap
POZ_DIR = os.path.join(KOK, "_kesik")


def hazirla(keys):
    """Figür görselleri tek klasörde (orijinaller ve ikinci pozlar); agac_susu_gercek bu klasörü okur."""
    os.makedirs(POZ_DIR, exist_ok=True)
    for k in set(keys):
        shutil.copy(os.path.join(PZ.KESIK, f"{k}.png"), os.path.join(POZ_DIR, f"{k}.png"))
    G.KESIK = POZ_DIR
    G.GECICI = os.path.join(POZ_DIR, "_doku")
    G.IP_R = IPR
    G.twine = lambda P, r=0.75, adim=4.2: [(*G._tup(np.asarray(P), IPR * r / 0.75, seg=10), 0)]   # düz, ince ip


def poz2(key):
    """İkinci poz anahtarı (<key>_poz2); bilgileri agac_susu_gercek'e kaydedilir. Döner: (anahtar, eklemler)."""
    yol, info, ek = PZ.kaydet(key, POZ_DIR)
    k2 = key + "_poz2"
    W0 = G.INFO[key]["boyut"][0]
    G.INFO[k2] = info
    G.GERCEK[k2] = dict(G.GERCEK[key], en=G.GERCEK[key]["en"] * info["boyut"][0] / W0)   # aynı px/mm
    return k2, ek


def ip_mat():
    return G.duz("ip_ince", (184, 18, 30), 0.55, sheen=0.35, gurultu=5000.0)


def fig_dunya(key, x, y, px):
    """Figür görselindeki piksel (px: N × 2) → dünya (mm), figür masada düz (açı 0), üst yüzde."""
    W0, H0 = G.INFO[key]["boyut"]
    p = W0 / G.GERCEK[key]["en"]
    px = np.asarray(px, float)
    T = G.GERCEK[key]["kalinlik"]
    return np.c_[x + (px[:, 0] - W0 / 2) / p, y + (H0 / 2 - px[:, 1]) / p, np.full(len(px), T)]


# ------------------------------------------------------------------ masada (1, 2, 4)

def masa_kur(yer, seed=1, L=10.0, pay=None):
    """yer: [(anahtar, x, y, açı)] mm. Figürler beyaz zeminde düz, ipleri yukarı doğru ilmek. pay: kadraja eklenecek
    (x0, y0, x1, y1) mm (yazı yeri). Döner kur() → (figür noktaları, kadraj, ip dahil kutu noktaları)."""
    def kur():
        rng = np.random.default_rng(seed)
        G.masa_zemin()
        mat = ip_mat()
        pts, hep = [], []
        for i, (key, x, y, aci) in enumerate(yer):
            _, Vw, hole = G.figur_koy(f"sus{i}", key, x, y, aci)
            pts.append(Vw * G.MM)
            ipn = [Vw]
            for k, (V, f, _) in enumerate(G.ip(hole, aci + rng.uniform(-7, 7), rng, G.figur(key)[5], L=L, a=3.6)):
                G.ekle(f"ip{i}_{k}", V, f, mat, smooth=True)
                ipn.append(np.asarray(V))
            hep.append(np.vstack(ipn) * G.MM)
        P = np.vstack(hep) / G.MM
        x0, y0, x1, y1 = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
        if pay:
            x0, y0, x1, y1 = min(x0, pay[0]), min(y0, pay[1]), max(x1, pay[2]), max(y1, pay[3])
        kad = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0.0, 6.0)]) * G.MM
        return pts, kad, hep
    return kur


def isik_masa(c, span):
    k = max(1.0, span / 0.15)
    G.isik("pencere", 23.0 * k * k, 0.9 * k, c + np.array([-0.75, 0.35, 0.55]) * k, c, (0.97, 0.985, 1.0))
    G.isik("dolgu", 2.8 * k * k, 1.0 * k, c + np.array([0.7, -0.6, 0.45]) * k, c, (0.94, 0.97, 1.0))
    G.isik("tepe", 1.7 * k * k, 0.6 * k, c + np.array([0.1, 0.4, 0.9]) * k, c, (1.0, 0.95, 0.88))


def cek(path, samples, kur, yon, fill, fstop, lens=85, isiklar=None, odak=None, vinyet=0.03, nokta=None):
    """Çekim; döner: figür kutuları (üst yüz, piksel), ip dahil kutular ve nokta (dünya mm listeleri) pikselleri."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    W, H = BOY
    sc = G.sahne(BOY, samples)
    G._MAT.clear()
    fig_pts, kad, hep = kur()
    cam = G.kamera(sc, lens, yon, kad, W / H, fill, fstop)
    yn = np.asarray(yon, float) / np.linalg.norm(yon)
    o = np.vstack(fig_pts).mean(0) if odak is None else np.asarray(odak) * G.MM
    cam.data.dof.focus_distance = float(np.dot(o - np.asarray(cam.location), -yn))
    c = kad.mean(0)
    (isiklar or isik_masa)(c, float(np.ptp(kad[:, 0])))
    ham = path[:-4] + "_ham.png"
    sc.render.filepath = ham
    sc.render.image_settings.file_format = "PNG"
    t0 = __import__("time").time()
    bpy.ops.render.render(write_still=True)
    G.son_islem(ham, path, vinyet=vinyet)
    os.remove(ham)

    def px(P):                                                  # dünya (m) → piksel
        uv = np.array([world_to_camera_view(sc, cam, Vector(tuple(q)))[:2] for q in P])
        return np.c_[uv[:, 0] * W, (1 - uv[:, 1]) * H]

    def kutu(P):
        q = px(P[::max(1, len(P) // 500)])
        return [float(q[:, 0].min()), float(q[:, 1].min()), float(q[:, 0].max()), float(q[:, 1].max())]
    ust = []
    for P in fig_pts:                                            # üst yüz: ölçü okları gerçek ölçüyü göstersin
        zt = P[:, 2].max()
        ust.append(kutu(P[P[:, 2] > zt - 0.05 * G.MM]))
    out = {"urunler": ust, "ipli": [kutu(P) for P in hep], "boyut": [W, H],
           "nokta": [px(np.asarray(n) * G.MM).tolist() for n in (nokta or [])]}
    json.dump(out, open(path[:-4] + ".json", "w"))
    print(f"{os.path.basename(path)}: {__import__('time').time() - t0:.0f} sn", flush=True)
    return out


# ------------------------------------------------------------------ yerleşimler

def izgara(keys, ax, ay):
    """4'lü: 2 × 2. 3'lü: üstte 1, altta 2. Sütun aralığı figür enine göre."""
    if len(keys) == 4:
        return [(keys[0], -ax, ay, 0.0), (keys[1], ax, ay, 0.0), (keys[2], -ax, -ay, 0.0), (keys[3], ax, -ay, 0.0)]
    return [(keys[0], 0.0, ay, 0.0), (keys[1], -ax, -ay, 0.0), (keys[2], ax, -ay, 0.0)]


def aralik(keys, bosluk_x, bosluk_y, ip=13.0):
    ws = [G.GERCEK[k]["en"] for k in keys]
    ax = (max(ws) + bosluk_x) / 2
    ay = (50.0 + ip + bosluk_y) / 2
    return ax, ay


# ------------------------------------------------------------------ ağaçta (3)

def dal_dunya(ad, bas, yaw, L, sark, seed, kalin=1.0, egim=0.12, bos=()):
    """Çam dalı: bas'tan (mm) yaw yönünde (0 = +x) L boyunca; ucu sarkar. bos: ip geçen yerel x'ler."""
    z_of = lambda x: egim * x - sark * (x / L) ** 2 * L         # noqa: E731
    dV, kV, aV = S.dal(0.0, L, z_of, 0.0, bos=bos, seed=seed)
    R = G.rotz(yaw)
    mats = [G.duz("dal", (78, 56, 38), 0.8, gurultu=300.0), G.duz("igne", (26, 66, 40), 0.5, sss=0.15),
            G.duz("igne_acik", (56, 102, 56), 0.5, sss=0.2)]
    for i, (V, f) in enumerate((dV, kV, aV)):
        V = np.asarray(V)
        V = (V * [1, kalin, 1]) @ R.T + bas
        G.ekle(f"{ad}_{i}", V, f, mats[i], smooth=True)
    return lambda x: np.asarray(bas) + R @ np.array([x, 0.0, z_of(x)])


def asili_ip(hole_w, nrm, ust, yan, r_dal):
    """Askı ipi: halkanın deliğinden geçer, iki kol yukarı çıkıp dalın üstünden aşar (kapalı ilmek).
    hole_w: delik üst kenarı (dünya), nrm: figür normali (deliğin ekseni), ust: dal ekseni üstündeki temas noktası,
    yan: dal yönüne dik yatay birim vektör."""
    a = nrm * 1.0
    z = np.array([0.0, 0.0, 1.0])
    k = r_dal + IPR
    P = [hole_w - z * 0.2, hole_w + a * 1.6 + z * 1.2, (hole_w + a * 1.6) * 0.6 + (ust - yan * k) * 0.4 + z * 3,
         ust - yan * k - z * 2.0, ust - yan * k * 0.7 + z * k * 0.7, ust + z * k, ust + yan * k * 0.7 + z * k * 0.7,
         ust + yan * k - z * 2.0, (hole_w - a * 1.6) * 0.6 + (ust + yan * k) * 0.4 + z * 3,
         hole_w - a * 1.6 + z * 1.2, hole_w - z * 0.2]
    return G._tup(G._yol(np.asarray(P)), IPR, seg=10)


def agac_kur(keys, seed=5):
    """Figürler y = 0 düzleminde asılı; dallar arkada (y > 0) katman katman, biri önde flu; en arkada sıcak ışıklar
    (bokeh) ve krem duvar. Döner kur()."""
    def kur():
        rng = np.random.default_rng(seed)
        mat = ip_mat()
        # figürlerin asılacağı noktalar (x, z: dal teması), sarkma boyu
        if len(keys) == 4:
            yer = [(-58, 150, 30), (52, 118, 26), (-44, 20, 34), (62, -18, 28)]
        else:
            yer = [(-50, 120, 30), (56, 76, 28), (-18, -10, 32)]
        Rh = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])     # figür dik, ön yüzü kameraya (-y)
        pts, hep = [], []
        for i, (key, (bx, bz, sarkma)) in enumerate(zip(keys, yer)):
            yaw = rng.uniform(-22, 22) + (180.0 if bx > 0 else 0.0)     # dal ağacın gövdesinden dışarı
            Ld = rng.uniform(150, 190)
            s0 = Ld * rng.uniform(0.55, 0.7)                       # temas dalın neresinde
            d = G.rotz(yaw) @ np.array([1.0, 0, 0])
            egim, sark = 0.10, rng.uniform(14, 22)
            zs = egim * s0 - sark * (s0 / Ld) ** 2
            bas = np.array([bx, 0.0, bz]) - d * s0 - [0, 0, zs]
            yer_f = dal_dunya(f"tasiyan{i}", bas, yaw, Ld, sark, seed * 10 + i, egim=egim, bos=(s0,))
            ust = yer_f(s0) + [0, 0, S.DAL_R * 0.95]
            yan = np.array([-d[1], d[0], 0.0])
            tw = rng.uniform(-14, 14)
            R = G.rotz(tw) @ Rh
            V, F_, uv, yol, delik, T = G.figur(key)
            hx, hy, hr = delik
            hole_l = np.array([hx, hy + hr - IPR, T / 2])
            hole_w0 = R @ hole_l
            hedef = ust - np.array([0, 0, sarkma])
            poz = hedef - hole_w0
            _, Vw, _ = G.figur_koy(f"sus{i}", key, poz[0], poz[1], tw, z=poz[2], egim=Rh)
            nrm = R @ np.array([0, 0, 1.0])
            Vc, fc = asili_ip(hedef, nrm, ust, yan if abs(yan[1]) > 0.3 else nrm, S.DAL_R)
            G.ekle(f"ip{i}", Vc, fc, mat, smooth=True)
            pts.append(Vw * G.MM)
            hep.append(np.vstack([Vw, Vc]) * G.MM)
        # arka dallar: ağacın içi (y 40–320), her yükseklikte; ortada gövdeye yakın daha sık
        for j in range(26):
            zb = rng.uniform(-260, 380)
            yb = rng.uniform(45, 330)
            sag = rng.random() < 0.5
            xb = rng.uniform(-60, 60)
            yaw = rng.uniform(-35, 35) + (180.0 if not sag else 0.0) + rng.uniform(-10, 10)
            dal_dunya(f"arka{j}", np.array([xb, yb, zb]), yaw, rng.uniform(170, 280), rng.uniform(25, 60),
                      seed * 100 + j, egim=rng.uniform(0.05, 0.2))
        # kameraya doğru uzanan dallar (uçları görünür), figürlerin arkasında
        for j in range(10):
            zb = rng.uniform(-240, 360)
            dal_dunya(f"uzanan{j}", np.array([rng.uniform(-120, 120), rng.uniform(150, 260), zb]),
                      -90.0 + rng.uniform(-35, 35), rng.uniform(120, 200), rng.uniform(20, 45), seed * 200 + j,
                      egim=0.15)
        # önde flu bir dal (köşede)
        dal_dunya("on0", np.array([240.0, -120.0, -205.0]), 165.0, 170.0, 30.0, seed * 300, egim=0.1)
        # en arkada: krem duvar ve sıcak ışıklar
        G.ekle("duvar", [(-2500, 1700, -1800), (2500, 1700, -1800), (2500, 1700, 2200), (-2500, 1700, 2200)],
               [(0, 1, 2, 3)], G.duz("duvar", (196, 178, 156), 0.9))
        amp = G.ampul("ampul")
        for j in range(70):
            yb = rng.uniform(500, 1500)
            sx = (yb + 1100) * 0.20
            c = np.array([rng.uniform(-sx, sx), yb, rng.uniform(-sx * 1.45, sx * 1.45) + 60])
            Vs, fs = S.kure(c, rng.uniform(2.5, 4.5), 12)
            G.ekle(f"amp{j}", Vs, fs, amp, smooth=True)
        # kadraj: ~300 × 450 mm, figürler ortada
        P = np.vstack(hep) / G.MM
        cx, cz = (P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 2].min() + P[:, 2].max()) / 2
        kad = np.array([[cx - 150, 0, cz - 225], [cx + 150, 0, cz + 225]]) * G.MM
        return pts, kad, hep
    return kur


def isik_agac(c, span):
    G.isik("anahtar", 60.0, 0.6, c + np.array([-0.55, -0.85, 0.55]), c, (1.0, 0.96, 0.9))
    G.isik("dolgu", 14.0, 0.8, c + np.array([0.8, -0.7, 0.1]), c, (0.95, 0.97, 1.0))
    G.isik("arka", 30.0, 0.5, c + np.array([0.3, 0.6, 0.7]), c, (1.0, 0.8, 0.55))
    G.isik("duvar", 120.0, 1.5, c + np.array([0.0, 0.9, 0.9]), c + np.array([0.0, 1.7, 0.0]), (1.0, 0.85, 0.65))


# ------------------------------------------------------------------ yazılar ve oklar

def font(boy, agirlik="500Medium"):
    return ImageFont.truetype(os.path.join(FONT, f"Unbounded_{agirlik}.ttf"), boy)


def logo(im, w=190, x=44, y=44):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((w, round(w * lg.height / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (x, y))
    return (x, y, x + lg.width, y + lg.height)


def _ok_ucu(d, p, yon, boy=13, gen=6, renk=INK):
    yon = np.asarray(yon, float) / np.linalg.norm(yon)
    n = np.array([-yon[1], yon[0]])
    p = np.asarray(p, float)
    d.polygon([tuple(p), tuple(p - yon * boy + n * gen), tuple(p - yon * boy - n * gen)], fill=renk)


def olcu_cizgisi(im, a, b, yazi, dikey, f, renk=INK, kalin=3):
    """a → b arasında çift uçlu ok, uçlarda kısa dik çizgiler; yazı ortada, çizgi yazının arkasında açılır."""
    d = ImageDraw.Draw(im)
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    for p in (a, b):
        d.line([tuple(p - n * 11), tuple(p + n * 11)], fill=renk, width=kalin)
    tw, th = d.textbbox((0, 0), yazi, font=f)[2:]
    L = np.linalg.norm(b - a)
    bos = (tw if not dikey else tw) / 2 + 14
    m = (a + b) / 2
    if L / 2 - bos > 20:
        d.line([tuple(a + u * 4), tuple(m - u * bos)], fill=renk, width=kalin)
        d.line([tuple(m + u * bos), tuple(b - u * 4)], fill=renk, width=kalin)
    _ok_ucu(d, a + u * 1, -u, renk=renk)
    _ok_ucu(d, b - u * 1, u, renk=renk)
    if dikey:                                                     # yazı çizgiyle aynı yönde (aşağıdan yukarı)
        t = Image.new("RGBA", (tw + 8, th + 12), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((4, 2), yazi, font=f, fill=renk)
        t = t.rotate(90, expand=True)
        im.alpha_composite(t, (int(m[0] - t.width / 2), int(m[1] - t.height / 2)))
    else:
        d.text((m[0] - tw / 2, m[1] - th / 2 - 4), yazi, font=f, fill=renk)


def yay_ok(im, merkez, r, a0, a1, renk=TURUNCU, kalin=5, iki=True):
    """Merkez çevresinde a0'dan a1'e (derece, ekranda saat yönü pozitif) yay; uçlarda ok."""
    d = ImageDraw.Draw(im)
    t = np.radians(np.linspace(a0, a1, 40))
    P = np.c_[merkez[0] + r * np.cos(t), merkez[1] + r * np.sin(t)]
    d.line([tuple(p) for p in P], fill=renk, width=kalin, joint="curve")
    _ok_ucu(d, P[-1] + (P[-1] - P[-2]) * 2, P[-1] - P[-3], boy=16, gen=9, renk=renk)
    if iki:
        _ok_ucu(d, P[0] + (P[0] - P[1]) * 2, P[0] - P[2], boy=16, gen=9, renk=renk)


def ortala(d, x, y, yazi, f, renk):
    w = d.textbbox((0, 0), yazi, font=f)[2]
    d.text((x - w / 2, y), yazi, font=f, fill=renk)


# ------------------------------------------------------------------ görseller

def g1_ana(urun, keys, samples):
    ax, ay = aralik(keys, 10.0, 7.0)
    yer = izgara(keys, ax, ay)
    path = os.path.join(KOK, urun, "1_ana.jpg")
    cek(path, samples, masa_kur(yer, seed=11), G.yon(90), fill=0.80, fstop=8.0)


def g2_olcu(urun, keys, samples):
    tek = len(set(keys)) == 1
    k_ = [keys[0]] if tek else keys
    if tek:
        yer = [(keys[0], 0.0, 0.0, 0.0)]
        pay = (-45, -52, 45, 50)
    else:
        ax, ay = aralik(keys, 34.0, 40.0)
        yer = izgara(keys, ax, ay)
        pay = None
    path = os.path.join(KOK, urun, "2_olcu.jpg")
    j = cek(path, samples, masa_kur(yer, seed=12, pay=pay), G.yon(90), fill=0.74 if not tek else 0.80, fstop=8.0)
    im = Image.open(path).convert("RGBA")
    f = font(34 if not tek else 46, "600SemiBold")
    fa = font(28 if not tek else 38, "500Medium")
    d = ImageDraw.Draw(im)
    for key, (x0, y0, x1, y1) in zip(k_, j["urunler"]):
        g = 30 if not tek else 44
        olcu_cizgisi(im, (x0 - g, y1), (x0 - g, y0), "5 cm", True, f)
        olcu_cizgisi(im, (x0, y1 + g), (x1, y1 + g), OLCU[key], False, f)
        ortala(d, (x0 + x1) / 2, y1 + g + (40 if not tek else 56), AD[key], fa, GRI)
    logo(im)
    fn = font(24, "400Regular")
    ortala(d, BOY[0] / 2, BOY[1] - 78, "Boy ölçüsüne asma halkası dahildir, ip dahil değildir.", fn, GRI)
    im.convert("RGB").save(path, quality=93)


def g3_agacta(urun, keys, samples):
    path = os.path.join(KOK, urun, "3_agacta.jpg")
    cek(path, samples, agac_kur(keys), G.yon(4), fill=1.0, fstop=3.2, lens=85, isiklar=isik_agac, vinyet=0.06)
    im = Image.open(path).convert("RGBA")
    lg = Image.new("RGBA", (238, 100), (255, 255, 255, 0))
    ImageDraw.Draw(lg).rounded_rectangle((0, 0, 237, 99), 20, fill=(255, 255, 255, 190))
    im.alpha_composite(lg, (30, 30))
    logo(im, 190, 54, 52)
    im.convert("RGB").save(path, quality=93)


def g4_hareket(urun, keys, samples):
    hk = [k for k in ("kutup_ayisi", "cam_agaci") if k in keys] if len(set(keys)) > 1 else [keys[0]]
    satirlar = []
    for k in hk:
        k2, ek = poz2(k)
        satirlar.append((k, k2, ek))
    n = len(satirlar)
    ws = [G.GERCEK[k2]["en"] for _, k2, _ in satirlar]
    ax = max(ws) / 2 + 2
    ay = 50.0 + 13 + 36 if n == 2 else 0.0
    yer, nok = [], []
    for i, (k, k2, ek) in enumerate(satirlar):
        y = ay / 2 - i * ay if n == 2 else 0.0
        T = G.GERCEK[k]["kalinlik"]
        yer += [(k, -ax, y, 0.0), (k2, ax, y, 0.0)]
        # hareket yayları: her parçanın ucu (eklemden en uzak nokta), pozdan sonraki yeri
        im0 = Image.open(os.path.join(PZ.KESIK, f"{k}.png"))
        pl = PZ.parcalar(k, im0.size)
        for (bolge, _, c, aci), ((cx, cy), _) in zip(pl, ek):
            yy, xx = np.nonzero(bolge & (np.asarray(im0.convert("RGBA"))[..., 3] > 0))
            dd = np.hypot(xx - c[0], yy - c[1])
            i_ = int(np.argmax(dd))
            r = dd[i_] + 7
            th = math.atan2(yy[i_] - c[1], xx[i_] - c[0]) - math.radians(aci)    # ekranda (y aşağı)
            ts = th + np.radians(np.linspace(-16, 16, 24))
            arc = np.c_[cx + r * np.cos(ts), cy + r * np.sin(ts)]
            nok.append(fig_dunya(k2, ax, y, arc) / 1.0)
            nok.append(fig_dunya(k2, ax, y, [[cx, cy]]))
    pay = None
    path = os.path.join(KOK, urun, "4_hareket.jpg")
    yuk = 40 if n == 2 else 60
    tum = [p for _, x, y, _ in yer for p in ((x, y),)]
    ys = [y for _, _, y, _ in yer]
    pay = (-ax - 30, min(ys) - 40, ax + 30, max(ys) + 40 + yuk)
    j = cek(path, samples, masa_kur(yer, seed=14, pay=pay), G.yon(90), fill=0.80, fstop=8.0, nokta=nok)
    im = Image.open(path).convert("RGBA")
    d = ImageDraw.Draw(im)
    for i in range(0, len(j["nokta"]), 2):
        arc = np.asarray(j["nokta"][i])
        c = np.asarray(j["nokta"][i + 1][0])
        r = float(np.mean(np.hypot(*(arc - c).T)))
        a = np.degrees(np.arctan2(arc[:, 1] - c[1], arc[:, 0] - c[0]))
        a = np.unwrap(np.radians(a))
        yay_ok(im, c, r, math.degrees(a[0]), math.degrees(a[-1]))
    fb, fa = font(44, "600SemiBold"), font(28, "500Medium")
    ip = j["ipli"]
    for i, (k, _, _) in enumerate(satirlar):
        a_, b_ = ip[2 * i], ip[2 * i + 1]
        ust = min(a_[1], b_[1])
        ortala(d, BOY[0] / 2, ust - 118, HAREKET[k], fb, INK)
        ortala(d, BOY[0] / 2, ust - 56, AD[k], fa, GRI)
    logo(im)
    im.convert("RGB").save(path, quality=93)


GORSELLER = {"1_ana": g1_ana, "2_olcu": g2_olcu, "3_agacta": g3_agacta, "4_hareket": g4_hareket}


def main(args):
    samples = int(args[args.index("--ornek") + 1]) if "--ornek" in args else 64
    sadece = args[args.index("--sadece") + 1].split(",") if "--sadece" in args else list(GORSELLER)
    for u in [a for a in args if a in URUNLER]:
        urun, keys = URUNLER[u]
        os.makedirs(os.path.join(KOK, urun), exist_ok=True)
        hazirla(keys)
        for ad in sadece:
            GORSELLER[ad](urun, keys, samples)


if __name__ == "__main__":
    main(sys.argv[1:])
