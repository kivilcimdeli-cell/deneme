"""Ürün fotoğrafı: Blender Cycles ile stüdyo çekimi (mat PLA, ince katman izi, yumuşak ışık)."""
import math

import numpy as np

from cekirdek import RENK


def _dog(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]


def _malzeme(bpy, renk, tur, onbellek):
    if (renk, tur) in onbellek:
        return onbellek[renk, tur]
    m = bpy.data.materials.new(f"{renk}_{tur}")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*_dog(RENK.get(renk, renk)), 1)
    b.inputs["Roughness"].default_value = 0.46
    if tur == "metal":
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1.0, 0.22
    elif tur == "saydam":
        b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value = 0.92, 0.08
        b.inputs["IOR"].default_value = 1.3
    elif tur == "isik":
        b.inputs["Emission Color"].default_value = (*_dog(RENK.get(renk, renk)), 1)
        b.inputs["Emission Strength"].default_value = 1.6
    else:
        b.inputs["Subsurface Weight"].default_value = 0.08
        b.inputs["Subsurface Radius"].default_value = (1.2, 0.8, 0.6)
        g = nt.nodes.new("ShaderNodeNewGeometry")                 # 0,2 mm katman izi (dünya z'si)
        s = nt.nodes.new("ShaderNodeSeparateXYZ")
        k = nt.nodes.new("ShaderNodeMath")
        k.operation, k.inputs[1].default_value = "MULTIPLY", 2 * math.pi / 0.42
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = "SINE"
        p = nt.nodes.new("ShaderNodeBump")
        p.inputs["Strength"].default_value, p.inputs["Distance"].default_value = 0.16, 0.05
        nt.links.new(g.outputs["Position"], s.inputs[0])
        nt.links.new(s.outputs["Z"], k.inputs[0])
        nt.links.new(k.outputs[0], n.inputs[0])
        nt.links.new(n.outputs[0], p.inputs["Height"])
        nt.links.new(p.outputs["Normal"], b.inputs["Normal"])
    onbellek[renk, tur] = m
    return m


