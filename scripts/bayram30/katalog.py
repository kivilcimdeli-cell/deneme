"""BOYDE Ramazan Bayramı kataloğu (A4 PDF): python3 scripts/bayram30/katalog.py <görsel klasörü (01.jpg, 01.json …)>"""
import html
import json
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "boyde_labs", "ramazan_bayrami")
LOGO, FNT = os.path.join(KOK, "boyde_labs", "logo"), os.path.join(KOK, "scripts", "fonts")
TEL, INSTA, WEB = "0546 475 45 08", "@boydelabs", "shopier.com/boyde"
# sayfa: başlık, alt cümle, büyük ürün, {no: (ad, açıklama)}
S = [
 ("Şeker ve ikram", "Misafir kapıdan girince ilk gördüğü şey.", 1, {
  1: ("Hilal şekerlik", "Hilalin içi şekerle, ortadaki yıldız çikolatayla dolar. Ön yüzünde soyadınız yazar."), 2: ("Kubbeli şekerlik", "Kapağı kubbe, tepesindeki hilalden tutup açılır."),
  3: ("Üç gözlü ikramlık", "Arkasında cami silüeti, önünde aile adı."), 4: ("İki katlı ikramlık", "Altta şeker, üstte çikolata; hilalden taşınır."), 5: ("Kolonya ve şeker tepsisi", "Kolonya şişesinin yuvası ve şeker kâsesi bir arada.")}),
 ("Çocuklar ve harçlık", "Hepsinde çocuğun kendi adı yazar.", 6, {
  6: ("Bonbon harçlık kutusu", "Ortadan açılır, içine harçlık rulo yapılıp konur. Zarf yerine bunu verirsiniz."), 7: ("Ay dede kumbara", "Harçlıklar üstteki yarıktan içeri."),
  8: ("Şeker toplama sepeti", "Kapı kapı gezerken kimin sepeti belli olsun."), 9: ("Harçlık feneri", "Küçük fenerin içinde harçlık; ağaca ya da kapıya asılır."), 10: ("İlk orucum madalyası", "İlk orucunu tutan çocuğa, adı ve yılıyla.")}),
 ("Ramazan boyunca", "Bayrama kadar her akşam sofrada.", 11, {
  11: ("30 çekmeceli iftar takvimi", "Her iftarda bir çekmece açılır, içinden şeker ya da küçük bir not çıkar. Her yıl yeniden doldurulur."), 12: ("Yıldız hurmalık", "Çekirdekler için ortasında ayrı kap var."),
  13: ("Oruç çetelesi", "Tutulan her gün için bir yıldız takılır."), 14: ("Sofra isimlikleri", "Kalabalık iftarda herkesin yeri belli."), 15: ("Cami silüetli peçetelik", "Standart peçeteye göre, altında yazınız.")}),
 ("Işık ve süs", "Akşam olunca yanan, kapıda karşılayan.", 16, {
  16: ("Masa mahyası", "İki minare arasında ışıklı yazı. Ramazanda “Hoş geldin”, bayramda “İyi bayramlar” çerçevesi takılır."), 17: ("Yıldızlı fener", "Selçuklu yıldızı kafesinden ışık süzülür."),
  18: ("Işıklı hilal", "Aile adınız hilalin önünde durur."), 19: ("Katmanlı gece lambası", "Ay, cami ve mahalle kat kat derinlik verir."), 20: ("Hilal kapı süsü", "Çiçekli hilal, baş harfiniz ve aile adınız.")}),
 ("İş yerleri için", "Müşteriye, personele ve kasanın üstüne.", 21, {
  21: ("Logolu çikolata kutusu", "24 çikolatalık; kapağında logonuz ve bayram mesajınız. Sonra da kutu olarak kullanılır."), 22: ("Bayram tebrik plaketi", "Girişe ya da masaya, logonuzla."),
  23: ("Kasa üstü şekerlik", "Önünde logo, arkasında kartvizit yeri."), 24: ("Hediye etiketleri", "Paketlere logolu ya da isimli etiket."), 25: ("Karekodlu tebrik", "Okutan, bayram mesajınızı ya da videonuzu açar.")}),
 ("Aile ve hatıra", "Bayram bitince de evde kalır.", 26, {
  26: ("Bayram yazısı", "Ayakta duran yazı, tabanında aile adı ve yıl."), 27: ("Bayram hatırası çerçevesi", "Bayramda çekilen aile fotoğrafı için."), 28: ("Yıldız bardak altlıkları", "Altılı takım, kendi standında."),
  29: ("Bayram mıknatısları", "Fener, çay, baklava, bonbon; yanında aile adınız."), 30: ("Tespih askısı", "Dedeye, anneanneye; tabanında hitabınız.")}),
]
CSS = """@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:FG;color:#17161A;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}h1,h2,h3{font-family:OF;font-weight:800;letter-spacing:-.015em}img{display:block;object-fit:cover}
.a{position:absolute;left:12mm}.h img{width:186mm;height:103.5mm;border-radius:2.5mm}.c img{width:90.5mm;height:51.5mm;border-radius:2mm}.n{color:#0F6B56}
.c h3{font-size:12pt;line-height:1.15;margin-top:2.2mm}.c p{font-size:9pt;line-height:1.35;color:#55545a;margin-top:.8mm}.o{white-space:nowrap;color:#8b8a90;font-size:8.2pt;margin-top:.8mm}
.alt{position:absolute;left:12mm;right:12mm;bottom:6.5mm;display:flex;justify-content:space-between;align-items:center;font-size:8pt;color:#8b8a90}.alt img{height:5.4mm;object-fit:contain}"""


