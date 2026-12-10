"""Ağaç süsleri: orijinal 3D modeller (boyde_labs/agac_susu/3mf/<anahtar>.3mf, kullanıcının kendi modelleri, X2D
tam tabla). Her 3MF'te bir figür nesnesi, renk başına bir parça (ad "kirmizi - Kirmizi" gibi); tablada aynı figürün
kopyaları. Burada yalnız parçaların ağları okunur (bir kopya, yerel koordinat: z = 0 tabla, yani figürün ARKA yüzü;
renkli ayrıntılar üstte, ön yüzde).

  yukle(anahtar) -> {"renk adı": (V (N × 3) mm, F (M × 3))}   (önbellek: 3mf/_onbellek/<anahtar>.npz, git'e girmez)
  parcala(V, F) -> bağlı bileşenlere göre yüz etiketleri (oynayan parçalar ayrı bileşen)
"""
import math
import os
import re
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_model as M  # noqa: E402

KLASOR = os.path.join(M.KOK, "boyde_labs", "agac_susu", "3mf")
ONBELLEK = os.path.join(KLASOR, "_onbellek")

# kullanıcının verdiği gerçek filament renkleri
RENK = {"kirmizi": "#C0262D", "beyaz": "#F4EFE6", "siyah": "#262322", "yesil": "#2E6B3A", "kahve": "#8A5A35",
        "zencefil": "#B5713A", "altin": "#D4A72C", "ten": "#F1C9A6"}


def rgb(ad):
    h = RENK[ad].lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


_V = re.compile(rb'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"')
_T = re.compile(rb'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"')
_O = re.compile(rb'<object id="(\d+)"')


def yukle(key):
    yol = os.path.join(ONBELLEK, f"{key}.npz")
    if os.path.exists(yol):
        z = np.load(yol, allow_pickle=True)
        return {ad: (z[f"{ad}_V"], z[f"{ad}_F"]) for ad in z["adlar"]}
    with zipfile.ZipFile(os.path.join(KLASOR, f"{key}.3mf")) as zf:
        ayar = zf.read("Metadata/model_settings.config").decode()
        veri = zf.read("3D/Objects/object_1.model")
    adlar = re.findall(r'<part id="(\d+)"[^>]*>\s*<metadata key="name" value="([^"]+)"', ayar)
    ad_of = {int(i): a.split(" - ")[0].strip().lower() for i, a in adlar}
    out = {}
    basl = [(m.start(), int(m.group(1))) for m in _O.finditer(veri)] + [(len(veri), None)]
    for (s, oid), (e, _) in zip(basl[:-1], basl[1:]):
        parca = veri[s:e]
        V = np.array(_V.findall(parca), dtype=float)
        F = np.array(_T.findall(parca), dtype=np.int64)
        out[ad_of[oid]] = (V, F)
    os.makedirs(ONBELLEK, exist_ok=True)
    np.savez_compressed(yol, adlar=np.array(list(out)), **{f"{a}_V": v for a, (v, f) in out.items()},
                        **{f"{a}_F": f for a, (v, f) in out.items()})
    return out


def baski_sirasi(P):
    """Üst üste binen parçalar baskıdaki gibi: listede sonra gelen parça öncekinin üstüne yazar (kaplamalar gövdeye
    gömülü; ör. kurabiyenin beyaz yakası kırmızı düğmenin içinden geçer, baskıda düğme kırmızı çıkar). Her parçadan
    kendisinden sonraki parçaların hacmi çıkarılır (manifold3d); render'da iç içe geçen yüzeyler yarık gibi görünmesin.
    Önbellek: _onbellek/<anahtar>_baski.npz (anahtar: yukle'nin önbelleğiyle aynı ad)."""
    import manifold3d as m3
    adlar = list(P)
    ms = [m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32)))
          for V, F in P.values()]
    out = {}
    for i, a in enumerate(adlar):
        m = ms[i]
        if i + 1 < len(ms):
            m = m - m3.Manifold.batch_boolean(ms[i + 1:], m3.OpType.Add)
        me = m.to_mesh()
        out[a] = (np.asarray(me.vert_properties, float)[:, :3], np.asarray(me.tri_verts, np.int64))
    return out