def ciz(parcalar, yol, W=1200, H=900, az=-25, el=24, zemin="#F0E8DA", spp=48, bosluk=1.12, odak=None, zeminsiz=False,
        kaydir=(0.0, 0.0), is_parcacigi=2):
    """az: kameranın sağa (+) sola (-) dönüşü, el: yüksekliği (derece). odak: (köşe_alt, köşe_üst) yalnız bu kutuyu kadraja al."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.max_bounces = "CPU", spp, True, 6
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.03
    sc.render.threads_mode, sc.render.threads = "FIXED", is_parcacigi
    sc.render.resolution_x, sc.render.resolution_y = W, H
    for vt in ("Khronos PBR Neutral", "Standard"):
        try:
            sc.view_settings.view_transform = vt
            break
        except TypeError:
            continue
    bellek = {}
    pts = []
    for i, p in enumerate(parcalar):
        me = bpy.data.meshes.new(p.ad)
        me.vertices.add(len(p.V))
        me.vertices.foreach_set("co", p.V.astype(np.float32).ravel())
        me.loops.add(len(p.F) * 3)
        me.loops.foreach_set("vertex_index", p.F.astype(np.int32).ravel())
        me.polygons.add(len(p.F))
        me.polygons.foreach_set("loop_start", np.arange(0, len(p.F) * 3, 3, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(p.F), bool))
        me.update(calc_edges=True)
        me.set_sharp_from_angle(angle=math.radians(38))
        me.materials.append(_malzeme(bpy, p.renk, p.tur, bellek))
        sc.collection.objects.link(bpy.data.objects.new(f"{i}_{p.ad}", me))
        pts.append(p.V[::max(1, len(p.V) // 400)])
        pts.append(np.array([p.V.min(0), p.V.max(0)]))
    V = np.vstack(pts)
    if odak is not None:
        a, b = np.array(odak[0], float), np.array(odak[1], float)
        V = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    boy = np.linalg.norm(V.max(0) - V.min(0))
    # kamera: noktaların izdüşümü kadraja sığana kadar
    a, e = math.radians(az), math.radians(el)
    yon = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    sag = np.array([math.cos(a), math.sin(a), 0.0])
    ust = np.cross(sag, -yon)
    ust = ust if ust[2] > 0 or abs(ust[2]) < 1e-9 else -ust
    fov = math.radians(24)
    tx = math.tan(fov / 2)
    ty = tx * H / W
    hedef = (V.max(0) + V.min(0)) / 2
    d = boy * 2.5
    for _ in range(12):
        q = V - (hedef + yon * d)
        z = q @ -yon
        u, v = (q @ sag) / z, (q @ ust) / z
        hedef = hedef + sag * (u.max() + u.min()) / 2 * d + ust * (v.max() + v.min()) / 2 * d
        d *= max((u.max() - u.min()) / 2 / tx, (v.max() - v.min()) / 2 / ty) * bosluk
    hedef = hedef + sag * kaydir[0] * d * tx + ust * kaydir[1] * d * ty
    from mathutils import Matrix, Vector
    cam = bpy.data.cameras.new("k")
    cam.angle, cam.sensor_fit, cam.clip_end, cam.clip_start = fov, "HORIZONTAL", d * 10, d / 100
    o = bpy.data.objects.new("k", cam)
    M = Matrix((( *sag, 0), (*ust, 0), (*yon, 0), (0, 0, 0, 1))).transposed()
    M.translation = Vector(hedef + yon * d)
    o.matrix_world = M
    sc.collection.objects.link(o)
    sc.camera = o
    # zemin ve fon: tek parça kıvrık perde
    z0 = min(p.V[:, 2].min() for p in parcalar)
    if not zeminsiz:
        n, L = 24, boy * 9
        prof = [(-L, 0.0)] + [(boy * 2.2 + boy * math.sin(t), boy * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, n)]
        prof += [(boy * 3.2, boy * 12)]
        vs, fs = [], []
        ileri = -np.array([yon[0], yon[1], 0]) / np.hypot(yon[0], yon[1])
        yan = np.array([ileri[1], -ileri[0], 0])
        for (u, w) in prof:
            for s in (-1, 1):
                vs.append(tuple(hedef * [1, 1, 0] + ileri * u + yan * s * L + [0, 0, z0 - 0.02 + w]))
        for i in range(len(prof) - 1):
            fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        me = bpy.data.meshes.new("perde")
        me.from_pydata(vs, [], fs)
        me.polygons.foreach_set("use_smooth", np.ones(len(fs), bool))
        m = bpy.data.materials.new("perde")
        m.use_nodes = True
        b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*_dog(zemin), 1), 0.9
        b.inputs["Specular IOR Level"].default_value = 0.15
        me.materials.append(m)
        sc.collection.objects.link(bpy.data.objects.new("perde", me))
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 1, 1, 1), 0.8

    def isik(ad, x, y, z, guc, boyut):
        L_ = bpy.data.lights.new(ad, "AREA")
        L_.energy, L_.size = guc * boy * boy * 17, boyut * boy
        ob = bpy.data.objects.new(ad, L_)
        p = hedef + (sag * x + np.array([yon[0], yon[1], 0]) * y + np.array([0, 0, 1.0]) * z) * boy
        ob.location = p
        ob.rotation_euler = Vector(hedef - p).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(ob)
    isik("ana", -1.5, 1.3, 2.1, 1.0, 1.3)
    isik("dolgu", 2.0, 1.5, 0.9, 0.28, 2.0)
    isik("arka", 0.8, -1.5, 2.2, 0.6, 1.2)
    sc.render.image_settings.file_format = "JPEG" if yol.endswith(".jpg") else "PNG"
    sc.render.image_settings.quality = 93
    sc.render.filepath = yol
    bpy.ops.render.render(write_still=True)
