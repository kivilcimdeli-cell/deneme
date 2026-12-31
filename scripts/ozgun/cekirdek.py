"""BOYDE özgün ürünler: ortak biçim dili ve modelleme araçları.

Bütün modeller sıfırdan, işaretli uzaklık alanlarıyla (SDF, mm) çizilir; hazır model kullanılmaz. Ortak dil: yumuşak
hacimler, üç katmanlı taban (en üstteki turuncu, logodaki gibi), turuncu yanaklar, her üründe BOYDE simgesi.
Ön yüz -y, yukarı +z. Bir ürün Parca listesidir; her parça kapalı bir ağdır (3MF'e aynen gider).
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, map_coordinates
from skimage.measure import marching_cubes

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(KOK, "scripts", "fonts")

RENK = {"murekkep": "#17181C", "kagit": "#F4F1EA", "turuncu": "#FF5A1F", "kum": "#D9C9A8", "krem": "#F3E3C3",
        "gri": "#8B8E94", "koyugri": "#3A3C42", "lila": "#B79AE8", "mor": "#6A45C9", "pembe": "#F59AB5", "gul": "#E8467C",
        "nane": "#8FDCC0", "yesil": "#3FA34D", "gok": "#7CC4F2", "mavi": "#2462D6", "lacivert": "#1C2B5A",
        "sari": "#FFC928", "kirmizi": "#DB2B2B", "kahve": "#8A5A3A", "acikkahve": "#B9835A", "cay": "#B5391B",
        "beyaz": "#FFFFFF", "turkuaz": "#1FA7A8", "metal": "#C9CCD1", "limon": "#C9E265", "tahta": "#E3B982",
        "bakir": "#C9743F", "fosfor": "#CFF5B0", "simit": "#C47A34", "susam": "#F2DDA8"}


class Parca:
    """ad, köşeler (n,3), yüzler (m,3), renk anahtarı, tür (pla / metal / saydam)."""

    def __init__(self, ad, V, F, renk, tur="pla"):
        self.ad, self.V, self.F, self.renk, self.tur = ad, np.asarray(V, float), np.asarray(F, int), renk, tur

    def tasi(self, M):
        V = self.V @ M[:3, :3].T + M[:3, 3]
        return Parca(self.ad, V, self.F, self.renk, self.tur)

    def boya(self, renk):
        return Parca(self.ad, self.V, self.F, renk, self.tur)


# ---------------------------------------------------------------- dönüşümler

def T(x=0, y=0, z=0):
    M = np.eye(4)
    M[:3, 3] = x, y, z
    return M


def R(eksen, d):
    a = np.radians(d)
    c, s = np.cos(a), np.sin(a)
    M = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[eksen]
    M[i, i] = M[j, j] = c
    M[i, j], M[j, i] = -s, s
    return M


def S(k):
    M = np.eye(4)
    M[:3, :3] *= k
    return M


def tasi(parcalar, *M):
    m = np.eye(4)
    for q in M:
        m = m @ q
    return [p.tasi(m) for p in parcalar]


def renkle(parcalar, **d):
    """Eski renk -> yeni renk (anahtar adlarıyla)."""
    return [p.boya(d.get(p.renk, p.renk)) for p in parcalar]


def sinir(parcalar):
    V = np.vstack([p.V for p in parcalar])
    return V.min(0), V.max(0)


# ---------------------------------------------------------------- SDF ilkelleri (P = (x, y, z) dizileri)

def kure(c, r):
    return lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r


def elips(c, r):
    def f(x, y, z):
        a, b, d = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
        k0 = np.sqrt(a * a + b * b + d * d) + 1e-9
        k1 = np.sqrt((a / r[0]) ** 2 + (b / r[1]) ** 2 + (d / r[2]) ** 2) + 1e-9
        return k0 * (k0 - 1) / k1
    return f


def kapsul(a, b, r, r2=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = d @ d + 1e-12

    def f(x, y, z):
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / L, 0, 1)
        q = np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2)
        return q - (r if r2 is None else r + (r2 - r) * t)
    return f


def yol(noktalar, r):
    """Noktalardan geçen tüp; r sayı ya da nokta başına liste."""
    n = len(noktalar)
    rr = [r] * n if np.isscalar(r) else r
    return birlik(*[kapsul(noktalar[i], noktalar[i + 1], rr[i], rr[i + 1]) for i in range(n - 1)])


def kutu(c, b, r=0.0):
    """Yuvarlak kenarlı kutu; b tam ölçüler."""
    h = np.asarray(b, float) / 2 - r

    def f(x, y, z):
        q = [np.abs(x - c[0]) - h[0], np.abs(y - c[1]) - h[1], np.abs(z - c[2]) - h[2]]
        d = np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q))
        return d + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    return f


def silindir(c, r, h, y=0.0, r2=None):
    """z ekseninde silindir / kesik koni (tabanı c); y kenar yuvarlaması."""
    r2 = r if r2 is None else r2

    def f(x, y_, z):
        q = np.sqrt((x - c[0]) ** 2 + (y_ - c[1]) ** 2)
        t = np.clip((z - c[2]) / h, 0, 1)
        egim = np.hypot(h, r2 - r) / h
        a = (q - (r + (r2 - r) * t)) / egim + y
        b = np.abs(z - c[2] - h / 2) - h / 2 + y
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - y
    return f


def simit(c, Rr, r, eksen="z"):
    def f(x, y, z):
        p = [x - c[0], y - c[1], z - c[2]]
        k = "xyz".index(eksen)
        e = p.pop(k)
        return np.sqrt((np.sqrt(p[0] ** 2 + p[1] ** 2) - Rr) ** 2 + e ** 2) - r
    return f


def uzat(f2, z0, z1, r=0.0):
    """2B alan (u, v) -> z0..z1 arası levha, r kenar yuvarlaması."""
    def f(x, y, z):
        a = f2(x, y) + r
        b = np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r
        return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
    return f


def birlik(*f):
    def g(x, y, z):
        d = f[0](x, y, z)
        for q in f[1:]:
            d = np.minimum(d, q(x, y, z))
        return d
    return g


def erit(k, *f):
    """Yumuşak birleşim (k mm)."""
    def g(x, y, z):
        d = f[0](x, y, z)
        for q in f[1:]:
            e = q(x, y, z)
            h = np.maximum(k - np.abs(d - e), 0) / k
            d = np.minimum(d, e) - h * h * k / 4
        return d
    return g


def kes(a, *b, k=0.0):
    def g(x, y, z):
        d = a(x, y, z)
        for q in b:
            e = -q(x, y, z)
            if k:
                h = np.maximum(k - np.abs(d - e), 0) / k
                d = np.maximum(d, e) + h * h * k / 4
            else:
                d = np.maximum(d, e)
        return d
    return g


def kesisim(*f):
    def g(x, y, z):
        d = f[0](x, y, z)
        for q in f[1:]:
            d = np.maximum(d, q(x, y, z))
        return d
    return g


def sis(f, m):
    return lambda x, y, z: f(x, y, z) - m


def don(f, M):
    """SDF'i M ile taşır / döndürür."""
    Q = np.linalg.inv(M)

    def g(x, y, z):
        return f(*(Q[i, 0] * x + Q[i, 1] * y + Q[i, 2] * z + Q[i, 3] for i in range(3)))
    return g


