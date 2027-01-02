"""Ağaç süsleri: GERÇEKÇİ ürün fotoğrafları (4. tur). Kullanıcı: "3D renderlanmış görüntüler olduğu için gerçekçi
durmuyorlar; daha gerçekçi, profesyonel olsun". Satış: 11'li set ve aynı figürden 3'lü paket.

Önceki çekimlerde (agac_susu_masa) figürler düz görsel olarak beyaz, dümdüz bir zemine yapıştırılıyordu; zemin, toplar
ve dallar da temiz CG idi. Burada:
  * Figür gerçek bir 3B parça: kesik görselin alfasından potrace ile çizilen çevre, 6 mm kalınlıkta, kenarı katman
    katman (0,2 mm) pahlı; üst yüzde figürün kendi görseli. Yan yüzlerde 0,2 mm katman izi, üst yüzde 45° baskı
    çizgileri (hafif kabartı). Işığı, gölgesi ve kalınlığı sahnenin kendisinden gelir; ip deliğin içinden geçer.
  * Zemin: beyaz mat yüzey (BOYDE ürünlerinin hepsinde olduğu gibi; ince lifli doku). İstenirse meşe masa
    (ZEMIN_BEYAZ = False).
  * Çevrede çam dalları, kozalaklar, peri ışıkları (sıcak ampuller; netlik dışında yuvarlak bokeh), cam toplar, kraft
    hediye kutusu ve kınnap.
  * Işık: soldan büyük pencere (yumuşak, yönlü gölge), sağdan zayıf dolgu, ampullerin sıcak parıltısı.
  * Kamera: 70 mm, hafif açılı; alan derinliği (açılı çekimde f/2,8). Ardından hafif film greni ve köşe kararması.

gercek(yerlesim, size, path, ...): yerlesim = [(anahtar, x, y, açı)] mm (x sağa, y masada geriye).
Ürünlerin piksel kutuları <path>.json'a (reklam testi için).
  python3 scripts/agac_susu_gercek.py [çekim ...] [--ornek 128]
"""
import json
import math
import os
import sys

import bpy
import manifold3d as m3
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_foto as S  # noqa: E402
import agac_susu_model as M  # noqa: E402
import paloma_logo as PL  # noqa: E402

MM = 0.001
KESIK = os.path.join(M.KOK, "boyde_labs", "agac_susu", "kesik")
INFO = json.load(open(os.path.join(KESIK, "kesik.json")))
OUT = os.path.join(M.KOK, "boyde_labs", "agac_susu", "gercek")
GECICI = os.path.join(OUT, "_doku")
ZEMIN_BEYAZ = True                                        # beyaz zemin (BOYDE ürün fotoğrafları); False: meşe masa
ZEMIN = (238, 237, 234)
BEYAZ = (244, 244, 242)                                    # zeminin son görüntüdeki rengi
POZ = 0.0                                               # pozlama (EV)
# gerçek ölçüler (kullanıcının Bambu Studio tablosu, urun_bilgileri.md): en, boy (halka dahil), kalınlık (mm)
GERCEK = json.load(open(os.path.join(M.KOK, "boyde_labs", "agac_susu", "urun_bilgileri.json")))
KATMAN = 0.2
IP_R = 0.75                                               # twine yarıçapı (mm)
J = m3.JoinType.Round
_MAT = {}


def srgb(c):
    c = np.asarray(c, float) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return (*lin, 1.0)


def rotz(a):
    a = math.radians(a)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


# ------------------------------------------------------------------ sahne

def sahne(size, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces = 8, 3, 4
    sc.cycles.transmission_bounces, sc.cycles.transparent_max_bounces = 6, 8
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"              # renkler doğru (AgX kırmızıyı pembeleştiriyordu)
    sc.view_settings.look = "None"
    sc.view_settings.exposure = POZ
    w = bpy.data.worlds.new("dunya")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.011, 0.0095, 0.008, 1.0)      # sıcak, loş oda
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    sc.use_nodes = True                                          # ampullerde hafif parıltı (lens)
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl, comp = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeComposite")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type, gl.quality, gl.threshold, gl.size, gl.mix = "FOG_GLOW", "HIGH", 4.0, 7, -0.6
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
    return sc


