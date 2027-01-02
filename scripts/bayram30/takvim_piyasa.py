"""Piyasadaki Ramazan takvimleri (iç kullanım): python3 takvim_piyasa.py <görsel klasörü>

Mağaza görselleri depoya girmez; PDF .gitignore'dadır, yalnız kaynak listesi girer.
"""
import html
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(KOK, "scripts", "sevgili"))
from piyasa_katalog import CSS, FNT, LOGO  # noqa: E402

OUT = os.path.join(KOK, "boyde_labs", "ramazan_bayrami")
ETK = {"B": "3D baskıya uygun", "U": "Uyarlamak gerekir", "X": "3D baskı işi değil"}
RENK = {"B": "#1d7a46", "U": "#4b5fa8", "X": "#8b7d7e"}
Y = "Satış izi bulamadım"
FC, EN, PD, AD = "https://shop.freshcalendars.com/products/", "https://www.enozeli.com/", "https://papierdrachen.de/product/", "https://adles.de/produkt/"
GC, TY = "https://www.giftcrea.com.tr/urun/", "https://www.trendyol.com/"


def am(p, n):
    return f"Puanı {p}, {n} yorum"


# (görsel, ad, açıklama, fiyat, satış izi, güç, etiket, sayfa, css)
S = [
 ("Çekmeceli ve kutulu", "Her gün bir kutu açılıyor, içine şeker, hurma ya da not konuyor.", "#1f4a36", [
  ("06_0", "İsimli cami, 30 çekmece", "Mekece. Ahşap, üstünde çocukların adı", "1.559 TL", "Trendyol ve Hepsiburada'da da satılıyor", 1, "U", "https://www.mekece.com/urun/ramazan-takvimi-rtm-01", "object-fit:contain;background:#fff"),
  ("46_0", "Kubbeli kutu, 30 çekmece", "Croblissful. Ahşap, 36 × 36 cm", "40,99 $", am("4,9", 103), 2, "U", FC + "croblissful-wooden-ramadan-calendar-30-drawers-14-17-x-14-17-in", "object-fit:contain;background:#fff"),
  ("47_0", "Altın minareli cami", "Gisgfim. Ahşap, 51 × 38 cm", "47,99 $", am("4,5", 93), 2, "U", FC + "gisgfim-wooden-mosque-ramadan-calendar-20-x-15-x-3-in", "object-fit:contain;background:#fff"),
  ("48_0", "Lacivert karton kutu", "Movinpe. 30 küçük kutu, dolu gibi duruyor", "20,99 $", am("5,0", 90), 2, "X", FC + "movinpe-blue-ramadan-countdown-calendar-30-boxes", "object-fit:contain;background:#fff"),
  ("50_0", "Mavi karton çekmece", "Karton, 30 numaralı çekmece", "22,99 $", am("4,3", 36), 1, "X", FC + "ramadan-advent-calendar-30-numbered-drawers-fillable-blue", "object-fit:contain;background:#fff"),
  ("100", "Renkli saray", "Papierdrachen. Kutular dizilince şehir oluyor", "22,90 €", Y, 0, "U", PD + "ramadan-kalender-zum-stecken/", ""),
  (None, "Lüks ahşap, 30 çekmece", "Deen Intr", "84 €", "İndirimden önce 120 € yazıyormuş", 0, "U", "https://deenintr.com/products/luxury-wooden-ramadan-advent-calendar", ""),
  (None, "Işıklı kubbeli cami", "HS Deluxe. 30 çekmece, 36 × 51 cm", "Fiyatı göremedim", Y, 0, "U", "https://www.hsdeluxe.com/product-page/ramadan-kalender?lang=en", ""),
  (None, "Kitap biçimli kutu", "The Craft Corner, Mısır. Ahşap", "900 Mısır lirası", Y, 0, "U", "https://thecraftcorner-eg.myshopify.com/products/ramadan-wooden-advent-calendar", "")]),
 ("Dönen, kayan, ay biçimli", "Küçük ve hareketli olanlar. 3D baskıya en yakın grup bu.", "#16324f", [
  ("28_0", "Işıklı dönen ay", "Crealux. Gün, çevirdikçe pencereden görünüyor", "55 €", Y, 0, "B", "https://www.crealux.fr/product/calendrier-ramadan-lumineux/", ""),
  ("70_0", "Halkalı hilal", "Enozeli. Sayılar halkanın üstünde", "324 TL", Y, 0, "B", EN + "standli-ramazan-takvimi-rmz-005", "object-position:50% 45%"),
  ("27_0", "İbreli saat, isimli", "Fée des cadeaux. 29 cm, ibreyi güne getiriyorsun", "39,90 €", Y, 0, "B", "https://fee-des-cadeaux.com/boutique/calendrier-du-ramadan-personnalise-modele-horloge-bois/", ""),
  ("35_0", "Aynalı hilal", "Muslim Children Store. Ayna pleksi", "40 dirhem", Y, 0, "U", "https://muslimchildrenstore.com/product/ramadan-countdown-mirrored-acrylic/", ""),
  ("36_0", "Yazılı büyük hilal", "Mlawan. Pleksi ve ahşap, üç boy", "220–600 dirhem", "Sitede 8 puan var, ortalaması 4,88", 1, "U", "https://www.mlawan.com/product/luxury-ramadan-countdown-calendar-gold-lettering/", ""),
  ("40_0", "Kayan hilalli şehir", "Ahşap, 49 × 19 cm. Hilal günün üstüne kayıyor", "23,99 $", am("4,1", 114), 2, "B", FC + "wooden-ramadan-countdown-calendar-30-days-moon-ornament-19-3-in", ""),
  (None, "Çarklı, ibreli sayaç", "Beril Home. 3D baskı, 22,5 × 22 cm", "599,99 TL", "Trendyol'da satılıyor, yorumunu göremedim", 1, "B", TY + "genel-markalar/beril-home-dizayn-3d-baski-ramazan-takvimi-carkli-ibreli-gun-sayaci-beyaz-gold-22-5x22-cm-p-1274594235", ""),
  (None, "Ayın evreleri", "Simply Impressions. Her gün ayın hâli", "Fiyatı göremedim", Y, 0, "B", "https://www.simplyimpressions.com/products/ramadan-lunar-cycle-calendar", ""),
  (None, "30 dişli ay kadranı", "Cults3D. Basılacak dosya, mekanik hilal", "Ücretsiz dosya", "İndirme sayısını göremedim", 0, "B", "https://cults3d.com/en/3d-model/home/ramadan-moon-phase-dial-interactive-30-day-ramadan-calendar-mechanical-cresc", "")]),
 ("Rakamı değişen masa sayacı", "En çok rastladığım tür. Ucuz, küçük, her eve uyuyor.", "#5a3a12", [
  ("07_0", "Kemerli sayaç, 3D baskı", "Robodemy. PLA, 4 parça, 17,5 cm", "350 TL", Y, 0, "B", "https://robodemy.com/urun/ramazan-takvimi", "object-position:50% 72%"),
  ("67_0", "Kafesli, tespihlikli", "Enozeli. Alt tablası eşya koymalık", "540 TL", Y, 0, "B", EN + "ahsap-standli-ramazan-takvimi-rmz-001", "object-position:50% 65%"),
  ("68_0", "Siyah altın, iftar dualı", "Enozeli. Altında iftar duası yazıyor", "540 TL", Y, 0, "B", EN + "altin-ve-siyah-iftar-duali-ramazan-takvimi-rmz-003", "object-position:50% 50%"),
  ("69_0", "Beyaz altın, iki kemer", "Enozeli. Üst üste iki katman", "540 TL", Y, 0, "B", EN + "altin-ve-beyaz-ramazan-takvimi-rmz-002", "object-position:50% 70%"),
  ("56_0", "Kafes kemerli ahşap", "20 cm, asmalı rakam", "8,99 $", am("4,2", 229), 2, "B", FC + "wooden-ramadan-countdown-calendar-interchangeable-numbers-7-9-in", "object-fit:contain;background:#fff"),
  ("54_0", "Küp rakamlı blok", "Tinlade. 12 cm, 2027 için satılıyor", "9,99 $", am("4,5", 227), 2, "B", FC + "tinlade-wooden-ramadan-countdown-calendar-2027-4-7-x-4-7-in", "object-fit:contain;background:#fff"),
  ("49_0", "Kızıl kahve tabela", "Oleek. 20 cm, asmalı rakam", "9,99 $", am("4,2", 108), 2, "B", FC + "oleek-ramadan-countdown-calendar-8-x-7-8-x-2-7-in", "object-fit:contain;background:#fff"),
  ("55_0", "Fenerli kemer", "Flangairy. 22 × 26 cm", "9,99 $", am("4,4", 35), 1, "B", FC + "wooden-ramadan-countdown-calendar-2027-30-day-8-7-x-10-1-in", "object-fit:contain;background:#fff"),
  ("104", "Siyah altın hilalli cami", "Papierdrachen. Ahşap, takmalı rakam", "12,90 €", Y, 0, "B", PD + "ramadan-countdown-holz-schwarz/", "object-fit:contain;background:#fff")]),
 ("İsme özel ve keseli", "Duvara asılıyor, 30 kesenin içini aile dolduruyor.", "#5b2340", [
  ("21_1", "Fenerli pano, 30 kese", "Zwayt. Çocuğun adı kabartma, 40 × 24,5 cm", "27,95 €", Y, 0, "U", "https://zwayt.shop/produkt/personalisierter-ramadankalender/", ""),
  ("22_a", "Ahşap rakamlı pano", "Adles. 38 × 30 cm, keseleri ayrıca seçiliyor", "29,99–51,99 €", Y, 0, "U", AD + "personalisierter-ramadan-kalender-mit-holzzahlen/", ""),
  ("64_a", "İsimli pano", "Adles. 38 × 30 cm", "31,99–46,99 €", Y, 0, "U", AD + "personalisierter-ramadan-kalender-2/", ""),
  ("65_a", "Yıldızlı pano", "Adles. 38 × 20 cm", "29,99–44,99 €", Y, 0, "U", AD + "personalisierter-ramadan-kalender-mit-sternen/", ""),
  ("31_0", "Altın keseli uzun pano", "ML Creations. Ahşap 30 × 30 cm", "63 €", Y, 0, "U", "https://www.mlcreationss.com/product-page/calendrier-ramadan", "object-position:50% 40%"),
  ("103", "Cami askılı kese seti", "Papierdrachen. 30 kese, kendin kuruyorsun", "39,90 €", Y, 0, "U", PD + "ramadan-kalender-set-saeckchen-natur-gold/", "object-fit:contain;background:#fff"),
  ("101", "Kubbeden sarkan mobil", "Papierdrachen. Tavana asılıyor", "18,90 €", Y, 0, "X", PD + "ramadan-haengekalender-mobile-moschee/", "object-fit:contain;background:#fff"),
  ("29_0", "Kafesli pano, rakam takmalı", "FK Créations. Ahşap", "64 €", Y, 0, "B", "https://www.fkcreations.net/product-page/copie-de-calendrier-du-ramadan", "object-fit:contain;background:#fff"),
  (None, "İsimli ahşap takvim", "Etsy. Huş kontrplak", "Fiyatı göremedim", "Yanında 1.853 yorum yazıyor, büyük ihtimalle mağaza toplamı", 2, "U", "https://www.etsy.com/listing/982071153/personalized-ramadan-calendar", "")]),
 ("Çocuk çetelesi ve pano", "Çocuk orucunu tuttukça yıldız yapıştırıyor ya da kart çekiyor.", "#7a2413", [
  ("01_0", "Mıknatıslı yıldızlı pano", "Giftcrea. Çocuğun adı yazılıyor", "499,90 TL", Y, 0, "B", GC + "kisiye-ozel-oruc-takvimi-miknatisli-yildizli-ramazan-cocuk-takvimi-panosu", "object-position:50% 42%"),
  ("04_0", "Oruç ağacı", "Hippodeco. Her gün ağaca bir kalp", "287 TL", "Sayfasında henüz yorum yok", 0, "B", "https://www.hippodeco.com/urun/cocuklar-icin-kisisellestirilebilir-oruc-agaci-isme-ozel-yapistirmali-kalpli-ramazan-takip-panosu", ""),
  ("42_2", "Keçe cepli takvim", "Ayda Dede Oyun Evi. Etkinlik kartlı", "Fiyatı göremedim", Y, 0, "X", "https://aydedeoyunevi.com.tr/products/ramazan-takvimi-cocuklar-i%CC%87cin-keceden-yapilmis-etkinlik-kartli-cocuk-ramazan-takvimi", "object-fit:contain;background:#fff"),
  ("08_0", "İsimli etkinlik takvimi", "İsme Özel Masal. A4, 4–7 yaş", "150 TL", Y, 0, "X", "https://ismeozelmasal.com/urun/ramazan-etkinlik-takvimi/", "object-fit:contain;background:#fff"),
  ("59_0", "Ahşap altlıklı 30 kart", "Giftcrea. Her güne bir kart", "399,90 TL", Y, 0, "U", GC + "kisiye-ozel-ramazan-takvimi-30-gunluk-ahsap", "object-position:50% 78%"),
  ("72_0", "Vazoda çiçekli kartlar", "Kitap Life. Kartlar üst üste buket oluyor", "349 TL", Y, 0, "U", "https://kitaplife.com/ramazan-takvimi/", "object-position:50% 35%"),
  ("66_0", "Şövalede günlük kart", "Enozeli. Her güne dua, ayet, hadis", "540 TL", Y, 0, "U", EN + "her-gune-ozel-ramazan-takvimi-rmz-004", "object-position:50% 65%"),
  ("51_0", "Yıldız yapıştırmalı afiş", "36 yıldız çıkartmalı", "9,99 $", am("4,6", 209), 2, "X", FC + "ramadan-countdown-calendar-poster-30-days-36-star-stickers", "object-fit:contain;background:#fff"),
  ("52_0", "Sökülüp takılan yıldızlar", "30 yıldız, tekrar kullanılıyor", "8,59 $", am("4,9", 92), 2, "X", FC + "ramadan-to-eid-countdown-calendar-30-reusable-star-stickers", "object-fit:contain;background:#fff")]),
 ("Pazaryeri ve baskı dosyaları", "Bu sitelerin fotoğraflarını alamıyorum. Karta dokun, sayfası açılsın.", "#2f2a5a", [
  (None, "3D Ramazan takvimi", "YK.3D.DESIGN, Trendyol", "399–650 TL", "Puanı 4,7, 29 değerlendirme. 3D baskıda gördüğüm en iyi iz", 2, "B", TY + "ramazan-geri-sayim-takvimi-y-s93487", ""),
  (None, "Pleksi 30 günlük takvim", "Hume Craft, Trendyol", "Fiyatı göremedim", "Puanı 4,6, 117 değerlendirme", 2, "U", TY + "ramazan-geri-sayim-takvimi-y-s93487", ""),
  (None, "Işıklı ahşap gün sayacı", "rosfloa, Trendyol", "499 TL", "Puanı 5,0, 10 değerlendirme", 1, "U", TY + "ramazan-geri-sayim-takvimi-y-s93487", ""),
  (None, "5 parça gün sayacı", "Printbox, Trendyol", "449 TL", "Yorumunu göremedim", 0, "B", TY + "printbox/ramazan-takvimi-gun-sayaci-p-899013774", ""),
  (None, "Ahşap gün sayacı", "Wooden Factory, Trendyol", "326,24 TL", "Yorumunu göremedim", 0, "B", TY + "wooden-factory/ahsap-ramazan-ayi-gun-sayaci-dekoratif-islami-takvim-p-899347253", ""),
  (None, "Camili, 30 çekmeceli", "Cults3D. Basılacak dosya, desteksiz", "Fiyatı göremedim", "İndirme sayısını göremedim", 0, "B", "https://cults3d.com/en/3d-model/home/hilal-mosque-advent-calendar-ramadan-countdown-with-30-treat-drawers-no-suppo", ""),
  (None, "Her gün bir parça ekle", "3DPrintBunny, MakerWorld. 336 g, 12,3 saat", "Ücretsiz dosya", "Sahne tamamlanınca Eid Mubarak yazıyor", 0, "B", "https://makerworld.com/en/models/2251363-ramadan-calendar", ""),
  (None, "Hilalli, fenerli sahne", "Snapmaker. Her gün bir parça", "Ücretsiz dosya", "İndirme sayısını göremedim", 0, "B", "https://space.snapmaker.com/en/model/8154-ramadan-calendar", ""),
  (None, "Işıklı ahşap, siyah altın", "Etsy. Pille çalışıyor", "62,99 $", "Yanında 23 yazıyor, büyük ihtimalle yorum", 1, "U", "https://www.etsy.com/market/ramadan_countdown", "")]),
]
KAPAK = ("28_0", "06_0", "21_1", "68_0", "27_0", "01_0", "40_0", "46_0", "103")
CSS2 = """.c .iz{font-size:8pt;line-height:1.25;margin-top:.7mm;color:#8b7d7e}.c .iz.g2{color:#1d7a46;font-weight:600}.c .iz.g1{color:#5a4d4e}.g{gap:3.4mm 5.1mm!important;top:33mm!important}.c{height:80.5mm!important}.c .i{height:50mm!important}
.k{width:58.6mm;height:50mm;border-radius:2mm;color:#F8F1E8;padding:5mm;display:flex;flex-direction:column;justify-content:space-between;text-decoration:none}.k b{font-size:17pt;line-height:1.1}.k span{font-size:8.6pt;line-height:1.35}.c h3 span{color:#1f6a4c}"""


