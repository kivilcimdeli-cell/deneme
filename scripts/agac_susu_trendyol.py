"""BOYDE LABS – Yılbaşı ağaç süsleri: Trendyol paket görselleri (kullanıcının 4 ürünlük isteği).

Figürler ORİJİNAL 3D MODELLERDEN (boyde_labs/agac_susu/3mf/<anahtar>.3mf, kullanıcının kendi modelleri; renk başına bir
parça) çekilir; yeniden çizim yok. Renkler kullanıcının verdiği gerçek filament renkleri (agac_susu_3mf.RENK). Yüzey:
hafif mat PLA; yan kenarlarda 0,12 mm katman izleri (modelin baskı katmanı), üst yüzde silik baskı çizgileri.
İkinci poz: modeldeki oynayan parçalar (kollar, bacaklar; çam ağacında katlar) kendi eklemlerinde döndürülür.

Ürünler: A karışık 4'lü (Noel Baba, Kutup Ayısı, Kurabiye Adam, Çam Ağacı) · B/C/D 3'lü (aynı figürden 3).
Görseller (1200 × 1800 JPG; bütün görsellerde aynı ışık, zemin tonu, yazı tipi Unbounded):
  1_ana       açık zemin, yalnız paketteki figürler, önden, üst üste binmeden, kadrajın ~%75'i; yazı/logo/dekor yok.
  2_olcu      ölçü okları (boy halka dahil, ip hariç; en).
  3_agacta    figürler ince kırmızı iplerinden gerçek boyutlu bir çam ağacının dallarında; arkada flu sıcak ışıklar.
  4_hareket   iki poz yan yana, küçük hareket okları.
  5_yakin     yakın çekim, yandan ışık: katman izleri. "3D baskıdır, ince katman izleri görülebilir"
  6_on_arka   ön ve arka yüz yan yana (arka modeldeki gibi). "Renkli detaylar ön yüzdedir"
4'lüde 4, 5, 6'da dört figür (4'te Kutup Ayısı ve Çam Ağacı). Logo 2–6'da köşede küçük; 1'de yok.

  python3 scripts/agac_susu_trendyol.py A [--ornek 64] [--sadece 1_ana,3_agacta] [--olcek 0.5] [--dil ru]
Çıktı: boyde_labs/agac_susu/trendyol_paket/<ürün>[_ru]/<görsel>.jpg (yazısız 1 ve 3 dilden bağımsız)
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_3mf as A  # noqa: E402
import agac_susu_foto as S  # noqa: E402
import agac_susu_gercek as G  # noqa: E402
import agac_susu_model as M  # noqa: E402

KOK = os.path.join(M.KOK, "boyde_labs", "agac_susu", "trendyol_paket")
FONT = os.path.join(M.KOK, "scripts", "fonts")
LOGO = os.path.join(M.KOK, "boyde_labs", "logo", "boyde_yatay_acik.png")
BOY = [1200, 1800]
INK, GRI, TURUNCU = (18, 19, 22), (104, 106, 112), (255, 90, 31)
KATMAN = 0.12                                               # modelin baskı katmanı (3MF: layer_height 0.12)

URUNLER = {
    "A": ("A_karisik_4lu", ["noel_baba", "kutup_ayisi", "zencefilli_kurabiye", "cam_agaci"]),
    "B": ("B_3lu_noel_baba", ["noel_baba"] * 3),
    "C": ("C_3lu_kutup_ayisi", ["kutup_ayisi"] * 3),
    "D": ("D_3lu_cam_agaci", ["cam_agaci"] * 3),
}
# görsellerdeki yazılar; --dil ru: Rusça (kullanıcının Antalya'daki Rusça Telegram satış sayfası için)
YAZI = {
    "tr": dict(
        ad={"noel_baba": "Noel Baba", "kutup_ayisi": "Kutup Ayısı", "zencefilli_kurabiye": "Kurabiye Adam",
            "cam_agaci": "Çam Ağacı"},
        olcu={"noel_baba": "3,2 cm", "kutup_ayisi": "3,5 cm", "zencefilli_kurabiye": "4 cm", "cam_agaci": "3,4 cm"},
        boy="5 cm",
        hareket={"noel_baba": "Kolları ve bacakları oynar", "kutup_ayisi": "Kolları ve bacakları oynar",
                 "zencefilli_kurabiye": "Kolları ve bacakları oynar", "cam_agaci": "3 katı hareket eder"},
        not_="Boy ölçüsüne asma halkası dahildir, ip dahil değildir.",
        katman="3D baskıdır, ince katman izleri görülebilir",
        on="ÖN", arka="ARKA", renkli="Renkli detaylar ön yüzdedir"),
    "ru": dict(
        ad={"noel_baba": "Санта", "kutup_ayisi": "Белый мишка", "zencefilli_kurabiye": "Пряничный человечек",
            "cam_agaci": "Ёлочка"},
        olcu={"noel_baba": "3,2 см", "kutup_ayisi": "3,5 см", "zencefilli_kurabiye": "4 см", "cam_agaci": "3,4 см"},
        boy="5 см",
        hareket={"noel_baba": "Двигаются ручки и ножки", "kutup_ayisi": "Двигаются ручки и ножки",
                 "zencefilli_kurabiye": "Двигаются ручки и ножки", "cam_agaci": "Двигаются 3 яруса"},
        not_="Высота указана с петелькой, без шнурка.",
        katman="3D-печать: могут быть видны тонкие слои",
        on="ЛИЦО", arka="ОБОРОТ", renkli="Цветные детали — только на лицевой стороне"),
}
DIL = ["tr"]


def Y(k):
    return YAZI[DIL[0]][k]


def klasor(urun):
    return os.path.join(KOK, urun + ("" if DIL[0] == "tr" else "_" + DIL[0]))
IPR = 0.75                                                  # kırmızı-beyaz pamuk askı ipi (Sensy Twine) yarıçapı
IP_L = 19.0                                                 # masada ilmeğin boyu (mm; kullanıcı: "daha uzun")
IP_BOY = 30.0                                               # halkanın üstünde ipin kapladığı yer (yerleşim)

# ------------------------------------------------------------------ model

_FG = {}


def fg(key):
    if key not in _FG:
        f = A.figur3d(key)
        hx, hy, hr = f["delik"]                               # halkanın kalınlığı (ipin üstünden geçtiği yer)
        zs = [v[np.unique(ff)][:, 2] for a, v, ff, c in f["parcalar"]
              if np.any(np.hypot(v[np.unique(ff)][:, 0] - hx, v[np.unique(ff)][:, 1] - hy) < hr + 1.2)]
        f["halka"] = float(max(z.max() for z in zs)) if zs else f["T"]
        _FG[key] = f
    return _FG[key]


def poz2(key):
    """İkinci poz: kollar ve bacaklar (eklem yüksekliğine göre: üstteki iki kol), çam ağacında orta ve üst kat."""
    f = fg(key)
    cs = [c for c, b in f["bilesen"].items() if b["kok"] is not None]
    if key == "cam_agaci":
        orta, ust = sorted(cs, key=lambda c: f["bilesen"][c]["eklem"][1])
        return {orta: -6.0, ust: 12.0}
    cs = sorted(cs, key=lambda c: -f["bilesen"][c]["eklem"][1])
    kol, bacak = cs[:2], cs[2:]
    p = {}
    for c in kol:
        p[c] = -24.0 if f["bilesen"][c]["eklem"][0] < 0 else 20.0       # iki kol da kalkık
    for c in bacak:
        p[c] = -10.0 if f["bilesen"][c]["eklem"][0] < 0 else 10.0       # bacaklar açık
    return p


def pla(renk):
    """Hafif mat PLA: yarı mat yüzey; yanlarda 0,12 mm katman izleri, üstte 45° silik baskı çizgileri (nesne
    koordinatında z = katman ekseni, figür nasıl dönerse dönsün)."""
    ad = "pla_" + renk
    if ad in G._MAT:
        return G._MAT[ad]
    m, nt, bs = G.malzeme(ad)
    L = nt.links
    bs.inputs["Base Color"].default_value = G.srgb(A.rgb(renk))
    bs.inputs["Roughness"].default_value = 0.5
    bs.inputs["Specular IOR Level"].default_value = 0.42
    if renk == "beyaz":                                        # beyaz PLA biraz ışık geçirir
        bs.inputs["Subsurface Weight"].default_value = 0.08
        bs.inputs["Subsurface Radius"].default_value = (0.0006, 0.0006, 0.0005)
    tc = G._n(nt, "ShaderNodeTexCoord")
    sep = G._n(nt, "ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])

    def cizgi(giris, adim):
        a = G._n(nt, "ShaderNodeMath", operation="MULTIPLY", i_Value_001=2 * math.pi / (adim * G.MM))
        L.new(giris, a.inputs[0])
        s = G._n(nt, "ShaderNodeMath", operation="SINE")
        L.new(a.outputs[0], s.inputs[0])
        return s.outputs[0]
    dg = G._n(nt, "ShaderNodeMath", operation="ADD")
    L.new(sep.outputs["X"], dg.inputs[0])
    L.new(sep.outputs["Y"], dg.inputs[1])
    ust = cizgi(dg.outputs[0], 0.42 * math.sqrt(2))
    yan = cizgi(sep.outputs["Z"], KATMAN)
    geo = G._n(nt, "ShaderNodeNewGeometry")
    vt = G._n(nt, "ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
    L.new(geo.outputs["Normal"], vt.inputs[0])
    sn = G._n(nt, "ShaderNodeSeparateXYZ")
    L.new(vt.outputs[0], sn.inputs[0])
    ab = G._n(nt, "ShaderNodeMath", operation="ABSOLUTE")
    L.new(sn.outputs["Z"], ab.inputs[0])
    st = G._n(nt, "ShaderNodeMapRange", i_From_Min=0.55, i_From_Max=0.9)
    L.new(ab.outputs[0], st.inputs["Value"])
    mx = G._n(nt, "ShaderNodeMix", data_type="FLOAT")
    L.new(st.outputs[0], mx.inputs[0])
    L.new(yan, mx.inputs[2])
    k = G._n(nt, "ShaderNodeMath", operation="MULTIPLY", i_Value_001=0.07)
    L.new(ust, k.inputs[0])
    L.new(k.outputs[0], mx.inputs[3])
    bump = G._n(nt, "ShaderNodeBump", i_Strength=0.85, i_Distance=0.00005)
    L.new(mx.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    # yanlarda katman olukları çok hafif koyu (ışık kenara vurunca çizgiler seçilir)
    yk = G._n(nt, "ShaderNodeMath", operation="MULTIPLY_ADD", i_Value_001=0.5, i_Value_002=0.5)
    L.new(yan, yk.inputs[0])
    tr = G._n(nt, "ShaderNodeMath", operation="SUBTRACT", i_Value=1.0)
    L.new(st.outputs[0], tr.inputs[1])
    gk = G._n(nt, "ShaderNodeMath", operation="MULTIPLY")
    L.new(yk.outputs[0], gk.inputs[0])
    L.new(tr.outputs[0], gk.inputs[1])
    dv = G._n(nt, "ShaderNodeMath", operation="MULTIPLY_ADD", i_Value_001=-0.11, i_Value_002=1.0)
    L.new(gk.outputs[0], dv.inputs[0])
    hs = G._n(nt, "ShaderNodeHueSaturation")
    hs.inputs["Color"].default_value = G.srgb(A.rgb(renk))
    L.new(dv.outputs[0], hs.inputs["Value"])
    L.new(hs.outputs["Color"], bs.inputs["Base Color"])
    nz = G._n(nt, "ShaderNodeTexNoise", i_Scale=900.0, i_Detail=4.0)     # pürüz oynaması (elle tutulmuş gibi)
    rg = G._n(nt, "ShaderNodeMapRange", i_To_Min=0.44, i_To_Max=0.58)
    L.new(nz.outputs["Fac"], rg.inputs["Value"])
    L.new(rg.outputs[0], bs.inputs["Roughness"])
    G._MAT[ad] = m
    return m


_MESH = {}


def _ag(key, poz, renk):
    """Bir figürün bir rengi (pozlu), tek mesh (aynı figürün kopyaları paylaşır)."""
    import bpy
    k = (key, tuple(sorted((poz or {}).items())), renk)
    if k in _MESH:
        return _MESH[k]
    f = fg(key)
    PM = A.poz_matrisleri(f, poz or {})
    Vs, Fs, n = [], [], 0
    for a, V, F, c in f["parcalar"]:
        if a != renk:
            continue
        u, inv = np.unique(F, return_inverse=True)
        v = V[u]
        v = (np.c_[v, np.ones(len(v))] @ PM[c].T)[:, :3]
        Vs.append(v)
        Fs.append(inv.reshape(-1, 3) + n)
        n += len(v)
    V = np.vstack(Vs) * G.MM
    F = np.vstack(Fs)
    me = bpy.data.meshes.new(f"{key}_{renk}")
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    me.update()
    me.validate()
    me.materials.append(pla(renk))
    _MESH[k] = (me, V / G.MM)
    return _MESH[k]


def model_koy(ad, key, Mw, poz=None):
    """Mw: 4 × 4 (mm) figür yerel → dünya. Döner: (dünya noktaları mm (örnek), ön yüz noktaları, delik dünya, normal)."""
    import bpy
    from mathutils import Matrix
    f = fg(key)
    Mm = np.array(Mw, float).copy()
    Mm[:3, 3] *= G.MM
    pts, on = [], []
    for renk in dict.fromkeys(a for a, *_ in f["parcalar"]):
        me, V = _ag(key, poz, renk)
        ob = bpy.data.objects.new(f"{ad}_{renk}", me)
        ob.matrix_world = Matrix(Mm.tolist())
        bpy.context.scene.collection.objects.link(ob)
        uc = [V[np.argmin(V[:, 0])], V[np.argmax(V[:, 0])], V[np.argmin(V[:, 1])], V[np.argmax(V[:, 1])]]
        q = np.vstack([V[::max(1, len(V) // 3000)], uc])                # uç noktalar kesin (ölçü okları)
        pts.append(q)
        on.append(q[q[:, 2] > f["T"] - 0.9])
    hom = lambda P: (np.c_[P, np.ones(len(P))] @ np.asarray(Mw).T)[:, :3]   # noqa: E731
    hx, hy, hr = f["delik"]
    return (hom(np.vstack(pts)), hom(np.vstack(on)), hom(np.array([[hx, hy, 0.0]]))[0],
            np.asarray(Mw)[:3, :3] @ [0, 0, 1.0])


def masa_M(x, y, aci=0.0, ters=False, key=None):
    """Masada düz: ön yüz yukarı (ters: arka yüz yukarı, y ekseni çevresinde çevrilmiş)."""
    R = np.eye(4)
    R[:3, :3] = G.rotz(aci)
    if ters:
        F_ = np.diag([-1.0, 1.0, -1.0, 1.0])
        F_[2, 3] = fg(key)["T"]
        R = R @ F_
    R[:3, 3] += [x, y, 0.0]
    return R


# ------------------------------------------------------------------ masada çekimler

G.IP_R = IPR                                                # ip: agac_susu_gercek.twine (kırmızı-beyaz, 4 kat bükülü)
G.ZEMIN = (198, 200, 201)                                   # açık gri zemin (kullanıcı: #D9DBDC civarı; beyaz figür
G.BEYAZ = (217, 219, 220)                                   # ve beyaz kaplamalar zeminden ayrılsın, patlamasın)


def masa_kur(yer, seed=1, L=IP_L, pay=None, nokta=None, ek=None, kad_ipsiz=False):
    """yer: [dict(key, x, y, aci=0, poz=None, ters=False)] mm. Figürler beyaz zeminde düz; ince kırmızı ip halkadan
    geçer, yukarı (+y) doğru ilmek. pay: kadraja eklenecek (x0, y0, x1, y1) mm. ek: kutu yerine figür noktaları ve
    bu noktalar (mm) kadraja girer (açılı çekimde kutunun köşeleri kadrajı gereksiz büyütür)."""
    def kur():
        rng = np.random.default_rng(seed)
        G.masa_zemin()
        mats = (G.ip_malzemesi(False), G.ip_malzemesi(True))
        pts, ons, hep = [], [], []
        for i, e in enumerate(yer):
            key = e["key"]
            Mw = masa_M(e["x"], e["y"], e.get("aci", 0.0), e.get("ters", False), key)
            P, on, hole, _ = model_koy(f"sus{i}", key, Mw, e.get("poz"))
            hole = np.array([hole[0], hole[1], 0.0])
            ipn = [P]
            yon = e.get("aci", 0.0) + rng.uniform(-7, 7)
            for k, (V, f, renk) in enumerate(G.ip(hole, yon, rng, fg(key)["halka"], L=L, a=5.0)):
                G.ekle(f"ip{i}_{k}", V, f, mats[renk], smooth=True)
                ipn.append(np.asarray(V))
            pts.append(P * G.MM)
            ons.append(np.c_[P[:, :2], np.full(len(P), P[:, 2].max())] * G.MM)
            hep.append(np.vstack(ipn) * G.MM)
        Q = np.vstack(hep) / G.MM
        x0, y0, x1, y1 = Q[:, 0].min(), Q[:, 1].min(), Q[:, 0].max(), Q[:, 1].max()
        if pay:
            x0, y0, x1, y1 = min(x0, pay[0]), min(y0, pay[1]), max(x1, pay[2]), max(y1, pay[3])
        kad = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0.0, 6.0)]) * G.MM
        if ek is not None:
            Qk = np.vstack(pts) / G.MM if kad_ipsiz else Q
            kad = np.vstack([Qk[::max(1, len(Qk) // 4000)], np.asarray(ek, float)]) * G.MM
        return dict(pts=pts, on=ons, hep=hep, kad=kad)
    return kur


def isik_masa(c, span):
    k = max(1.0, span / 0.15)
    G.isik("pencere", 23.0 * k * k, 0.9 * k, c + np.array([-0.75, 0.35, 0.55]) * k, c, (0.97, 0.985, 1.0))
    G.isik("dolgu", 2.8 * k * k, 1.0 * k, c + np.array([0.7, -0.6, 0.45]) * k, c, (0.94, 0.97, 1.0))
    G.isik("tepe", 1.7 * k * k, 0.6 * k, c + np.array([0.1, 0.4, 0.9]) * k, c, (1.0, 0.95, 0.88))


def isik_yan(c, span):
    """Yakın çekim: soldan alçak, sert sayılır yan ışık (kenarlardaki katman izleri seçilsin) ve zayıf dolgu."""
    k = max(1.0, span / 0.15)
    G.isik("yan", 30.0 * k * k, 0.25 * k, c + np.array([-0.9, 0.15, 0.22]) * k, c, (1.0, 0.97, 0.93))
    G.isik("dolgu", 3.0 * k * k, 1.0 * k, c + np.array([0.7, -0.6, 0.5]) * k, c, (0.94, 0.97, 1.0))
    G.isik("tepe", 2.2 * k * k, 0.8 * k, c + np.array([0.1, 0.3, 0.9]) * k, c, (1.0, 0.97, 0.92))


def cek(path, samples, kur, yon, fill, fstop, lens=85, isiklar=None, odak=None, vinyet=0.03, nokta=None,
        beyaz=True):
    """Çekim; döner: figür kutuları (ön yüz, piksel), ip dahil kutular, nokta pikselleri (dünya mm listeleri)."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    W, H = BOY
    sc = G.sahne(tuple(BOY), samples)
    G._MAT.clear()
    _MESH.clear()
    s = kur()
    cam = G.kamera(sc, lens, yon, s["kad"], W / H, fill, fstop)
    yn = np.asarray(yon, float) / np.linalg.norm(yon)
    o = np.vstack(s["pts"]).mean(0) if odak is None else np.asarray(odak) * G.MM
    cam.data.dof.focus_distance = float(np.dot(o - np.asarray(cam.location), -yn))
    c = s["kad"].mean(0)
    (isiklar or isik_masa)(c, float(np.ptp(s["kad"][:, 0])))
    ham = path[:-4] + "_ham.png"
    sc.render.filepath = ham
    sc.render.image_settings.file_format = "PNG"
    t0 = __import__("time").time()
    bpy.ops.render.render(write_still=True)
    G.ZEMIN_BEYAZ = beyaz                                       # beyaz zemin seviyelemesi (ağaçta yok)
    G.son_islem(ham, path, vinyet=vinyet)
    G.ZEMIN_BEYAZ = True
    os.remove(ham)

    def px(P):
        uv = np.array([world_to_camera_view(sc, cam, Vector(tuple(q)))[:2] for q in P])
        return np.c_[uv[:, 0] * W, (1 - uv[:, 1]) * H]

    def kutu(P):
        q = px(np.vstack([P[::max(1, len(P) // 600)], P[np.argmin(P[:, 0])], P[np.argmax(P[:, 0])],
                          P[np.argmin(P[:, 1])], P[np.argmax(P[:, 1])]]))
        return [float(q[:, 0].min()), float(q[:, 1].min()), float(q[:, 0].max()), float(q[:, 1].max())]
    out = {"urunler": [kutu(P) for P in s["on"]], "tum": [kutu(P) for P in s["pts"]],
           "ipli": [kutu(P) for P in s["hep"]], "boyut": [W, H],
           "nokta": [px(np.asarray(n) * G.MM).tolist() for n in (nokta or [])]}
    json.dump(out, open(path[:-4] + ".json", "w"))
    print(f"{os.path.basename(path)}: {__import__('time').time() - t0:.0f} sn", flush=True)
    return out


# ------------------------------------------------------------------ ağaçta

def dal_dunya(ad, bas, yaw, L, sark, seed, egim=0.12, bos=()):
    """Çam dalı: bas'tan (mm) yaw yönünde (0 = +x) L boyunca; ucu sarkar. bos: ip geçen yerel x'ler."""
    z_of = lambda x: egim * x - sark * (x / L) ** 2      # noqa: E731
    dV, kV, aV = S.dal(0.0, L, z_of, 0.0, bos=bos, seed=seed)
    R = G.rotz(yaw)
    mats = [G.duz("dal", (78, 56, 38), 0.8, gurultu=300.0), G.duz("igne", (26, 66, 40), 0.5, sss=0.15),
            G.duz("igne_acik", (56, 102, 56), 0.5, sss=0.2)]
    for i, (V, f) in enumerate((dV, kV, aV)):
        G.ekle(f"{ad}_{i}", np.asarray(V) @ R.T + bas, f, mats[i], smooth=True)
    return lambda x: np.asarray(bas) + R @ np.array([x, 0.0, z_of(x)])


def asili_ip(hole_w, nrm, ust, yan, r_dal):
    """Askı ipi: halkanın deliğinden geçer, iki kol yukarı çıkıp dalın üstünden aşar (kapalı ilmek)."""
    a = nrm / np.linalg.norm(nrm)
    z = np.array([0.0, 0.0, 1.0])
    k = r_dal + IPR
    P = [hole_w - z * 0.2, hole_w + a * 1.6 + z * 1.2, (hole_w + a * 1.6) * 0.6 + (ust - yan * k) * 0.4 + z * 3,
         ust - yan * k - z * 2.0, ust - yan * k * 0.7 + z * k * 0.7, ust + z * k, ust + yan * k * 0.7 + z * k * 0.7,
         ust + yan * k - z * 2.0, (hole_w - a * 1.6) * 0.6 + (ust + yan * k) * 0.4 + z * 3,
         hole_w - a * 1.6 + z * 1.2, hole_w - z * 0.2]
    return G.twine(G._yol(np.asarray(P)), r=IPR)


def agac_kur(keys, seed=5):
    """Figürler y ≈ 0 düzleminde dallardan asılı; dallar arkada katman katman, biri önde flu; en arkada sıcak ışıklar
    (bokeh) ve krem duvar."""
    def kur():
        rng = np.random.default_rng(seed)
        mats = (G.ip_malzemesi(False), G.ip_malzemesi(True))
        if len(keys) == 4:
            yer = [(-60, 168, 52), (55, 136, 46), (-45, 36, 56), (62, -2, 50)]
        else:
            yer = [(-52, 140, 52), (56, 96, 48), (-18, 6, 54)]
        Rh = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])          # dik, ön yüz kameraya (-y)
        pts, ons, hep = [], [], []
        for i, (key, (bx, bz, sarkma)) in enumerate(zip(keys, yer)):
            yaw = rng.uniform(-22, 22) + (180.0 if bx > 0 else 0.0)
            Ld = rng.uniform(150, 190)
            s0 = Ld * rng.uniform(0.55, 0.7)
            d = G.rotz(yaw) @ np.array([1.0, 0, 0])
            egim, sark = 0.10, rng.uniform(14, 22)
            zs = egim * s0 - sark * (s0 / Ld) ** 2
            bas = np.array([bx, 0.0, bz]) - d * s0 - [0, 0, zs]
            yer_f = dal_dunya(f"tasiyan{i}", bas, yaw, Ld, sark, seed * 10 + i, egim=egim, bos=(s0,))
            ust = yer_f(s0) + [0, 0, S.DAL_R * 0.95]
            yan = np.array([-d[1], d[0], 0.0])
            f = fg(key)
            hx, hy, hr = f["delik"]
            R = G.rotz(rng.uniform(-14, 14)) @ Rh
            hole_l = np.array([hx, hy + hr - IPR, f["halka"] / 2])
            hedef = ust - np.array([0, 0, sarkma])
            Mw = np.eye(4)
            Mw[:3, :3] = R
            Mw[:3, 3] = hedef - R @ hole_l
            P, on, _, nrm = model_koy(f"sus{i}", key, Mw)
            ipler = asili_ip(hedef, nrm, ust, yan, S.DAL_R)
            for k, (V_, f_, renk) in enumerate(ipler):
                G.ekle(f"ip{i}_{k}", V_, f_, mats[renk], smooth=True)
            Vc = np.vstack([q[0] for q in ipler])
            pts.append(P * G.MM)
            ons.append(on * G.MM)
            hep.append(np.vstack([P, Vc]) * G.MM)
        for j in range(58):                                     # arka dallar (ağacın içi, sık)
            yaw = rng.uniform(-35, 35) + (0.0 if rng.random() < 0.5 else 180.0) + rng.uniform(-10, 10)
            dal_dunya(f"arka{j}", np.array([rng.uniform(-90, 90), rng.uniform(35, 300), rng.uniform(-280, 400)]), yaw,
                      rng.uniform(170, 300), rng.uniform(25, 60), seed * 100 + j, egim=rng.uniform(0.05, 0.2))
        for j in range(18):                                     # kameraya doğru uzanan dallar
            dal_dunya(f"uzanan{j}", np.array([rng.uniform(-120, 120), rng.uniform(150, 260), rng.uniform(-240, 360)]),
                      -90.0 + rng.uniform(-35, 35), rng.uniform(120, 200), rng.uniform(20, 45), seed * 200 + j,
                      egim=0.15)
        dal_dunya("on0", np.array([240.0, -120.0, -205.0]), 165.0, 170.0, 30.0, seed * 300, egim=0.1)
        G.ekle("duvar", [(-2500, 1700, -1800), (2500, 1700, -1800), (2500, 1700, 2200), (-2500, 1700, 2200)],
               [(0, 1, 2, 3)], G.duz("duvar", (120, 96, 76), 0.9))
        amp = G.ampul("ampul")
        for j in range(70):
            yb = rng.uniform(500, 1500)
            sx = (yb + 1100) * 0.20
            c = np.array([rng.uniform(-sx, sx), yb, rng.uniform(-sx * 1.45, sx * 1.45) + 60])
            Vs, fs = S.kure(c, rng.uniform(2.5, 4.5), 12)
            G.ekle(f"amp{j}", Vs, fs, amp, smooth=True)
        Q = np.vstack(hep) / G.MM
        cx, cz = (Q[:, 0].min() + Q[:, 0].max()) / 2, (Q[:, 2].min() + Q[:, 2].max()) / 2
        kad = np.array([[cx - 150, 0, cz - 225], [cx + 150, 0, cz + 225]]) * G.MM
        return dict(pts=pts, on=ons, hep=hep, kad=kad)
    return kur


