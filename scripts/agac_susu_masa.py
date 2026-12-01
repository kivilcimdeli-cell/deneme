"""Ağaç süsleri: masaüstü (üstten) ürün fotoğrafları. Kullanıcı 3. tur: "görsellerin AI tarafından yapıldıkları
belli; daha profesyonel; uzun ipler hoşuma gitmedi; geniş açıda ürünler silik".

Sorunun kaynağı: figürler kullanıcının görselinde masada yatarken, hafif önden ve üstten (~78°) çekilmiş, ışık sol
üstten. Asılı (önden) sahnede bu ışık ve açı tutmuyordu. Burada sahne kaynak görselin kendi açısına getirilir:
süsler beyaz, hafif dokulu bir masada yatar; kamera önden 78° yukarıdan, ana ışık sol üstten (kaynakla aynı). Süslerin
gölgesi kaynak görselden aktarılır (zemine oranla çarpım: gerçek gölge). Çevrede yöntemle kurulan çam dalları, cam
toplar, yıldızlar; her süsün kısa, aynı boyda kırmızı ip ilmeği masada (deliğinden çıkar). Tek tip ince film greni
fotoğrafı birleştirir. Süsler kadrajın büyük kısmını kaplar.

masa(yerlesim, size, path, ...): yerlesim = [(anahtar, x, y, açı)] (mm; x sağa, y masada geriye).
Ürünlerin piksel kutuları <path>.json'a (reklam testi için).
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_foto as S  # noqa: E402
import agac_susu_model as M  # noqa: E402
import boyde_anahtarlik_foto as AF  # noqa: E402
import boyde_urun_foto as F  # noqa: E402
import restoran_masalik_foto as R  # noqa: E402

KESIK = os.path.join(M.KOK, "boyde_labs", "agac_susu", "kesik")
INFO = json.load(open(os.path.join(KESIK, "kesik.json")))

EL = 78.0
MASA = (243, 241, 237)
PARLAKLIK = 1.06                                         # süsler: kaynak gri zeminde çekildi, beyaz masada biraz açılır
I3 = np.c_[np.eye(3), np.zeros(3)]


def ppm(key):
    """Kaynak görselde bu figürün mm başına pikseli (iki kaynak farklı ölçekte)."""
    return INFO[key]["ppm"]


def boyut(key):
    w, h = INFO[key]["boyut"]
    return w / ppm(key), h / ppm(key)


def rotz(a):
    a = math.radians(a)
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


def masa_malzemesi():
    """Mat, çok hafif dokulu kâğıt/keten masa (düz plastik gibi durmasın)."""
    m = bpy.data.materials.new("masa_doku")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = R.srgb(MASA)
    bs.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def _yumusak_yol(P, n=None):
    """Noktalardan düzgün (kübik) yol; n noktaya yeniden örnekler."""
    from scipy.interpolate import splev, splprep
    P = np.asarray(P, float)
    tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1))
    n = n or max(40, int(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)) / 0.12))
    return np.array(splev(np.linspace(0, 1, n), tck)).T


def _bukulu_ip(P, r=None, kat=3, adim=1.9, seg=7):
    """Gerçek bükülü ip: yol boyunca birbirine sarılan `kat` ince lif (her biri ip yarıçapının ~%55'i), bükülme adımı
    `adim` mm. Döner: [(V, yüzler)]."""
    r = r or S.IP_R
    d = np.gradient(P, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.tile([0, 0, 1.0], (len(P), 1))
    a_ = np.cross(d, up)
    a_ /= np.linalg.norm(a_, axis=1)[:, None]
    b_ = np.cross(d, a_)
    uzunluk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    rl, ofs = 0.56 * r, 0.50 * r
    for k in range(kat):
        th = 2 * np.pi * (uzunluk / adim + k / kat)
        Q = P + ofs * (np.cos(th)[:, None] * a_ + np.sin(th)[:, None] * b_)
        dq = np.gradient(Q, axis=0)
        dq /= np.linalg.norm(dq, axis=1)[:, None]
        sq = np.cross(dq, up)
        sq /= np.linalg.norm(sq, axis=1)[:, None]
        out.append(AF.tube(Q, np.cross(sq, dq), sq, rl, seg=seg))
    return out


def ilmek(hole, yon, rng, L=18.0, a=5.0):
    """Masada yatan kırmızı ip: deliğin içinden geçer, halkanın hemen üstünde düğümlenir (iki kısa uç), ötesinde
    hafif düzensiz, elle bırakılmış gibi bir ilmek. Bükülü (3 kat) ip. Döner: [(V, yüzler, süsün altında mı)]."""
    R_ = rotz(yon)
    z_ust = 4.0 + S.IP_R                                       # süsün üst yüzü (~4 mm) üstünden geçer
    yer = lambda q: np.c_[q] @ R_.T + hole * np.array([1, 1, 0])   # noqa: E731
    kd = np.array([0.25, 4.2])                                 # düğüm (yerel x, y), halkanın hemen dışında
    zd = S.IP_R + 1.1
    # deliğin içinden düğüme iki kol (biri halkanın üstünde, biri altında / içinde)
    kol1 = [(0.0, -0.4, 1.0), (0.3, 0.6, z_ust - 0.2), (0.55, 2.2, z_ust), (0.5, 3.4, zd + 0.9), (kd[0] + 0.3, kd[1], zd)]
    kol2 = [(0.0, -0.4, 1.0), (-0.45, -1.4, 0.6), (-0.9, 1.0, S.IP_R + 0.2), (-0.5, 3.0, S.IP_R + 0.3),
            (kd[0] - 0.3, kd[1], zd)]
    # ilmek: düğümden çıkar, düzensiz döner, düğüme geri gelir
    t = np.linspace(0.0, 2 * np.pi, 15)
    bozul = 1 + 0.12 * np.sin(2 * t + rng.uniform(0, 6.3)) + 0.06 * np.sin(3 * t + rng.uniform(0, 6.3))
    lx = a * np.sin(t) * (0.55 + 0.45 * np.sin(t / 2)) * bozul + rng.uniform(-0.8, 0.8) * np.sin(t / 2) ** 2
    ly = kd[1] + L * (1 - np.cos(t)) / 2 * (1 + 0.05 * np.sin(t + rng.uniform(0, 6.3)))
    lz = np.where(np.sin(t / 2) < 0.12, zd, S.IP_R)
    ilm = np.c_[lx + kd[0], ly, lz]
    ilm[0], ilm[-1] = (kd[0] - 0.35, kd[1] + 0.2, zd), (kd[0] + 0.35, kd[1] + 0.2, zd)
    parcalar = [(V, f, False) for V, f in _bukulu_ip(yer(_yumusak_yol(kol1)))]
    parcalar += [(V, f, True) for V, f in _bukulu_ip(yer(_yumusak_yol(kol2)))]      # süsün altından geçen kol
    parcalar += [(V, f, False) for V, f in _bukulu_ip(yer(_yumusak_yol(ilm)))]
    # düğüm: kısa, sıkı sarılmış birkaç tur (topak), iki kısa uç
    u = np.linspace(0, 2.6 * 2 * np.pi, 120)
    dug = np.c_[kd[0] + 0.55 * np.cos(u), kd[1] + 0.35 * np.sin(u) + 0.10 * u / (2 * np.pi), zd + 0.25 * np.sin(u)]
    parcalar += [(V, f, False) for V, f in _bukulu_ip(yer(dug), r=S.IP_R * 0.95, adim=1.4)]
    for aci_u, boy in ((-80.0 + rng.uniform(-12, 12), 3.6), (75.0 + rng.uniform(-12, 12), 3.0)):   # yanlara açılır
        yonu = rotz(aci_u) @ np.array([0.0, 1.0, 0.0])
        uc = [(kd[0], kd[1] - 0.2, zd), (kd[0] + yonu[0] * boy * 0.5, kd[1] + yonu[1] * boy * 0.5, S.IP_R + 0.4),
              (kd[0] + yonu[0] * boy, kd[1] + yonu[1] * boy, S.IP_R)]
        parcalar += [(V, f, False) for V, f in _bukulu_ip(yer(_yumusak_yol(uc)))]
    return parcalar


def ip_malzemesi():
    """Kırmızı, mat, hafif parlak lifli kumaş ip (saten/polyester büküm): sheen, yüksek pürüz."""
    import restoran_masalik_foto as R2
    m = bpy.data.materials.new("ip_kumas")
    m.use_nodes = True
    bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = R2.srgb(S.IP)
    bs.inputs["Roughness"].default_value = 0.62
    bs.inputs["Sheen Weight"].default_value = 0.6
    bs.inputs["Sheen Tint"].default_value = (1.0, 0.75, 0.75, 1.0)
    return m


def yatik_dal(c, aci, L, seed):
    """Masada yatan çam dalı (dal yerden 3 mm yukarıda; aşağı bakan iğneler masaya gömülür, görünmez)."""
    dl = S.dal(-L / 2, L / 2, lambda x: 3.0, 0.0, seed=seed)
    Rz = rotz(aci)
    out = []
    for V, f in dl:
        out.append((V @ Rz.T + c, f))
    return out


def sus_ekle(engel, bolge, rng, n_top=4, n_yildiz=3, n_dal=2):
    """Boş yerlere (ürünlerden uzak) çam dalları, cam toplar ve yıldızlar. engel: [(x, y, yarıçap)]; bolge: kadraj
    (x0, y0, x1, y1) mm."""
    x0, y0, x1, y1 = bolge
    k = 0
    for j in range(n_dal):                                   # dallar köşelerden kadraja girer
        cx = x0 - 25 if j % 2 == 0 else x1 + 25
        cy = y1 + 10 if j % 2 == 0 else y0 - 10
        aci = (-35 if j % 2 == 0 else 145) + rng.uniform(-10, 10)
        for i, (V, f) in enumerate(yatik_dal(np.array([cx, cy, 0.0]), aci, 150.0, seed=31 + j)):
            AF.add(f"m_dal{j}_{i}", V, f, [S.mat("dal", S.DAL, 0.8), S.mat("igne", S.IGNE, 0.45),
                                          S.mat("igne_acik", S.IGNE_ACIK, 0.5)][i], I3, smooth=True)
        engel.append((cx, cy, 70.0))
    yer = []
    for tur, n in (("top", n_top), ("yildiz", n_yildiz)):
        for _ in range(n):
            for _deneme in range(400):
                r = rng.uniform(8.0, 11.0) if tur == "top" else rng.uniform(6.0, 8.0)
                p = np.array([rng.uniform(x0 + r, x1 - r), rng.uniform(y0 + r, y1 - r)])
                if all(np.hypot(*(p - e[:2])) > e[2] + r + 5 for e in engel + yer):
                    yer.append((p[0], p[1], r))
                    break
            else:
                continue
            if tur == "top":
                rk = ("kirmizi", S.KIRMIZI, 0.12, 0.0) if k % 2 == 0 else ("altin_top", S.ALTIN, 0.22, 0.9)
                V, f = S.kure(np.array([p[0], p[1], r]), r, 40)
                AF.add(f"m_top{k}", V, f, S.ozel(rk[0], rk[1], rk[2], rk[3], coat=0.8), I3, smooth=True)
                a = rng.uniform(0, 360)
                V, f = S.silindir(np.zeros(3), 1.8, 2.6)
                V = V @ np.array([[1, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]).T @ rotz(a).T      # yan yatık kapak
                V += np.array([p[0], p[1], r]) + rotz(a) @ np.array([0, -r + 0.4, 0])
                AF.add(f"m_kapak{k}", V, f, S.ozel("altin", S.ALTIN, 0.28, 0.95), I3, smooth=True)
            else:
                V, f = S.yildiz(np.zeros(3), r)
                V = V @ np.array([[1, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]).T @ rotz(rng.uniform(0, 72)).T
                V += np.array([p[0], p[1], 1.4])
                AF.add(f"m_yildiz{k}", V, f, S.ozel("altin", S.ALTIN, 0.28, 0.95), I3)
            k += 1


def masa(yerlesim, size, path, samples=96, alt=0.0, ust=0.0, fill=0.86, sus=True, seed=5, kenar=0.0):
    sc = AF.studio(False, samples, size)
    S._MAT.clear()
    fon = bpy.data.objects["fon"]
    fon.data.materials[0] = masa_malzemesi()
    rng = np.random.default_rng(seed)
    kutular, yerler, engel, ipler = [], [], [], {}
    for key, x, y, aci in yerlesim:
        w, h = boyut(key)
        hx, hy, hr = INFO[key]["delik"]
        W0, H0 = INFO[key]["boyut"]
        hole = np.array([x + (hx - W0 / 2) / ppm(key), y + (H0 / 2 - hy) / ppm(key), 2.0])
        yon = aci + rng.uniform(-18, 18)
        ipler[key] = (hole, yon)
        ipm = S._MAT.setdefault("ip_kumas", ip_malzemesi())
        for k_, (V, f, alt_kol) in enumerate(ilmek(hole, yon, rng)):    # alttaki kol ip geçişine girmez
            AF.add(f"{'ipalt' if alt_kol else 'ip'}_{key}_{k_}", V, f, ipm, I3, smooth=True)
        kutular.append(np.array([[x - w / 2, y - h / 2, 0], [x + w / 2, y + h / 2 + 18, 6]]))
        engel.append((x, y + 6, max(w, h) / 2 + 8))
        yerler.append((key, np.array([x, y, 4.0])))
    K = np.vstack(kutular)
    lo, hi = K.min(0), K.max(0)
    hgt = hi[1] - lo[1]
    gen = hi[0] - lo[0]
    hedef = np.vstack([K, [[lo[0] - kenar * gen, lo[1] - alt * hgt, 0], [hi[0] + kenar * gen, hi[1] + ust * hgt, 0]]])
    cam = F.camera(sc, 85)
    e = math.radians(EL)
    d = np.array([0.0, -math.cos(e), math.sin(e)])
    cam["dir"] = d.tolist()
    res = sc.render
    F.frame(cam, hedef * F.MM, res.resolution_x / res.resolution_y, fill)
    cam.data.dof.aperture_fstop = 5.6
    bpy.context.view_layer.update()
    W, H = size

    def px(q):
        u = world_to_camera_view(sc, cam, Vector((q[0] * F.MM, q[1] * F.MM, q[2] * F.MM)))
        return np.array([u.x * W, (1 - u.y) * H])

    def mm(pix):                                             # piksel -> masa düzlemi (z = 0), yaklaşık
        c = np.array([0.0, 0.0, 0.0])
        a0 = px(c)
        a1, a2 = px(c + [100, 0, 0]), px(c + [0, 100, 0])
        A = np.c_[(a1 - a0) / 100, (a2 - a0) / 100]
        return np.linalg.solve(A, np.asarray(pix) - a0)
    if sus:
        x0, y0 = mm((0, H))
        x1, y1 = mm((W, 0))
        sus_ekle(engel, (x0, y0, x1, y1), rng)
    for ob in [o for o in sc.collection.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(ob)
    c = hedef.mean(0) * F.MM
    span = float(np.ptp(hedef[:, 0])) * F.MM
    R.light("ana", 90.0 * max(1, span / 0.25) ** 2, 1.2 * max(1, span / 0.25),
            c + np.array([-0.55, 0.45, 0.75]) * max(1, span / 0.25), c, (1.0, 0.97, 0.93))
    R.light("dolgu", 18.0 * max(1, span / 0.25) ** 2, 1.4 * max(1, span / 0.25),
            c + np.array([0.6, -0.4, 0.5]) * max(1, span / 0.25), c, (0.95, 0.97, 1.0))
    konum = []
    for key, p in yerler:
        a0, a1 = px(p), px(p + np.array([10.0, 0, 0]))
        hole, yon = ipler[key]
        h0 = px(hole + np.array([0, 0, 2.0]))                    # deliğin ağzı (süsün üst yüzü ~4 mm)
        h1 = px(hole + np.array([0, 0, 2.0]) + rotz(yon) @ np.array([0.0, 6.0, 0.0]))
        h2 = px(hole + np.array([0, 0, 2.0]) + rotz(yon) @ np.array([2.0, 3.0, 0.0]))   # üstten geçen kolun tarafı
        konum.append((key, a0, float(np.linalg.norm(a1 - a0)) / 10.0, h0, h1, h2))
    ip = cek_ipli(sc, path, samples)
    yapistir(path, konum, ip)


def cek_ipli(sc, path, samples):
    """Ana çekim (F.shoot ile aynı seviye ayarı ve doygunluk) ve yalnız ipler görünür ikinci geçiş (saydam fon, aynı
    ışık). İkinci geçiş, ipin süsün halkası üstünden geçen kolunu süsün üstüne çizmek için. Döner: ipin RGBA'sı."""
    from PIL import Image
    t0 = __import__("time").time()
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    ham = path[:-4] + "_ham.png"
    sc.render.filepath = ham
    bpy.ops.render.render(write_still=True)
    im = np.asarray(Image.open(ham).convert("RGB")).astype(float)
    kenar = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)])
    oran = np.asarray(F.BEYAZ, float) / np.median(kenar, 0)       # F.level'in beyaz noktası
    F.level(ham, path, F.BEYAZ)
    AF.saturate(path)
    for ob in sc.objects:                                         # ikinci geçiş: yalnız ipler (ışıklar kalır)
        if ob.type != "LIGHT" and not ob.name.startswith("ip_") and ob.type != "CAMERA":
            ob.hide_render = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.cycles.samples = max(32, samples // 2)
    gecis = path[:-4] + "_ip.png"
    sc.render.filepath = gecis
    bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(gecis).convert("RGBA")).astype(float)
    os.remove(gecis)
    rgb, al = a[..., :3] * oran, a[..., 3] / 255.0
    if F.VINYET:                                                  # F.level'deki köşe kararması
        h, w = rgb.shape[:2]
        y, x = np.mgrid[0:h, 0:w]
        r = np.hypot((x - w / 2) / (w / 2), (y - h * 0.52) / (h / 2)) / math.sqrt(2)
        u = np.clip((r - 0.3) / 0.7, 0, 1)
        rgb = rgb * (1 - F.VINYET * u * u * (3 - 2 * u))[..., None]
    hsv = np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("HSV")).astype(float)
    w_ = np.clip((hsv[..., 1] - 50) / 40, 0, 1) * np.clip((hsv[..., 2] - 40) / 40, 0, 1)
    hsv[..., 1] = np.clip(hsv[..., 1] * (1 + AF.DOYGUNLUK * w_), 0, 255)            # AF.saturate ile aynı
    rgb = np.asarray(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")).astype(float)
    print(f"{os.path.basename(path)[:-4]}: {__import__('time').time() - t0:.0f} sn", flush=True)
    return rgb, al


def _kenar_uzat(rgb, al):
    """Süsün dışındaki (alfa < 0,5) piksellere en yakın süs pikselinin rengi yazılır: büyütme ve keskinleştirmede gri
    zemin süsün kenarına karışıp parlak/koyu hare yapmasın."""
    from scipy import ndimage as ndi
    _, (iy, ix) = ndi.distance_transform_edt(al < 0.5, return_indices=True)
    return rgb[iy, ix]


def _golge_orani(rgb, al, zemin, yakin=3.0):
    """Kaynak görselde zemine oranla gölge. Süse en yakın `yakin` piksel (süsün yumuşak, açık kenarı) gölgeyi
    kesmesin: oradaki değer, biraz dışarıdaki gölgeden alınır (süs ile gölgesi arasında beyaz çizgi kalmaz)."""
    from scipy import ndimage as ndi
    oran = np.clip(rgb / zemin, 0.35, 1.0).mean(2)
    uzak = ndi.distance_transform_edt(al < 0.5)
    _, (iy, ix) = ndi.distance_transform_edt(uzak < yakin, return_indices=True)
    return oran[iy, ix]


def yapistir(path, konum, ip=None, gren=2.2):
    """Süsler kaynak görseldeki çevreleriyle (gölgeleri dahil) yerleşir: çevre bölgesi masaya, kaynak zemine oranla
    çarpılır (gerçek gölge, kenara doğru yumuşar); süsün kendisi üstüne. ip verilirse (yalnız iplerin geçişi), ipin
    deliğe giren kolu süsün halkasının üstüne çizilir, altına ince gölgesi düşer (öteki kol süsün altında kalır).
    Sonra bütün kareye ince film greni."""
    from scipy import ndimage as ndi
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    H, W = im.shape[:2]
    kutular = []
    for key, p, ppm, h0, h1, _ in konum:
        s = ppm / INFO[key]["ppm"]
        ZEMIN = np.array(INFO[key]["zemin"])
        cev = Image.open(os.path.join(KESIK, "cevre", f"{key}.png"))
        cw, ch = max(1, round(cev.width * s)), max(1, round(cev.height * s))
        ham = np.asarray(cev.convert("RGB")).astype(float)
        al0 = np.asarray(cev.getchannel("A")).astype(float) / 255.0
        rgb_im = Image.fromarray(np.clip(_kenar_uzat(ham, al0), 0, 255).astype(np.uint8)).resize((cw, ch), Image.LANCZOS)
        if s > 1.15:
            rgb_im = rgb_im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=50, threshold=2))
        rgb = np.asarray(rgb_im).astype(float)
        al = np.asarray(cev.getchannel("A").resize((cw, ch), Image.LANCZOS)).astype(float)[..., None] / 255.0
        oran = np.asarray(Image.fromarray(_golge_orani(ham, al0, ZEMIN).astype(np.float32), "F")
                          .resize((cw, ch), Image.BILINEAR))[..., None]
        ox_, oy_ = INFO[key]["cevre"]
        w0, hh0 = INFO[key]["boyut"]
        cx = (ox_ + w0 / 2) * s
        cy = (oy_ + hh0 / 2) * s
        x0, y0 = int(round(p[0] - cx)), int(round(p[1] - cy))
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + cw), min(H, y0 + ch)
        if xa >= xb or ya >= yb:
            continue
        sub = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
        uzak = ndi.distance_transform_edt(al[..., 0] < 0.5)           # süsten uzaklık (piksel)
        wgt = np.clip(1.0 - (uzak - 4 * s) / (26 * s), 0, 1) ** 1.5   # gölge yalnız süsün çevresinde, yumuşak biter
        wgt = wgt[sub][..., None]
        bolge = im[ya:yb, xa:xb]
        bolge = bolge * (1 - wgt * (1 - oran[sub]))
        a = al[sub]
        # temas gölgesi: süs masaya değer, ışık sol üstten; sağ alt kenarda dar, yumuşak koyuluk (yoksa beyaz süsün
        # yanında gölgesiz masa şeridi kalır ve süs "parlıyor" gibi görünür)
        temas = ndi.gaussian_filter(ndi.shift(al[..., 0], (1.0 * ppm, 0.7 * ppm), order=1), 0.9 * ppm)[sub]
        bolge = bolge * (1 - 0.30 * temas * (1 - a[..., 0]))[..., None]
        sus = np.clip(rgb[sub] * PARLAKLIK, 0, 255)                 # süs masanın ışığında biraz daha açık
        bolge = bolge * (1 - a) + sus * a
        if ip is not None:                                            # ipin halkanın üstünden geçen kolu
            ip_rgb, ip_al = ip[0][ya:yb, xa:xb], ip[1][ya:yb, xa:xb]
            yy, xx = np.mgrid[ya:yb, xa:xb]
            d = np.asarray(h1, float) - np.asarray(h0, float)
            yakin = np.hypot(xx - h0[0], yy - h0[1]) < 1.3 * np.linalg.norm(d)        # halka ve düğüm bölgesi
            m = ndi.gaussian_filter((yakin & (a[..., 0] > 0.5)).astype(float), 0.6)
            golge = ndi.shift(ip_al, (0.9 * ppm, 0.5 * ppm), order=1)                 # ışık sol üstten
            golge = ndi.gaussian_filter(golge, 0.6 * ppm) * m
            bolge = bolge * (1 - 0.35 * golge[..., None])
            k = (ip_al * m)[..., None]
            bolge = bolge * (1 - k) + ip_rgb * k
        im[ya:yb, xa:xb] = bolge
        ys, xs = np.nonzero(a[..., 0] > 0.5)
        kutular.append([xa + int(xs.min()), ya + int(ys.min()), xa + int(xs.max()), ya + int(ys.max())])
    rng = np.random.default_rng(3)
    im = im + rng.normal(0, gren, im.shape[:2])[..., None]
    Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(path, quality=93)
    json.dump({"urunler": kutular, "boyut": [W, H]}, open(path[:-4] + ".json", "w"))


