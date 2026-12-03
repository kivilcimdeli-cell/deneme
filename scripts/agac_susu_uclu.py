"""BOYDE LABS – Yılbaşı ağaç süsleri 3'LÜ PAKET: aynı figürden 3 adet (kullanıcı: "tek adet yerine 3 adet aynı üründen
satacağız"; önceki tekli satış bunun yerine geçti). Her figür için Shopier görselleri (1200 × 1200) ve açıklaması,
Trendyol fotoğrafları (yazısız) ve ilan metni.

Fotoğraflar agac_susu_gercek'ten (gerçekçi çekim; her figür için iki):
  uclu_<anahtar>        açılı, yakın (masada üç süs yan yana, arkası netlik dışında)
  uclu_<anahtar>_dikey  üstten, 1200 × 1800 (Trendyol)
  uclu_<anahtar>_kare   üstten, kare, üçgen diziliş (Shopier; altta başlık şeridi payı)
Görsel dil set ilanıyla aynı (agac_susu_reklam.sayfa: logo, buzlu cam başlık şeridi); rozet "3'LÜ PAKET". Son Shopier
görseli 11'li setin fotoğrafı ("11'li set olarak da var").

  python3 scripts/agac_susu_gercek.py [uclu_<anahtar> ...]     # çekimler
  python3 scripts/agac_susu_uclu.py                             # sayfalar, metinler, test, zip
Çıktı: boyde_labs/agac_susu/uclu/<nn>_<anahtar>/{shopier,trendyol}/ ve boyde_labs/agac_susu/agac_susu_uclu.zip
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
FOTO = R.FOTO
OUT = os.path.join(KOK, "uclu")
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
ROZET = "3'LÜ PAKET"


def eklem(key):
    return EKLEM.get(key, "Kolları, bacakları oynar")


def kucuk(key):
    ad, _ = AD[key]
    return ad if key == "noel_baba" else ad.lower()


def kare(ad):
    """Dikey çekimden süsleri ortalayan 1200 × 1200 kare (süslerin yatay ve düşey ortası; başlık şeridi altta olduğu
    için grup biraz yukarıda)."""
    im = Image.open(os.path.join(FOTO, ad + ".jpg"))
    j = json.load(open(os.path.join(FOTO, ad + ".json")))
    K = j["urunler"]
    W, H = im.size
    s = W
    b, d = min(q[1] for q in K), max(q[3] for q in K)
    cy = (b + d) / 2 + 0.03 * s
    y0 = int(min(max(cy - s / 2, 0), H - s))
    out = ad + "_kare"
    im.crop((0, y0, s, y0 + s)).save(os.path.join(FOTO, out + ".jpg"), quality=93)
    json.dump({"urunler": [[a, q - y0, c, e - y0] for a, q, c, e in K], "boyut": [s, s]},
              open(os.path.join(FOTO, out + ".json"), "w"))
    return out


def aciklama(key):
    ad, _ = AD[key]
    hareket = ("parçaları oynar" if key in EKLEM else "kolları ve bacakları oynar")
    return f"""{ad} Yılbaşı Ağaç Süsü 3'lü Paket – Eklemli 3D Baskı Figür

Sevimli {kucuk(key)} süsü, 3'lü pakette; her biri kırmızı askı ipiyle, ağacınıza asmaya hazır.

Ürün 3'lü paket olarak satılır: 1 adet sipariş = 3 adet {kucuk(key)} süsü.
Süslerin hepsini isterseniz {R.ADET}'li setimize göz atın: {R.LISTE}.

Pakette neler var?
• 3 adet {kucuk(key)} ağaç süsü
• 3 adet kırmızı askı ipi; süslere takılı gelir

Özellikler
• Eklemli figür: {hareket}
• Çok renkli 3D baskı: boya yok, renkler filamentin kendisi; solmaz, dökülmez
• Boyut: her süs yaklaşık 4 cm boy, 3–4 cm en, 1 cm kalınlık
• Malzeme: PLA; hafif, dalı eğmez, cam süs gibi kırılmaz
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
{ad} Yılbaşı Ağaç Süsü 3'lü Paket – Eklemli 3D Baskı Yılbaşı Figürü, Askı İpli

KATEGORİ ÖNERİSİ
Ev & Mobilya > Yılbaşı Süsleri > Yılbaşı Ağacı Süsü

AÇIKLAMA
{govde}
ÖZELLİKLER (ürün özellik alanları)
Adet: 3 · Malzeme: PLA (plastik) · Renk: çok renkli · Boyut: ~4 × 3–4 × 1 cm (her biri) · Askı: kırmızı ip, takılı

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
1 üç {kucuk(key)} süsü, üstten · 2 yakından
"""


def shopier_isleri(key):
    _, baslik = AD[key]
    return [(f"uclu_{key}", f"{baslik} · 3'lü", ROZET), (f"uclu_{key}_kare", eklem(key), ROZET),
            ("set_kapak", f"{R.ADET}'li set olarak da var", f"{R.ADET}'Lİ SET")]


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
        boy = min(d - b for a, b, c, d in kut) / H
        if boy < 0.09:
            sorun.append(f"{ph}: ürün küçük (%{100 * boy:.0f})")
    return sorun


def main(args):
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
            tys = [f"uclu_{key}_dikey", f"uclu_{key}"]
            for k, ph in enumerate(tys, 1):
                Image.open(os.path.join(FOTO, ph + ".jpg")).convert("RGB").save(os.path.join(ty, f"{k}_{ph}.jpg"),
                                                                                  quality=92)
            with open(os.path.join(ty, "ilan.txt"), "w", encoding="utf-8") as f:
                f.write(ilan(key))
            sorun += test([(ph, 1200, 1200, True, roz) for ph, _, roz in isler] +
                          [(tys[0], 1200, 1800, False, None), (tys[1], 1200, 1200, False, None)])
            dirs.append(d)
            print(key, "tamam")
    print("SORUN:", sorun or "yok")
    ims = [Image.open(os.path.join(d, "shopier", sorted(os.listdir(os.path.join(d, "shopier")))[0])).resize((480, 480))
           for d in dirs]
    sheet = Image.new("RGB", (4 * 480 + 5 * 20, 3 * 480 + 4 * 20), (245, 245, 245))
    for k, im in enumerate(ims):
        sheet.paste(im, (20 + (k % 4) * 500, 20 + (k // 4) * 500))
    sheet.save(os.path.join(KOK, "onizleme_uclu.jpg"), quality=88)
    zp = os.path.join(KOK, "agac_susu_uclu.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for d in dirs:
            for root, _, files in os.walk(d):
                for f in sorted(files):
                    z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
    print(os.path.relpath(zp, M.KOK), os.path.getsize(zp) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1:])
