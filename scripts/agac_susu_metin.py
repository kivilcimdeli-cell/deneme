"""Yılbaşı ağaç süsleri: Shopier ve Trendyol ürün adları ve açıklamaları (11'li set ve 3'lü paket).

Kullanıcı: "açıklama metni yazarken dürüst ve şeffaf olmaya özen göster". Bu yüzden:
  * Yalnız bildiğimiz şeyler kesin dille yazılır. Ölçü ve ağırlık ayıcığın 3MF dosyasından ölçüldü:
    28,2 × 40,2 × 10,5 mm, dolu hesapta ~5,2 g; PLA, 4 renk (Bambu PLA Basic). Öteki figürler aynı seriden;
    ölçüleri "yaklaşık" ve "figüre göre biraz değişir" diye verilir.
  * Abartılı iddia yok ("kırılmaz", "solmaz" gibi): PLA'nın sınırları (sıcak, güneş, zorlanan ince eklem) yazılır.
  * Görseller fotoğraf değil, 3D modelden hazırlanmış görselleştirme: bu açıkça söylenir. Görseldeki dekor (dal,
    kozalak, top, ışık, kutu) pakete dahil değil.
  * Baskı ürünü: katman izleri ve parçadan parçaya küçük farklar olabilir.
  * Kullanıcının onaylaması gerekenler METINLER.md'nin başında listelenir (askı ipi, eklemler, tasarım hakkı).
"""

ADET = 11
LISTE = ("Noel Baba, kardan adam, çam ağacı, ren geyiği, atkılı ayıcık, kutup ayısı, zencefilli kurabiye, penguen, "
         "yılbaşı topu, yıldız ve hediye kutusu")
# anahtar: (ad, eklem açıklaması)
FIGUR = {"noel_baba": ("Noel Baba", "kolları ve bacakları"), "kardan_adam": ("Kardan adam", "kolları ve bacakları"),
         "cam_agaci": ("Çam ağacı", "parçaları"), "ren_geyigi": ("Ren geyiği", "kolları ve bacakları"),
         "atkili_ayicik": ("Atkılı ayıcık", "kolları ve bacakları"),
         "kutup_ayisi": ("Kutup ayısı", "kolları ve bacakları"),
         "zencefilli_kurabiye": ("Zencefilli kurabiye", "kolları ve bacakları"),
         "penguen": ("Penguen", "kanatları ve ayakları"), "yilbasi_topu": ("Yılbaşı topu", "kolları ve bacakları"),
         "yildiz": ("Yıldız", "kolları ve bacakları"), "hediye_kutusu": ("Hediye kutusu", "kolları ve bacakları")}

OLCU = "her süs yaklaşık 4 cm boy, 3–4 cm en ve 1 cm kalınlıkta (figüre göre birkaç milimetre değişir)"
AGIRLIK = "tanesi yaklaşık 5 gram"


def duzle(metin):
    """Kaynakta okunsun diye bölünmüş satırları birleştirir: iki boşlukla başlayan satır bir öncekinin devamıdır. Her
    paragraf ve her madde tek satır olur (Shopier ve Trendyol'a yapıştırınca cümle ortasında satır kırılmasın)."""
    out = []
    for ln in metin.split("\n"):
        if ln.startswith("  ") and out:
            out[-1] = out[-1].rstrip() + " " + ln.strip()
        else:
            out.append(ln)
    return "\n".join(out)


def _kucuk(key):
    ad = FIGUR[key][0]
    return ad if key == "noel_baba" else ad.lower()


