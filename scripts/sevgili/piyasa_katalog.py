"""Piyasadan örnek ürünler (iç seçim kataloğu, A4 PDF): python3 scripts/sevgili/piyasa_katalog.py <indirilen görsel klasörü>
Görseller mağazalara aittir; repoya konmaz, müşteriye gösterilmez. Klasörde im/NNN ve yd/NNN dosyaları beklenir."""
import html
import json
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "boyde_labs", "sevgililer_gunu")
LOGO, FNT = os.path.join(KOK, "boyde_labs", "logo"), os.path.join(KOK, "scripts", "fonts")
BS, BG, BD, KV, AR, F3, BZ = "Baskı Sepetin", "BG Studio", "BADU CRAFT", "Hediye Kovanı", "3D Artölyemiz", "3DFigur", "3D Baskı Zamanı"
RS, MS, PD, V3, CM = "Relastory, ABD doları", "Mini Skyline", "Pinedecor, Avrupa", "3D Vinci, Gürcistan", "Cities Model, ABD"
# etiket: B doğrudan basılır, L baskı + LED, U pleksi/ahşap/cam üründür 3D baskıya uyarlanır, F yalnız fikir (tasarım satıcıya özel)
ETK = {"B": "3D baskı", "L": "3D baskı + LED", "U": "Uyarlamak gerekir", "F": "Yalnız fikir"}
S = [
 ("Fotoğraflı ışıklar", "Gezdiğim Türk mağazalarında en çok bu var. Fotoğraf yükleniyor, lamba geliyor.", [
  ("yd/000", "Kalp fotoğraf lambası", "Işık yanınca fotoğraf beliriyor", "1.245 TL", BS, "L"),
  ("im/000", "Dört fotoğraflı küp lamba", "Her yüzünde ayrı fotoğraf", "655 TL", BS, "L"),
  ("yd/001", "Fotoğraflı ay lamba", "Ay yüzeyine işlenmiş fotoğraf", "599 TL", BS, "L"),
  ("yd/003", "Işıklı şarkı plağı", "Fotoğraf, şarkı adı ve kod", "349 TL", BS, "L"),
  ("im/037", "Işıklı çift heykeli", "Fotoğraftan içi aydınlanan heykel", "Fiyat sorulur", BD, "F"),
  ("im/072", "Sonsuzluk fotoğraf lambası", "Çok Satanlar'da, 13 değerlendirme", "999,90 TL", KV, "U"),
  ("im/083", "Yağmurda şemsiye lamba", "Kalp pleksi, fotoğraflı çift", "999,90 TL", KV, "U"),
  ("im/079", "Baş harfli fotoğraf lambası", "Çok Satanlar'da", "999,90 TL", KV, "U"),
  ("im/098", "Yapboz fotoğraf çerçevesi", "Kalp yapboz ve tanışma takvimi", "42,99 $", RS, "U")]),
 ("İsim, yıldız ve masa lambaları", "Fotoğraf istemeyen, hazırlaması daha kolay ışıklar.", [
  ("im/071", "İsim yazılı lamba", "Çok Satanlar'da", "949,90 TL", KV, "U"),
  ("yd/002", "Yıldız haritası lamba", "O gecenin gökyüzü, tarih ve şehir", "374 TL", BS, "L"),
  ("im/078", "Kalp yıldız haritası", "Çok Satanlar'da", "949,90 TL", KV, "U"),
  ("yd/004", "Işıklı lale buketi", "Solmayan çiçek, vazoda isim", "849 TL", BS, "L"),
  ("yd/005", "İsimli kelebek lamba", "Kanatlar yanıyor, tabanda isim", "887 TL", BS, "L"),
  ("im/082", "LOVE yazılı lamba", "İki isim ve tarih", "949,90 TL", KV, "U"),
  ("im/095", "Kalp şehir haritası lamba", "Her şeyin başladığı yer işaretli", "29,95 $", RS, "U"),
  ("im/024", "Mantar lamba", "Trend masa lambası", "Fiyat sorulur", BD, "L"),
  ("im/014", "Spiral masa lambası", "Kişiye özel değil, dekor olarak satılıyor", "1.099 TL", BG, "L")]),
 ("İki isim ve haritalar", "Yurt dışındaki mağazalarda sık karşıma çıkan iki fikir.", [
  ("im/091", "İki yönden iki isim", "Soldan bir isim, sağdan öbürü", "27,99 $", RS, "B"),
  ("im/089", "Kutulu iki isim", "Aynı fikir, şeffaf kutu ve kalple", "27,99 $", RS, "B"),
  ("im/093", "Işıklı küre içinde isim", "Cam küre, iki yönden iki isim", "32,95 $", RS, "U"),
  ("yd/008", "Kalp biçimli şehir haritası", "Tanıştığınız mahalle, kalp kesim", "Harita aracı", MS, "B"),
  ("yd/016", "Şehir yapbozu", "Binaları kabartma, parçalar geçmeli", "Harita aracı", MS, "B"),
  ("yd/015", "İsimli, tarihli harita", "Kenarında isimler ve koordinat", "Harita aracı", MS, "B"),
  ("yd/017", "İlk evimiz anahtarlığı", "Ev biçiminde küçük harita", "Harita aracı", MS, "B"),
  ("im/097", "I ♥ U harita blokları", "Parçaların üstünde şehir haritası", "35,99 $", RS, "U"),
  ("yd/055", "Ceviz çerçeveli şehir maketi", "Gerçek bina yükseklikleri", "89 $'dan", CM, "B")]),
 ("Cebe, çantaya ve ona", "Küçük bütçe ve erkeğe hediye.", [
  ("im/070b", "Kalp tutan çift anahtarlık", "İki minik figür", "246,91 TL", BZ, "B"),
  ("yd/021", "Yapboz kalp anahtarlık", "İki yarım, iki isim", "9,99 €", PD, "U"),
  ("im/084", "Sonsuzluk anahtarlık", "İki isim sonsuzluk işaretinde", "209,90 TL", KV, "U"),
  ("im/086", "Güllü kalp anahtarlık", "İki isim arasında kalp", "209,90 TL", KV, "U"),
  ("im/085", "Tarihli çift anahtarlık", "İki adet, isim ve tarih", "319,90 TL", KV, "U"),
  ("yd/006", "İki renk isimli anahtarlık", "Listedeki en ucuz ürün", "47 TL", BS, "B"),
  ("im/023", "Mini ben çanta süsü", "Fotoğraftan minik figür", "Fiyat sorulur", BD, "B"),
  ("im/043", "Desenli kartlık", "Erkeğe, cepte taşınır", "Fiyat sorulur", BD, "F"),
  ("im/021", "İsimli oyuncu standı", "Kulaklık ve kol için", "949 TL", BG, "B")]),
 ("Çift figürleri ve anılar", "Listedeki en pahalı grup. Modelleme ve boya emeği yüksek.", [
  ("im/064", "Sevgili figürü", "Fotoğraftan karikatür çift", "8.999 TL'den", F3, "B"),
  ("im/063", "Çift figürlü kutu", "Kalp kapaklı kutu", "9.999 TL", F3, "B"),
  ("im/036", "Müzikli çift figürü", "Tabandaki kod şarkıyı açıyor", "Fiyat sorulur", BD, "F"),
  ("im/031", "Kutulu aksiyon figürü", "Onun figürü, oyuncak kutusunda", "Fiyat sorulur", BD, "B"),
  ("im/039", "Ses dalgası heykeli", "Ses kaydı ve karekod", "Fiyat sorulur", BD, "F"),
  ("im/100", "Parmak izi kalp çerçeve", "Çift kendisi yapıyor, hazır set", "34,95 $", RS, "U"),
  ("yd/022", "Öpüşen çift mumluk", "Mum yanınca gölgesi duvara düşüyor", "7,99 €", PD, "U"),
  ("im/051", "Kalp balonlu kedi", "Sevgililer Günü için hazır ürün", "Fiyat sorulur", AR, "B"),
  ("im/029", "Kişiye özel kitap desteği", "Okuyan sevgiliye", "Fiyat sorulur", BD, "B")]),
 ("Takı, kutu ve çiçek", "Kadına hediye, LED istemez.", [
  ("im/022", "İris yüzük kutusu", "Çevirince yaprak gibi açılıyor", "Fiyat sorulur", BD, "B"),
  ("yd/024", "Yivli yüzük kutusu", "Tek renk, sade, kapaklı", "15 lari", V3, "B"),
  ("im/047", "Anı kutusu", "Fotoğraf ve mektup için", "Fiyat sorulur", BD, "F"),
  ("yd/025", "Çantada takı kutusu", "Üç gözlü, kapaklı", "18 lari", V3, "B"),
  ("im/010", "Harfli, isimli takı standı", "Baş harf ve isim, küpe delikli", "999 TL", BG, "B"),
  ("im/054", "Ağaç takı standı", "Kolye ve yüzük dalları", "Fiyat sorulur", AR, "B"),
  ("im/013", "Solmayan lale", "Tek ya da set, renk seçmeli", "299 TL'den", BG, "B"),
  ("im/011", "İsimli makyaj düzenleyici", "Öne isim yazılıyor", "899 TL", BG, "B"),
  ("im/058", "Burgulu vazo", "Gerçek çiçekle verilebilir", "Fiyat sorulur", AR, "B")]),
]
ONER = [("yd/004", "İsimli çiçek, 849 TL'ye satılıyor; çiçek, sap ve vazo ayrı ayrı basılabilir."), ("yd/000", "Listedeki Türk 3D baskı lambaların en pahalısı; fotoğraf işi talebin merkezinde."),
        ("im/091", "LED istemez, 18–24 cm. Yurt dışında on kadar mağazada aynı fikri gördüm."), ("im/010", "999 TL'ye satılıyor, elektronik yok, her gün kullanılıyor."),
        ("yd/021", "Uygun fiyatlı, küçük; tek tablaya çok sayıda sığar."), ("yd/024", "İki parça ve tek renk, LED yok; evlenme teklif edeceklere.")]