SIRA = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi", "atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye",
        "penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]                    # 11'li set


def izgara(keys, sutun, ax=40.0, ay=50.0, kay=0.5):
    """Süsler satır satır (alt satır yarım aralık kayık, hafif açılı): (anahtar, x, y, açı)."""
    out, i = [], 0
    rows = [keys[k:k + sutun] for k in range(0, len(keys), sutun)]
    for r, row in enumerate(rows):
        n = len(row)
        for j, k in enumerate(row):
            x = (j - (n - 1) / 2) * ax
            y = ((len(rows) - 1) / 2 - r) * ay
            out.append((k, x, y, (-6, 4, -3, 7, -5, 3, -4)[i % 7]))
            i += 1
    return out


def satirlar(rows, ax=44.0, ay=54.0, kay=0.0):
    """rows: [[anahtar, ...], ...] üstten alta; her satır ortalı; kay: satırlar dönüşümlü sağa sola kayık (mm)."""
    out, i = [], 0
    n = len(rows)
    for r, row in enumerate(rows):
        for j, k in enumerate(row):
            x = (j - (len(row) - 1) / 2) * ax + (kay if r % 2 else -kay) * (1 if n > 1 else 0)
            y = ((n - 1) / 2 - r) * ay
            out.append((k, x, y, (-6, 4, -3, 7, -5, 3, -4)[i % 7]))
            i += 1
    return out