def _ortak(eklem):
    return f"""Ürün hakkında
• Malzeme: PLA (bitki kökenli, 3D baskıda en yaygın kullanılan plastik). Boya kullanılmaz; renkler filamentin
  kendi rengidir, bu yüzden boya dökülmesi ya da soyulması olmaz.
• Ölçü: {OLCU}.
• Ağırlık: {AGIRLIK}; cam süslere göre çok hafif, dalı aşağı çekmez.
• Eklemli: {eklem} baskıyla birlikte oluşan menteşelerle hareket eder. Menteşeler ince olduğu için zorlanırsa
  kırılabilir; nazik kullanın.
• Askı: kırmızı askı ipiyle gönderilir.

Bilmeniz gerekenler
• 3D baskı ürünüdür: yüzeyde ince katman çizgileri görülür, bu baskının doğal dokusudur. Her süs tek tek basıldığı
  için parçalar arasında küçük farklar olabilir.
• Görseller, ürünün 3D modelinden hazırlanmış görselleştirmelerdir; fotoğraf değildir. Renk tonları ekrana ve ışığa
  göre biraz farklı görünebilir.
• Görsellerdeki çam dalı, kozalak, cam top, ışık ve kutu gibi süsleme ürünleri pakete dahil değildir.
• PLA yüksek sıcaklığa dayanıklı değildir: kalorifer, soba, sıcak araç içi gibi 50 °C üstü ortamlarda şekli
  bozulabilir. Uzun süre doğrudan güneş altında renkleri zamanla açılabilir.
• Oyuncak değildir, süs eşyasıdır. Küçük parçalar içerdiğinden 3 yaş altı çocukların ulaşamayacağı yerde tutun.
"""


# ------------------------------------------------------------------ 11'li set

SET_SHOPIER_AD = f"Yılbaşı Ağaç Süsü Seti – {ADET}'li, Eklemli 3D Baskı Figürler"
SET_TRENDYOL_AD = f"BOYDE LABS Yılbaşı Ağaç Süsü Seti {ADET}'li Eklemli 3D Baskı Figür Askı İpli Çok Renkli"


def set_govde():
    return f"""Bir arada {ADET} farklı yılbaşı figürü: {LISTE}. Her birinin kırmızı askı ipi var; ağaca, kapıya,
  pencereye ya da hediye paketine asabilirsiniz.

Paket içeriği
• {ADET} adet ağaç süsü, her figürden 1 tane
• {ADET} adet kırmızı askı ipi
Set olarak satılır: 1 adet sipariş = {ADET} süsün hepsi. Aynı figürden birkaç tane isterseniz 3'lü paketlerimize
  bakabilirsiniz.

{_ortak("figürlerin kolları ve bacakları (penguende kanatları, çam ağacında parçaları)")}
Süsleri kendi atölyemizde 3D yazıcıyla basıyor ve paketliyoruz."""


def set_shopier():
    return duzle(f"""{SET_SHOPIER_AD}

{set_govde()}

Sorularınız için Shopier mesaj ya da Instagram @boydelabs üzerinden yazabilirsiniz.
BOYDE LABS
""")


def set_trendyol(gorsel_sirasi):
    return duzle(f"""ÜRÜN ADI
{SET_TRENDYOL_AD}

KATEGORİ ÖNERİSİ
Ev & Mobilya > Yılbaşı Süsleri > Yılbaşı Ağacı Süsü

ÜRÜN AÇIKLAMASI
{set_govde()}

Sorularınız için Satıcıya Sor bölümünden yazabilirsiniz.

ÜRÜN ÖZELLİKLERİ (özellik alanları)
Marka: BOYDE LABS · Adet: {ADET} · Materyal: Plastik (PLA) · Renk: Çok renkli
Boyut: yaklaşık 4 × 3–4 × 1 cm (her biri) · Ağırlık: yaklaşık 5 g (her biri) · Askı: kırmızı ip

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
{gorsel_sirasi}
""")


# ------------------------------------------------------------------ 3'lü paket

def uclu_shopier_ad(key):
    return f"{FIGUR[key][0]} Yılbaşı Ağaç Süsü – 3'lü Paket, Eklemli 3D Baskı"


def uclu_trendyol_ad(key):
    return f"BOYDE LABS {FIGUR[key][0]} Yılbaşı Ağaç Süsü 3'lü Paket Eklemli 3D Baskı Askı İpli"