SIG = {"yd/015": "object-fit:contain;background:#15233f", "yd/022": "object-fit:contain;background:#fff", "im/051": "object-fit:contain", "im/058": "object-position:50% 75%", "yd/016": "object-fit:contain;background:#15233f"}
CSS = """@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:FG;color:#231a1b;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}.fr{font-family:FR;font-weight:600;letter-spacing:-.01em}img{display:block}
.g{position:absolute;left:12mm;top:35mm;width:186mm;display:grid;grid-template-columns:repeat(3,58.6mm);gap:4.6mm 5.1mm}.c{height:79mm}.c .i{width:58.6mm;height:53mm;object-fit:cover;border-radius:2mm;background:#f3efea}
.c h3{font-size:11pt;line-height:1.15;margin-top:2mm}.c h3 span{color:#B3121F}.c p{font-size:8.6pt;line-height:1.3;color:#6a5c5d;margin-top:.7mm}.c .f{display:flex;justify-content:space-between;align-items:baseline;font-size:9.6pt;margin-top:1.2mm}.c .f b{font-weight:600}
.e{font-size:7.9pt;font-weight:600}.B{color:#1d7a46}.L{color:#a35a00}.U{color:#4b5fa8}.F{color:#B3121F}.kay{font-size:7.9pt;color:#8b7d7e;margin-top:.5mm}
.alt{position:absolute;left:12mm;right:12mm;bottom:6mm;display:flex;justify-content:space-between;align-items:center;font-size:7.8pt;color:#8b7d7e}.alt img{height:5.2mm}"""


