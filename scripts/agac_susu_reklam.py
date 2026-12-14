"""BOYDE LABS – Yılbaşı ağaç süsü SETİ (11'li; önce 7'li, sonra penguen, yılbaşı topu, yıldız, hediye kutusu
eklendi): Shopier görselleri (1200 × 1200) ve açıklaması, Trendyol fotoğrafları
(1200 × 1800, yazısız) ve ilan metni, Instagram gönderi (1080 × 1350) ve hikaye (1080 × 1920).

Kullanıcı (2. tur): "daha tasarımsal bir yılbaşı ortamı; beyaz arka plan ve yazı stillerimizden vazgeçmeyelim; ince
yazıları kaldıralım, yalnızca manşet başlıklar olsun": görsellerde yalnız başlık, logo ve 11'Lİ SET rozeti; bilgiler
açıklama metninde. Fotoğraflarda ışık zinciri, cam toplar, yıldızlar ve zeminde hediye kutuları (agac_susu_foto.susle,
zemin).

Kullanıcı: dikey basılan anahtarlıklar tablada devrildi; yerine düz basılan, eklemli ağaç süsleri 7'li set olarak
satılacak; eski anahtarlık ilanları Shopier'dan ve Trendyol'dan kaldırılacak. Görsel dil önceki yılbaşı setininki
(logo, turuncu "7'Lİ SET" rozeti, buzlu cam şerit, beyaz stüdyo).

Kullanıcı (4. tur): "3D render olduğu belli, daha gerçekçi olsun": fotoğraflar agac_susu_gercek'ten (gerçek kalınlıkta
figürler, ahşap masa, peri ışıkları, alan derinliği).

Önce fotoğraflar:
  python3 scripts/agac_susu_kes.py                 # figürler kullanıcının görselinden
  python3 scripts/agac_susu_gercek.py              # gerçekçi çekimler (set_* ve uclu_*)
Sonra: python3 scripts/agac_susu_reklam.py
Çıktı: boyde_labs/agac_susu/{shopier,trendyol,instagram}/ ve boyde_labs/agac_susu/agac_susu_reklam.zip
"""
import json
import os
import shutil
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_model as M  # noqa: E402
import boyde_katalog as K  # noqa: E402
import boyde_marka as BM  # noqa: E402

INK, PAPER, ORANGE, GRAY = K.INK, K.PAPER, K.ORANGE, K.GRAY
KOK = os.path.join(M.KOK, "boyde_labs", "agac_susu")
FOTO, KESIK = os.path.join(KOK, "gercek"), os.path.join(KOK, "kesik")   # gerçekçi çekimler (agac_susu_gercek)
import agac_susu_metin as T  # noqa: E402

ADET, LISTE = T.ADET, T.LISTE
ACIKLAMA = T.set_shopier()                               # dürüst, şeffaf metin (agac_susu_metin)
TRENDYOL_GORSEL = ("1 set (11 süs), üstten · 2 penguen, top, yıldız, hediye kutusu · 3 Noel Baba, kardan adam, "
                   "çam ağacı · 4 ren geyiği, ayıcık, kutup ayısı")


def foto(name, maxw=1600):
    return K.uri(os.path.join(FOTO, f"{name}.jpg"), maxw)


LOGO = (44, 40, 44 + 260, 40 + 58)                       # sayfadaki yerleri (1200 × 1200'e göre): test için
ROZET_W, ROZET_H = 214, 54
SERIT_H = 120                                            # başlık şeridi: alttan 28 px yukarıda


def rozet(right=44, top=40, size=24, yazi=f"{ADET}'Lİ SET"):
    return (f'<span style="position:absolute;right:{right}px;top:{top}px;padding:12px 22px;border-radius:99px;'
            f'background:{ORANGE};color:#fff;font-size:{size}px;font-weight:800;letter-spacing:.06em">{yazi}</span>')


def sayfa(photo, baslik, W=1200, H=1200, k=1.0, rozet_yazi=f"{ADET}'Lİ SET"):
    """Bütün sayfaların tek düzeni: fotoğraf tam kadraj; sol üstte logo, sağ üstte 11'Lİ SET; altta buzlu cam şeritte
    yalnız başlık (turuncu çizgi + manşet)."""
    return f"""<div style="position:relative;width:{W}px;height:{H}px;overflow:hidden">
      <img src="{foto(photo, 1800)}" style="position:absolute;inset:0;width:100%;height:100%;display:block">
      <div style="position:absolute;left:{30 * k:.0f}px;top:{28 * k:.0f}px;padding:{12 * k:.0f}px {16 * k:.0f}px;
        border-radius:{18 * k:.0f}px;background:rgba(255,255,255,.66);backdrop-filter:blur(18px)">
        {K.logo("acik", int(250 * k), int(56 * k))}</div>
      {rozet(int(44 * k), int(40 * k), int(24 * k), rozet_yazi) if rozet_yazi else ""}
      <div style="position:absolute;left:{28 * k:.0f}px;right:{28 * k:.0f}px;bottom:{28 * k:.0f}px;height:{SERIT_H * k:.0f}px;
        display:flex;align-items:center;gap:{22 * k:.0f}px;padding:0 {32 * k:.0f}px 0 {28 * k:.0f}px;border-radius:{26 * k:.0f}px;
        background:rgba(255,255,255,.66);backdrop-filter:blur(22px) saturate(1.3);
        box-shadow:inset 0 0 0 1.5px rgba(18,19,22,.08);color:{INK}">
        <span style="flex:none;width:{12 * k:.0f}px;height:{64 * k:.0f}px;border-radius:6px;background:{ORANGE}"></span>
        <p class="u" style="flex:1;font-size:{46 * k:.0f}px;line-height:1.05;letter-spacing:-.01em">{baslik}</p></div></div>"""


