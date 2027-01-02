"""Ürün fotoğrafı (Blender Cycles): sıcak ev ortamı; ışıklı ürünler loş sahnede, parlama çekimden sonra eklenir."""
import math
import os

import numpy as np

from kit import RENK

SAHNE = {"krem": ("#E4D8C6", 1.0), "pudra": ("#E3BFB6", 1.0), "gul": ("#C98280", 1.0), "bordo": ("#5C0E1B", 1.15), "antrasit": ("#8C8580", 1.0), "gece": ("#3B2422", 0.0)}


def dog(h):
    h = h.lstrip("#")
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]


def _mat(bpy, q, bel):
    k = (q.renk, q.tur, q.resim, q.guc)
    if k in bel:
        return bel[k]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*dog(RENK.get(q.renk, q.renk)), 1)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = 0.5
    if q.tur == "metal":
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 1.0, 0.18
    elif q.tur == "cam":
        b.inputs["Transmission Weight"].default_value, b.inputs["Roughness"].default_value, b.inputs["IOR"].default_value = 1.0, 0.0, 2.0
    elif q.tur == "cam_siyah":
        b.inputs["Roughness"].default_value = 0.04
    elif q.tur == "parlak":
        b.inputs["Roughness"].default_value = 0.12
    elif q.tur == "isik":
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, q.guc or 4
    elif q.tur == "foto":
        uv, im, rp = nt.nodes.new("ShaderNodeUVMap"), nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeValToRGB")
        im.image = bpy.data.images.load(q.resim)
        im.image.colorspace_settings.name = "Non-Color"
        el = rp.color_ramp.elements
        el[0].position, el[0].color = 0.04, (0.018, 0.006, 0.002, 1)
        el[1].position, el[1].color = 1.0, (1.0, 0.72, 0.40, 1)
        e = el.new(0.55)
        e.color = (0.50, 0.20, 0.060, 1)
        nt.links.new(uv.outputs[0], im.inputs[0])
        nt.links.new(im.outputs[0], rp.inputs[0])
        nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = q.guc or 3
        b.inputs["Base Color"].default_value = (0.10, 0.07, 0.05, 1)
    else:
        b.inputs["Subsurface Weight"].default_value = 0.06
        b.inputs["Subsurface Radius"].default_value = (1.2, 0.7, 0.5)
        g, s, k1, n, bp, bv = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeBump", "ShaderNodeBevel"))
        k1.operation, k1.inputs[1].default_value, n.operation = "MULTIPLY", 2 * math.pi / 0.4, "SINE"
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.10, 0.05
        bv.samples, bv.inputs["Radius"].default_value = 4, 0.35
        nt.links.new(g.outputs["Position"], s.inputs[0])
        nt.links.new(s.outputs["Z"], k1.inputs[0])
        nt.links.new(k1.outputs[0], n.inputs[0])
        nt.links.new(n.outputs[0], bp.inputs["Height"])
        nt.links.new(bv.outputs[0], bp.inputs["Normal"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    bel[k] = m
    return m


def ciz(P, yol, W=1200, H=900, sahne="krem", az=-15, el=14, spp=48, bosluk=1.2, odak=None, is_parcacigi=2, kaydir=(0, 0)):
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.max_bounces = "CPU", spp, True, 6
    c.use_adaptive_sampling, c.adaptive_threshold, c.sample_clamp_indirect = True, 0.03, 4
    sc.render.threads_mode, sc.render.threads = "FIXED", is_parcacigi
    sc.render.resolution_x, sc.render.resolution_y = W, H
    try:
        sc.view_settings.view_transform = "Khronos PBR Neutral"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    bel, pts = {}, []
    for i, q in enumerate(P):
        me = bpy.data.meshes.new(q.ad)
        me.vertices.add(len(q.V))
        me.vertices.foreach_set("co", q.V.astype(np.float32).ravel())
        me.loops.add(len(q.F) * 3)
        me.loops.foreach_set("vertex_index", q.F.astype(np.int32).ravel())
        me.polygons.add(len(q.F))
        me.polygons.foreach_set("loop_start", np.arange(0, len(q.F) * 3, 3, dtype=np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(q.F), bool))
        me.update(calc_edges=True)
        if q.uv is not None:
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", q.uv[q.F.ravel()].astype(np.float32).ravel())
        me.set_sharp_from_angle(angle=math.radians(34))
        me.materials.append(_mat(bpy, q, bel))
        sc.collection.objects.link(bpy.data.objects.new(f"{i}", me))
        pts += [q.V[::max(1, len(q.V) // 400)], np.array([q.V.min(0), q.V.max(0)])]
    tum = np.vstack(pts)
    V = tum
    if odak is not None:
        a, b = np.array(odak[0], float), np.array(odak[1], float)
        V = np.array([[(a, b)[i][0], (a, b)[j][1], (a, b)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    boy = float(np.linalg.norm(tum.max(0) - tum.min(0)))
    a, e = math.radians(az), math.radians(el)
    yon = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    sag = np.array([math.cos(a), math.sin(a), 0.0])
    ust = np.cross(yon, sag)
    tx = math.tan(math.radians(11))
    ty = tx * H / W
    hedef, d = (V.max(0) + V.min(0)) / 2, boy * 2.5
    for _ in range(14):
        q = V - (hedef + yon * d)
        z = q @ -yon
        u, v = (q @ sag) / z, (q @ ust) / z
        hedef = hedef + sag * (u.max() + u.min()) / 2 * d + ust * (v.max() + v.min()) / 2 * d
        d *= max((u.max() - u.min()) / 2 / tx, (v.max() - v.min()) / 2 / ty) * bosluk
    hedef = hedef + sag * kaydir[0] * d * tx + ust * kaydir[1] * d * ty
    cam = bpy.data.cameras.new("k")
    cam.angle, cam.sensor_fit, cam.clip_end, cam.clip_start = math.radians(22), "HORIZONTAL", d * 20, d / 100
    o = bpy.data.objects.new("k", cam)
    M = Matrix(((*sag, 0), (*ust, 0), (*yon, 0), (0, 0, 0, 1))).transposed()
    M.translation = Vector(hedef + yon * d)
    o.matrix_world = M
    sc.collection.objects.link(o)
    sc.camera = o
    cam.dof.use_dof, cam.dof.focus_distance = True, d
    cam.dof.aperture_fstop = cam.lens / (d * 0.012)                   # arka plan hafif yumuşak, ürün net
    # masa + duvar
    renk, kat = SAHNE[sahne]
    orta = np.r_[(tum.max(0) + tum.min(0))[:2] / 2, 0]
    z0 = tum[:, 2].min()
    ileri = -np.array([yon[0], yon[1], 0]) / np.hypot(yon[0], yon[1])
    yan = np.array([ileri[1], -ileri[0], 0])
    rk = boy * 0.5
    prof = [(-boy * 9, 0.0)] + [(boy * 1.25 + rk * math.sin(t), rk * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 24)] + [(boy * 1.25 + rk, boy * 12)]
    vs = [tuple(orta + ileri * u + yan * s * boy * 9 + [0, 0, z0 - 0.02 + w]) for u, w in prof for s in (-1, 1)]
    me = bpy.data.meshes.new("fon")
    me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    m = bpy.data.materials.new("fon")
    m.use_nodes = True
    b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*dog(renk), 1), 0.75 if sahne != "gece" else 0.45
    b.inputs["Specular IOR Level"].default_value = 0.2 if sahne != "gece" else 0.4
    me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("fon", me))
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND")
    yer = orta + [0, 0, (tum[:, 2].max() + z0) / 2]
    yo = np.array([yon[0], yon[1], 0]) / np.hypot(yon[0], yon[1])

    def alan(x, y, z, guc, boyut, r=(1, 1, 1)):
        L = bpy.data.lights.new("a", "AREA")
        L.energy, L.size, L.color = guc * boy * boy * 17, boyut * boy, r
        ob = bpy.data.objects.new("a", L)
        q = yer + (sag * x + yo * y + np.array([0, 0, 1.0]) * z) * boy
        ob.location = q
        ob.rotation_euler = Vector(yer - q).to_track_quat("-Z", "Y").to_euler()
        ob.visible_camera = False
        sc.collection.objects.link(ob)
    if sahne == "gece":
        bg.inputs[0].default_value, bg.inputs[1].default_value = (0.55, 0.62, 1, 1), 0.16
        alan(-1.7, 0.9, 1.5, 0.42, 1.0, (0.75, 0.82, 1))
        alan(1.6, 1.2, 0.9, 0.22, 1.4, (1, 0.85, 0.7))
        alan(0.9, -0.9, 1.6, 0.42, 0.8, (1, 0.78, 0.6))
    else:
        bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 0.985, 0.96, 1), 0.62 * kat
        alan(-1.7, 0.75, 1.55, 2.1 * kat, 0.75, (1, 0.965, 0.91))
        alan(1.9, 1.3, 0.8, 0.42 * kat, 1.9, (0.95, 0.97, 1))
        alan(0.7, -0.9, 1.9, 0.7 * kat, 0.9)
    gec = yol + ".png"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = gec
    bpy.ops.render.render(write_still=True)
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    im = np.asarray(Image.open(gec).convert("RGB"), float) / 255
    if any(q.tur in ("isik", "foto") for q in P):
        k = np.clip(im - 0.72, 0, 1) * 1.5
        pr = sum(gaussian_filter(k, (s * W, s * W, 0)) * g for s, g in ((0.004, 0.30), (0.015, 0.45), (0.05, 0.75)))
        im = 1 - (1 - im) * (1 - np.clip(pr, 0, 1) * np.array([1, 0.86, 0.68]))
    Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).save(yol, quality=93)
    os.remove(gec)
