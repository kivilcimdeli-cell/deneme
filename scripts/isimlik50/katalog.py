"""BOYDE 50 isimlik kataloğu (A4 PDF): python3 scripts/isimlik50/katalog.py <görsel klasörü (01.jpg, 01.json …)>"""
import html
import json
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "boyde_labs", "isimlik50")
LOGO, FNT = os.path.join(KOK, "boyde_labs", "logo"), os.path.join(KOK, "scripts", "fonts")
TEL, INSTA, WEB = "0546 475 45 08", "@boydelabs", "shopier.com/boyde"
# sayfa: başlık, alt cümle, büyük ürün, {no: (ad, açıklama)}
S = [
 ("Bayrağın yerine siz", "Blok aynı, soldaki bölme size ait.", 1, {
  1: ("Logolu blok", "Firmanızın logosu kendi renginde kabartma basılır, sağda ad ve unvan yazar."), 2: ("Sizin logonuz", "Logonuzu gönderin, kesikli çerçevenin yerine koyalım."),
  3: ("Baş harfli blok", "Logosu olmayana: adın baş harfleri büyük ve altın renkli."), 4: ("Meslek simgeli blok", "Avukata terazi, doktora kalp, ustaya anahtar."), 5: ("Formalı blok", "Takımının renkleri ve kendi numarası.")}),
 ("Bayrağın yerine bir hikâye", "Şehriniz, imzanız ya da sevdiğiniz manzara.", 7, {
  7: ("Şehir silüeti", "Bloğun arkasından şehriniz yükselir. Örnekte İstanbul; Ankara, İzmir ya da başka bir şehir de çizilir."), 6: ("Kendi imzanız", "Kâğıda attığınız imzanın fotoğrafından kabartma."),
  8: ("Manzaralı blok", "Dört katman dağ ve güneş; renkleri siz seçin."), 9: ("Karekodlu blok", "Okutan, numaranızı ya da sayfanızı açar."), 10: ("Bayrak ve logo bir arada", "Solda Türk bayrağı, sağda firmanızın logosu.")}),
 ("Bayraksız, sade", "Masada bağırmayan beş tasarım.", 15, {
  15: ("Havada duran levha", "İnce levha iki dikmenin üstünde durur, altından ışık geçer."), 11: ("Düz blok", "Siyah gövde, beyaz ad ve tek renkli nokta."), 12: ("Ton sür ton", "Yazı ve gövde aynı renk; adı gölgesi okutur."),
  13: ("Üçgen isimlik", "İki yüzünde de ad yazar, misafir de okur siz de."), 14: ("Kemer", "Üç katman sıcak renk; kuaför, butik ve kafe masasına.")}),
 ("Yazının kendisi isimlik", "Levha yok, ad doğrudan heykel.", 17, {
  17: ("El yazısı isim", "Ad tek parça el yazısı olarak ayakta durur, unvan tabanda yazar."), 16: ("Ayakta harfler", "Her harf 24 mm kalınlığında, uzaktan okunur."), 18: ("Oyma isimlik", "Harfler gövdeye oyuk, içinden ikinci renk görünür."),
  19: ("Dev baş harf", "12 cm'lik harfin önünden ad bandı geçer."), 20: ("İki yönden iki kelime", "Soldan bakınca ad, sağdan bakınca meslek. İkisi aynı ürün.")}),
 ("Masada iş görenler", "İsimlik dururken bir işe de yarasın.", 24, {
  24: ("Saksılı isimlik", "Yanında küçük bir bitki için saksı."), 21: ("Kalemlikli isimlik", "Ad bloğuyla tek parça, fitilli kalemlik."), 22: ("Kartvizitlikli isimlik", "Önünde ad, arkasında kartlarınız."),
  23: ("Telefon standı", "Telefon dik durur, alt kenarında ad yazar."), 25: ("Not kâğıtlı isimlik", "Küp not kâğıdı için tepsi, arkasında ad.")}),
 ("Dönen ve değişen", "Durumunuz ya da çalışanınız değişince isimlik de değişsin.", 29, {
  29: ("Işıklı isimlik", "Ad içeriden ışıkla yanar; resepsiyon ve gece çalışanlar için."), 26: ("Durum çevirmeli", "Topuzu çevirin: müsait, toplantıda, molada."), 27: ("Takvimli isimlik", "Küpleri her sabah çevirin; ay çubukları değişir, her yıl kullanılır."),
  28: ("Değişen plakalı", "Çalışan değişince yalnız içindeki plaka yenilenir."), 30: ("Harf dizmeli", "Harf taşları raya oturur, istediğiniz adı dizersiniz.")}),
 ("Mesleğe özel", "Görünce ne iş yaptığınız anlaşılsın.", 34, {
  34: ("Kalp ritmi", "Doktor, hemşire ve eczacıya: ritim çizgisi kalpte biter."), 31: ("Dev kurşun kalem", "Öğretmene; 22 cm'lik kalemin üstünde ad yazar."), 32: ("Klavye tuşları", "Yazılımcıya; her harf bir tuş, enter tuşunda logo."),
  33: ("Cetvel isimlik", "Mimar ve mühendise; üst kenarı 20 cm'lik cetvel."), 35: ("Plaka isimlik", "Galeriye, ustaya, şoföre; il kodu, ad ve sayı.")}),
 ("Ofis kapısına", "Kapıya ya da duvara bantla veya vidayla takılır.", 37, {
  37: ("Sürgülü durum levhası", "Topuzu sağa kaydırın yeşil “müsait”, sola kaydırın kırmızı “dolu” görünür."), 36: ("Logolu kapı levhası", "Solda logo bandı, sağda ad ve unvan."), 38: ("Koridordan görünen", "Duvara dik durur, uzaktan iki yönden okunur."),
  39: ("Ekip listesi", "Kişi değişince yalnız o çubuk çıkar."), 40: ("Kabartma yazılı oda levhası", "Altında görme engelliler için Braille yazı.")}),
 ("Ev kapısına", "Soyadınız ya da çocuğunuzun adı yazsın.", 42, {
  42: ("Bulutlu çocuk odası", "Ad renkli harflerle bulutun üstünde, yanında ay ve yıldızlar."), 41: ("Ev biçimli aile levhası", "Çatısı ayrı renk; soyadı ve kapı numarası yazar."), 43: ("Kapı kolu askısı", "Bir yüzü toplantıda, öbür yüzü buyurun."),
  44: ("Zil levhası", "Zil düğmesini çevreler; soyadı ve daire numarası."), 45: ("Yapraklı kapı süsü", "Solmayan çelenk, ortasında aile adı.")}),
 ("Masa ve kapı dışında", "Aynı isimlik fikri, başka yerler.", 48, {
  48: ("Restoran masa numarası", "Numara, rezerve yazısı ve menü karekodu bir arada."), 46: ("Yaka isimliği", "Mağaza ve servis ekibine; arkası mıknatıslı."), 47: ("Ekran üstü isimliği", "Bilgisayar ekranının tepesine geçer, masada yer kaplamaz."),
  49: ("Dolap ve çekmece etiketi", "Mutfak, ofis ve atölye için istediğiniz yazıyla takım."), 50: ("Teşekkür plaketi", "Yıl dönümü, emeklilik ve ödül için; logonuzla.")}),
]
CSS = """@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:FG;color:#17161A;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}h1,h2,h3{font-family:OF;font-weight:800;letter-spacing:-.015em}img{display:block;object-fit:cover}
.a{position:absolute;left:12mm}.h img{width:186mm;height:99mm;border-radius:2.5mm}.c img{width:90.5mm;height:51.5mm;border-radius:2mm}.n{color:#F04A10}
.c h3{font-size:12pt;line-height:1.15;margin-top:2.2mm}.c p{font-size:9pt;line-height:1.35;color:#55545a;margin-top:.8mm}.o{white-space:nowrap;color:#8b8a90;font-size:8.2pt;margin-top:.8mm}
.alt{position:absolute;left:12mm;right:12mm;bottom:6.5mm;display:flex;justify-content:space-between;align-items:center;font-size:8pt;color:#8b8a90}.alt img{height:5.4mm;object-fit:contain}"""


