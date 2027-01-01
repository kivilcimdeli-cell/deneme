"""BOYDE Sevgililer Günü: modelleme araçları (manifold3d, mm). Ön yüz -y, yukarı +z. Her parça kapalı ağdır."""
import functools
import math
import os

import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from manifold3d import CrossSection, JoinType, Manifold, OpType

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(KOK, "scripts", "fonts")
F = {"el": "Pacifico-Regular", "zarif": "Playball-Regular", "serif": "Fraunces-SemiBold", "italik": "Fraunces-SemiBoldItalic",
     "sans": "Outfit-SemiBold", "kalin": "Outfit-ExtraBold", "blok": "Poppins-ExtraBold", "mini": "Poppins-SemiBold"}
RENK = {"bordo": "#6B1020", "kirmizi": "#B3121F", "gul": "#D98A8C", "pudra": "#EBC9C1", "krem": "#F3E9DA", "beyaz": "#F7F4EE", "siyah": "#17161A",
        "antrasit": "#34343A", "gece": "#14213F", "altin": "#C59A4A", "yesil": "#41583C", "ceviz": "#6A4630", "gri": "#A9A6A3", "turuncu": "#FF5A1F",
        "gumus": "#D5D7DB", "isik": "#FFC98A", "ekran": "#08090C"}


class Parca:
    def __init__(self, ad, V, F_, renk, tur="pla", uv=None, resim=None, guc=None):
        self.ad, self.V, self.F, self.renk, self.tur = ad, np.asarray(V, float), np.asarray(F_, int), renk, tur
        self.uv, self.resim, self.guc = uv, resim, guc

    def tasi(self, M):
        return Parca(self.ad, self.V @ M[:3, :3].T + M[:3, 3], self.F, self.renk, self.tur, self.uv, self.resim, self.guc)


def p(ad, m, renk, tur="pla", guc=None):
    if m.is_empty():
        raise ValueError(f"{ad}: boş parça")
    g = m.to_mesh()
    return Parca(ad, np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), renk, tur, guc=guc)


def T(x=0, y=0, z=0):
    M = np.eye(4)
    M[:3, 3] = x, y, z
    return M


def R(e, d):
    a = math.radians(d)
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[e]
    M[i, i] = M[j, j] = c
    M[i, j], M[j, i] = -s, s
    return M


def tasi(P, *Ms):
    M = np.eye(4)
    for m in Ms:
        M = M @ m
    return [q.tasi(M) for q in P]


def sinir(P):
    return np.min([q.V.min(0) for q in P], 0), np.max([q.V.max(0) for q in P], 0)


def otur(P):
    return tasi(P, T(0, 0, -sinir(P)[0][2]))


def diz(*gr):
    out = []
    for g in gr:
        P, x, y, a = (*g, 0, 0, 0)[:4] if len(g) < 4 else g[:4]
        out += tasi(P, T(x, y, 0), R("z", a))
    return out


# ------------------------------------------------------------ 2B

@functools.lru_cache(None)
def _font(ad):
    yol = os.path.join(FONT, F.get(ad, ad) + ".ttf")
    t = TTFont(yol)
    return t, t.getGlyphSet(), hb.Font(hb.Face(hb.Blob.from_file_path(yol)))