SHOPIER = [("set_kapak", "Yılbaşı ağaç süsü seti"), ("set_aci", f"{ADET} süs, tek sette."),
           ("set_yeni4", "Penguen, top, yıldız ve hediye"), ("set_karisik_2", "Kolları, bacakları oynar"),
           ("set_karisik_1", "Renkler boyadan değil, baskıdan"), ("set_kare", "Sepete ekleyin, gerisi bizde")]
TRENDYOL_SIRA = ["set_dikey", "set_yeni4_dikey", "set_karisik_1_dikey", "set_karisik_2_dikey"]
INSTAGRAM = [("set_gonderi", f"Ağacınıza {ADET} yeni dost.", 1080, 1350),
             ("set_hikaye", f"{ADET} süs, tek sette.", 1080, 1920)]


def shopier(P):
    out = os.path.join(KOK, "shopier")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for i, (ph, t) in enumerate(SHOPIER, 1):
        K.sq(P, sayfa(ph, t), os.path.join(out, f"{i:02d}_{ph}.jpg"))
    with open(os.path.join(out, "aciklama.txt"), "w", encoding="utf-8") as f:
        f.write(ACIKLAMA)
    return out


def trendyol():
    out = os.path.join(KOK, "trendyol")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for i, src in enumerate(TRENDYOL_SIRA, 1):
        Image.open(os.path.join(FOTO, f"{src}.jpg")).convert("RGB").save(os.path.join(out, f"{i}_{src}.jpg"),
                                                                           quality=92)
    with open(os.path.join(out, "ilan.txt"), "w", encoding="utf-8") as f:
        f.write(T.set_trendyol(TRENDYOL_GORSEL))
    return out


def instagram(P):
    out = os.path.join(KOK, "instagram")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    for ph, t, W, H in INSTAGRAM:
        tmp = os.path.join(out, "_g.png")
        P.png(sayfa(ph, t, W, H, W / 1200), W, H, tmp, css=K.CSS)
        Image.open(tmp).convert("RGB").save(os.path.join(out, f"{ph}.jpg"), quality=92)
        os.remove(tmp)
    return out


def test():
    """Kendi içinde sınama: her görselde ürünler (piksel kutuları) logo, rozet ve başlık şeridiyle çakışmıyor, kadrajdan
    taşmıyor; ürünlerin görsel içindeki payı (ön planda mı) ve sayfalar arası tutarlılık (aynı düzen) raporlanır."""
    sorun, satir = [], []
    isler = [(ph, 1200, 1200, True) for ph, _ in SHOPIER] + [(ph, W, H, True) for ph, _, W, H in INSTAGRAM] + \
            [(ph, 1200, 1800, False) for ph in TRENDYOL_SIRA]
    for ph, W, H, yazili in isler:
        j = json.load(open(os.path.join(FOTO, f"{ph}.json")))
        sx, sy = W / j["boyut"][0], H / j["boyut"][1]
        k = W / 1200
        kutular = [(a * sx, b * sy, c * sx, d * sy) for a, b, c, d in j["urunler"]]
        engel = []
        if yazili:
            engel = [("logo", (LOGO[0] * k, LOGO[1] * k, LOGO[2] * k, LOGO[3] * k)),
                     ("rozet", (W - (44 + ROZET_W) * k, 40 * k, W - 44 * k, (40 + ROZET_H) * k)),
                     ("şerit", (28 * k, H - (28 + SERIT_H) * k, W - 28 * k, H - 28 * k))]
        for a, b, c, d in kutular:
            if a < 4 or b < 4 or c > W - 4 or d > H - 4:
                sorun.append(f"{ph}: ürün kadrajdan taşıyor")
            for ad, (e, f, g, h) in engel:
                if a < g and c > e and b < h and d > f:
                    sorun.append(f"{ph}: ürün {ad} altında")
        x0, y0 = min(q[0] for q in kutular), min(q[1] for q in kutular)
        x1, y1 = max(q[2] for q in kutular), max(q[3] for q in kutular)
        pay = sum((c - a) * (d - b) for a, b, c, d in kutular) / (W * H)
        en = max((x1 - x0) / W, (y1 - y0) / H)                 # grubun kapladığı en büyük boyut (en ya da boy)
        boy = min(d - b for a, b, c, d in kutular) / H
        if len(kutular) == 1:                                    # tek ürün: yakın çekim, boyu yeter
            en = max(en, 1.6 * boy)
        satir.append(f"{ph:20s} ürün sayısı {len(kutular)}  ürünlerin alanı %{100 * pay:4.1f}  grubun kapladığı %{100 * en:3.0f}"
                     f"  en küçük ürün boyu %{100 * boy:4.1f}")
        if en < 0.45 or boy < 0.09:
            sorun.append(f"{ph}: ürünler küçük kalıyor (grup %{100 * en:.0f}, en küçük ürün %{100 * boy:.0f})")
    return satir, sorun


def main():
    satir, sorun = test()
    print("\n".join(satir))
    print("SORUN:", sorun or "yok")
    with BM.painter() as P:
        dirs = [shopier(P), instagram(P)]
    dirs.append(trendyol())
    zp = os.path.join(KOK, "agac_susu_reklam.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for d in dirs:
            for f in sorted(os.listdir(d)):
                z.write(os.path.join(d, f), os.path.join(os.path.basename(d), f))
    for d in dirs:
        print(os.path.relpath(d, M.KOK), len(os.listdir(d)))
    print(os.path.relpath(zp, M.KOK), os.path.getsize(zp) // 1024, "KB")


if __name__ == "__main__":
    main()