def ag(ad, f, lo, hi, renk, h=0.45, tur="pla"):
    """SDF -> kapalı üçgen ağ (Parca). lo, hi kutunun köşeleri."""
    lo, hi = np.asarray(lo, float) - 2 * h, np.asarray(hi, float) + 2 * h
    n = np.maximum(np.ceil((hi - lo) / h).astype(int) + 1, 4)
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    x, y, z = np.meshgrid(*ax, indexing="ij", sparse=True)
    d = np.broadcast_to(f(x, y, z), n).astype(np.float32).copy()
    for i in range(3):                                          # kutudan taşan yer kapatılır
        s = [slice(None)] * 3
        for u in (0, -1):
            s[i] = u
            d[tuple(s)] = np.maximum(d[tuple(s)], h)
    if d.min() >= 0:
        raise ValueError(f"{ad}: boş")
    V, F, _, _ = marching_cubes(d, 0.0, spacing=(h, h, h))
    return Parca(ad, V + lo, F[:, ::-1], renk, tur)


# ---------------------------------------------------------------- 2B alanlar: yazı, çokgen, simge

def _raster(im, oran, x0, y0):
    a = np.asarray(im) > 127
    d = (distance_transform_edt(~a) - distance_transform_edt(a)) / oran

    def f(u, v):
        u, v = np.broadcast_arrays(u, v)
        r, c = (y0 - v) * oran, (u - x0) * oran
        e = map_coordinates(d, [np.clip(r, 0, d.shape[0] - 1).ravel(), np.clip(c, 0, d.shape[1] - 1).ravel()], order=1)
        dis = np.hypot(r - np.clip(r, 0, d.shape[0] - 1), c - np.clip(c, 0, d.shape[1] - 1)) / oran
        return e.reshape(u.shape) + dis
    return f


