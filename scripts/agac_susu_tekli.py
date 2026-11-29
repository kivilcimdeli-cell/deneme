"""BOYDE LABS – Yılbaşı ağaç süsleri TEK TEK satış: her figür için Shopier görselleri (1200 × 1200) ve açıklaması,
Trendyol fotoğrafları (1200 × 1800, yazısız) ve ilan metni. Kullanıcı: "bu ürünleri teker teker de satmak istiyorum".

Set ilanıyla aynı görsel dil (agac_susu_reklam.sayfa: logo, buzlu cam başlık şeridi; masaüstü çekim, agac_susu_masa).
Tek süslerde "11'Lİ SET" rozeti yok; yalnız son Shopier görseli setin fotoğrafı ("11'li set olarak da var").

Her figür için iki dikey çekim (farklı açı ve süs düzeni): Trendyol'a olduğu gibi, Shopier'a figürün çevresinden
kare kırpılarak gider.
  python3 scripts/agac_susu_tekli.py foto [anahtar ...] [--ornek 64]   # çekimler (figür başına ~7 dk)
  python3 scripts/agac_susu_tekli.py                                   # sayfalar, metinler, test, zip
Çıktı: boyde_labs/agac_susu/tekli/<nn>_<anahtar>/{shopier,trendyol}/ ve boyde_labs/agac_susu/agac_susu_tekli.zip
"""
import json
import os
import shutil
import sys
import zipfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agac_susu_model as M  # noqa: E402
import agac_susu_reklam as R  # noqa: E402

KOK = os.path.join(M.KOK, "boyde_labs", "agac_susu")
FOTO = os.path.join(KOK, "foto")
OUT = os.path.join(KOK, "tekli")
SIRA = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi", "atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye",
        "penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]
# anahtar: (ad, Shopier başlığı)
AD = {"noel_baba": ("Noel Baba", "Noel Baba ağaç süsü"), "kardan_adam": ("Kardan adam", "Kardan adam ağaç süsü"),
      "cam_agaci": ("Çam ağacı", "Çam ağacı süsü"), "ren_geyigi": ("Ren geyiği", "Ren geyiği ağaç süsü"),
      "atkili_ayicik": ("Atkılı ayıcık", "Atkılı ayıcık ağaç süsü"),
      "kutup_ayisi": ("Kutup ayısı", "Kutup ayısı ağaç süsü"),
      "zencefilli_kurabiye": ("Zencefilli kurabiye", "Zencefilli kurabiye süsü"),
      "penguen": ("Penguen", "Penguen ağaç süsü"), "yilbasi_topu": ("Yılbaşı topu", "Yılbaşı topu süsü"),
      "yildiz": ("Yıldız", "Yıldız ağaç süsü"), "hediye_kutusu": ("Hediye kutusu", "Hediye kutusu süsü")}
EKLEM = {"cam_agaci": "Eklemli, parçaları oynar"}          # ötekiler: kolları, bacakları oynar
TY = (1200, 1800)


def eklem(key):
    return EKLEM.get(key, "Kolları, bacakları oynar")


def foto_adi(key, n):
    return f"tek_{key}_{n}"


def cek(keys, samples):
    import agac_susu_masa as MS
    for i, key in enumerate(keys):
        k = SIRA.index(key)
        for n, (aci, seed) in enumerate(((-4, 300 + k), (7, 400 + k)), 1):
            MS.masa([(key, 0.0, 0.0, aci)], TY, os.path.join(FOTO, foto_adi(key, n) + ".jpg"), samples, seed=seed,
                    alt=0.5, ust=0.5)