def yazi2(s, boy, font="sans", ara=0.0, hiza="o", kalin=0.0):
    """Metin alanı; boy = büyük harf yüksekliği (mm), ara = harf arası (mm). Ortası (0,0): büyük harf ortası."""
    t, gs, hf = _font(font)
    k = boy / (getattr(t["OS/2"], "sCapHeight", 0) or 700)
    b = hb.Buffer()
    b.add_str(s)
    b.guess_segment_properties()
    b.language = "tr"
    hb.shape(hf, b, {"kern": True, "liga": ara == 0, "calt": True})
    hep, x = CrossSection(), 0.0
    for gi, gp in zip(b.glyph_infos, b.glyph_positions):
        if gi.codepoint == 0:
            raise ValueError(f"{font}: '{s}' içinde eksik harf")
        pen = DecomposingRecordingPen(gs)
        gs[t.getGlyphName(gi.codepoint)].draw(pen)
        cs, c, son = [], [], None
        for op, a in pen.value:
            if op == "moveTo":
                c, son = [a[0]], a[0]
            elif op == "lineTo":
                c.append(a[0])
                son = a[0]
            elif op == "qCurveTo":
                pts = list(a)
                if pts[-1] is None:
                    pts[-1] = son
                on = [((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2) for i in range(len(pts) - 2)] + [pts[-1]]
                for q, e in zip(pts[:-1], on):
                    c += [((1 - u) ** 2 * son[0] + 2 * u * (1 - u) * q[0] + u * u * e[0], (1 - u) ** 2 * son[1] + 2 * u * (1 - u) * q[1] + u * u * e[1]) for u in np.linspace(0, 1, 9)[1:]]
                    son = e
            elif op == "curveTo":
                q1, q2, e = a
                c += [tuple((1 - u) ** 3 * son[i] + 3 * u * (1 - u) ** 2 * q1[i] + 3 * u * u * (1 - u) * q2[i] + u ** 3 * e[i] for i in (0, 1)) for u in np.linspace(0, 1, 13)[1:]]
                son = e
            elif op in ("closePath", "endPath") and len(c) > 2:
                cs.append(c)
        if cs:
            g = CrossSection.non_zero([[((u + gp.x_offset) * k + x, (v + gp.y_offset) * k) for u, v in c] for c in cs])
            hep = hep + g
        x += gp.x_advance * k + ara
    if kalin:
        hep = hep.offset(kalin, JoinType.Round, 2.0, 48)
    a = hep.bounds()
    dx = {"o": -(a[0] + a[2]) / 2, "s": -a[0], "r": -a[2]}[hiza]
    return hep.translate((dx, -boy / 2))


def en(cs):
    a = cs.bounds()
    return a[2] - a[0]


def sigdir(s, boy, font, gen, **k):
    """Metni en çok `gen` mm genişliğe sığdırır."""
    c = yazi2(s, boy, font, **k)
    return c if en(c) <= gen else yazi2(s, boy * gen / en(c), font, **k)


def kalp2(w, sivri=0.02):
    yr = [((0, -0.93), (-0.36, -0.60), (-1.0, -0.22), (-1.0, 0.32)), ((-1.0, 0.72), (-0.74, 0.93), (-0.48, 0.93)), ((-0.24, 0.93), (-0.07, 0.79), (0, 0.60))]
    pts, son = [], None
    for q in yr:
        q = q if son is None else (son, *q)
        pts += [tuple((1 - u) ** 3 * q[0][i] + 3 * u * (1 - u) ** 2 * q[1][i] + 3 * u * u * (1 - u) * q[2][i] + u ** 3 * q[3][i] for i in (0, 1)) for u in np.linspace(0, 1, 41)[:-1]]
        son = q[3]
    pts += [son] + [(-x, y) for x, y in pts[:0:-1]]
    c = CrossSection.non_zero([[(x * w / 2, y * w / 2) for x, y in pts]])
    return c.offset(-w * sivri, JoinType.Round, 2.0, 48).offset(w * sivri, JoinType.Round, 2.0, 48)


def kutu2(w, h, r=0.0):
    if r <= 0:
        return CrossSection.square((w, h), True)
    return CrossSection.square((w - 2 * r, h - 2 * r), True).offset(r, JoinType.Round, 2.0, 48)


def daire(r):
    return CrossSection.circle(r, 128)


def cizgi2(pts, g):
    """Yuvarlak uçlu çizgi."""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        out.append(CrossSection.hull(CrossSection.circle(g / 2, 16).translate(tuple(a)) + CrossSection.circle(g / 2, 16).translate(tuple(b))))
    return CrossSection.batch_boolean(out, OpType.Add) if len(out) > 1 else out[0]


# ------------------------------------------------------------ 3B

def cik(cs, h, z=0.0, pah=0.0):
    """Çıkıntı; pah > 0 üst kenarı yumuşatır."""
    if not pah:
        return cs.extrude(h).translate((0, 0, z))
    n = 5 if pah < 2.5 else 14
    ms = [cs.extrude(h - pah)]
    for i in range(n):
        a0, a1 = math.pi / 2 * i / n, math.pi / 2 * (i + 1) / n
        ms.append(cs.offset(-pah * (1 - math.cos(a1)), JoinType.Round, 2.0, 48).extrude(pah * (math.sin(a1) - math.sin(a0)) + 0.001).translate((0, 0, h - pah + pah * math.sin(a0) - 0.001)))
    return Manifold.batch_boolean(ms, OpType.Add).translate((0, 0, z))


def dik(m):
    """Yatık çizimi ayağa kaldırır: y -> z, kalınlık öne (-y)."""
    return m.rotate((90, 0, 0))


def tup(pts, r, n=20, uc=True):
    """Eğri boyunca boru (kapalı ağ)."""
    P_ = np.asarray(pts, float)
    r = np.broadcast_to(np.asarray(r, float), (len(P_),))
    t = np.gradient(P_, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t[0], [0.3, 0.1, 1.0] if abs(t[0][2]) < 0.9 else [1.0, 0, 0])
    V = []
    for c, d, rr in zip(P_, t, r):
        u = u - d * (u @ d)
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        V += [c + rr * (math.cos(a) * u + math.sin(a) * w) for a in np.arange(n) * 2 * math.pi / n]
    m = len(P_)
    Fs = [f for i in range(m - 1) for j in range(n) for f in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + j), (i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]
    V += [P_[0], P_[-1]]
    Fs += [(m * n, (j + 1) % n, j) for j in range(n)] + [(m * n + 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n) for j in range(n)]
    return np.array(V), np.array(Fs)


def kabuk(G, kal):
    """(nu, nv, 3) yüzey ızgarasını kalınlık vererek kapalı kabuğa çevirir."""
    nu, nv, _ = G.shape
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1))
    n /= np.linalg.norm(n, axis=2)[..., None] + 1e-9
    a, b = (G + n * kal / 2).reshape(-1, 3), (G - n * kal / 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    k = (i * nv + j).ravel()
    U = np.vstack([np.c_[k, k + nv, k + 1], np.c_[k + 1, k + nv, k + nv + 1]])
    N = nu * nv
    kenar = [j for j in range(nv)] + [i * nv + nv - 1 for i in range(1, nu)] + [(nu - 1) * nv + j for j in range(nv - 2, -1, -1)] + [i * nv for i in range(nu - 2, 0, -1)]
    Y = [f for x, y in zip(kenar, kenar[1:] + kenar[:1]) for f in ((x, y, x + N), (y, y + N, x + N))]
    return np.vstack([a, b]), np.vstack([U, U[:, ::-1] + N, np.array(Y)])


def imza(w=9.0):
    """Küçük BOYDE yazısı (tabanın arkası ya da altı için)."""
    return yazi2("BOYDE", w / 5.2, "sans", ara=w / 30)


def halka(x, y, z, r=13.0, d=2.0, a=0):
    t = np.linspace(0, 2 * math.pi, 73)
    V, Fa = tup(np.c_[r * np.cos(t), np.zeros(73), r * np.sin(t)], d / 2, 14)
    return tasi([Parca("Çelik halka", V, Fa, "gumus", "metal")], T(x, y, z), R("z", a))