def main():
    kay, g = sys.argv[1], "/tmp/boyde_piyasa_pdf"
    os.makedirs(g, exist_ok=True)
    e = html.escape

    def im(k):
        y = os.path.join(g, k.replace("/", "_") + ".jpg")
        if not os.path.exists(y):
            r = Image.open(os.path.join(kay, k)).convert("RGBA")
            z = Image.new("RGBA", r.size, "white")
            z.alpha_composite(r)
            r = z.convert("RGB")
            r.thumbnail((1000, 1000))
            r.save(y, quality=85)
        return y
    P, no, ad, top = [], {}, {}, sum(len(q) for _, _, q in S)

    def s(ic, st=""):
        P.append(f'<section class="s" style="{st}">{ic}</section>')

    def alt():
        return f'<div class="alt"><img src="{LOGO}/boyde_yatay_acik.svg"><span>İç kullanım: görseller satan mağazalara aittir, müşteriye gösterilmez · {len(P) + 1}</span></div>'
    n = 0
    for _, _, q in S:
        for u in q:
            n += 1
            no[u[0]], ad[u[0]] = f"P{n:02d}", u
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:50mm;object-fit:cover">' for k in ("yd/004", "im/091", "yd/000", "yd/008", "im/064", "yd/024", "im/010", "im/078", "im/022"))
    s(f'''<img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:10mm;top:13mm;height:19mm"><h1 class="fr" style="position:absolute;left:12mm;top:45mm;font-size:42pt;line-height:1.05">Piyasada<br>ne satılıyor?</h1>
      <p style="position:absolute;left:12mm;top:84mm;font-size:13pt;color:#e9cfc6;width:170mm;line-height:1.4">Sevgililer Günü için {top} hazır örnek, Türkiye ve yurt dışı. İçinden 5 ya da 6 ürün seçeceğiz.</p>
      <div style="position:absolute;left:3mm;top:112mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <p style="position:absolute;left:12mm;right:12mm;bottom:12mm;font-size:9pt;color:#c99a98;line-height:1.45">İç seçim kataloğu, 1 Ocak 2027. Görseller ve fiyatlar mağazaların kendi sayfalarından alındı.</p>''', "background:#3c0a13;color:#F8F1E8")
    for b, a, q in S:
        k = "".join(f'''<div class="c"><a href="{e(KAYNAK[u[0]])}"><img class="i" style="{SIG.get(u[0], '')}" src="{im(u[0])}"></a><h3 class="fr"><span>{no[u[0]]}</span> {e(u[1])}</h3><p>{e(u[2])}</p><div class="f"><b>{e(u[3])}</b><span class="e {u[5]}">{ETK[u[5]]}</span></div><div class="kay">{e(u[4])}</div></div>''' for u in q)
        s(f'<h2 class="fr" style="position:absolute;left:12mm;top:12mm;font-size:24pt">{e(b)}</h2><p style="position:absolute;left:12mm;top:24.5mm;font-size:10.5pt;color:#6a5c5d">{e(a)}</p><div class="g">{k}</div>{alt()}')
    o = "".join(f'''<div style="display:flex;gap:5mm;align-items:center;padding:2.6mm 0;border-top:.25mm solid #e5dcd6"><img src="{im(k)}" style="width:36mm;height:26mm;object-fit:cover;border-radius:2mm"><div><h3 class="fr" style="font-size:13.5pt"><span style="color:#B3121F">{no[k]}</span> {e(ad[k][1])}</h3><p style="font-size:10pt;line-height:1.4;color:#4b3f40;margin-top:1mm">{e(t)}</p></div></div>''' for k, t in ONER)
    s(f'''<h2 class="fr" style="position:absolute;left:12mm;top:12mm;font-size:24pt">Benim altı önerim</h2><div style="position:absolute;left:12mm;right:12mm;top:28mm">{o}</div>
      <div style="position:absolute;left:12mm;right:12mm;top:222mm;font-size:10pt;line-height:1.5"><h3 class="fr" style="font-size:13.5pt;margin-bottom:1.5mm">Etiketler ne demek?</h3>
      <p><b class="B">3D baskı</b>: yazıcıdan çıkar. <b class="L">3D baskı + LED</b>: ışık parçası almak gerekir. <b class="U">Uyarlamak gerekir</b>: satılan ürün pleksi, ahşap ya da cam; fikri 3D baskıya çeviririz. <b class="F">Yalnız fikir</b>: satıcı tasarımın kendisine özel olduğunu yazmış.</p>
      <p style="margin-top:2mm">Seçtiklerini aynen kopyalamayız, kendi çizimimizi yaparız. “Çok Satanlar” notu Hediye Kovanı'nın kendi sayfasından. “Harita aracı” hazır ürün değil, harita üreten bir site; satmadan önce lisans sayfasına bakılmalı.</p></div>{alt()}''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("FR", 600, "Fraunces-SemiBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h = os.path.join(g, "k.html")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>Piyasa örnekleri · Sevgililer Günü 2027</title><style>{ff}{CSS}</style><body>{''.join(P)}</body></html>".replace('src="/', 'src="file:///'))
    pdf = os.path.join(OUT, "piyasa_ornekleri.pdf")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, "piyasa_kaynaklari.md"), "w") as f:
        f.write("# Piyasa örnekleri: kaynak bağlantıları (1 Ocak 2027)\n\n| No | Ürün | Fiyat | Mağaza | Tür | Sayfa |\n|---|---|---|---|---|---|\n" + "".join(f"| {no[k]} | {u[1]} | {u[3]} | {u[4]} | {ETK[u[5]]} | [aç]({KAYNAK[k]}) |\n" for k, u in ad.items()))
    print(len(P), "sayfa", top, "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    W = sys.argv[1]
    KAYNAK = {f"im/{r['i']:03d}": r["u"] for r in json.load(open(os.path.join(W, "urun.json")))}
    KAYNAK |= {f"yd/{i:03d}": r[0] for i, r in enumerate(json.load(open(os.path.join(W, "yd.json"))))}
    KAYNAK["im/070b"] = KAYNAK["im/070"]
    main()