def kare(key, n):
    """Dikey çekimden figürü ortalayan 1200 × 1200 kare (figürün yatay ortası, düşeyde kırpım sınırda kalır)."""
    ad = foto_adi(key, n)
    im = Image.open(os.path.join(FOTO, ad + ".jpg"))
    j = json.load(open(os.path.join(FOTO, ad + ".json")))
    a, b, c, d = j["urunler"][0]
    W, H = im.size
    s = W
    cy = (b + d) / 2 + 0.03 * s                         # başlık şeridi altta: figür biraz yukarıda kalsın
    y0 = int(min(max(cy - s / 2, 0), H - s))
    out = ad + "_kare"
    im.crop((0, y0, s, y0 + s)).save(os.path.join(FOTO, out + ".jpg"), quality=93)
    json.dump({"urunler": [[a, b - y0, c, d - y0]], "boyut": [s, s]}, open(os.path.join(FOTO, out + ".json"), "w"))
    return out


def aciklama(key):
    ad, _ = AD[key]
    hareket = ("parçaları oynar" if key in EKLEM else "kolları ve bacakları oynar")
    return f"""{ad} Yılbaşı Ağaç Süsü – Eklemli 3D Baskı Figür

Sevimli {ad.lower() if key != "noel_baba" else "Noel Baba"} süsü, kırmızı askı ipiyle; ağacınıza asmaya hazır.

Ürün tek süs olarak satılır: 1 adet sipariş = 1 adet {ad.lower() if key != "noel_baba" else "Noel Baba"} süsü.
Süslerin hepsini isterseniz {R.ADET}'li setimize göz atın: {R.LISTE}.

Özellikler
• Eklemli figür: {hareket}
• Çok renkli 3D baskı: boya yok, renkler filamentin kendisi; solmaz, dökülmez
• Boyut: yaklaşık 4 cm boy, 3–4 cm en, 1 cm kalınlık
• Malzeme: PLA; hafif, dalı eğmez, cam süs gibi kırılmaz
• Kırmızı askı ipi takılı gelir
• Çam ağacı, kapı süsü, hediye paketi ya da pencere süsü olarak kullanılabilir

Yılbaşı hediyesi, hediye paketine küçük bir sürpriz ya da ofiste çekilişlik hediye için ideal.

Kendi atölyemizde tasarlayıp basıyoruz. Baskı ürünü olduğu için yüzeyde ince katman izleri görülebilir; bu, 3D
baskının doğal dokusudur. Küçük parçalar içerdiğinden 3 yaş altı çocuklar için uygun değildir.

Sorularınız için Shopier mesaj ya da Instagram @boydelabs üzerinden yazabilirsiniz.
BOYDE LABS · Her katman size özel.
"""


def ilan(key):
    ad, _ = AD[key]
    govde = aciklama(key).split("\n", 2)[2]
    govde = govde.replace("Sorularınız için Shopier mesaj ya da Instagram @boydelabs üzerinden yazabilirsiniz.",
                          "Sorularınız için Satıcıya Sor bölümünden yazabilirsiniz.")
    govde = govde.replace("\nBOYDE LABS · Her katman size özel.\n", "\n")
    return f"""BAŞLIK
{ad} Yılbaşı Ağaç Süsü – Eklemli 3D Baskı Yılbaşı Figürü, Askı İpli

KATEGORİ ÖNERİSİ
Ev & Mobilya > Yılbaşı Süsleri > Yılbaşı Ağacı Süsü

AÇIKLAMA
{govde}
ÖZELLİKLER (ürün özellik alanları)
Adet: 1 · Malzeme: PLA (plastik) · Renk: çok renkli · Boyut: ~4 × 3–4 × 1 cm · Askı: kırmızı ip, takılı

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
1 {ad.lower() if key != "noel_baba" else "Noel Baba"} süsü · 2 başka açıdan
"""


def shopier_isleri(key):
    _, baslik = AD[key]
    return [(kare(key, 1), baslik, None), (kare(key, 2), eklem(key), None),
            ("set_kare", f"{R.ADET}'li set olarak da var", f"{R.ADET}'Lİ SET")]


