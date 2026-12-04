"""Yılbaşı ağaç süsleri: Shopier ve Trendyol ürün adları ve açıklamaları (11'li set ve 3'lü paket).

Kullanıcı: "açıklama metni yazarken dürüst ve şeffaf olmaya özen göster". Bu yüzden:
  * Ölçü, ağırlık, eklemler ve malzeme kullanıcının ürün tablosundan (boyde_labs/agac_susu/urun_bilgileri.md;
    Bambu Studio dilimleme sonucu): boy ~50 mm (halka dahil), en 32–47 mm, kalınlık 5,4–6,4 mm, 3,0–4,2 g; Bambu
    PLA Basic; gövde + 2 kol + 2 bacak (çam ağacı 3 kat, kardan adamda yalnız kollar oynar); renkler ön yüzde,
    arkada kazınmış logo.
  * Abartılı iddia yok ("kırılmaz", "solmaz" gibi): PLA'nın sınırları (sıcak, güneş, zorlanan ince eklem) yazılır.
  * Görseller fotoğraf değil, 3D modelden hazırlanmış görselleştirme: bu açıkça söylenir. Görseldeki dekor (dal,
    kozalak, top, ışık, kutu) pakete dahil değil.
  * Baskı ürünü: katman izleri ve parçadan parçaya küçük farklar olabilir.
  * Kullanıcının onaylaması gerekenler METINLER.md'nin başında listelenir.
"""
import json
import os

_KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GERCEK = json.load(open(os.path.join(_KOK, "boyde_labs", "agac_susu", "urun_bilgileri.json"), encoding="utf-8"))

ADET = 11
SIRA = ["noel_baba", "kardan_adam", "cam_agaci", "ren_geyigi", "atkili_ayicik", "kutup_ayisi", "zencefilli_kurabiye",
        "penguen", "yilbasi_topu", "yildiz", "hediye_kutusu"]
# anahtar: (ad, ne oynar); adlar kullanıcının ürün tablosundaki gibi
FIGUR = {"noel_baba": ("Noel Baba", "Kolları ve bacakları oynar."),
         "kardan_adam": ("Kardan adam", "Yalnızca kolları oynar."),
         "cam_agaci": ("Çam ağacı", "Üç katı ayrı ayrı oynar."),
         "ren_geyigi": ("Ren geyiği", "Kolları ve bacakları oynar."),
         "atkili_ayicik": ("Atkılı ayıcık", "Kolları ve bacakları oynar."),
         "kutup_ayisi": ("Kutup ayısı", "Kolları ve bacakları oynar."),
         "zencefilli_kurabiye": ("Kurabiye adam", "Kolları ve bacakları oynar."),
         "penguen": ("Penguen", "Kanatları ve ayakları oynar."),
         "yilbasi_topu": ("Noel topu", "Kolları ve bacakları oynar."),
         "yildiz": ("Yıldız", "Kolları ve bacakları oynar."),
         "hediye_kutusu": ("Hediye kutusu", "Kolları ve bacakları oynar.")}
def _kucuk(key):
    ad = FIGUR[key][0]
    return ad if ad.startswith("Noel") else ad.lower()


def _baslik(key):                                         # ürün adında her kelime büyük: "Kardan Adam"
    return " ".join(w[:1].upper() + w[1:] for w in FIGUR[key][0].split())


LISTE = ", ".join(_kucuk(k) for k in SIRA[:-1]) + " ve " + _kucuk(SIRA[-1])


def _sayi(x):
    t = f"{x:.1f}".replace(".", ",")
    return t[:-2] if t.endswith(",0") else t


def olcu(key):
    g = GERCEK[key]
    return (f"{_sayi(g['en'])} × {_sayi(g['boy'])} mm (en × boy, askı halkası dahil), en kalın yeri "
            f"{_sayi(g['kalinlik'])} mm")


def agirlik(key):
    return f"yaklaşık {_sayi(GERCEK[key]['net_g'])} gram"


def _aralik(alan):
    v = [GERCEK[k][alan] for k in SIRA]
    return min(v), max(v)


def set_olcu():
    e0, e1 = _aralik("en")
    k0, k1 = _aralik("kalinlik")
    return (f"her süs yaklaşık 5 cm boyunda (askı halkası dahil); eni figüre göre {_sayi(e0 / 10)}–{_sayi(e1 / 10)} cm, "
            f"en kalın yeri {_sayi(k0)}–{_sayi(k1)} mm")


def set_agirlik():
    g0, g1 = _aralik("net_g")
    return f"tanesi {_sayi(g0)}–{_sayi(g1)} gram"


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