def parcala(V, F):
    """Yüzlerin bağlı bileşenleri (ortak köşe; aynı konumdaki köşeler birleştirilir). Döner: yüz başına etiket."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True)
    inv = inv.ravel()
    Fi = inv[F]
    n = inv.max() + 1
    r = np.r_[Fi[:, 0], Fi[:, 1], Fi[:, 2]]
    c = np.r_[Fi[:, 1], Fi[:, 2], Fi[:, 0]]
    g = coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    return lab[Fi[:, 0]]


if __name__ == "__main__":
    for k in sys.argv[1:] or ["noel_baba", "kutup_ayisi", "zencefilli_kurabiye", "cam_agaci"]:
        P = yukle(k)
        print("==", k)
        for ad, (V, F) in P.items():
            lab = parcala(V, F)
            say = np.bincount(lab)
            print(f"  {ad:9s} V {len(V):7d} F {len(F):7d}  x {V[:, 0].min():6.2f}..{V[:, 0].max():6.2f} "
                  f"y {V[:, 1].min():6.2f}..{V[:, 1].max():6.2f} z {V[:, 2].min():5.2f}..{V[:, 2].max():5.2f} "
                  f"bileşen {len(say)} (büyükler {sorted(say)[::-1][:8]})")


# ------------------------------------------------------------------ figür: parçalar, eklemler, delik

AD_ANA = {"noel_baba": "kirmizi", "kutup_ayisi": "beyaz", "zencefilli_kurabiye": "zencefil", "cam_agaci": "yesil"}
_GRID = 0.1                                                 # üstten maske çözünürlüğü (mm)


def _maske(V, F, x0, y0, nx, ny):
    """Üçgenlerin üstten izdüşümü (dolu) → bool ızgara (ny × nx)."""
    from PIL import Image, ImageDraw
    im = Image.new("L", (nx, ny), 0)
    d = ImageDraw.Draw(im)
    P = (V[:, :2] - [x0, y0]) / _GRID
    for t in P[F]:
        d.polygon([(t[0, 0], t[0, 1]), (t[1, 0], t[1, 1]), (t[2, 0], t[2, 1])], fill=255)
    return np.asarray(im) > 0


def figur3d(key):
    """Döner: dict(parcalar=[(renk, V, F, bileşen)], bilesen={no: dict(eklem=(x, y), kok=no)}, delik=(x, y, r),
    T=kalınlık, ana=gövde bileşeni). V: mm, x/y figürün kutusuna göre ortalanmış, z 0 arka yüz .. T ön yüz.
    Bileşen: ana renkteki bağlı parçalar (gövde, kollar, bacaklar; çam ağacında katlar); renkli kaplamalar üzerinde
    durdukları bileşenle birlikte döner."""
    P = baski_sirasi(yukle(key))
    ana = AD_ANA[key]
    hepsi = np.vstack([v for v, f in P.values()])
    mn, mx = hepsi.min(0), hepsi.max(0)
    mer = np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, 0.0])
    P = {a: (v - mer, f) for a, (v, f) in P.items()}
    V, F = P[ana]
    lab = parcala(V, F)
    say = np.bincount(lab)
    sira = list(np.argsort(-say))
    x0, y0 = mn[0] - mer[0] - 1, mn[1] - mer[1] - 1
    nx, ny = int((mx[0] - mn[0] + 2) / _GRID) + 1, int((mx[1] - mn[1] + 2) / _GRID) + 1
    mask = {c: _maske(V, F[lab == c], x0, y0, nx, ny) for c in sira}
    parcalar = []
    for c in sira:
        parcalar.append((ana, V, F[lab == c], int(c)))
    for a, (v, f) in P.items():                                  # kaplamalar: altındaki bileşen
        if a == ana:
            continue
        lb = parcala(v, f)
        for c2 in np.unique(lb):
            ff = f[lb == c2]
            q = v[np.unique(ff)]
            ix = np.clip(((q[:, 0] - x0) / _GRID).astype(int), 0, nx - 1)
            iy = np.clip(((q[:, 1] - y0) / _GRID).astype(int), 0, ny - 1)
            oy = [mask[c][iy, ix].sum() for c in sira]
            parcalar.append((a, v, ff, int(sira[int(np.argmax(oy))])))
    # eklemler
    from scipy import ndimage as ndi
    govde = int(sira[0])
    bilesen = {govde: dict(eklem=None, kok=None)}
    if key == "cam_agaci":                                       # katlar alttan üste: alt (gövde) ← orta ← üst
        ys = {int(c): V[np.unique(F[lab == c])][:, 1].mean() for c in sira}
        kat = sorted(ys, key=ys.get)
        govde = kat[0]
        bilesen = {govde: dict(eklem=None, kok=None)}
        for alt, ust in zip(kat[:-1], kat[1:]):
            q = V[np.unique(F[lab == ust])]
            ymax_alt = V[np.unique(F[lab == alt])][:, 1].max()
            top = q[q[:, 1] < ymax_alt]
            bilesen[ust] = dict(eklem=(float(top[:, 0].mean()), float(top[:, 1].mean())), kok=alt)
    else:
        r = int(1.5 / _GRID)
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        kapali = ndi.binary_closing(mask[govde], xx ** 2 + yy ** 2 <= r * r, iterations=1)
        for c in sira[1:]:
            q = V[np.unique(F[lab == c])]
            ix = np.clip(((q[:, 0] - x0) / _GRID).astype(int), 0, nx - 1)
            iy = np.clip(((q[:, 1] - y0) / _GRID).astype(int), 0, ny - 1)
            ic = q[kapali[iy, ix]]
            bilesen[int(c)] = dict(eklem=(float(ic[:, 0].mean()), float(ic[:, 1].mean())), kok=govde)
    # askı deliği: tüm figürün üstten silüetindeki kapalı boşluklardan en üstteki
    tum = np.zeros((ny, nx), bool)
    for c in sira:
        tum |= mask[c]
    bos, n = ndi.label(~tum)
    en_ust = None
    for i in range(1, n + 1):
        m = bos == i
        if m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any():
            continue
        yi, xi = np.nonzero(m)
        if len(yi) < 30:
            continue
        cy = y0 + yi.mean() * _GRID
        if en_ust is None or cy > en_ust[1]:
            en_ust = (x0 + xi.mean() * _GRID, cy, math.sqrt(len(yi) / math.pi) * _GRID)
    T = float(max(v[:, 2].max() for v, _ in P.values()))
    return dict(parcalar=parcalar, bilesen=bilesen, delik=en_ust, T=T, ana=govde,
                boyut=(float(mx[0] - mn[0]), float(mx[1] - mn[1])))


def rot2(a, c):
    """xy düzleminde c çevresinde a derece (saat yönünün tersi) döndüren 4 × 4."""
    t = math.radians(a)
    R = np.eye(4)
    R[:2, :2] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
    R[:2, 3] = np.asarray(c) - R[:2, :2] @ np.asarray(c)
    return R


def poz_matrisleri(fg, poz):
    """poz: {bileşen: açı}. Döner {bileşen: 4 × 4} (zincir: kökün dönüşü çocuklara da uygulanır)."""
    out = {}

    def m(c):
        if c in out:
            return out[c]
        b = fg["bilesen"][c]
        if b["kok"] is None:
            out[c] = np.eye(4)
            return out[c]
        K = m(b["kok"])
        e = K @ np.array([b["eklem"][0], b["eklem"][1], 0.0, 1.0])
        out[c] = rot2(poz.get(c, 0.0), e[:2]) @ K
        return out[c]
    for c in fg["bilesen"]:
        m(c)
    return out