def main():
    kay, g, e = sys.argv[1], "/tmp/boyde_takvim", html.escape
    os.makedirs(g, exist_ok=True)

    def im(k):
        y = os.path.join(g, k + ".jpg")
        if not os.path.exists(y):
            r = Image.open(os.path.join(kay, k)).convert("RGBA")
            z = Image.new("RGBA", r.size, "white")
            z.alpha_composite(r)
            z = z.convert("RGB")
            z.thumbnail((1100, 1100))
            z.save(y, quality=85)
        return "file://" + y
    P, md, guc, n, top = [], [], [], 0, sum(len(x[3]) for x in S)

    def alt():
        return f'<div class="alt"><img src="file://{LOGO}/boyde_yatay_acik.svg"><span>İç kullanım: görseller sahiplerine aittir, müşteriye gösterilmez · {len(P) + 1}</span></div>'
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:50mm;object-fit:cover">' for k in KAPAK)
    P.append(f'''<section class="s" style="background:#12372a;color:#F8F1E8"><img src="file://{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:10mm;top:13mm;height:19mm"><h1 class="fr" style="position:absolute;left:12mm;top:45mm;font-size:42pt;line-height:1.05">Ramazan<br>takvimleri</h1>
      <p style="position:absolute;left:12mm;top:84mm;font-size:13pt;color:#cfe0d2;width:170mm;line-height:1.4">Piyasadan {top} örnek, Türkiye ve yurt dışı. Her birinin altında fiyatı ve bulduğum satış izi yazıyor.</p>
      <div style="position:absolute;left:3mm;top:112mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <p style="position:absolute;left:12mm;right:12mm;bottom:12mm;font-size:9pt;color:#9dbba6;line-height:1.45">İç seçim kataloğu, 2 Ocak 2027. Bir ürüne dokununca sayfası açılır. Ramazan 8 Şubat 2027'de başlıyor.</p></section>''')
    for b, a, rk, q in S:
        k = ""
        for v, ad, ac, fi, iz, gu, et, u, st in q:
            n += 1
            no = f"T{n:02d}"
            ust = f'<a href="{e(u)}"><img class="i" style="{st}" src="{im(v)}"></a>' if v else f'<a class="k" style="background:{rk}" href="{e(u)}"><b class="fr">{e(ad)}</b><span>Görselini buraya alamadım.<br>Dokun, sayfası açılsın.</span></a>'
            k += f'<div class="c">{ust}<h3 class="fr"><span>{no}</span> {e(ad)}</h3><p>{e(ac)}</p><div class="f"><b>{e(fi)}</b><span class="e" style="color:{RENK[et]}">{ETK[et]}</span></div><div class="iz g{gu}">{e(iz)}</div></div>'
            md.append(f"| {no} | {ad} | {ac} | {fi} | {iz} | {ETK[et]} | [aç]({u}) |\n")
            if gu == 2:
                guc.append((no, ad, iz, fi, et))
        P.append(f'<section class="s"><h2 class="fr" style="position:absolute;left:12mm;top:11mm;font-size:24pt">{e(b)}</h2><p style="position:absolute;left:12mm;top:23mm;font-size:10.5pt;color:#6a5c5d">{e(a)}</p><div class="g">{k}</div>{alt()}</section>')
    t = "".join(f'<div style="display:flex;gap:5mm;padding:2mm 0;border-top:.25mm solid #e5dcd6;align-items:baseline"><span class="fr" style="color:#1f6a4c;font-size:11.5pt;width:12mm">{a}</span><b style="font-size:10.5pt;width:52mm">{e(b)}</b><span style="flex:1;font-size:9.4pt;color:#4b3f40">{e(c)}</span><b style="font-size:10pt;width:25mm;text-align:right">{e(d)}</b><span class="e" style="color:{RENK[x]};width:31mm;text-align:right">{ETK[x]}</span></div>' for a, b, c, d, x in guc)
    P.append(f'''<section class="s"><h2 class="fr" style="position:absolute;left:12mm;top:11mm;font-size:24pt">Satış izi en güçlü olanlar</h2><p style="position:absolute;left:12mm;top:23mm;font-size:10.5pt;color:#6a5c5d">Zevke göre değil, bulduğum sayılara göre.</p><div style="position:absolute;left:12mm;right:12mm;top:33mm">{t}</div>
      <div style="position:absolute;left:12mm;right:12mm;bottom:20mm;font-size:10pt;line-height:1.5"><h3 class="fr" style="font-size:13.5pt;margin-bottom:1.5mm">Bizim için hangisi mantıklı?</h3>
      <p><b>Rakamı değişen sayaç:</b> küçük, çabuk basılır, isim eklenir. Türkiye'de gördüklerim 324–650 TL arası. Yurt dışında ise 9–14 dolara satılıyor, yani bizi ayıran şey isim ve tasarım olur.</p>
      <p style="margin-top:1.5mm"><b>Dönen ya da kayan takvim:</b> T10, T12 ve T15 tarzı. Rakam parçası kaybolmuyor, 3D baskıya da uyuyor.</p>
      <p style="margin-top:1.5mm"><b>30 çekmeceli:</b> en pahalı grup ama baskısı uzun. Ramazan'a beş hafta kala az sayıda yapılabilir.</p>
      <h3 class="fr" style="font-size:13.5pt;margin:4mm 0 1.5mm">Sayılar ne kadar sağlam?</h3>
      <p>Hiçbir site ürün başına satış adedi vermiyor. Dolarlı ürünlerdeki puanlar, Amazon'a yönlendiren Fresh Calendars sitesinden. Trendyol, Etsy, Cults3D ve MakerWorld bilgileri arama sonuçlarından geldi; o sayfaları açıp doğrulayamadım. Mekece, Deen Intr ve Craft Corner fiyatları da öyle.</p>
      <p style="margin-top:1.5mm">Seçtiklerini kopyalamayız, kendi çizimimizi yaparız.</p></div>{alt()}</section>''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("FR", 600, "Fraunces-SemiBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h, pdf = os.path.join(g, "k.html"), os.path.join(OUT, "takvim_ornekleri.pdf")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>Ramazan takvimleri · piyasa örnekleri 2027</title><style>{ff}{CSS}{CSS2}</style><body>{''.join(P)}</body></html>")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, "takvim_kaynaklari.md"), "w") as f:
        f.write("# Ramazan takvimleri: kaynaklar (2 Ocak 2027)\n\nSayılar dolaylı kanıttır. Trendyol, Etsy, Cults3D, MakerWorld bilgileri ile Mekece, Deen Intr ve Craft Corner fiyatları arama sonuçlarından; sayfaları açılıp doğrulanamadı.\n\n| No | Ürün | Açıklama | Fiyat | Satış izi | 3D baskı | Sayfa |\n|---|---|---|---|---|---|---|\n" + "".join(md))
    print(len(P), "sayfa", n, "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