def main():
    kay, g, e = sys.argv[1], "/tmp/boyde_isimlik50", html.escape
    os.makedirs(g, exist_ok=True)
    os.makedirs(os.path.join(OUT, "gorsel"), exist_ok=True)
    for k in range(1, 51):
        Image.open(os.path.join(kay, f"{k:02d}.jpg")).convert("RGB").save(os.path.join(OUT, "gorsel", f"{k:02d}.jpg"), quality=86, optimize=True)

    def im(k):
        return "file://" + os.path.join(OUT, "gorsel", f"{k:02d}.jpg")

    def ol(k):
        w, d, h = json.load(open(os.path.join(kay, f"{k:02d}.json")))
        if k == 39:
            w = 200      # çizimde bir çubuk yarı çekili, ölçü kapalı hâlin
        if 36 <= k <= 49 and k not in (38, 47, 48):
            a, b = (w, d) if k == 46 else (w, h)
            return f"{a} × {b} mm"
        if k == 38:
            return f"{d} × {h} mm, duvardan çıkıntı {d} mm"
        return f"{w} × {h} mm, derinlik {d} mm"
    P = []

    def alt():
        return f'<div class="alt"><img src="file://{LOGO}/boyde_yatay_acik.svg"><span>{TEL} · {INSTA} · {len(P) + 1}</span></div>'
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:38mm">' for k in (1, 42, 17, 30, 34, 41, 24, 37, 32, 7, 45, 16))
    P.append(f'''<section class="s" style="background:#17161A;color:#fff"><img class="a" src="file://{LOGO}/boyde_yatay_koyu.svg" style="left:9mm;top:12mm;height:19mm"><h1 class="a" style="top:42mm;font-size:45pt;line-height:1.02">50 farklı<br>isimlik</h1>
      <p class="a" style="top:81mm;font-size:13.5pt;color:#c9c8cc;width:125mm;line-height:1.4">Masa, kapı ve daha fazlası. Adınız, unvanınız ve logonuzla size özel basılır.</p>
      <div class="a" style="left:3mm;top:104mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <div class="a" style="right:12mm;bottom:10mm;display:flex;justify-content:space-between;font-size:11pt;color:#c9c8cc"><span>{TEL}</span><span>{INSTA}</span></div></section>''')
    md = []
    for b, a, bu, q in S:
        h = f'<div class="a h" style="top:32mm"><img src="{im(bu)}"><div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:2.6mm"><h3 style="font-size:16pt"><span class="n">{bu:02d}</span> {e(q[bu][0])}</h3><span class="o">{ol(bu)}</span></div><p style="font-size:10pt;color:#55545a;margin-top:1mm;width:186mm">{e(q[bu][1])}</p></div>'
        kk = "".join(f'<div class="a c" style="left:{12 + 95.5 * (i % 2)}mm;top:{150 + 67.5 * (i // 2)}mm;width:90.5mm"><img src="{im(k)}"><div style="display:flex;justify-content:space-between;align-items:baseline"><h3><span class="n">{k:02d}</span> {e(v[0])}</h3><span class="o">{ol(k).split(",")[0]}</span></div><p>{e(v[1])}</p></div>' for i, (k, v) in enumerate((k, v) for k, v in q.items() if k != bu))
        P.append(f'<section class="s"><h2 class="a" style="top:10.5mm;font-size:25pt;line-height:1">{e(b)}</h2><p class="a" style="top:22.5mm;font-size:11pt;color:#55545a">{e(a)}</p>{h}{kk}{alt()}</section>')
        md += [f"| {k:02d} | {v[0]} | {ol(k)} | {v[1]} |\n" for k, v in q.items()]
    ad = "".join(f'<div style="display:flex;gap:7mm;padding:5mm 0;border-top:.3mm solid #3d3c42;font-size:13pt;line-height:1.4"><b class="n" style="font-family:OF;width:7mm">{i}</b><span>{t}</span></div>' for i, t in enumerate(("Katalogdaki numarayı yazın: 07 gibi.", "Ad, unvan ve logonuzu gönderin. Logonuz yoksa baş harfinizi kullanırız.", "Renkleri seçin, çizimi gönderelim. Onaylayınca basarız."), 1))
    P.append(f'''<section class="s" style="background:#17161A;color:#fff"><img class="a" src="file://{LOGO}/boyde_yatay_koyu.svg" style="left:9mm;top:12mm;height:19mm"><h2 class="a" style="top:48mm;font-size:38pt;line-height:1.05">Numarayı seçin,<br>adınızı yazın.</h2><div class="a" style="top:90mm;width:160mm">{ad}</div>
      <p class="a" style="top:158mm;width:160mm;font-size:11.5pt;line-height:1.5;color:#c9c8cc">Aynı tasarımı masa, kapı ve yaka için takım olarak da yaparız. Ölçü, renk ve yazı tipi değişebilir.</p>
      <div class="a" style="top:188mm"><p style="font-size:10pt;color:#c9c8cc">Telefon ve WhatsApp</p><h3 style="font-size:28pt;margin:1mm 0 7mm">{TEL}</h3><div style="display:flex;gap:20mm"><div><p style="font-size:10pt;color:#c9c8cc">Instagram</p><h3 style="font-size:16pt;margin-top:1mm">{INSTA}</h3></div><div><p style="font-size:10pt;color:#c9c8cc">Mağaza</p><h3 style="font-size:16pt;margin-top:1mm">{WEB}</h3></div></div></div>
      <p class="a" style="right:12mm;bottom:11mm;font-size:8pt;line-height:1.5;color:#8b8a90">Görseller 3D tasarım çizimidir; basılan üründe renk, ölçü ve ayrıntı farklılık gösterebilir. Kapı, kalem, telefon, kartvizit, not kâğıdı, bitki, zil ve ekran ürüne dahil değildir. Adlar örnektir.</p></section>''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("OF", 800, "Outfit-ExtraBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h, pdf = os.path.join(g, "k.html"), os.path.join(OUT, "isimlik_katalogu.pdf")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>BOYDE LABS · 50 farklı isimlik</title><style>{ff}{CSS}</style><body>{''.join(P)}</body></html>")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, "urunler.md"), "w") as f:
        f.write("| No | Ürün | Ölçü | Açıklama |\n|---|---|---|---|\n" + "".join(sorted(md)))
    print(len(P), "sayfa", len(md), "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