def test(isler):
    """Ürün kutuları logo, rozet ve başlık şeridinin altında kalmıyor, kadrajdan taşmıyor, yeterince büyük."""
    sorun = []
    for ph, W, H, yazili, roz in isler:
        j = json.load(open(os.path.join(FOTO, f"{ph}.json")))
        sx, sy = W / j["boyut"][0], H / j["boyut"][1]
        kut = [(a * sx, b * sy, c * sx, d * sy) for a, b, c, d in j["urunler"]]
        engel = []
        if yazili:
            engel = [("logo", R.LOGO), ("şerit", (28, H - 28 - R.SERIT_H, W - 28, H - 28))]
            if roz:
                engel.append(("rozet", (W - 44 - R.ROZET_W, 40, W - 44, 40 + R.ROZET_H)))
        for a, b, c, d in kut:
            if a < 4 or b < 4 or c > W - 4 or d > H - 4:
                sorun.append(f"{ph}: ürün kadrajdan taşıyor")
            for ad, (e, f, g, h) in engel:
                if a < g and c > e and b < h and d > f:
                    sorun.append(f"{ph}: ürün {ad} altında")
        if len(kut) == 1 and (kut[0][3] - kut[0][1]) / H < 0.26:
            sorun.append(f"{ph}: ürün küçük (%{100 * (kut[0][3] - kut[0][1]) / H:.0f})")
    return sorun


def main(args):
    if args and args[0] == "foto":
        samples = int(args[args.index("--ornek") + 1]) if "--ornek" in args else 64
        keys = [a for a in args[1:] if a in SIRA] or SIRA
        cek(keys, samples)
        return
    import boyde_katalog as K
    import boyde_marka as BM
    shutil.rmtree(OUT, ignore_errors=True)
    sorun, dirs = [], []
    with BM.painter() as P:
        for i, key in enumerate(SIRA, 1):
            d = os.path.join(OUT, f"{i:02d}_{key}")
            sh, ty = os.path.join(d, "shopier"), os.path.join(d, "trendyol")
            os.makedirs(sh)
            os.makedirs(ty)
            isler = shopier_isleri(key)
            for k, (ph, baslik, roz) in enumerate(isler, 1):
                K.sq(P, R.sayfa(ph, baslik, rozet_yazi=roz), os.path.join(sh, f"{k:02d}_{ph}.jpg"))
            with open(os.path.join(sh, "aciklama.txt"), "w", encoding="utf-8") as f:
                f.write(aciklama(key))
            tys = [foto_adi(key, 1), foto_adi(key, 2)]
            for k, ph in enumerate(tys, 1):
                Image.open(os.path.join(FOTO, ph + ".jpg")).convert("RGB").save(os.path.join(ty, f"{k}_{ph}.jpg"),
                                                                                  quality=92)
            with open(os.path.join(ty, "ilan.txt"), "w", encoding="utf-8") as f:
                f.write(ilan(key))
            sorun += test([(ph, 1200, 1200, True, roz) for ph, _, roz in isler] +
                          [(ph, TY[0], TY[1], False, None) for ph in tys])
            dirs.append(d)
            print(key, "tamam")
    print("SORUN:", sorun or "yok")
    # önizleme: her figürün ilk Shopier görseli
    ims = [Image.open(os.path.join(d, "shopier", sorted(os.listdir(os.path.join(d, "shopier")))[0])).resize((480, 480))
           for d in dirs]
    sheet = Image.new("RGB", (4 * 480 + 5 * 20, 3 * 480 + 4 * 20), (245, 245, 245))
    for k, im in enumerate(ims):
        sheet.paste(im, (20 + (k % 4) * 500, 20 + (k // 4) * 500))
    sheet.save(os.path.join(KOK, "onizleme_tekli.jpg"), quality=88)
    zp = os.path.join(KOK, "agac_susu_tekli.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for d in dirs:
            for root, _, files in os.walk(d):
                for f in sorted(files):
                    z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
    print(os.path.relpath(zp, M.KOK), os.path.getsize(zp) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1:])