T1 = ["noel_baba", "kardan_adam", "cam_agaci"]
T2 = ["ren_geyigi", "atkili_ayicik", "kutup_ayisi"]
T3 = ["kutup_ayisi", "zencefilli_kurabiye", "noel_baba"]
IKI = ["zencefilli_kurabiye", "kardan_adam"]
YAKIN = ["ren_geyigi", "atkili_ayicik"]
YENI = ["penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]               # sete sonradan eklenen dört figür
K1 = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi"]                 # 11'li set: satırlar 4 + 4 + 3
K2 = ["penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]
K3 = ["atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye"]


def cekimler(out, samples):
    j = lambda n: os.path.join(out, n + ".jpg")  # noqa: E731
    sq, ig, st, ty = (1600, 1600), (1080, 1350), (1080, 1920), (1200, 1800)
    BAS = dict(alt=0.34, ust=0.20)                           # kare / gönderi: başlık şeridi ve logo payı
    B11 = dict(alt=0.22, ust=0.06, fill=0.92)                 # 11 süs: grup ortada, köşeler (logo, rozet) boş kalır
    sat = dict(ax=50.0, ay=60.0)                              # ipler üst satıra girmesin
    yield "kapak", lambda: masa(satirlar([K1, K2, K3], **sat), sq, j("kapak"), samples, seed=1, **B11)
    yield "set_kare", lambda: masa(satirlar([K3[::-1], K2[::-1], K1[::-1]], **sat), sq, j("set_kare"), samples,
                                   seed=2, **B11)
    yield "gonderi", lambda: masa(satirlar([K1, K2, K3], **sat), ig, j("gonderi"), samples, seed=3, alt=0.26,
                                  ust=0.06, fill=0.92)
    yield "hikaye", lambda: masa(satirlar([SIRA[:3], SIRA[3:6], SIRA[6:9], SIRA[9:]], ax=50.0, ay=58.0), st,
                                 j("hikaye"), samples, seed=4, alt=0.20, ust=0.06, fill=0.92)
    yield "dikey", lambda: masa(satirlar([SIRA[:3], SIRA[3:6], SIRA[6:9], SIRA[9:]], **sat), ty, j("dikey"), samples,
                                seed=5, alt=0.04, ust=0.04)
    yield "yeni_4", lambda: masa(satirlar([YENI[:2], YENI[2:]], ax=50.0, ay=58.0), sq, j("yeni_4"), samples, seed=6,
                                 **B11)
    yield "yeni_4_dikey", lambda: masa(satirlar([YENI[:2], YENI[2:]], ax=52.0, ay=62.0), ty, j("yeni_4_dikey"),
                                       samples, seed=7, alt=0.14, ust=0.14)
    for k, (ad, keys) in enumerate((("uclu_1", T1), ("uclu_2", T2), ("uclu_3", T3))):
        yield ad, (lambda keys=keys, ad=ad, k=k: masa(satirlar([keys]), sq, j(ad), samples, seed=10 + k, **BAS))
        yield ad + "_dikey", (lambda keys=keys, ad=ad, k=k: masa(
            satirlar([[keys[0]], [keys[1]], [keys[2]]], ay=52.0, kay=13.0), ty, j(ad + "_dikey"), samples,
            seed=20 + k, alt=0.10, ust=0.10))
    for k, (ad, keys) in enumerate((("ikili", IKI), ("yakin", YAKIN))):
        yield ad, (lambda keys=keys, ad=ad, k=k: masa(satirlar([keys], ax=46.0), sq, j(ad), samples, seed=30 + k,
                                                      **BAS))
        yield ad + "_dikey", (lambda keys=keys, ad=ad, k=k: masa(
            satirlar([[keys[0]], [keys[1]]], ay=56.0, kay=12.0), ty, j(ad + "_dikey"), samples, seed=40 + k,
            alt=0.14, ust=0.14))


def main(args):
    out = os.path.join(M.KOK, "boyde_labs", "agac_susu", "foto")
    os.makedirs(out, exist_ok=True)
    samples = int(args[args.index("--ornek") + 1]) if "--ornek" in args else 96
    sec = [a for a in args if not a.startswith("-") and not a.isdigit()]
    if "deneme" in sec:
        masa(satirlar([SIRA[:3]]), (1200, 1200), os.path.join(out, "masa_deneme.jpg"), samples, alt=0.25, ust=0.15)
        return
    for ad, f in cekimler(out, samples):
        if not sec or ad in sec:
            f()


if __name__ == "__main__":
    main(sys.argv[1:])