def yazi2(t, boy, font="SpaceGrotesk_700Bold.ttf", ara=0.0):
    """Yazı; büyük harf boyu `boy` mm, ortası (0, 0). f.en: genişlik."""
    oran = 24.0
    fn = ImageFont.truetype(os.path.join(FONT, font), 400)
    b = fn.getbbox("H")
    px = 400 * boy * oran / (b[3] - b[1])
    fn = ImageFont.truetype(os.path.join(FONT, font), max(8, int(px)))
    b = fn.getbbox("H")
    ws = [fn.getlength(h) + ara * oran for h in t]
    W, pad = int(sum(ws) - ara * oran), int(2 * oran)
    im = Image.new("L", (W + 2 * pad, int((b[3] - b[1]) * 1.9) + 2 * pad), 0)
    dr = ImageDraw.Draw(im)
    x = pad
    orta = im.height / 2
    for h, w in zip(t, ws):
        dr.text((x, orta - (b[1] + b[3]) / 2), h, font=fn, fill=255)
        x += w
    f = _raster(im, oran, -im.width / 2 / oran, orta / oran)
    f.en = W / oran
    return f


def cokgen2(noktalar, oran=16.0):
    """Çokgen (ya da çokgenler listesi: ilki dış, ötekiler delik)."""
    ps = [np.asarray(p, float) for p in (noktalar if np.ndim(noktalar[0]) == 2 else [noktalar])]
    lo, hi = ps[0].min(0) - 1.5, ps[0].max(0) + 1.5
    W, H = ((hi - lo) * oran).astype(int) + 1
    im = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(im)
    for i, p in enumerate(ps):
        dr.polygon([((x - lo[0]) * oran, (hi[1] - y) * oran) for x, y in p], fill=0 if i else 255)
    return _raster(im, oran, lo[0], hi[1])


def kutu2(c, b, r=0.0):
    def f(u, v):
        p, q = np.abs(u - c[0]) - b[0] / 2 + r, np.abs(v - c[1]) - b[1] / 2 + r
        return np.sqrt(np.maximum(p, 0) ** 2 + np.maximum(q, 0) ** 2) + np.minimum(np.maximum(p, q), 0) - r
    return f


def birlik2(*f):
    def g(u, v):
        d = f[0](u, v)
        for q in f[1:]:
            d = np.minimum(d, q(u, v))
        return d
    return g


def simge2(s, c=(0.0, 0.0)):
    """BOYDE simgesi (nozul ve üç katman), boy s mm, ortası c. Döner (ana, turuncu katman)."""
    def k(x0, y0, x1, y1, r):
        return kutu2((c[0] + (x0 + x1 - 1) / 2 * s, c[1] + (y0 + y1 - 1) / 2 * s), ((x1 - x0) * s, (y1 - y0) * s), r * s)
    koni = cokgen2([(c[0] + (x - 0.5) * s, c[1] + (y - 0.5) * s) for x, y in
                    ((0.47, 0.76), (0.82, 0.76), (0.82, 0.70), (0.69, 0.46), (0.60, 0.46), (0.47, 0.70))], max(16, 160 / s))
    ana = birlik2(k(0.37, 0.80, 0.92, 1.0, 0.045), koni, k(0.0, 0.155, 1.0, 0.262, 0.05), k(0.0, 0.0, 1.0, 0.107, 0.05))
    return ana, k(0.0, 0.31, 0.68, 0.417, 0.05)


# ---------------------------------------------------------------- yüzeye işlenen ögeler

def _uv(yon):
    """Bakış yönüne göre (u, v, derinlik): on (-y), arka (+y), ust (+z), alt (-z)."""
    return {"on": lambda x, y, z: (x, z, -y), "arka": lambda x, y, z: (-x, z, y), "ust": lambda x, y, z: (x, y, z),
            "alt": lambda x, y, z: (-x, y, -z), "sag": lambda x, y, z: (y, z, x), "sol": lambda x, y, z: (-y, z, -x)}[yon]