def uclu_govde(key):
    ad, eklem = FIGUR[key]
    return f"""Aynı figürden 3 adet: {_kucuk(key)} yılbaşı süsü. Her birinin kırmızı askı ipi var; ağaca, kapıya,
  pencereye ya da hediye paketine asabilirsiniz.

Paket içeriği
• 3 adet {_kucuk(key)} ağaç süsü (üçü de aynı figür)
• 3 adet kırmızı askı ipi
1 adet sipariş = 3 adet süs. Bütün figürleri birer tane isterseniz {ADET}'li setimize bakabilirsiniz
  ({LISTE}).

{_ortak(eklem)}
Süsleri kendi atölyemizde 3D yazıcıyla basıyor ve paketliyoruz."""


def uclu_shopier(key):
    return duzle(f"""{uclu_shopier_ad(key)}

{uclu_govde(key)}

Sorularınız için Shopier mesaj ya da Instagram @boydelabs üzerinden yazabilirsiniz.
BOYDE LABS
""")


def uclu_trendyol(key):
    return duzle(f"""ÜRÜN ADI
{uclu_trendyol_ad(key)}

KATEGORİ ÖNERİSİ
Ev & Mobilya > Yılbaşı Süsleri > Yılbaşı Ağacı Süsü

ÜRÜN AÇIKLAMASI
{uclu_govde(key)}

Sorularınız için Satıcıya Sor bölümünden yazabilirsiniz.

ÜRÜN ÖZELLİKLERİ (özellik alanları)
Marka: BOYDE LABS · Adet: 3 · Materyal: Plastik (PLA) · Renk: Çok renkli
Boyut: yaklaşık 4 × 3–4 × 1 cm (her biri) · Ağırlık: yaklaşık 5 g (her biri) · Askı: kırmızı ip

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
1 üç {_kucuk(key)} süsü, üstten · 2 yakından
""")


ONAY = """# Ağaç süsleri: ürün adları ve açıklamalar

Kopyala-yapıştır için hepsi burada; aynı metinler zip'lerde `aciklama.txt` (Shopier) ve `ilan.txt` (Trendyol) olarak
da var.

## Yayınlamadan önce kontrol et

Metinler dürüst olsun diye kesin bilmediğim şeyleri ya yazmadım ya da "yaklaşık" dedim. Şunları senin doğrulaman
gerekiyor:

1. **Ölçü ve ağırlık:** yalnız ayıcığın 3MF'inden ölçüldü (28,2 × 40,2 × 10,5 mm, ~5 g). Diğer figürlerin 3MF'leri
   gelince kontrol edilecek.
2. **Askı ipi:** "kırmızı askı ipiyle gönderilir" yazdım. İp takılı mı gidiyor, ayrı mı? Rengi hep kırmızı mı?
3. **Eklemler:** hepsinde kollar ve bacaklar (penguende kanatlar, çam ağacında parçalar) oynuyor mu?
4. **Tasarım hakkı:** "atölyemizde basıyoruz" yazdım, "tasarlıyoruz" demedim. Figürler başkasının modeliyse (ör.
   MakerWorld, Printables), lisansın satışa izin verdiğinden emin ol.
5. **Görseller:** açıklamada "görseller 3D modelden hazırlanmış görselleştirmedir" diye belirttim. Gerçek ürün
   fotoğrafı eklersen bu cümleyi kaldırabiliriz.
6. **Kargo ve iade:** süre ya da koşul yazmadım; bunlar mağaza ayarlarından gelsin.
"""


def metinler_md(sira):
    out = [ONAY, "\n## 11'li set\n", f"**Shopier ürün adı:** {SET_SHOPIER_AD}\n",
           f"**Trendyol ürün adı:** {SET_TRENDYOL_AD}\n", "**Açıklama:**\n", "```\n" + duzle(set_govde()) + "\n```\n",
           "\n## 3'lü paketler\n"]
    for key in sira:
        out += [f"\n### {FIGUR[key][0]}\n", f"**Shopier ürün adı:** {uclu_shopier_ad(key)}\n",
                f"**Trendyol ürün adı:** {uclu_trendyol_ad(key)}\n", "**Açıklama:**\n",
                "```\n" + duzle(uclu_govde(key)) + "\n```\n"]
    return "\n".join(out)