def _ortak(eklem, olcu_, agirlik_):
    return f"""Ürün hakkında
• Malzeme: PLA (Bambu PLA Basic; bitki kökenli, 3D baskıda en yaygın kullanılan plastik). Boya kullanılmaz;
  renkler filamentin kendi rengidir, bu yüzden boya dökülmesi ya da soyulması olmaz. Renkli detaylar ön yüzdedir;
  arka yüz ana renktedir ve üzerinde kazınmış logomuz vardır.
• Ölçü: {olcu_}.
• Ağırlık: {agirlik_}; cam süslere göre çok hafif.
• Hareketli: {eklem} Parçalar baskıdan birbirine geçmiş olarak çıkar, montaj gerekmez. Eklemler ince olduğu için
  zorlanırsa kırılabilir; nazik kullanın.
• Askı: üstteki halkadan geçen kırmızı-beyaz pamuk askı ipiyle (twine) gönderilir.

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

SET_SHOPIER_AD = f"Yılbaşı Ağaç Süsü Seti – {ADET}'li, Hareketli 3D Baskı Figürler"
SET_TRENDYOL_AD = f"BOYDE LABS Yılbaşı Ağaç Süsü Seti {ADET}'li Hareketli Eklemli 3D Baskı Figür Askı İpli"


def set_govde():
    return f"""Bir arada {ADET} farklı yılbaşı figürü: {LISTE}. Her birinin kırmızı-beyaz askı ipi var; ağaca, kapıya,
  pencereye ya da hediye paketine asabilirsiniz.

Paket içeriği
• {ADET} adet ağaç süsü, her figürden 1 tane
• {ADET} adet kırmızı-beyaz pamuk askı ipi
Set olarak satılır: 1 adet sipariş = {ADET} süsün hepsi. Aynı figürden birkaç tane isterseniz 3'lü paketlerimize
  bakabilirsiniz.

{_ortak("figürler gövde, iki kol ve iki bacaktan oluşur; kollar ve bacaklar oynar (penguende kanatlar ve ayaklar). İstisnalar: çam ağacının üç katı ayrı ayrı oynar, kardan adamın yalnızca kolları oynar.", set_olcu(), set_agirlik())}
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
Boyut (her biri): {set_olcu()} · Ağırlık: {set_agirlik()} · Askı: kırmızı-beyaz pamuk ip

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
{gorsel_sirasi}
""")


# ------------------------------------------------------------------ 3'lü paket

def uclu_shopier_ad(key):
    return f"{_baslik(key)} Yılbaşı Ağaç Süsü – 3'lü Paket, Hareketli 3D Baskı"


def uclu_trendyol_ad(key):
    return f"BOYDE LABS {_baslik(key)} Yılbaşı Ağaç Süsü 3'lü Paket Hareketli Eklemli 3D Baskı Askı İpli"


def uclu_govde(key):
    ad, eklem = FIGUR[key]
    return f"""Aynı figürden 3 adet: {_kucuk(key)} yılbaşı süsü. Her birinin kırmızı-beyaz askı ipi var; ağaca, kapıya,
  pencereye ya da hediye paketine asabilirsiniz.

Paket içeriği
• 3 adet {_kucuk(key)} ağaç süsü (üçü de aynı figür)
• 3 adet kırmızı-beyaz pamuk askı ipi
1 adet sipariş = 3 adet süs. Bütün figürleri birer tane isterseniz {ADET}'li setimize bakabilirsiniz
  ({LISTE}).

{_ortak(eklem, olcu(key), agirlik(key))}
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
Boyut (her biri): {olcu(key)} · Ağırlık (her biri): {agirlik(key)} · Askı: kırmızı-beyaz pamuk ip

GÖRSEL SIRASI (trendyol/ klasörü; görsellerde yazı, logo, fiyat yok – Trendyol kuralı)
1 üç {_kucuk(key)} süsü, üstten · 2 yakından
""")


ONAY = """# Ağaç süsleri: ürün adları ve açıklamalar

Kopyala-yapıştır için hepsi burada; aynı metinler zip'lerde `aciklama.txt` (Shopier) ve `ilan.txt` (Trendyol) olarak
da var.

## Yayınlamadan önce kontrol et

Ölçü, gram, malzeme ve eklemler senin ürün tablondan (`urun_bilgileri.md`). Gramlar dilimleyici tahmini olduğu için
"yaklaşık" yazdım. Şunları senin doğrulaman gerekiyor:

1. **Askı ipi:** senin seçtiğin kırmızı-beyaz pamuk ipe (Sensy Twine) göre "üstteki halkadan geçen kırmızı-beyaz
   pamuk askı ipiyle gönderilir" yazdım; görsellerdeki ip de bu. İp süse takılı mı gidiyor, ayrı mı? Ayrıysa
   "takılı" anlamı çıkmasın diye cümleyi değiştirelim.
2. **Ürün tipi:** tablonda bunlar "hareketli anahtarlık" (boy halka dahil 50 mm). İlanlarda ağaç süsü + askı ipi
   yazdım. Anahtarlık halkası ya da zinciri de veriliyorsa söyle, paket içeriğine ekleyelim.
3. **İlk 7 figürün görseli:** Noel Baba, kardan adam, çam ağacı, ren geyiği, ayıcık, kutup ayısı ve kurabiye adamın
   görselleri senin ilk attığın kaynak görselden. Orada boy ~41 mm, tablonda 50 mm; yani halka kısmı gerçek üründe
   daha uzun olabilir. Gerçek ürünle karşılaştır; farklıysa güncel 3MF ya da fotoğraf gönder, görseli düzelteyim.
   (Penguen, Noel topu, yıldız, hediye kutusu tablodaki ölçülerle birebir uyuşuyor.)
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