def isle(ad, govde, f2, yon, kutu_, renk, kabar=0.35, der=0.8, taban=0.0, h=0.2):
    """2B deseni gövdenin yüzeyine oturtur: yüzeyden `kabar` mm çıkan, `der` mm giren ayrı renkli parça.
    kutu_: (u0, v0, u1, v1); taban: yalnız bu derinlikten ötesi (arka yüze taşmasın)."""
    q = _uv(yon)

    def f(x, y, z):
        u, v, w = q(x, y, z)
        g = govde(x, y, z)
        return np.maximum(np.maximum(np.maximum(g - kabar, -der - g), f2(u, v)), taban - w)
    u0, v0, u1, v1 = kutu_
    D = isle.derinlik
    lo, hi = {"on": ((u0, -D, v0), (u1, -taban, v1)), "arka": ((-u1, taban, v0), (-u0, D, v1)),
              "ust": ((u0, v0, taban), (u1, v1, D)), "alt": ((-u1, v0, -D), (-u0, v1, -taban)),
              "sag": ((taban, u0, v0), (D, u1, v1)), "sol": ((-D, -u1, v0), (-taban, -u0, v1))}[yon]
    lo, hi = _daralt(f, np.array(lo, float), np.array(hi, float))
    return ag(ad, f, lo, hi, renk, h)


isle.derinlik = 60.0


def _daralt(f, lo, hi, n=56):
    """Boş hacmi kırpar: ince örgü yalnız parçanın olduğu yerde kurulsun."""
    ax = [np.linspace(lo[i], hi[i], n) for i in range(3)]
    x, y, z = np.meshgrid(*ax, indexing="ij", sparse=True)
    d = np.broadcast_to(f(x, y, z), (n, n, n))
    adim = (hi - lo) / (n - 1)
    m = d < np.linalg.norm(adim) * 0.9
    if not m.any():
        return lo, hi
    out_lo, out_hi = lo.copy(), hi.copy()
    for i in range(3):
        k = np.where(m.any(axis=tuple(j for j in range(3) if j != i)))[0]
        out_lo[i], out_hi[i] = max(lo[i], ax[i][k[0]] - adim[i]), min(hi[i], ax[i][k[-1]] + adim[i])
    return out_lo, out_hi


def simge(govde, s, c, yon, renk="kagit", taban=0.0, turuncu="turuncu", kabar=0.35):
    a, t = simge2(s, c)
    k = (c[0] - s * 0.55, c[1] - s * 0.55, c[0] + s * 0.55, c[1] + s * 0.55)
    h = min(0.2, s / 45)
    return [isle("BOYDE simgesi", govde, a, yon, k, renk, kabar, taban=taban, h=h),
            isle("BOYDE turuncu katman", govde, t, yon, k, turuncu, kabar, taban=taban, h=h)]


def yazi(govde, t, boy, c, yon, renk="kagit", taban=0.0, kabar=0.35, font="SpaceGrotesk_700Bold.ttf", ara=0.0, der=0.8):
    f = yazi2(t, boy, font, ara)
    g = lambda u, v: f(u - c[0], v - c[1])  # noqa: E731
    k = (c[0] - f.en / 2 - 0.6, c[1] - boy * 0.95, c[0] + f.en / 2 + 0.6, c[1] + boy * 0.95)
    return [isle(f"Yazı {t}", govde, g, yon, k, renk, kabar, taban=taban, h=min(0.2, boy / 22), der=der)]


