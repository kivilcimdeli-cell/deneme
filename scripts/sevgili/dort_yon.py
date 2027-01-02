"""Dördüncü seçim kataloğu, dört yeni yön (iç kullanım, A4 PDF): python3 scripts/sevgili/dort_yon.py <görsel klasörü>
Klasörde 000, 001… adlı görseller beklenir; görseller satıcılara aittir, repoya konmaz. Görseli olmayan ürün bağlantılı kart olur."""
import html
import os
import subprocess
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piyasa_katalog import CSS, FNT, LOGO, OUT  # noqa: E402

KD, V3, RM, BG, EM = "https://kady3dprinting.com/model/", "https://3dvinci.space/products/", "https://rame.gr/product/", "https://3d.bgstudio.com.tr/urunler/", "https://www.etsy.com/"
ETK = {"K": "Kolay", "O": "Orta", "Z": "Uğraştırır", "L": "LED gerekir"}
RENK = {"K": "#1d7a46", "O": "#4b5fa8", "Z": "#7a3b8f", "L": "#a35a00"}
M = "Ücretsiz model"
# görsel no (None: kart), ad, açıklama, fiyat, satış izi, güç (2 güçlü, 1 zayıf, 0 yok), etiket, sayfa, görsel ayarı
S = [
 ("Sürprizli, mekanik", "Açılan, dönen, içinden bir şey çıkan hediyeler. LED istemiyorlar.", "#3c0a13", [
  (21, "Açılan çiçek kutu", "Yapraklar açılıyor, içinden yüzük ya da not çıkıyor", "3 $ (dosya)", "Etsy'de basılmış benzeri 17,99 $, yanında 128 yazıyor", 2, "O", "https://3d-mon.com/products/blooming-flower-ring-box/", ""),
  (57, "Diyafram yüzük kutusu", "Çevirince göz gibi açılıyor, yüzük yükseliyor", "Fiyat sorulur", "MakerWorld'de benzerlerinin sayacı 1.000–2.400", 1, "Z", "https://iris-calculator.com/a-new-engagement-ring-iris-box/", ""),
  (0, "Fermuarlı kalp kutu", "Fermuarı gerçekten çalışan kalp", M, "Satış izi bulamadım", 0, "O", KD + "heart-box-with-working-zipper", ""),
  (2, "Dişli kalp", "Çevirdikçe parçaları dönüp yeniden kalp oluyor", M, "Satış izi bulamadım", 0, "Z", KD + "3d-printed-valentines-heart-gears", ""),
  (14, "Duvarları açılan kutu", "Kapağı kaldırınca dört yanı birden düşüyor", M, "Satış izi bulamadım", 0, "K", KD + "surprise-box", "object-position:50% 62%"),
  (22, "Ay yüzük kutusu", "Ay yüzeyli küre, yüzük içinde duruyor", "3 $ (dosya)", "Satış izi bulamadım", 0, "K", "https://3d-mon.com/products/moon-ring-box/", ""),
  (6, "Yaylı yüzük kutusu", "Düğmeye basınca kapak fırlıyor", M, "Satış izi bulamadım", 0, "O", KD + "3d-printed-spring-loaded-box", "object-position:50% 68%"),
  (8, "Dönme dolap kutu", "Her bölmesine ayrı hediye ya da not", M, "MakerWorld'de fotoğraflı dönme dolabın sayacı 5.000", 1, "O", KD + "3d-printed-ferris-wheel-storage-box-using-filament-spool", "object-position:50% 45%"),
  (4, "Uçan kelebek", "Kur, kartın arasına koy, açınca uçsun", M, "Satış izi bulamadım", 0, "K", KD + "3d-printed-monarch-flying-butterfly", "object-position:50% 45%")]),
 ("Solmayan çiçekler", "Sevgiliye hediye olarak satış izi en net grup bu.", "#1f4a36", [
  (None, "Gül demeti", "Tek tek basılan güller, demet halinde", "25 $", "Etsy'de yanında 695 yazıyor, büyük ihtimalle yorum", 2, "K", EM + "market/3d_printed_bouquet", ""),
  (None, "17'li lale buketi", "Beş renk lale bir arada", "69,90 $", "Etsy'de satışta; 9'lusu 39,90–49,90 $", 1, "K", EM + "listing/1887142938/3d-printed-17-tulip-bouquet-modern-home", ""),
  (None, "Vazoda 1–6 gül", "Gül sayısını müşteri seçiyor", "14,99–19,99 $", "Etsy'de yıl dönümü hediyesi olarak satılıyor", 1, "K", EM + "listing/1893728451/handmade-3d-printed-rose-bouquet-in-vase", ""),
  (None, "Sapında kalp olan gül", "Tek dal, sapı kalp şeklinde kıvrılıyor", M, "MakerWorld'de yaklaşık 24.000 indirme", 2, "K", "https://makerworld.com/en/models/2157365-eternal-love-rose-heart-edition-valentine-s-day", ""),
  (53, "Ayaklı lale", "Kendi tabanında duruyor, vazo istemiyor", "299 TL", "Kuşadası'nda bir 3D atölyesi satıyor", 1, "K", BG + "dekoratif-lale/", ""),
  (24, "Blok çiçek kutusu", "Çiçekler takılıp çıkıyor, altı saklama kutusu", "45 lari", "Mağazanın popülerlik sırasında ilk 10'da", 1, "O", V3 + "3d-prints/brick-flower-storage-box/", ""),
  (18, "Nilüfer stant", "Parfüm ya da mum koyunca yaprakları kapanıyor", M, "Satış izi bulamadım", 0, "O", KD + "3d-printed-flower-self-adjusting-coaster", "object-position:50% 75%"),
  (11, "Ayaklı minik gül", "Yüzü ve ayakları var, masada duruyor", "Dosya satılıyor", "Satış izi bulamadım", 0, "K", KD + "zou-flower---flower-with-legs", "object-position:12% 50%"),
  (5, "Dönen ayçiçeği", "Bahçe ya da balkon için, rüzgârda dönüyor", M, "Satış izi bulamadım", 0, "O", KD + "3d-printed-sunflower-windmill--608-bearing-mod", "object-position:50% 45%")]),
 ("Tasarım lamba ve vazo", "İsim yok, fotoğraf yok. Eve konan şık parça.", "#5b3a12", [
  (None, "Akdeniz tarzı masa lambası", "Başucu lambası, kadına hediye diye satılıyor", "Fiyatı sayfada", "Etsy mağazasının toplam 17.800 satışı var", 2, "L", EM + "ie/listing/1782833590/boho-mediterranean-table-lamp-3d-printed", ""),
  (None, "Mantar lamba", "Baskı abajur, seramik taban", "Fiyatı sayfada", "Etsy mağazasının toplam 2.800 satışı var", 2, "L", EM + "shop/3DPLamp", ""),
  (52, "Çerçeveli dalga lamba", "Çerçeve içinde üst üste ışıklı dalgalar", "899 TL", "Kuşadası'nda bir 3D atölyesi satıyor", 1, "L", BG + "cerceveli-dalga-lamba/", ""),
  (54, "Renkli masa lambası", "Pastel renkler, sade şekil", "799 TL", "Aynı atölye satıyor", 1, "L", BG + "renkli-masa-lambasi/", ""),
  (36, "Çiçekli lamba", "Oyun manzarası gibi, çiçeği hareket ediyor", "120 €", "Mağazanın popülerlik sırasında ilk ürün", 1, "L", RM + "meadow-sprig-lamp/", "object-fit:contain;background:#fff"),
  (31, "Burgulu lamba", "Krem rengi, ahşap görünümlü taban", "65 lari", "Satış izi bulamadım", 0, "L", V3 + "3d-prints/twist-lamp/", "object-fit:contain;background:#fff"),
  (28, "Oturan lamba", "Utangaç bir karakter, başında abajur", "45 lari", "Satış izi bulamadım", 0, "L", V3 + "3d-prints/the-moodies-lamp-shy/", "object-fit:contain;background:#fff"),
  (50, "Papatya lamba", "Şişme oyuncak gibi, yarı saydam", "78 €", "Satış izi bulamadım", 0, "L", RM + "jelly-daisy/", "object-fit:contain;background:#fff"),
  (48, "Parçalı vazo", "Parçaların yerini değiştirip şeklini seçiyorsun", "60 €", "Satış izi bulamadım", 0, "K", RM + "shape-shifter-vase/", "object-position:50% 85%")]),
 ("Ucuz, küçük ürünler", "Ana hediyenin yanına ya da toplu satışa.", "#1b2c52", [
  (None, "Mini şişe anahtarlık", "10 cm, kapağı açılıyor, içine not konuyor", "9,99 $", "Satıcı 25.000–30.000 adet sattığını yazıyor", 2, "K", "https://www.3dprintco.com/product-page/mini-bottle-keychain", ""),
  (23, "Dişli kalp anahtarlık", "İki yarım kalp, dişlileri birlikte dönüyor", "10 lari", "Mağazanın popülerlik sırasında birinci", 1, "K", V3 + "3d-models/automotive/key-fobs-keychains/fidgets/gear-heart-fidget-keychain/", "object-fit:contain;background:#fff"),
  (35, "Oturan kalp", "Kolu bacağı oynuyor, rafın kenarında oturuyor", "6 lari", "Satış izi bulamadım", 0, "K", V3 + "3d-prints/articulated-heart/", "object-fit:contain;background:#fff"),
  (27, "Ruj kılıfı anahtarlık", "Çantaya takılıyor, ruj içinde", "6 lari", "eBay'de kalplisi 5 $", 1, "K", V3 + "3d-prints/lipstick-holder-keychain/", "object-fit:contain;background:#fff"),
  (3, "Kalp yay", "Merdivenden inen yayın kalplisi", M, "Satış izi bulamadım", 0, "K", KD + "heart-slinky", ""),
  (13, "Çıtırdayan kalp dişli", "Cep oyuncağı, 20 dakikada basılıyor", M, "eBay'de kalpli tıklama oyuncakları satılıyor", 1, "K", KD + "3d-printed-print-in-place-hearty-fidget-gear", "object-position:50% 62%"),
  (16, "Esneyen kalp", "Küçük karelerden, elde bükülüyor", M, "Satış izi bulamadım", 0, "K", KD + "3d-printed-flexigrid-heart-fidget-toy", "object-position:50% 52%"),
  (44, "Kalpte kurbağa mıknatıs", "Buzdolabına, esprili sevgiliye", "12 €", "Satış izi bulamadım", 0, "K", RM + "frogg-heart-magnet/", "object-position:50% 62%"),
  (39, "Ay ve bulut takı tabağı", "Yüzük, küpe ve anahtar için", "29 €", "Satış izi bulamadım", 0, "K", RM + "night-shift/", "object-position:50% 35%")]),
]
CSS2 = """.c .iz{font-size:8pt;line-height:1.25;margin-top:.7mm;color:#8b7d7e}.c .iz.g2{color:#1d7a46;font-weight:600}.c .iz.g1{color:#5a4d4e}.g{gap:3.4mm 5.1mm!important;top:33mm!important}.c{height:80.5mm!important}.c .i{height:50mm!important}
.k{width:58.6mm;height:50mm;border-radius:2mm;color:#F8F1E8;padding:5mm;display:flex;flex-direction:column;justify-content:space-between;text-decoration:none}.k b{font-size:17pt;line-height:1.1}.k span{font-size:8.6pt;line-height:1.35}"""