def isik_agac(c, span):
    G.isik("anahtar", 16.0, 0.6, c + np.array([-0.55, -0.85, 0.55]), c, (1.0, 0.96, 0.9))
    G.isik("dolgu", 3.5, 0.8, c + np.array([0.8, -0.7, 0.1]), c, (0.95, 0.97, 1.0))
    G.isik("arka", 8.0, 0.5, c + np.array([0.3, 0.6, 0.7]), c, (1.0, 0.8, 0.55))
    G.isik("duvar", 30.0, 1.5, c + np.array([0.0, 0.9, 0.9]), c + np.array([0.0, 1.7, 0.0]), (1.0, 0.82, 0.6))


# ------------------------------------------------------------------ yazılar ve oklar

def font(boy, agirlik="500Medium"):
    return ImageFont.truetype(os.path.join(FONT, f"Unbounded_{agirlik}.ttf"), int(boy))


def logo(im, w=190, x=44, y=44):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((int(w), round(w * lg.height / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (int(x), int(y)))


def _ok_ucu(d, p, yon, boy=13, gen=6, renk=INK):
    yon = np.asarray(yon, float) / np.linalg.norm(yon)
    n = np.array([-yon[1], yon[0]])
    p = np.asarray(p, float)
    d.polygon([tuple(p), tuple(p - yon * boy + n * gen), tuple(p - yon * boy - n * gen)], fill=renk)


def olcu_cizgisi(im, a, b, yazi, dikey, f, renk=INK, kalin=3):
    """a → b çift uçlu ok, uçlarda kısa dik çizgi; yazı ortada (dikeyde çizgi yönünde döndürülmüş)."""
    d = ImageDraw.Draw(im)
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    for p in (a, b):
        d.line([tuple(p - n * 11), tuple(p + n * 11)], fill=renk, width=kalin)
    tw, th = d.textbbox((0, 0), yazi, font=f)[2:]
    L = np.linalg.norm(b - a)
    bos = tw / 2 + 14
    m = (a + b) / 2
    if L / 2 - bos > 20:
        d.line([tuple(a + u * 4), tuple(m - u * bos)], fill=renk, width=kalin)
        d.line([tuple(m + u * bos), tuple(b - u * 4)], fill=renk, width=kalin)
    _ok_ucu(d, a + u * 1, -u, renk=renk)
    _ok_ucu(d, b - u * 1, u, renk=renk)
    if dikey:
        t = Image.new("RGBA", (tw + 8, th + 12), (0, 0, 0, 0))
        ImageDraw.Draw(t).text((4, 2), yazi, font=f, fill=renk)
        t = t.rotate(90, expand=True)
        im.alpha_composite(t, (int(m[0] - t.width / 2), int(m[1] - t.height / 2)))
    else:
        d.text((m[0] - tw / 2, m[1] - th / 2 - 4), yazi, font=f, fill=renk)


def yay_ok(im, P, renk=TURUNCU, kalin=5):
    """P: yay noktaları (piksel); iki ucunda ok."""
    d = ImageDraw.Draw(im)
    P = np.asarray(P, float)
    d.line([tuple(p) for p in P], fill=renk, width=kalin, joint="curve")
    _ok_ucu(d, P[-1] + (P[-1] - P[-2]) * 2, P[-1] - P[-3], boy=16, gen=9, renk=renk)
    _ok_ucu(d, P[0] + (P[0] - P[1]) * 2, P[0] - P[2], boy=16, gen=9, renk=renk)


def ortala(d, x, y, yazi, f, renk):
    w = d.textbbox((0, 0), yazi, font=f)[2]
    d.text((x - w / 2, y), yazi, font=f, fill=renk)


def bilgi_seridi(im, yazi, y=None):
    """Alt bilgi: açık, yarı saydam şerit üstünde tek satır (bütün görsellerde aynı)."""
    W, H = im.size
    f = font(38, "600SemiBold")
    d = ImageDraw.Draw(im)
    tw, th = d.textbbox((0, 0), yazi, font=f)[2:]
    y = H - 150 if y is None else y
    kat = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(kat).rounded_rectangle((W / 2 - tw / 2 - 40, y - 26, W / 2 + tw / 2 + 40, y + th + 30), 30,
                                          fill=(255, 255, 255, 200))
    im.alpha_composite(kat)
    ImageDraw.Draw(im).text((W / 2 - tw / 2, y - 4), yazi, font=f, fill=INK)


# ------------------------------------------------------------------ yerleşimler

def izgara(keys, bx, by, ip=IP_BOY):
    """4'lü 2 × 2; 3'lü üstte 1, altta 2. bx/by: figürler arası boşluk (mm)."""
    w = max(fg(k)["boyut"][0] for k in keys)
    ax = (w + bx) / 2
    ay = (50.0 + ip + by) / 2
    if len(keys) == 4:
        xy = [(-ax, ay), (ax, ay), (-ax, -ay), (ax, -ay)]
    else:
        xy = [(0.0, ay), (-ax, -ay), (ax, -ay)]
    return [dict(key=k, x=x, y=y) for k, (x, y) in zip(keys, xy)]


# ------------------------------------------------------------------ görseller

def g1_ana(urun, keys, samples):
    cek(os.path.join(klasor(urun), "1_ana.jpg"), samples, masa_kur(izgara(keys, 9.0, 6.0), seed=11), G.yon(89.8),
        fill=0.80, fstop=8.0)


def g2_olcu(urun, keys, samples):
    tek = len(set(keys)) == 1
    k_ = [keys[0]] if tek else keys
    if tek:
        yer, pay = [dict(key=keys[0], x=0.0, y=0.0)], (-44, -50, 40, 46)
    else:
        yer, pay = izgara(keys, 34.0, 40.0), None
    path = os.path.join(klasor(urun), "2_olcu.jpg")
    j = cek(path, samples, masa_kur(yer, seed=12, pay=pay), G.yon(89.8), fill=0.74 if not tek else 0.78, fstop=8.0)
    im = Image.open(path).convert("RGBA")
    f = font(34 if not tek else 46, "600SemiBold")
    fa = font(28 if not tek else 38)
    d = ImageDraw.Draw(im)
    for key, (x0, y0, x1, y1) in zip(k_, j["urunler"]):
        g = 30 if not tek else 46
        olcu_cizgisi(im, (x0 - g, y1), (x0 - g, y0), Y("boy"), True, f)
        olcu_cizgisi(im, (x0, y1 + g), (x1, y1 + g), Y("olcu")[key], False, f)
        ortala(d, (x0 + x1) / 2, y1 + g + (40 if not tek else 56), Y("ad")[key], fa, GRI)
    logo(im)
    ortala(d, BOY[0] / 2, BOY[1] - 80, Y("not_"), font(24, "400Regular"),
           GRI)
    im.convert("RGB").save(path, quality=93)


def g3_agacta(urun, keys, samples):
    path = os.path.join(klasor(urun), "3_agacta.jpg")
    cek(path, samples, agac_kur(keys), G.yon(4), fill=1.0, fstop=3.2, lens=85, isiklar=isik_agac, vinyet=0.08,
        beyaz=False)
    im = Image.open(path).convert("RGBA")
    kat = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(kat).rounded_rectangle((30, 30, 268, 130), 20, fill=(255, 255, 255, 190))
    im.alpha_composite(kat)
    logo(im, 190, 54, 56)
    im.convert("RGB").save(path, quality=93)


def _hareket_yaylari(key, x, y, poz):
    """Oynayan her parçanın ucunda (eklemden en uzak nokta) kısa yay: dünya mm noktaları."""
    f = fg(key)
    PM = A.poz_matrisleri(f, poz)
    out = []
    for c, b in f["bilesen"].items():
        if b["kok"] is None or c not in poz:
            continue
        V = np.vstack([v[np.unique(ff)] for a, v, ff, cc in f["parcalar"] if cc == c])
        V = (np.c_[V, np.ones(len(V))] @ PM[c].T)[:, :3]
        e = (PM[c] @ [b["eklem"][0], b["eklem"][1], 0, 1])[:2]
        dd = np.hypot(V[:, 0] - e[0], V[:, 1] - e[1])
        if key == "cam_agaci":                                  # katın kanat ucu (sağ), halka değil
            yak = np.abs(V[:, 1] - e[1]) < 9.0
            i = int(np.argmax(np.where(yak, V[:, 0], -1e9)))
        else:
            i = int(np.argmax(dd))
        r = dd[i] + 2.6
        th = math.atan2(V[i, 1] - e[1], V[i, 0] - e[0])
        ts = th + np.radians(np.linspace(-1, 1, 24) * min(24.0, math.degrees(7.0 / r)))
        out.append(np.c_[x + e[0] + r * np.cos(ts), y + e[1] + r * np.sin(ts), np.full(24, f["T"])])
    return out


def g4_hareket(urun, keys, samples):
    hk = [k for k in ("kutup_ayisi", "cam_agaci") if k in keys] if len(set(keys)) > 1 else [keys[0]]
    n = len(hk)
    ax = max(fg(k)["boyut"][0] for k in hk) / 2 + 12
    ay = 50.0 + IP_BOY + 27
    yer, nok = [], []
    for i, k in enumerate(hk):
        y = (ay / 2 - i * ay) if n == 2 else 0.0
        p = poz2(k)
        yer += [dict(key=k, x=-ax, y=y), dict(key=k, x=ax, y=y, poz=p)]
        nok += _hareket_yaylari(k, ax, y, p)
    ys = [e["y"] for e in yer]
    pay = (-ax - 24, min(ys) - 30, ax + 24, max(ys) + 33 + (19 if n == 2 else 26))
    path = os.path.join(klasor(urun), "4_hareket.jpg")
    j = cek(path, samples, masa_kur(yer, seed=14, pay=pay), G.yon(89.8), fill=0.88, fstop=8.0, nokta=nok)
    im = Image.open(path).convert("RGBA")
    for P in j["nokta"]:
        yay_ok(im, P)
    d = ImageDraw.Draw(im)
    fb, fa = font(44, "600SemiBold"), font(28)
    for i, k in enumerate(hk):
        ust = min(j["ipli"][2 * i][1], j["ipli"][2 * i + 1][1])
        fk, boy = fb, 44                                        # başlık logoya değmesin: ortada ~700 px'e sığar
        while d.textbbox((0, 0), Y("hareket")[k], font=fk)[2] > BOY[0] - 2 * 250 and boy > 28:
            boy -= 2
            fk = font(boy, "600SemiBold")
        ortala(d, BOY[0] / 2, ust - 128 + (44 - boy) / 2, Y("hareket")[k], fk, INK)
        ortala(d, BOY[0] / 2, ust - 66, Y("ad")[k], fa, GRI)
    logo(im)
    im.convert("RGB").save(path, quality=93)


def g5_yakin(urun, keys, samples):
    """Yakın, açılı (yan kenarlar görünsün), soldan alçak ışık; derin alan (f/16), hepsi net. 4'lü: dördü sıkı 2 × 2,
    kadraj figürlere (ipler kenardan taşabilir); 3'lü: tek figür."""
    if len(set(keys)) > 1:
        yer = [dict(e, aci=a) for e, a in zip(izgara(keys, 3.0, 4.0), (-4.0, 3.0, 3.0, -3.0))]
    else:
        yer = [dict(key=keys[0], x=0.0, y=0.0, aci=-10.0)]
    ys = [e["y"] for e in yer]
    ek = [(0.0, min(ys) - 25 - (8 if len(yer) > 1 else 11), 0.0)]          # altta yazı şeridi payı
    path = os.path.join(klasor(urun), "5_yakin.jpg")
    cek(path, samples, masa_kur(yer, seed=15, ek=ek, kad_ipsiz=True), G.yon(58, -18), fill=0.95, fstop=16.0,
        lens=100, isiklar=isik_yan, vinyet=0.05)
    im = Image.open(path).convert("RGBA")
    logo(im)
    bilgi_seridi(im, Y("katman"))
    im.convert("RGB").save(path, quality=93)


def g6_on_arka(urun, keys, samples):
    """Ön ve arka yan yana. 4'lü: 2 × 2 hücre, her hücrede bir figürün önü ve arkası; 3'lü: tek figür."""
    k_ = keys if len(set(keys)) > 1 else [keys[0]]
    w = max(fg(k)["boyut"][0] for k in k_)
    d = w + 4.0                                                   # hücre içinde ön-arka arası
    yer = []
    if len(k_) == 4:
        hx, hy = (d + w) / 2 + 6.0, (50.0 + IP_BOY + 40.0) / 2      # hücre merkezleri (altta ÖN/ARKA ve ad)
        for k, (cx, cy) in zip(k_, [(-hx, hy), (hx, hy), (-hx, -hy), (hx, -hy)]):
            yer += [dict(key=k, x=cx - d / 2, y=cy), dict(key=k, x=cx + d / 2, y=cy, ters=True)]
    else:
        yer = [dict(key=k_[0], x=-d / 2 - 4, y=0.0), dict(key=k_[0], x=d / 2 + 4, y=0.0, ters=True)]
    ys = [e["y"] for e in yer]
    xs = [e["x"] for e in yer]
    pay = (min(xs) - w / 2 - 2, min(ys) - 25 - (44 if len(k_) == 4 else 34), max(xs) + w / 2 + 2,
           max(ys) + 25 + IP_BOY + 6)
    path = os.path.join(klasor(urun), "6_on_arka.jpg")
    j = cek(path, samples, masa_kur(yer, seed=16, pay=pay), G.yon(89.8), fill=0.96, fstop=8.0)
    im = Image.open(path).convert("RGBA")
    dr = ImageDraw.Draw(im)
    f = font(26 if len(k_) == 4 else 34, "600SemiBold")
    fa = font(30 if len(k_) == 4 else 40, "600SemiBold")
    for i, (a, b) in enumerate(zip(j["tum"][0::2], j["tum"][1::2])):
        for bx, yazi in ((a, Y("on")), (b, Y("arka"))):
            ortala(dr, (bx[0] + bx[2]) / 2, bx[3] + 14, yazi, f, GRI)
        if len(k_) == 4:
            ortala(dr, (a[0] + b[2]) / 2, max(a[3], b[3]) + 50, Y("ad")[k_[i]], fa, INK)
    logo(im)
    bilgi_seridi(im, Y("renkli"))
    im.convert("RGB").save(path, quality=93)


GORSELLER = {"1_ana": g1_ana, "2_olcu": g2_olcu, "3_agacta": g3_agacta, "4_hareket": g4_hareket,
             "5_yakin": g5_yakin, "6_on_arka": g6_on_arka}


def main(args):
    samples = int(args[args.index("--ornek") + 1]) if "--ornek" in args else 64
    if "--dil" in args:
        DIL[0] = args[args.index("--dil") + 1]
    sadece = args[args.index("--sadece") + 1].split(",") if "--sadece" in args else list(GORSELLER)
    if "--olcek" in args:                                       # hızlı deneme: küçük çözünürlük (yazılar da küçülür)
        k = float(args[args.index("--olcek") + 1])
        BOY[0], BOY[1] = int(1200 * k), int(1800 * k)
    for u in [a for a in args if a in URUNLER]:
        urun, keys = URUNLER[u]
        os.makedirs(klasor(urun), exist_ok=True)
        for ad in sadece:
            GORSELLER[ad](urun, keys, samples)


if __name__ == "__main__":
    main(sys.argv[1:])