def ekle(name, V, faces, mat, smooth=False, uv=None):
    """V: mm, dünya koordinatı. uv: köşe başına (u, v) (döngülere dağıtılır)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata((np.asarray(V) * MM).tolist(), [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        li = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        lay.data.foreach_set("uv", np.asarray(uv, np.float32)[li].ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def isik(name, guc, boyut, konum, hedef, renk, kare=True, gorunmez=True):
    li = bpy.data.lights.new(name, "AREA")
    li.energy, li.color = guc, renk
    li.shape = "RECTANGLE"
    li.size, li.size_y = (boyut, boyut * 0.7) if kare else (boyut, boyut)
    ob = bpy.data.objects.new(name, li)
    ob.location = konum
    d = Vector(hedef) - Vector(konum)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if gorunmez:
        ob.visible_camera = False
        ob.visible_glossy = True
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------ malzemeler (yöntemle)

def _n(nt, tip, **kw):
    n = nt.nodes.new(tip)
    for k, v in kw.items():
        if k.startswith("i_"):
            ad = k[2:]
            soket = next((i for i in n.inputs if i.identifier == ad and i.enabled), None) or \
                next((i for i in n.inputs if i.name == ad.replace("_", " ") and i.enabled), None) or \
                next(i for i in n.inputs if i.name == ad.replace("_", " "))
            soket.default_value = v
        else:
            setattr(n, k, v)
    return n


def malzeme(ad):
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def ahsap():
    """Sıcak meşe masa: 11 cm'lik tahtalar (x boyunca), her tahtada farklı ton ve damar. Damar: tahta boyunca uzamış
    gürültünün eş yükselti çizgileri (kesilmiş ağaç halkaları, "katedral" deseni) ve ince gözenek çizgileri; aralarda
    koyu derz; yer yer daha parlak (cilalı, eskimiş). Koordinat: nesne (m)."""
    if "ahsap" in _MAT:
        return _MAT["ahsap"]
    m, nt, bs = malzeme("ahsap")
    L = nt.links

    def mat_(op, a, b=None, c=None, **kw):
        n = _n(nt, "ShaderNodeMath", operation=op, **kw)
        for k, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[k].default_value = x
            else:
                L.new(x, n.inputs[k])
        return n.outputs[0]

    def vec(x, y, z):
        n = _n(nt, "ShaderNodeCombineXYZ")
        for k, v in enumerate((x, y, z)):
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                L.new(v, n.inputs[k])
        return n.outputs[0]

    def gurultu(v, olcek, detay, puruz=0.5, boz=0.0):
        n = _n(nt, "ShaderNodeTexNoise", i_Scale=olcek, i_Detail=detay, i_Roughness=puruz, i_Distortion=boz)
        L.new(v, n.inputs["Vector"])
        return n.outputs["Fac"]

    tc = _n(nt, "ShaderNodeTexCoord")
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    yb = mat_("DIVIDE", Y, 0.112)                                  # tahta sırası
    sira = mat_("FLOOR", yb)
    fr = mat_("FRACT", yb)
    rnd = _n(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
    L.new(sira, rnd.inputs["W"])
    r = rnd.outputs["Value"]
    kay = mat_("MULTIPLY", r, 37.0)
    # halkalar: tahta boyunca çok uzamış gürültünün eş yükselti çizgileri
    n1 = gurultu(vec(mat_("ADD", mat_("MULTIPLY", X, 1.1), kay), mat_("MULTIPLY", Y, 16.0), kay), 1.0, 3.0, 0.45, 0.2)
    halka = mat_("FRACT", mat_("MULTIPLY", n1, 11.0))
    cizgi = mat_("POWER", mat_("SUBTRACT", 1.0, mat_("ABSOLUTE", mat_("SUBTRACT", mat_("MULTIPLY", halka, 2.0), 1.0))),
                 6.0)                                              # halka sınırında ince koyu çizgi
    tonl = gurultu(vec(mat_("MULTIPLY", X, 3.0), mat_("MULTIPLY", Y, 30.0), kay), 1.0, 6.0, 0.55, 0.0)
    goz = gurultu(vec(mat_("MULTIPLY", X, 90.0), mat_("MULTIPLY", Y, 2400.0), kay), 1.0, 2.0, 0.5, 0.0)
    gozc = _n(nt, "ShaderNodeMapRange", i_From_Min=0.55, i_From_Max=0.75, clamp=True)
    L.new(goz, gozc.inputs["Value"])
    ramp = _n(nt, "ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.30, srgb((104, 64, 36))
    cr.elements[1].position, cr.elements[1].color = 0.72, srgb((170, 116, 70))
    L.new(tonl, ramp.inputs[0])
    koyu = mat_("SUBTRACT", 1.0, mat_("ADD", mat_("MULTIPLY", cizgi, 0.32), mat_("MULTIPLY", gozc.outputs[0], 0.22)))
    tahta = mat_("MULTIPLY_ADD", r, 0.30, 0.80)                    # tahta başına ton
    olc = mat_("MULTIPLY", koyu, tahta)
    renk = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", i_Factor=1.0)
    L.new(ramp.outputs[0], renk.inputs[6])
    L.new(olc, renk.inputs[7])
    # derz: tahta kenarında ~0,7 mm koyu yarık
    kenar = mat_("PINGPONG", fr, 0.5)
    kd = _n(nt, "ShaderNodeMapRange", i_From_Min=0.0, i_From_Max=0.0065, clamp=True)
    L.new(kenar, kd.inputs["Value"])
    son = _n(nt, "ShaderNodeMix", data_type="RGBA")
    L.new(mat_("SUBTRACT", 1.0, kd.outputs[0]), son.inputs[0])
    L.new(renk.outputs[2], son.inputs[6])
    son.inputs[7].default_value = srgb((34, 22, 14))
    L.new(son.outputs[2], bs.inputs["Base Color"])
    lek = gurultu(tc.outputs["Object"], 5.0, 4.0)
    rg = _n(nt, "ShaderNodeMapRange", i_From_Min=0.3, i_From_Max=0.7, i_To_Min=0.34, i_To_Max=0.62)
    L.new(lek, rg.inputs["Value"])
    L.new(mat_("ADD", rg.outputs[0], mat_("MULTIPLY", gozc.outputs[0], 0.15)), bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.5
    bump = _n(nt, "ShaderNodeBump", i_Strength=0.3, i_Distance=0.0003)
    L.new(mat_("SUBTRACT", mat_("MULTIPLY", kd.outputs[0], 1.0), mat_("ADD", mat_("MULTIPLY", gozc.outputs[0], 0.4),
                                                                       mat_("MULTIPLY", cizgi, 0.2))),
          bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    _MAT["ahsap"] = m
    return m


def keten(rgb=(210, 196, 172)):
    """Keten örtü: ince dokuma (iki yönde iplik), iplik kalınlığında düzensizlik; mat, hafif sheen."""
    if "keten" in _MAT:
        return _MAT["keten"]
    m, nt, bs = malzeme("keten")
    L = nt.links
    tc = _n(nt, "ShaderNodeTexCoord")
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    hs = []
    for eks in ("X", "Y"):
        mm_ = _n(nt, "ShaderNodeMath", operation="MULTIPLY", i_Value_001=2 * math.pi / 0.00055)
        L.new(sep.outputs[eks], mm_.inputs[0])
        sn = _n(nt, "ShaderNodeMath", operation="SINE")
        L.new(mm_.outputs[0], sn.inputs[0])
        hs.append(sn)
    t = _n(nt, "ShaderNodeMath", operation="ADD")
    L.new(hs[0].outputs[0], t.inputs[0])
    L.new(hs[1].outputs[0], t.inputs[1])
    slub = _n(nt, "ShaderNodeTexNoise", i_Scale=180.0, i_Detail=3.0)
    L.new(tc.outputs["Object"], slub.inputs["Vector"])
    h = _n(nt, "ShaderNodeMath", operation="MULTIPLY_ADD", i_Value_001=0.5)
    L.new(t.outputs[0], h.inputs[0])
    L.new(slub.outputs["Fac"], h.inputs[2])
    bump = _n(nt, "ShaderNodeBump", i_Strength=0.35, i_Distance=0.0002)
    L.new(h.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    ton = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", i_Factor=0.12)
    ton.inputs[6].default_value = srgb(rgb)
    L.new(slub.outputs["Color"], ton.inputs[7])
    L.new(ton.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.9
    bs.inputs["Sheen Weight"].default_value = 0.4
    bs.inputs["Specular IOR Level"].default_value = 0.3
    _MAT["keten"] = m
    return m


def duz(ad, rgb, rough, metal=0.0, coat=0.0, sss=0.0, sheen=0.0, gurultu=0.0):
    if ad in _MAT:
        return _MAT[ad]
    m, nt, bs = malzeme(ad)
    bs.inputs["Base Color"].default_value = srgb(rgb)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Sheen Weight"].default_value = sheen
    if sss:
        bs.inputs["Subsurface Weight"].default_value = sss
        bs.inputs["Subsurface Radius"].default_value = (0.002, 0.004, 0.001)
    if gurultu:                                                  # ton ve pürüz oynaması (doğal malzeme)
        L = nt.links
        nz = _n(nt, "ShaderNodeTexNoise", i_Scale=gurultu, i_Detail=6.0)
        mx = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", i_Factor=0.35)
        mx.inputs[6].default_value = srgb(rgb)
        L.new(nz.outputs["Color"], mx.inputs[7])
        L.new(mx.outputs[2], bs.inputs["Base Color"])
        bump = _n(nt, "ShaderNodeBump", i_Strength=0.2)
        L.new(nz.outputs["Fac"], bump.inputs["Height"])
        L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    _MAT[ad] = m
    return m


def ampul(ad="ampul"):
    if ad in _MAT:
        return _MAT[ad]
    m, nt, bs = malzeme(ad)
    bs.inputs["Base Color"].default_value = srgb((255, 214, 150))
    bs.inputs["Emission Color"].default_value = srgb((255, 168, 82))
    bs.inputs["Emission Strength"].default_value = 12.0
    _MAT[ad] = m
    return m


def figur_malzemesi(key, yol):
    """Figürün kendi görseli üst yüzde; yanlarda kenar rengi (görsel kenarından uzatıldı). Baskı izleri: üstte 45°
    0,42 mm çizgi (çok hafif), yanlarda 0,2 mm katman. PLA: yarı mat, hafif parlak."""
    m, nt, bs = malzeme("fig_" + key)
    L = nt.links
    tx = _n(nt, "ShaderNodeTexImage", interpolation="Linear")
    tx.image = bpy.data.images.load(yol)
    tx.extension = "EXTEND"
    hsv = _n(nt, "ShaderNodeHueSaturation", i_Saturation=1.06, i_Value=1.0)
    L.new(tx.outputs["Color"], hsv.inputs["Color"])
    L.new(hsv.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.42
    bs.inputs["Specular IOR Level"].default_value = 0.42
    tc = _n(nt, "ShaderNodeTexCoord")
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])

    def cizgi(giris, adim):
        a = _n(nt, "ShaderNodeMath", operation="MULTIPLY", i_Value_001=2 * math.pi / (adim * MM))
        L.new(giris, a.inputs[0])
        s = _n(nt, "ShaderNodeMath", operation="SINE")
        L.new(a.outputs[0], s.inputs[0])
        return s.outputs[0]
    dg = _n(nt, "ShaderNodeMath", operation="ADD")
    L.new(sep.outputs["X"], dg.inputs[0])
    L.new(sep.outputs["Y"], dg.inputs[1])
    ust = cizgi(dg.outputs[0], 0.42 * math.sqrt(2))
    yan = cizgi(sep.outputs["Z"], KATMAN)
    geo = _n(nt, "ShaderNodeNewGeometry")
    sn = _n(nt, "ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Normal"], sn.inputs[0])
    ab = _n(nt, "ShaderNodeMath", operation="ABSOLUTE")
    L.new(sn.outputs["Z"], ab.inputs[0])
    st = _n(nt, "ShaderNodeMapRange", i_From_Min=0.6, i_From_Max=0.9)
    L.new(ab.outputs[0], st.inputs["Value"])
    mx = _n(nt, "ShaderNodeMix", data_type="FLOAT")
    L.new(st.outputs[0], mx.inputs[0])
    L.new(yan, mx.inputs[2])
    k = _n(nt, "ShaderNodeMath", operation="MULTIPLY", i_Value_001=0.25)        # üst çizgiler daha silik
    L.new(ust, k.inputs[0])
    L.new(k.outputs[0], mx.inputs[3])
    bump = _n(nt, "ShaderNodeBump", i_Strength=0.35, i_Distance=0.00003)
    L.new(mx.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


# ------------------------------------------------------------------ figür (gerçek kalınlıkta parça)

_FIG = {}


def figur(key):
    """Döner: (V mm (merkezli, z 0..kalınlık), üçgenler, uv, doku yolu, delik (x, y, r) mm, kalınlık mm). Ölçek:
    figürün eni gerçek ene eşit (kesik görselin eni, ürün tablosundaki en); kalınlık tablodan."""
    if key in _FIG:
        return _FIG[key]
    from scipy import ndimage as ndi
    im = Image.open(os.path.join(KESIK, f"{key}.png")).convert("RGBA")
    W0, H0 = im.size
    p0 = INFO[key]["ppm"]
    p = W0 / GERCEK[key]["en"]                                   # px/mm: gerçek en
    a = np.asarray(im)[..., 3].astype(float)
    up = 6
    big = Image.fromarray(a.astype(np.uint8)).resize((W0 * up, H0 * up), Image.BICUBIC).filter(
        ImageFilter.GaussianBlur(up * 0.6))
    maske = np.asarray(big) > 140
    polys = []
    for _, pts in PL.trace(maske):
        if pts[:, 0].min() < 2 or pts[:, 1].min() < 2 or pts[:, 0].max() > W0 * up - 3 or pts[:, 1].max() > H0 * up - 3:
            continue                                              # resim çerçevesi (potrace zemini de çizer)
        xy = np.c_[(pts[:, 0] / up - W0 / 2) / p, (H0 / 2 - pts[:, 1] / up) / p]
        polys.append(xy)
    cs = m3.CrossSection(polys, m3.FillRule.EvenOdd).simplify(0.01)
    cs = cs.offset(-0.25, J).offset(0.25, J)                     # 0,5 mm'den ince kırıntılar (gerçek baskı)
    T, k = GERCEK[key]["kalinlik"], KATMAN
    katlar = [(0.0, k, -0.15), (k, T - 3 * k, 0.0), (T - 3 * k, k, -0.08), (T - 2 * k, k, -0.18),
              (T - k, k, -0.32)]
    parca = [cs.offset(o, J).extrude(h).translate((0, 0, z)) if o else cs.extrude(h).translate((0, 0, z))
             for z, h, o in katlar]
    man = m3.Manifold.batch_boolean(parca, m3.OpType.Add)
    mesh = man.to_mesh()
    V = np.asarray(mesh.vert_properties)[:, :3]
    F_ = np.asarray(mesh.tri_verts)
    uv = np.c_[(V[:, 0] * p + W0 / 2) / W0, (V[:, 1] * p + H0 / 2) / H0]
    # doku: kenar içeri 1,5 px yenir (gri zemin karışmasın), dışarı en yakın içteki renk
    rgb = np.asarray(im)[..., :3].astype(float)
    ic = ndi.binary_erosion(a > 128, iterations=2)
    _, (iy, ix) = ndi.distance_transform_edt(~ic, return_indices=True)
    dolu = rgb[iy, ix]
    os.makedirs(GECICI, exist_ok=True)
    yol = os.path.join(GECICI, f"{key}.png")
    img = Image.fromarray(np.clip(dolu, 0, 255).astype(np.uint8))
    if p0 < 10:                                                   # düşük çözünürlüklü kaynak: 2 kat, keskin
        img = img.resize((W0 * 2, H0 * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2))
    img.save(yol)
    hx, hy, hr = INFO[key]["delik"]
    delik = ((hx - W0 / 2) / p, (H0 / 2 - hy) / p, hr / p)
    _FIG[key] = (V, F_, uv, yol, delik, T)
    return _FIG[key]


def figur_koy(name, key, x, y, aci, z=0.0, egim=None):
    V, F_, uv, yol, delik, _ = figur(key)
    mat = _MAT.setdefault("fig_" + key, figur_malzemesi(key, yol))
    R_ = rotz(aci)
    if egim is not None:                                          # (eksen açısı, derece): bir şeye yaslanmış
        R_ = R_ @ egim
    Vw = V @ R_.T + [x, y, z]
    ob = ekle(name, Vw, F_, mat, uv=uv)
    ob["sus"] = key
    hole = np.array([delik[0], delik[1], 0.0]) @ R_.T + [x, y, z]
    return ob, Vw, hole


# ------------------------------------------------------------------ ip

def _yol(P, n=None):
    from scipy.interpolate import splev, splprep
    P = np.asarray(P, float)
    tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1))
    n = n or max(40, int(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)) / 0.12))
    return np.array(splev(np.linspace(0, 1, n), tck)).T


def _tup(path, r, seg=8):
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.where(np.abs(d[:, 2:3]) > 0.9, [[1.0, 0, 0]], [[0, 0, 1.0]])
    a = np.cross(d, up)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    phi = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = (path[:, None, :] + r * (np.cos(phi)[None, :, None] * a[:, None, :]
                                 + np.sin(phi)[None, :, None] * b[:, None, :])).reshape(-1, 3)
    n = len(path)
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j)
         for i in range(n - 1) for j in range(seg)]
    V = np.vstack([V, path[0], path[-1]])
    c0, c1 = len(V) - 2, len(V) - 1
    f += [(c0, (j + 1) % seg, j) for j in range(seg)] + [(c1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg)
                                                        for j in range(seg)]
    return V, f


def bukulu(P, r=IP_R, kat=3, adim=1.9):
    """Bükülü ip: `kat` lif birbirine sarılır."""
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.tile([0, 0, 1.0], (len(P), 1))
    a = np.cross(d, up)
    a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]
    b = np.cross(d, a)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    Vs, Fs, k = [], [], 0
    for i in range(kat):
        th = 2 * np.pi * (s / adim + i / kat)
        Q = P + 0.5 * r * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b)
        V, f = _tup(Q, 0.56 * r, seg=7)
        Vs.append(V)
        Fs += [tuple(q + k for q in ff) for ff in f]
        k += len(V)
    return np.vstack(Vs), Fs


def twine(P, r=0.75, adim=4.2):
    """Kırmızı-beyaz bükülü pamuk ip (kullanıcının seçtiği Sensy Twine): 4 kat, sırayla kırmızı ve beyaz; döner
    [(V, yüzler, renk 0 kırmızı / 1 beyaz)]."""
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.tile([0, 0, 1.0], (len(P), 1))
    a = np.cross(d, up)
    a /= np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]
    b = np.cross(d, a)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for i in range(4):
        th = 2 * np.pi * (s / adim + i / 4)
        Q = P + 0.52 * r * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b)
        V, f = _tup(Q, 0.52 * r, seg=7)
        out.append((V, f, (i // 2) % 2))                      # iki kat kırmızı, iki kat beyaz: geniş çizgi
    return out


def ip(hole, yon, rng, z_ust, L=18.5, a=5.5):
    """Kırmızı-beyaz twine askı ipi: deliğin içinden geçer, halkanın üstünden düğüme; ötesinde elle bırakılmış gibi ilmek (masada).
    hole: delik merkezi (dünya, mm), yon: ilmeğin yönü (derece; 0 = +y)."""
    R_ = rotz(yon)
    yer = lambda q: np.asarray(q) @ R_.T + [hole[0], hole[1], 0.0]   # noqa: E731
    z0 = hole[2]
    kd = np.array([0.2, 4.4])
    zd = z0 + IP_R + 0.9
    kol1 = [(0.0, -0.3, z0 + 1.0), (0.1, 0.2, z_ust - 1.0), (0.4, 1.4, z_ust + IP_R), (0.5, 3.0, z_ust * 0.6 + zd * 0.4),
            (kd[0] + 0.3, kd[1], zd)]
    kol2 = [(0.0, -0.3, z0 + 1.0), (-0.3, -1.0, z0 + IP_R), (-0.8, 1.2, z0 + IP_R * 0.9),
            (-0.5, 3.0, z0 + IP_R), (kd[0] - 0.3, kd[1], zd)]
    t = np.linspace(0.0, 2 * np.pi, 15)
    boz = 1 + 0.12 * np.sin(2 * t + rng.uniform(0, 6.3)) + 0.06 * np.sin(3 * t + rng.uniform(0, 6.3))
    lx = a * np.sin(t) * (0.55 + 0.45 * np.sin(t / 2)) * boz + rng.uniform(-0.8, 0.8) * np.sin(t / 2) ** 2
    ly = kd[1] + L * (1 - np.cos(t)) / 2 * (1 + 0.05 * np.sin(t + rng.uniform(0, 6.3)))
    lz = np.where(np.sin(t / 2) < 0.12, zd, z0 + IP_R)
    ilm = np.c_[lx + kd[0], ly, lz]
    ilm[0], ilm[-1] = (kd[0] - 0.35, kd[1] + 0.2, zd), (kd[0] + 0.35, kd[1] + 0.2, zd)
    yollar = [kol1, kol2, ilm]
    out = [t for q in yollar for t in twine(yer(_yol(q)))]
    u = np.linspace(0, 2.6 * 2 * np.pi, 120)
    dug = np.c_[kd[0] + 0.55 * np.cos(u), kd[1] + 0.35 * np.sin(u) + 0.1 * u / (2 * np.pi), zd + 0.25 * np.sin(u)]
    out += twine(yer(dug), r=0.7, adim=2.4)
    for au, boy in ((-80.0 + rng.uniform(-12, 12), 3.6), (75.0 + rng.uniform(-12, 12), 3.0)):
        v = rotz(au) @ np.array([0.0, 1.0, 0.0])
        uc = [(kd[0], kd[1] - 0.2, zd), (kd[0] + v[0] * boy * 0.5, kd[1] + v[1] * boy * 0.5, z0 + IP_R + 0.4),
              (kd[0] + v[0] * boy, kd[1] + v[1] * boy, z0 + IP_R)]
        out += twine(yer(_yol(uc)))
    return out


def ip_malzemesi(beyaz=False):
    """Pamuk twine: mat, hafif tüylü (sheen), lif dokusu."""
    return duz("ip_beyaz" if beyaz else "ip_kirmizi", (240, 238, 232) if beyaz else (200, 20, 32), 0.85, sheen=0.5,
               gurultu=9000.0)


# ------------------------------------------------------------------ dekor

def kozalak_malzemesi():
    """Kozalak: koyu kahve, pul uçları ve kenarları açık, gri-bej (Pointiness ile); odunsu pürüz."""
    if "kozalak" in _MAT:
        return _MAT["kozalak"]
    m, nt, bs = malzeme("kozalak")
    L = nt.links
    geo = _n(nt, "ShaderNodeNewGeometry")
    rg = _n(nt, "ShaderNodeMapRange", i_From_Min=0.5, i_From_Max=0.58, clamp=True)
    L.new(geo.outputs["Pointiness"], rg.inputs["Value"])
    nz = _n(nt, "ShaderNodeTexNoise", i_Scale=1500.0, i_Detail=8.0)
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA")
    L.new(rg.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = srgb((70, 40, 22))
    mx.inputs[7].default_value = srgb((150, 118, 84))
    mx2 = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", i_Factor=0.4)
    L.new(mx.outputs[2], mx2.inputs[6])
    L.new(nz.outputs["Color"], mx2.inputs[7])
    L.new(mx2.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.78
    bump = _n(nt, "ShaderNodeBump", i_Strength=0.4)
    L.new(nz.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    _MAT["kozalak"] = m
    return m


def kozalak(c, yon, L=52.0, R=17.0, seed=0, yatik=True):
    """Çam kozalağı: pullar altın açıyla dizilir, uca doğru küçülür; her pul yassı, ucu yukarı kalkık."""
    rng = np.random.default_rng(seed)
    n = 110
    Vs, Fs, k = [], [], 0
    sV, sF = S.kure(np.zeros(3), 1.0, 12)
    sV = np.asarray(sV)
    for i in range(n):
        t = (i + 0.5) / n                                      # 0 dip .. 1 uç
        x = (t - 0.45) * L
        r = R * (math.sin(math.pi * min(1.0, t * 1.08)) ** 0.75) * (1 - 0.25 * t) + 2.0
        ph = i * 2.39996 + rng.normal(0, 0.05)
        boy = 0.55 * r * (1.1 - 0.5 * t) + 2.0
        en = boy * 0.85
        P = sV * [boy / 2, en / 2, 1.5]
        P[:, 0] += boy / 2
        egim = math.radians(62 - 30 * t)                         # dipte açık, uca doğru kapanır
        Ry = np.array([[math.cos(egim), 0, -math.sin(egim)], [0, 1, 0], [math.sin(egim), 0, math.cos(egim)]])
        P = P @ Ry.T                                           # pul dışa ve uca doğru
        Rx = np.array([[0, 0, 1.0], [0, 1, 0], [-1.0, 0, 0]])  # pulun ekseni dışa (radyal)
        P = P @ Rx.T
        Rph = np.array([[1, 0, 0], [0, math.cos(ph), -math.sin(ph)], [0, math.sin(ph), math.cos(ph)]])
        P = (P + [0, 0, r * 0.55]) @ Rph.T + [x, 0, 0]
        Vs.append(P)
        Fs += [tuple(q + k for q in f) for f in sF]
        k += len(P)
    V = np.vstack(Vs)
    eksen = S.kure(np.zeros(3), 1.0, 16)
    eV = np.asarray(eksen[0]) * [L * 0.40, R * 0.40, R * 0.40] + [L * 0.0, 0, 0]
    V = np.vstack([V, eV])
    Fs += [tuple(q + k for q in f) for f in eksen[1]]
    if yatik:
        V[:, 2] -= V[:, 2].min()
    V = V @ rotz(yon).T + c
    ekle(f"kozalak{seed}", V, Fs, kozalak_malzemesi(), smooth=True)


def top(c, r, tur, i):
    V, f = S.kure(np.asarray(c, float) + [0, 0, r], r, 48)
    mat = {"kirmizi": duz("top_k", (168, 18, 28), 0.08, coat=1.0),
           "altin": duz("top_a", (212, 160, 70), 0.3, metal=1.0, gurultu=4000.0),
           "mat": duz("top_m", (236, 228, 214), 0.55, sheen=0.3),
           "yesil": duz("top_y", (24, 72, 48), 0.1, coat=1.0)}[tur]
    ekle(f"top{i}", V, f, mat, smooth=True)
    a = np.random.default_rng(i).uniform(0, 360)
    V, f = S.silindir(np.zeros(3), r * 0.22, r * 0.28, 24)
    V = np.asarray(V) @ np.array([[1, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]).T @ rotz(a).T
    V = V + np.asarray(c) + [0, 0, r] + rotz(a) @ np.array([0, -r + 0.6, 0])
    ekle(f"kapak{i}", V, f, duz("top_kapak", (196, 160, 96), 0.3, metal=1.0), smooth=True)


def dal(c, aci, L, seed):
    """Masada yatan çam dalı (agac_susu_foto.dal), iğneler doğal yeşil, hafif yarı saydam."""
    d = S.dal(-L / 2, L / 2, lambda x: 3.0, 0.0, seed=seed)
    R_ = rotz(aci)
    mats = [duz("dal", (82, 58, 40), 0.8, gurultu=300.0), duz("igne", (30, 74, 44), 0.5, sss=0.15),
            duz("igne_acik", (62, 112, 60), 0.5, sss=0.2)]
    for i, (V, f) in enumerate(d):
        ekle(f"dal{seed}_{i}", np.asarray(V) @ R_.T + c, f, mats[i], smooth=True)


def peri_isiklari(nokta, seed=0, aralik=32.0):
    """Masada kıvrılan ince bakır tel ve üstünde sıcak ampuller (minik pirinç taneleri gibi)."""
    rng = np.random.default_rng(seed)
    P = _yol(np.asarray(nokta, float))
    tel = _tup(P, 0.35, seg=6)
    ekle(f"tel{seed}", tel[0], tel[1], duz("tel", (120, 82, 50), 0.35, metal=1.0), smooth=True)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for j, si in enumerate(np.arange(aralik * rng.uniform(0.3, 0.9), s[-1], aralik)):
        i = int(np.searchsorted(s, si))
        V, f = S.kure(np.zeros(3), 1.0, 16)
        V = np.asarray(V) * [2.4, 1.6, 1.6]
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        a = math.degrees(math.atan2(d[1], d[0]))
        V = V @ rotz(a).T + P[i] + [0, 0, 1.0]
        ekle(f"ampul{seed}_{j}", V, f, ampul(), smooth=True)


def kutu(c, w, d, h, aci, i):
    """Kraft kağıda sarılı hediye kutusu, kınnapla çapraz bağlı, üstte fiyonk."""
    R_ = rotz(aci)
    b = m3.Manifold.cube((w, d, h), True).translate((0, 0, h / 2))
    b = m3.Manifold.batch_boolean([b], m3.OpType.Add)
    mh = b.to_mesh()
    V = np.asarray(mh.vert_properties)[:, :3] @ R_.T + c
    ekle(f"kutu{i}", V, np.asarray(mh.tri_verts), duz("kraft", (176, 132, 88), 0.85, gurultu=1500.0))
    km = duz("kinnap", (196, 172, 130), 0.9, sheen=0.5, gurultu=2500.0)
    for yon in (0, 90):
        L_ = (w if yon == 0 else d) + 1.6
        Hh = h + 0.6
        yol = [(-L_ / 2, 0, 0.4), (-L_ / 2, 0, Hh), (0, 0, Hh + 0.2), (L_ / 2, 0, Hh), (L_ / 2, 0, 0.4)]
        Q = np.array(yol) @ rotz(yon).T
        Q = _yol(Q, 200)
        V2, f2 = bukulu(Q, r=0.7, adim=3.0)
        ekle(f"kinnap{i}_{yon}", V2 @ R_.T + c, f2, km, smooth=True)
    for s_ in (-1, 1):                                           # fiyonk: iki ilmek
        t = np.linspace(0, 2 * np.pi, 40)
        Q = np.c_[s_ * (6 * (1 - np.cos(t)) / 2) * 1.2, 3.5 * np.sin(t), h + 1.2 + 2.0 * (1 - np.cos(t)) / 2]
        V2, f2 = bukulu(_yol(Q, 160), r=0.7, adim=3.0)
        ekle(f"fiyonk{i}_{s_}", V2 @ R_.T + c, f2, km, smooth=True)


def keten_ortu(c, w, d, aci, duz_yer=(), seed=0):
    """Keten örtü: kadrajı kaplar; süslerin altı düz (süsler yatar), çevresinde yumuşak kıvrımlar ve birkaç keskin
    kırışık (katlanmış kumaş izi). duz_yer: [(x0, y0, x1, y1)] mm."""
    rng = np.random.default_rng(seed)
    nx, ny = 220, 180
    xs, ys = np.linspace(-w / 2, w / 2, nx), np.linspace(-d / 2, d / 2, ny)
    X, Y = np.meshgrid(xs, ys)
    Pw = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)] @ rotz(aci).T + c
    Z = np.zeros(X.size)
    for _ in range(7):                                           # yumuşak dalgalar
        k = rng.uniform(0.012, 0.035)
        th = rng.uniform(0, np.pi)
        Z += rng.uniform(0.6, 1.6) * np.sin(k * (Pw[:, 0] * math.cos(th) + Pw[:, 1] * math.sin(th))
                                            + rng.uniform(0, 6.3)) ** 2
    for _ in range(4):                                           # kırışık: dar sırt
        th = rng.uniform(0, np.pi)
        o = rng.uniform(-0.4, 0.4) * np.array([w, d])
        u = (Pw[:, 0] - c[0] - o[0]) * math.cos(th) + (Pw[:, 1] - c[1] - o[1]) * math.sin(th)
        v = -(Pw[:, 0] - c[0] - o[0]) * math.sin(th) + (Pw[:, 1] - c[1] - o[1]) * math.cos(th)
        Z += rng.uniform(1.0, 2.2) * np.exp(-(u / rng.uniform(2.0, 4.0)) ** 2) * np.exp(-(v / rng.uniform(40, 90)) ** 2)
    uz = np.full(X.size, 1e9)
    for x0, y0, x1, y1 in duz_yer:
        dx = np.maximum(np.maximum(x0 - Pw[:, 0], Pw[:, 0] - x1), 0)
        dy = np.maximum(np.maximum(y0 - Pw[:, 1], Pw[:, 1] - y1), 0)
        uz = np.minimum(uz, np.hypot(dx, dy))
    Z = 0.15 + Z * np.clip((uz - 8.0) / 35.0, 0, 1) ** 1.5
    V = np.c_[Pw[:, :2], Z]
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1)
         for i in range(nx - 1)]
    ekle(f"ortu{seed}", V, f, keten(), smooth=True)


def serbest_yer(rng, engel, bolge, r, n=600, eksen=None):
    """bolge (x0, y0, x1, y1) içinde, engellere (x, y, r) değmeyen rastgele nokta. eksen: (açı, boy) verilirse çizgi
    boyunca örneklenen noktalar da engellere değmez (dal). Döner: (x, y) ya da None; bulunan yer engellere eklenir."""
    x0, y0, x1, y1 = bolge
    for _ in range(n):
        p = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1)])
        if eksen is None:
            noktalar = [p]
        else:
            a, L = eksen
            u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
            noktalar = [p + t * u for t in np.linspace(-L / 2, L / 2, 15)]
        if all(np.hypot(*(q - e[:2])) > e[2] + r for q in noktalar for e in engel):
            engel += [(q[0], q[1], r) for q in noktalar]
            return p
    return None


# ------------------------------------------------------------------ çekim

def kamera(sc, lens, yon, hedef_pts, aspect, fill, fstop):
    cd = bpy.data.cameras.new("kamera")
    cd.lens = lens
    cd.sensor_fit, cd.sensor_width = "AUTO", 36.0              # uzun kenar 36 mm
    cam = bpy.data.objects.new("kamera", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    yon = np.asarray(yon, float) / np.linalg.norm(yon)
    c = hedef_pts.mean(0)
    dist = 0.5
    for _ in range(40):
        cam.location = tuple(c + yon * dist)
        cam.rotation_euler = Vector(tuple(-yon)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        uv = np.array([world_to_camera_view(sc, cam, Vector(tuple(q)))[:2] for q in hedef_pts])
        need = max(np.max(np.abs(uv[:, 0] - 0.5)), np.max(np.abs(uv[:, 1] - 0.5))) * 2
        dist *= 1 + 0.7 * (need / fill - 1)
    cd.dof.use_dof = True
    cd.dof.focus_distance = float(np.linalg.norm(np.asarray(cam.location) - c))
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    return cam


def son_islem(ham, path, gren=2.0, vinyet=0.10, sicak=0.0):
    """Beyaz noktası (zemin her çekimde aynı beyaz: BEYAZ), film greni (açıklığa göre), hafif köşe kararması."""
    im = np.asarray(Image.open(ham).convert("RGB")).astype(float)
    h, w = im.shape[:2]
    if ZEMIN_BEYAZ:                                              # kenar şeridindeki renksiz, açık pikseller = zemin
        b = max(8, h // 12)
        kenar = np.concatenate([im[:b].reshape(-1, 3), im[-b:].reshape(-1, 3), im[:, :b].reshape(-1, 3),
                                im[:, -b:].reshape(-1, 3)])
        z = kenar[(kenar.max(1) - kenar.min(1) < 22) & (kenar.mean(1) > 120)]
        if len(z) > 500:
            k = np.clip(np.asarray(BEYAZ, float) / np.median(z, 0), 0.85, 1.35)
            im = im * k
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) / math.sqrt(2)
    u = np.clip((r - 0.35) / 0.65, 0, 1)
    im = im * (1 - vinyet * u * u * (3 - 2 * u))[..., None]
    im = im * np.array([1.0 + 0.012 * sicak, 1.0, 1.0 - 0.018 * sicak])
    rng = np.random.default_rng(7)
    lum = im.mean(2, keepdims=True) / 255.0
    g = rng.normal(0, 1, (h, w, 1))
    g = 0.7 * g + 0.3 * np.asarray(Image.fromarray(((g[..., 0] + 4) * 30).clip(0, 255).astype(np.uint8))
                                   .filter(ImageFilter.GaussianBlur(0.7))).astype(float)[..., None] / 30 - 4 * 0.3
    im = im + gren * g * (0.6 + 0.8 * np.sqrt(lum) * (1 - lum) * 2)
    Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(path, quality=93)


def cek(path, size, samples, kur, yon, fill=0.85, fstop=4.0, lens=70, isik_olcek=1.0, kirp=None):
    """kur(): sahneyi kurar, döner (figür noktaları [m], kadraj noktaları [m]). yon: kameranın sahneye göre yönü."""
    sc = sahne(size, samples)
    _MAT.clear()
    fig_pts, kadraj = kur()
    W, H = size
    cam = kamera(sc, lens, yon, kadraj, W / H, fill, fstop)
    odak = np.vstack(fig_pts).mean(0)                              # netlik figürlerde (kadraj ortasında değil)
    cam.data.dof.focus_distance = float(np.dot(odak - np.asarray(cam.location), -np.asarray(yon) / np.linalg.norm(yon)))
    c = kadraj.mean(0)
    span = float(np.ptp(kadraj[:, 0]))
    k = max(1.0, span / 0.15)
    isik("pencere", 23.0 * k * k * isik_olcek, 0.9 * k, c + np.array([-0.75, 0.35, 0.55]) * k, c,
         (0.97, 0.985, 1.0))
    isik("dolgu", 2.8 * k * k * isik_olcek, 1.0 * k, c + np.array([0.7, -0.6, 0.45]) * k, c, (0.94, 0.97, 1.0))
    isik("tepe", 1.7 * k * k * isik_olcek, 0.6 * k, c + np.array([0.1, 0.4, 0.9]) * k, c, (1.0, 0.95, 0.88))
    ham = path[:-4] + "_ham.png"
    sc.render.filepath = ham
    sc.render.image_settings.file_format = "PNG"
    t0 = __import__("time").time()
    bpy.ops.render.render(write_still=True)
    son_islem(ham, path)
    os.remove(ham)
    kutular = []                                                  # ürün kutuları (piksel)
    for pts in fig_pts:
        uv = np.array([world_to_camera_view(sc, cam, Vector(tuple(q)))[:2] for q in pts[::max(1, len(pts) // 400)]])
        kutular.append([int(uv[:, 0].min() * W), int((1 - uv[:, 1].max()) * H), int(uv[:, 0].max() * W),
                        int((1 - uv[:, 1].min()) * H)])
    json.dump({"urunler": kutular, "boyut": [W, H]}, open(path[:-4] + ".json", "w"))
    print(f"{os.path.basename(path)}: {__import__('time').time() - t0:.0f} sn", flush=True)


def beyaz_zemin():
    """Beyaz mat zemin (kullanıcı: "arka planlar beyaz, her ürünümüzde olduğu gibi"): kırık beyaz, kâğıt/sıva gibi çok
    ince lifli doku ve geniş, belli belirsiz ton oynaması; dümdüz CG beyazı gibi durmasın."""
    if "beyaz" in _MAT:
        return _MAT["beyaz"]
    m, nt, bs = malzeme("beyaz")
    L = nt.links
    tc = _n(nt, "ShaderNodeTexCoord")
    ince = _n(nt, "ShaderNodeTexNoise", i_Scale=2600.0, i_Detail=6.0, i_Roughness=0.6)
    genis = _n(nt, "ShaderNodeTexNoise", i_Scale=4.0, i_Detail=3.0)
    L.new(tc.outputs["Object"], ince.inputs["Vector"])
    L.new(tc.outputs["Object"], genis.inputs["Vector"])
    rg = _n(nt, "ShaderNodeMapRange", i_From_Min=0.3, i_From_Max=0.7, i_To_Min=0.975, i_To_Max=1.0)
    L.new(genis.outputs["Fac"], rg.inputs["Value"])
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", i_Factor=1.0)
    mx.inputs[6].default_value = srgb(ZEMIN)
    L.new(rg.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.82
    bs.inputs["Specular IOR Level"].default_value = 0.35
    bump = _n(nt, "ShaderNodeBump", i_Strength=0.06)
    L.new(ince.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], bs.inputs["Normal"])
    _MAT["beyaz"] = m
    return m


def masa_zemin(w=900.0, d=700.0, c=(0.0, 0.0)):
    V = np.array([[-w / 2, -d / 2, 0], [w / 2, -d / 2, 0], [w / 2, d / 2, 0], [-w / 2, d / 2, 0]]) + [c[0], c[1], 0]
    ekle("masa", V, [(0, 1, 2, 3)], beyaz_zemin() if ZEMIN_BEYAZ else ahsap())


def susler_koy(yerlesim, rng, ipli=True):
    pts = []
    for i, (key, x, y, aci) in enumerate(yerlesim):
        ob, Vw, hole = figur_koy(f"sus{i}", key, x, y, aci)
        pts.append(Vw * MM)
        if ipli:
            yon = aci + rng.uniform(-18, 18)
            for k, (V, f, renk) in enumerate(ip(hole, yon, rng, figur(key)[5])):
                ekle(f"ip{i}_{k}", V, f, ip_malzemesi(renk == 1), smooth=True)
    return pts


# ------------------------------------------------------------------ kompozisyonlar

SIRA = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi", "atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye",
        "penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]
K1 = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi"]
K2 = ["penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]
K3 = ["atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye"]
ACILAR = (-6, 4, -3, 7, -5, 3, -4, 5, -2, 6, -7)


def satirlar(rows, ax=54.0, ay=74.0, kay=0.0):          # gerçek boy ~50 mm + ip ilmeği
    out, i = [], 0
    n = len(rows)
    for r, row in enumerate(rows):
        for j, k in enumerate(row):
            x = (j - (len(row) - 1) / 2) * ax + (kay if r % 2 else -kay) * (1 if n > 1 else 0)
            y = ((n - 1) / 2 - r) * ay
            out.append((k, x, y, ACILAR[i % len(ACILAR)]))
            i += 1
    return out


def set_kur(yerlesim, seed, ortu=False, isikli=True, arka=False):
    """11'li set düz serili (flat lay): masa, isteğe bağlı keten örtü; köşelerde dallar, kozalaklar, toplar ve
    kadrajın kenarından geçen peri ışıkları."""
    def kur():
        rng = np.random.default_rng(seed)
        masa_zemin()
        pts = susler_koy(yerlesim, rng)
        P = np.vstack(pts) / MM
        x0, y0 = P[:, 0].min(), P[:, 1].min()
        x1, y1 = P[:, 0].max(), P[:, 1].max() + 20
        if ortu:                                                  # kadrajı kaplayan keten (süslerin altı düz)
            kutular = [(q[:, 0].min() / MM - 2, q[:, 1].min() / MM - 2, q[:, 0].max() / MM + 2, q[:, 1].max() / MM + 20)
                       for q in pts]
            keten_ortu(np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0]), (x1 - x0) * 2.6, (y1 - y0) * 2.6, -4, kutular,
                       seed)
        g, h = x1 - x0, y1 - y0
        if arka:                                                  # açılı çekim: arkası netlik dışında
            arka_dekor(x0, x1, y0, y1, rng, seed)
            kad = np.array([[x0 - 6, y0 - 6, 0], [x1 + 6, y1 + 6, 6]]) * MM
            kad = np.array([[x, y, z] for x in kad[:, 0] for y in kad[:, 1] for z in kad[:, 2]])
            return pts, np.vstack([kad, [[(x0 + x1) / 2 * MM, (y1 + 40) * MM, 0.0]]])
        dal(np.array([x0 - 0.42 * g, y1 + 0.26 * h, 0.0]), -32 + rng.uniform(-8, 8), 190.0, seed=31 + seed)
        dal(np.array([x1 + 0.42 * g, y0 - 0.28 * h, 0.0]), 148 + rng.uniform(-8, 8), 190.0, seed=41 + seed)
        kozalak(np.array([x1 + 0.16 * g, y1 + 0.20 * h, 0.0]), 200 + rng.uniform(-20, 20), seed=seed + 1)
        kozalak(np.array([x0 - 0.14 * g, y0 - 0.16 * h, 0.0]), 20 + rng.uniform(-20, 20), L=44, R=14,
                seed=seed + 2)
        top(np.array([x1 + 0.22 * g, y1 - 0.05 * h, 0.0]), 11.0, "kirmizi", 1)
        top(np.array([x0 - 0.20 * g, y0 + 0.30 * h, 0.0]), 9.0, "altin", 2)
        top(np.array([x0 - 0.10 * g, y1 + 0.32 * h, 0.0]), 8.0, "mat", 3)
        if isikli:
            nok = [(x0 - 0.5 * g, y1 + 0.42 * h, 0), (x0, y1 + 0.30 * h, 0), (x0 + 0.5 * g, y1 + 0.36 * h, 0),
                   (x1, y1 + 0.28 * h, 0), (x1 + 0.35 * g, y1 + 0.05 * h, 0), (x1 + 0.4 * g, y0 + 0.4 * h, 0),
                   (x1 + 0.6 * g, y0, 0)]
            peri_isiklari(nok, seed)
        kad = np.array([[x0 - 6, y0 - 6, 0], [x1 + 6, y1 + 6, 6]]) * MM
        kad = np.array([[x, y, z] for x in kad[:, 0] for y in kad[:, 1] for z in kad[:, 2]])
        return pts, kad
    return kur


def arka_dekor(x0, x1, y0, y1, rng, seed):
    """Açılı çekimin arkası (netlik dışında): kraft hediye kutusu, dallar, kozalak, toplar, iki sıra peri ışığı."""
    g, hh = x1 - x0, y1 - y0
    kutu(np.array([x0 + 0.15 * g, y1 + 70.0, 0.0]), 62, 56, 44, -14, 1)
    dal(np.array([x1 + 0.10 * g, y1 + 55.0, 0.0]), 160 + rng.uniform(-10, 10), 210.0, seed=51 + seed)
    dal(np.array([x0 - 0.45 * g, y0 + 0.2 * hh, 0.0]), -70 + rng.uniform(-10, 10), 150.0, seed=61 + seed)
    kozalak(np.array([x1 + 0.38 * g, y1 + 8.0, 0.0]), 150, seed=seed + 3)
    top(np.array([x1 + 0.50 * g, y0 + 0.15 * hh, 0.0]), 10.0, "kirmizi", 1)
    top(np.array([x0 + 0.75 * g, y1 + 120.0, 0.0]), 12.0, "altin", 2)
    nok = [(x0 - 1.3 * g, y1 + 95, 0), (x0 - 0.2 * g, y1 + 125, 0), (x0 + 0.6 * g, y1 + 100, 0),
           (x1 + 0.2 * g, y1 + 130, 0), (x1 + 1.3 * g, y1 + 105, 0)]
    peri_isiklari(nok, seed, aralik=22.0)
    nok2 = [(x0 - 1.5 * g, y1 + 200, 0), (x0, y1 + 175, 0), (x1, y1 + 215, 0), (x1 + 1.5 * g, y1 + 185, 0)]
    peri_isiklari(nok2, seed + 9, aralik=22.0)


def ust_dekor(yer, x0, x1, y0, y1, rng, seed, en_boy=2 / 3):
    """Üstten çekimde süslerin çevresi: dallar, toplar, kozalak boş yerlere (süslere ve iplerine değmez); kadrajın
    solundan geçen peri ışıkları."""
    engel = []
    for key, x, y, _ in yer:
        w, h = boyut(key)
        engel += [(x, y, 0.5 * math.hypot(w, h) + 4), (x, y + h * 0.5 + 10, 10.0)]
    vh = (y1 - y0) / 0.8 + 20
    vw = vh * en_boy
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    b = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
    for k, (a, L) in enumerate(((rng.uniform(70, 110), 160.0), (rng.uniform(-20, 20), 150.0))):
        p = serbest_yer(rng, engel, (b[0] - 40, b[1] - 30, b[2] + 40, b[3] + 30), 14.0, eksen=(a, L))
        if p is not None:
            dal(np.array([p[0], p[1], 0.0]), a, L, seed=71 + seed + k)
    for k, (tur, r) in enumerate((("altin", 10.0), ("kirmizi", 8.0), ("mat", 7.0))):
        p = serbest_yer(rng, engel, (b[0] + 8, b[1] + 8, b[2] - 8, b[3] - 8), r + 4)
        if p is not None:
            top(np.array([p[0], p[1], 0.0]), r, tur, k + 1)
    p = serbest_yer(rng, engel, (b[0] + 10, b[1] + 10, b[2] - 10, b[3] - 10), 26.0)
    if p is not None:
        kozalak(np.array([p[0], p[1], 0.0]), rng.uniform(0, 360), L=46, R=15, seed=seed + 4)
    nok = [(b[0] + 6, b[1] - 10, 0), (b[0] + 14, cy - vh * 0.2, 0), (b[0] + 4, cy + vh * 0.1, 0),
           (b[0] + 16, cy + vh * 0.38, 0), (cx - vw * 0.1, b[3] - 4, 0), (b[2] + 10, b[3] - 12, 0)]
    peri_isiklari(nok, seed, aralik=28.0)


def boyut(key):
    W0, H0 = INFO[key]["boyut"]
    return GERCEK[key]["en"], GERCEK[key]["en"] * H0 / W0


def grup_kur(keys, seed, duzen="yelpaze"):
    """Birkaç süs (3'lü pakette aynı figürden 3 adet). yelpaze: yan yana, hafif farklı açılar, sırayla biraz önde
    biraz arkada; açılı çekim, arkası netlik dışında (arka_dekor). dikey: üstten çekim, süsler çapraz dizilir (4 süs:
    2 × 2), çevresi ust_dekor."""
    def kur():
        rng = np.random.default_rng(seed)
        masa_zemin()
        ws = [boyut(k)[0] for k in keys]
        hs = [boyut(k)[1] for k in keys]
        if duzen == "yelpaze":
            xs = np.cumsum([0] + [(ws[i] + ws[i + 1]) / 2 * 1.04 + 4 for i in range(len(keys) - 1)])
            xs -= xs.mean()
            dy, ac = (4.0, -6.0, 5.0, -4.0), (9.0, -3.0, -10.0, 6.0)
            yer = [(k, xs[i], dy[i % 4], ac[i % 4]) for i, k in enumerate(keys)]
        elif duzen == "ucgen":                                   # kare, üstten: ikisi üstte, biri altta ortada
            w, h = max(ws), max(hs)
            ax, ay = w * 0.62 + 5, h * 0.55 + 10
            yer = [(keys[0], -ax, ay * 0.5 + 3, 7.0), (keys[1], ax, ay * 0.5 - 3, -6.0), (keys[2], 0.0, -ay * 0.75, 3.0)]
        elif len(keys) == 3:
            w, h = max(ws), max(hs)
            ay = h * 1.05 + 24
            yer = [(keys[0], -w * 0.35, ay, 8.0), (keys[1], w * 0.30, 0.0, -6.0), (keys[2], -w * 0.25, -ay, 4.0)]
        else:
            w, h = max(ws), max(hs)
            ax, ay = w * 0.62 + 4, h * 0.55 + 10
            yer = [(keys[0], -ax, ay + 6, 7.0), (keys[1], ax, ay - 6, -5.0), (keys[2], -ax, -ay + 4, -4.0),
                   (keys[3], ax, -ay - 6, 6.0)]
        pts = susler_koy(yer, rng)
        P = np.vstack(pts) / MM
        x0, y0 = P[:, 0].min(), P[:, 1].min()
        x1, y1 = P[:, 0].max(), P[:, 1].max() + 18
        if duzen == "yelpaze":
            arka_dekor(x0, x1, y0, y1, rng, seed)
        else:
            ust_dekor(yer, x0, x1, y0, y1, rng, seed, 1.0 if duzen == "ucgen" else 2 / 3)
        kad = np.array([[x0 - 5, y0 - 5, 0], [x1 + 5, y1 + 5, 6]]) * MM
        kad = np.array([[x, y, z] for x in kad[:, 0] for y in kad[:, 1] for z in kad[:, 2]])
        if duzen == "yelpaze":                                   # arkası da kadrajda (ürünler alt-orta üçte)
            kad = np.vstack([kad, [[(x0 + x1) / 2 * MM, (y1 + 45) * MM, 0.0]]])
        if duzen == "ucgen":                                     # altta başlık şeridi payı
            kad = np.vstack([kad, [[(x0 + x1) / 2 * MM, (y0 - 0.32 * (y1 - y0)) * MM, 0.0]]])
        return pts, kad
    return kur


def uclu_kur(key, seed, duzen="yelpaze"):
    return grup_kur([key] * 3, seed, duzen)


def yon(el, az=0.0):
    e, a = math.radians(el), math.radians(az)
    return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])


T1 = ["noel_baba", "kardan_adam", "cam_agaci"]
T2 = ["ren_geyigi", "atkili_ayicik", "kutup_ayisi"]
YENI = ["penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]


def cekimler(samples):
    """11'li set: Shopier (1200²), Instagram, Trendyol (1200 × 1800). 3'lü paket: her figür için açılı kare ve üstten
    dikey."""
    j = lambda n: os.path.join(OUT, n + ".jpg")  # noqa: E731
    sq, ig, st, ty = (1200, 1200), (1080, 1350), (1080, 1920), (1200, 1800)
    s3 = satirlar([K1, K2, K3])
    s4 = satirlar([SIRA[:3], SIRA[3:6], SIRA[6:9], SIRA[9:]])
    A = dict(fill=0.80, fstop=2.8, lens=85)                    # açılı yakın
    yield "set_kapak", lambda: cek(j("set_kapak"), sq, samples, set_kur(s3, 1), yon(72), fill=0.72, fstop=4.0)
    yield "set_aci", lambda: cek(j("set_aci"), sq, samples, set_kur(satirlar([K3, K2, K1], ay=70.0), 2, arka=True),
                                 yon(50, -4), fill=0.84, fstop=6.3, lens=70)
    yield "set_kare", lambda: cek(j("set_kare"), sq, samples, set_kur(satirlar([K3[::-1], K2[::-1], K1[::-1]]), 6),
                                  yon(74, 6), fill=0.72, fstop=4.0)
    yield "set_yeni4", lambda: cek(j("set_yeni4"), sq, samples, grup_kur(YENI, 7), yon(48, -6), **A)
    yield "set_karisik_1", lambda: cek(j("set_karisik_1"), sq, samples, grup_kur(T1, 8), yon(48, 5), **A)
    yield "set_karisik_2", lambda: cek(j("set_karisik_2"), sq, samples, grup_kur(T2, 9), yon(48, -5), **A)
    yield "set_gonderi", lambda: cek(j("set_gonderi"), ig, samples, set_kur(s3, 3), yon(70), fill=0.80, fstop=4.0)
    yield "set_hikaye", lambda: cek(j("set_hikaye"), st, samples, set_kur(s4, 5), yon(74), fill=0.76, fstop=4.0)
    yield "set_dikey", lambda: cek(j("set_dikey"), ty, samples, set_kur(s4, 4), yon(74), fill=0.82, fstop=4.0)
    yield "set_yeni4_dikey", lambda: cek(j("set_yeni4_dikey"), ty, samples, grup_kur(YENI, 10, "dikey"), yon(80, 4),
                                         fill=0.80, fstop=4.0)
    yield "set_karisik_1_dikey", lambda: cek(j("set_karisik_1_dikey"), ty, samples, grup_kur(T1, 11, "dikey"),
                                             yon(80, -4), fill=0.80, fstop=4.0)
    yield "set_karisik_2_dikey", lambda: cek(j("set_karisik_2_dikey"), ty, samples, grup_kur(T2, 12, "dikey"),
                                             yon(80, 4), fill=0.80, fstop=4.0)
    for i, key in enumerate(SIRA):
        yield f"uclu_{key}", (lambda key=key, i=i: cek(j(f"uclu_{key}"), sq, samples, uclu_kur(key, 100 + i),
                                                       yon(48, (-6, 6)[i % 2]), **A))
        yield f"uclu_{key}_dikey", (lambda key=key, i=i: cek(j(f"uclu_{key}_dikey"), ty, samples,
                                                             uclu_kur(key, 200 + i, "dikey"), yon(80, 4), fill=0.80,
                                                             fstop=4.0))
        yield f"uclu_{key}_kare", (lambda key=key, i=i: cek(j(f"uclu_{key}_kare"), sq, samples,
                                                            uclu_kur(key, 300 + i, "ucgen"), yon(80, -4), fill=0.82,
                                                            fstop=4.0))


def main(args):
    os.makedirs(OUT, exist_ok=True)
    samples = int(args[args.index("--ornek") + 1]) if "--ornek" in args else 128
    sec = [a for a in args if not a.startswith("-") and not a.isdigit()]
    for ad, f in cekimler(samples):
        if not sec or ad in sec:
            f()


if __name__ == "__main__":
    main(sys.argv[1:])