def main():
    kay, g, e = sys.argv[1], "/tmp/boyde_dort_yon", html.escape
    os.makedirs(g, exist_ok=True)

    def im(k):
        y = os.path.join(g, f"{k:03d}.jpg")
        if not os.path.exists(y):
            r = Image.open(os.path.join(kay, f"{k:03d}")).convert("RGBA")
            z = Image.new("RGBA", r.size, "white")
            z.alpha_composite(r)
            z = z.convert("RGB")
            z.thumbnail((1100, 1100))
            z.save(y, quality=85)
        return "file://" + y
    P, md, guc, n = [], [], [], 0

    def alt():
        return f'<div class="alt"><img src="file://{LOGO}/boyde_yatay_acik.svg"><span>İç kullanım: görseller sahiplerine aittir, müşteriye gösterilmez · {len(P) + 1}</span></div>'
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:50mm;object-fit:cover">' for k in (21, 53, 52, 0, 50, 24, 54, 23, 22))
    P.append(f'''<section class="s" style="background:#3c0a13;color:#F8F1E8"><img src="file://{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:10mm;top:13mm;height:19mm"><h1 class="fr" style="position:absolute;left:12mm;top:45mm;font-size:42pt;line-height:1.05">Sıfırdan,<br>dört yeni yön</h1>
      <p style="position:absolute;left:12mm;top:84mm;font-size:13pt;color:#e9cfc6;width:170mm;line-height:1.4">Sevgililer Günü için 36 ürün. Her birinin altında bulduğum satış izi yazıyor; bulamadıysam onu da yazdım.</p>
      <div style="position:absolute;left:3mm;top:112mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <p style="position:absolute;left:12mm;right:12mm;bottom:12mm;font-size:9pt;color:#c99a98;line-height:1.45">İç seçim kataloğu, 1 Ocak 2027. Bir ürüne dokununca sayfası açılır.</p></section>''')
    for b, a, rk, q in S:
        k = ""
        for v, ad, ac, fi, iz, gu, et, u, st in q:
            n += 1
            no = f"Y{n:02d}"
            ust = f'<a href="{e(u)}"><img class="i" style="{st}" src="{im(v)}"></a>' if v is not None else f'<a class="k" style="background:{rk}" href="{e(u)}"><b class="fr">{e(ad)}</b><span>Görselini buraya alamadım.<br>Dokun, satıcının sayfası açılsın.</span></a>'
            k += f'<div class="c">{ust}<h3 class="fr"><span>{no}</span> {e(ad)}</h3><p>{e(ac)}</p><div class="f"><b>{e(fi)}</b><span class="e" style="color:{RENK[et]}">{ETK[et]}</span></div><div class="iz g{gu}">{e(iz)}</div></div>'
            md.append(f"| {no} | {ad} | {fi} | {iz} | {ETK[et]} | [aç]({u}) |\n")
            if gu == 2:
                guc.append((no, ad, iz, fi))
        P.append(f'<section class="s"><h2 class="fr" style="position:absolute;left:12mm;top:11mm;font-size:24pt">{e(b)}</h2><p style="position:absolute;left:12mm;top:23mm;font-size:10.5pt;color:#6a5c5d">{e(a)}</p><div class="g">{k}</div>{alt()}</section>')
    t = "".join(f'<div style="display:flex;gap:6mm;padding:4.6mm 0;border-top:.25mm solid #e5dcd6;align-items:baseline"><span class="fr" style="color:#B3121F;font-size:14pt;width:14mm">{a}</span><div style="flex:1"><h3 class="fr" style="font-size:14pt">{e(b)}</h3><p style="font-size:10.5pt;margin-top:1mm;color:#4b3f40">{e(c)}</p></div><b style="font-size:11pt">{e(d)}</b></div>' for a, b, c, d in guc)
    P.append(f'''<section class="s"><h2 class="fr" style="position:absolute;left:12mm;top:11mm;font-size:24pt">Satış izi en güçlü olanlar</h2><p style="position:absolute;left:12mm;top:23mm;font-size:10.5pt;color:#6a5c5d">Zevke göre değil, bulduğum sayılara göre.</p><div style="position:absolute;left:12mm;right:12mm;top:33mm">{t}</div>
      <div style="position:absolute;left:12mm;right:12mm;bottom:22mm;font-size:10pt;line-height:1.5"><h3 class="fr" style="font-size:13.5pt;margin-bottom:1.5mm">Sayılar ne kadar sağlam?</h3>
      <p>Hiçbir site ürün başına satış adedi vermiyor. Mağaza satışları o mağazadaki bütün ürünlerin toplamı. Etsy ve MakerWorld sayıları arama sonuçlarından geldi, sayfaları açıp doğrulayamadım. “Yanında 128 yazıyor” gibi sayılar büyük ihtimalle yorum.</p>
      <p style="margin-top:2mm">Kolay, Orta, Uğraştırır: benim tahminim, henüz hiçbirini basmadık. Seçtiklerini kopyalamayız, kendi çizimimizi yaparız.</p></div>{alt()}</section>''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("FR", 600, "Fraunces-SemiBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h, pdf = os.path.join(g, "k.html"), os.path.join(OUT, "dort_yon_ornekleri.pdf")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>Dört yeni yön · Sevgililer Günü 2027</title><style>{ff}{CSS}{CSS2}</style><body>{''.join(P)}</body></html>")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, "dort_yon_kaynaklari.md"), "w") as f:
        f.write("# Dört yeni yön: kaynaklar (1 Ocak 2027)\n\nSayılar dolaylı kanıttır: mağaza toplamı, yorum ya da indirme. Etsy ve MakerWorld sayıları arama sonuçlarından.\n\n| No | Ürün | Fiyat | Satış izi | Zorluk | Sayfa |\n|---|---|---|---|---|---|\n" + "".join(md))
    print(len(P), "sayfa", n, "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