def main():
    kay, g, e = sys.argv[1], "/tmp/boyde_bayram30", html.escape
    os.makedirs(g, exist_ok=True)
    os.makedirs(os.path.join(OUT, "gorsel"), exist_ok=True)
    for k in range(1, 31):
        Image.open(os.path.join(kay, f"{k:02d}.jpg")).convert("RGB").save(os.path.join(OUT, "gorsel", f"{k:02d}.jpg"), quality=86, optimize=True)

    def im(k):
        return "file://" + os.path.join(OUT, "gorsel", f"{k:02d}.jpg")

    def ol(k):
        w, d, h = json.load(open(os.path.join(kay, f"{k:02d}.json")))
        if k in (10, 20, 24, 28, 29):
            return f"{w} × {h if k in (10, 20, 29) else d} mm"
        if k in (1, 4, 5, 12):
            return f"{w} × {d} mm, yükseklik {h} mm"
        return f"{w} × {h} mm, derinlik {d} mm"
    P = []

    def alt():
        return f'<div class="alt"><img src="file://{LOGO}/boyde_yatay_acik.svg"><span>{TEL} · {INSTA} · {len(P) + 1}</span></div>'
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:38mm">' for k in (1, 16, 6, 11, 2, 20, 8, 21, 26))
    P.append(f'''<section class="s" style="background:#14213F;color:#fff"><img class="a" src="file://{LOGO}/boyde_yatay_koyu.svg" style="left:9mm;top:12mm;height:19mm"><h1 class="a" style="top:44mm;font-size:47pt;line-height:1.02">Ramazan<br>Bayramı</h1>
      <p class="a" style="top:84mm;font-size:13.5pt;color:#cfd3de;width:150mm;line-height:1.4">Adınız, aileniz ya da logonuzla basılan 30 ürün.</p><p class="a" style="top:93mm;font-size:13.5pt;color:#E3B55F;font-weight:600">9–11 Mart 2027</p>
      <div class="a" style="left:3mm;top:122mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <div class="a" style="right:12mm;bottom:12mm;display:flex;justify-content:space-between;font-size:11pt;color:#cfd3de"><span>{TEL}</span><span>{INSTA}</span></div></section>''')
    md = []
    for b, a, bu, q in S:
        h = f'<div class="a h" style="top:29.5mm"><img src="{im(bu)}"><div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:2.6mm"><h3 style="font-size:16pt"><span class="n">{bu:02d}</span> {e(q[bu][0])}</h3><span class="o">{ol(bu)}</span></div><p style="font-size:10pt;color:#55545a;margin-top:1mm;width:186mm">{e(q[bu][1])}</p></div>'
        kk = "".join(f'<div class="a c" style="left:{12 + 95.5 * (i % 2)}mm;top:{150 + 67.5 * (i // 2)}mm;width:90.5mm"><img src="{im(k)}"><div style="display:flex;justify-content:space-between;align-items:baseline"><h3><span class="n">{k:02d}</span> {e(v[0])}</h3><span class="o">{ol(k).split(",")[0]}</span></div><p>{e(v[1])}</p></div>' for i, (k, v) in enumerate((k, v) for k, v in q.items() if k != bu))
        P.append(f'<section class="s"><h2 class="a" style="top:10.5mm;font-size:25pt;line-height:1">{e(b)}</h2><p class="a" style="top:21.5mm;font-size:11pt;color:#55545a">{e(a)}</p>{h}{kk}{alt()}</section>')
        md += [f"| {k:02d} | {v[0]} | {ol(k)} | {v[1]} |\n" for k, v in q.items()]
    ad = "".join(f'<div style="display:flex;gap:7mm;padding:5mm 0;border-top:.3mm solid #33415f;font-size:13pt;line-height:1.4"><b style="color:#E3B55F;font-family:OF;width:7mm">{i}</b><span>{t}</span></div>' for i, t in enumerate(("Katalogdaki numarayı yazın: 07 gibi.", "Yazılacak adı, aile adını ya da logonuzu gönderin.", "Renkleri seçin, çizimi gönderelim. Onaylayınca basarız."), 1))
    P.append(f'''<section class="s" style="background:#14213F;color:#fff"><img class="a" src="file://{LOGO}/boyde_yatay_koyu.svg" style="left:9mm;top:12mm;height:19mm"><h2 class="a" style="top:48mm;font-size:38pt;line-height:1.05">Numarayı seçin,<br>adınızı yazın.</h2><div class="a" style="top:90mm;width:160mm">{ad}</div>
      <p class="a" style="top:158mm;width:160mm;font-size:11.5pt;line-height:1.5;color:#cfd3de">Ramazan 8 Şubat 2027’de başlıyor; iftar takvimi, çetele ve mahya için erken yazın. Ölçü, renk ve yazı değişebilir.</p>
      <div class="a" style="top:188mm"><p style="font-size:10pt;color:#cfd3de">Telefon ve WhatsApp</p><h3 style="font-size:28pt;margin:1mm 0 7mm">{TEL}</h3><div style="display:flex;gap:20mm"><div><p style="font-size:10pt;color:#cfd3de">Instagram</p><h3 style="font-size:16pt;margin-top:1mm">{INSTA}</h3></div><div><p style="font-size:10pt;color:#cfd3de">Mağaza</p><h3 style="font-size:16pt;margin-top:1mm">{WEB}</h3></div></div></div>
      <p class="a" style="right:12mm;bottom:11mm;font-size:8pt;line-height:1.5;color:#8b8a90">Görseller 3D tasarım çizimidir; basılan üründe renk, ölçü ve ayrıntı farklılık gösterebilir. Şeker, çikolata, hurma, kolonya, para, peçete, kurdele, bardak, fotoğraf ve tespih ürüne dahil değildir. Açık yiyecek için kabın içine kâğıt ya da cam kâse koyun. Küçük parçalı ürünler 3 yaş altına uygun değildir. Adlar örnektir.</p></section>''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("OF", 800, "Outfit-ExtraBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h, pdf = os.path.join(g, "k.html"), os.path.join(OUT, "ramazan_bayrami_katalogu.pdf")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>BOYDE LABS · Ramazan Bayramı 2027</title><style>{ff}{CSS}</style><body>{''.join(P)}</body></html>")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, "urunler.md"), "w") as f:
        f.write("| No | Ürün | Ölçü | Açıklama |\n|---|---|---|---|\n" + "".join(sorted(md)))
    print(len(P), "sayfa", len(md), "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