def yuz(govde, c, s, hal="mutlu", yon="on", taban=0.0, renk="murekkep", yanak="turuncu", ara=1.0):
    """BOYDE yüzü: oval gözler ve ışıltı, turuncu yanak, küçük ağız. s: göz aralığının yarısı (mm)."""
    cx, cz = c
    k = lambda r: (cx - r * s, cz - r * s, cx + r * s, cz + r * s)  # noqa: E731
    dx = s * ara

    def oval(x0, z0, a, b):
        return lambda u, v: (np.sqrt(((u - x0) / a) ** 2 + ((v - z0) / b) ** 2) - 1) * min(a, b)

    def yay(x0, z0, r, t, alt=True, ac=0.45):
        def f(u, v):
            p, q = u - x0, (v - z0) * (1 if alt else -1)
            d = np.abs(np.hypot(p, q) - r) - t
            uc = np.hypot(np.abs(p) - r * np.cos(ac), q + r * np.sin(ac)) - t
            return np.where(q < -r * np.sin(ac), d, uc)
        return f
    e, goz = 0.23 * s, []
    if hal in ("mutlu", "saskin"):
        goz = [oval(cx + i * dx, cz, e, e * 1.32) for i in (-1, 1)]
    elif hal == "uykulu":
        goz = [yay(cx + i * dx, cz + 0.1 * s, 0.26 * s, 0.075 * s) for i in (-1, 1)]
    elif hal == "gulen":
        goz = [yay(cx + i * dx, cz - 0.1 * s, 0.26 * s, 0.075 * s, False) for i in (-1, 1)]
    elif hal == "kizgin":
        goz = [oval(cx + i * dx, cz, e, e * 1.2) for i in (-1, 1)]
        goz += [(lambda i: lambda u, v: np.maximum(np.abs((v - cz - 0.42 * s) - i * 0.4 * (u - cx - i * dx)) - 0.075 * s,
                                                  np.abs(u - cx - i * dx) - 0.33 * s))(i) for i in (-1, 1)]
    agiz = oval(cx, cz - 0.42 * s, 0.15 * s, 0.2 * s) if hal == "saskin" else \
        yay(cx, cz - (0.25 if hal != "kizgin" else 0.62) * s, 0.24 * s, 0.07 * s, hal != "kizgin")
    P = [isle("Göz ve ağız", govde, birlik2(*goz, agiz), yon, k(1.9), renk, 0.4, taban=taban, h=min(0.22, s / 20))]
    if hal in ("mutlu", "saskin", "kizgin"):
        P.append(isle("Göz ışığı", govde, birlik2(*[oval(cx + i * dx - 0.07 * s, cz + 0.12 * s, 0.08 * s, 0.09 * s) for i in
                                                    (-1, 1)]), yon, k(1.6), "beyaz", 0.55, taban=taban, h=min(0.12, s / 40)))
    if yanak:
        P.append(isle("Yanak", govde, birlik2(*[oval(cx + i * dx * 1.38, cz - 0.42 * s, 0.24 * s, 0.16 * s) for i in (-1, 1)]),
                      yon, k(2.1), yanak, 0.3, taban=taban, h=min(0.22, s / 20)))
    return P


def katman_taban(r, h=9.0, ana="murekkep", z=0.0, ara=0.5, kare=None):
    """Marka tabanı: üst üste üç yuvarlak katman, en üstteki turuncu (logodaki gibi)."""
    t = (h - 2 * ara) / 3
    P = []
    for i in range(3):
        z0 = z + i * (t + ara)
        f = silindir((0, 0, z0), r, t, t * 0.45) if kare is None else kutu((0, 0, z0 + t / 2), (kare[0], kare[1], t), t * 0.45)
        a, b = (r, r) if kare is None else (kare[0] / 2, kare[1] / 2)
        P.append(ag(f"Taban katmanı {i + 1}", f, (-a, -b, z0), (a, b, z0 + t), "turuncu" if i == 2 else ana, 0.4))
    f = silindir((0, 0, z + 0.3), r - 1.2, h - 0.8) if kare is None else kutu((0, 0, z + h / 2 - 0.1), (kare[0] - 2.4, kare[1] - 2.4, h - 0.8))
    a, b = (r, r) if kare is None else (kare[0] / 2, kare[1] / 2)
    P.append(ag("Taban göbeği", f, (-a, -b, z), (a, b, z + h), ana, 0.6))
    return P


def halka(p=(0, 0, 0), yon=0.0, egik=0.0, bakla=3, buyuk=9.0):
    """Çelik anahtarlık halkası: p'den yukarı birkaç bakla ve bölünmüş halka."""
    P = []
    z = 0.0
    for i in range(bakla):
        f = birlik(*[kapsul((s * 1.5, 0, z + 0.8), (s * 1.5, 0, z + 4.0), 0.55) for s in (-1, 1)],
                   kesisim(simit((0, 0, z + 4.0), 1.5, 0.55, "y"), lambda x, y, q, z=z: z + 4.0 - q),
                   kesisim(simit((0, 0, z + 0.8), 1.5, 0.55, "y"), lambda x, y, q, z=z: q - z - 0.8))
        b = [ag("Zincir", f, (-2.2, -0.6, z - 1.4), (2.2, 0.6, z + 6.2), "metal", 0.22, "metal")]
        P += tasi(b, R("z", 90 * (i % 2)))
        z += 3.9
    f = birlik(simit((0, 0, z + buyuk), buyuk, 0.75, "y"), simit((0, 1.3, z + buyuk), buyuk, 0.75, "y"))
    P += tasi([ag("Halka", f, (-buyuk - 1, -1, z - 1), (buyuk + 1, 2.2, z + 2 * buyuk + 1), "metal", 0.3, "metal")],
              R("z", 90 * (bakla % 2)))
    return tasi(P, T(*p), R("z", yon), R("y", egik))


def kulp(c, r=2.9, t=1.5, eksen="y"):
    """Halka geçen baskı kulağı (SDF)."""
    return simit(c, r, t, eksen)
