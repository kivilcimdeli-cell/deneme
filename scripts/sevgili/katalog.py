"""BOYDE Sevgililer Günü kataloğu 2027 (A4 PDF): python3 scripts/sevgili/katalog.py [görsel klasörü]"""
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "boyde_labs", "sevgililer_gunu")
LOGO, FNT = os.path.join(KOK, "boyde_labs", "logo"), os.path.join(KOK, "scripts", "fonts")
TEL, INSTA, WEB = "0546 475 45 08", "@boydelabs", "shopier.com/boyde"

# no: ad, tek cümle, anlatım, bizden istenen bilgiler, ölçü, renk notu, (detay 1, detay 2)
U = {
 1: ("İsim Işığı", "Adınız yanar, oda ısınır.", "İki isim tek parça el yazısı olarak basılır, içinden sıcak beyaz ışık verir. Gündüz heykel, gece lamba. Tabanına tarihiniz yazılır.",
     "İki isim ya da tek isim, tarih", "196 × 47 × 54 mm", "Gövde beyaz, kırmızı ya da siyah", ("Gündüz, ışık kapalı", "Tek isimle kırmızı gövde")),
 2: ("İki İsim Bir Yerde", "Soldan bakınca sen, sağdan bakınca o.", "Aynı harfler bir yönden bir ismi, öbür yönden diğer ismi okutur. Fotoğraftaki tek bir parçadır; yalnız bakış açısı değişir.",
     "İki isim (harf sayısı farklıysa boşluk kalple dolar), tarih", "183 × 43 × 50 mm", "Harfler ve taban ayrı renk", ("Soldan: CEREN", "Sağdan: KEREM")),
 3: ("Işıkta Biz", "Kapalıyken beyaz kabartma, yanınca fotoğrafınız.", "Fotoğrafınız kalınlık farkıyla basılır. Işık kapalıyken belli belirsizdir; düğmeye basınca bütün ayrıntısıyla ortaya çıkar.",
     "Bir fotoğraf, iki isim", "116 × 57 × 139 mm", "Taban ceviz ya da siyah", ("Işık kapalı", "Işık açık, yakından")),
 4: ("O Gecenin Gökyüzü", "Tanıştığınız gece yıldızlar tam böyleydi.", "Verdiğiniz tarih, saat ve şehir için gökyüzü hesaplanır; yıldızlar ve takımyıldızlar gerçek yerlerine basılır. Arkadan ışıkla yıldızlar yanar.",
     "Tarih, saat, şehir, iki isim", "150 × 76 × 199 mm", "Lacivert ya da bordo", ("Yıldızlar ve takımyıldız çizgileri", "Işıksız bordo")),
 5: ("Soran Kutu", "Kapağında isimler, içinde o soru.", "Kalp kutunun içinde yüzük yuvası ve sizin cümleniz var. Evlenme teklifi, yıldönümü ya da bir kolye için.",
     "İki isim, tarih, iç cümle", "111 × 102 × 50 mm", "Bordo, kırmızı, siyah", ("Kapak açıkken", "Yüzük yuvası ve mesaj")),
 6: ("Solmayan Gül", "Yarın da açık, seneye de.", "Yaprakları üst üste saran tek bir gül, kendi tabanında durur. Tabana isim yazılır. Su istemez, solmaz.",
     "Tabana yazılacak isim", "Boy 170 mm, çap 72 mm", "Kırmızı, pudra, siyah", ("Yaprak detayı", "Pudra ve siyah gül")),
 7: ("Lale Buketi", "Beş lale, bir vazo, bir isim.", "Burgulu vazosuyla birlikte gelen beş lalelik buket. Çiçeklerin rengini siz seçersiniz; vazoda isim yazar.",
     "Vazodaki isim, çiçek renkleri", "112 × 72 × 213 mm", "Lalelerde üç renge kadar", ("Karışık üç renk", "Beyaz ve pudra, anneye")),
 8: ("Yarım Kalp", "Biri sende, biri onda.", "İki anahtarlık birbirine kilitlenince kalp tamamlanır. Her yarıda kendi harfi, birinde tarih. Çelik halkalı.",
     "İki baş harf, gün ve ay", "Birleşik 51 × 52 × 7 mm", "Her yarı ayrı renk", ("Birleşince", "Siyah ve kırmızı")),
 9: ("Bizim Şarkımız", "Okut, şarkınız çalsın.", "Kapağın üstündeki karekod şarkınızı açar, arkasındaki plakta isimleriniz yazar. Karekod bir listeye ya da videoya da gidebilir.",
     "Şarkının bağlantısı ve adı, iki isim, tarih", "198 × 44 × 130 mm", "Kapak ve plak ayrı renk", ("Plak etiketi", "Siyah kapak, kırmızı plak")),
 10: ("Aramızda", "Ayrı şehirlerde olanlar için.", "Türkiye haritasında iki şehriniz kalple işaretlenir, aradaki kuş uçuşu mesafe yazılır. Uzaktan sevenler için en doğru hediye.",
      "İki şehir, istenirse alt yazı", "210 × 56 × 136 mm", "Lacivert, bordo, siyah", ("Kalpler ve yol", "Ankara ile İzmir")),
 11: ("O Gün", "Takvimde bir gün hep işaretli.", "Her şeyin başladığı ay, o günün üstünde kalple. Masada durur; unutma bahanesi kalmaz.",
      "Gün, ay, yıl, kısa not", "128 × 65 × 148 mm", "Krem ya da siyah", ("O günün kalbi", "Siyah, gül kurusu kalp")),
 12: ("Sesin Bende", "Bir ses kaydı, elle tutulur hâlde.", "Gönderdiğiniz ses kaydının dalgası heykele dönüşür, tabandaki karekod kaydı çalar. “Seni seviyorum” demenin kalıcı yolu.",
      "Kısa ses kaydı, tabana yazılacak söz", "207 × 54 × 88 mm", "Dalga ve taban ayrı renk", ("Karekod kaydı açar", "Krem dalga, bordo taban")),
 13: ("Gece Standı", "Telefonu kalkınca mesajınız çıkar.", "Telefon, saat, kulaklık ve anahtar için tek yer. Telefon yerindeyken sade durur; eline alınca arkasındaki cümle görünür.",
      "İsim, iki satır mesaj", "216 × 117 × 114 mm", "Siyah ya da ceviz", ("Telefon kalkınca", "Ceviz rengi, krem detay")),
 14: ("Yüzük Tabağı", "Takılarının yeri belli olsun.", "Kalp biçimli derin tabak ve ortasında yüzük kulesi. İçinde ismi yazar. Komodine, lavaboya, makyaj masasına.",
      "Tabaktaki isim", "118 × 109 × 51 mm", "Pudra, krem, siyah", ("Yüzük kulesi", "Siyah ve altın")),
 15: ("10 Söz", "Bozdurulmayı bekleyen on küçük söz.", "Kutusunda on jeton: kahvaltı, masaj, film seçimi, “haklısın, konu kapandı”. Her birinin yazısını siz değiştirebilirsiniz.",
      "Kutudaki isim, istenirse 10 söz", "74 × 61 × 50 mm, jeton Ø 44 mm", "Beş renk karışık", ("On söz bir arada", "Siyah kutu")),
 16: ("Kalbi Topla", "Dokuz parça birleşince cümle okunur.", "Parçaları karışık verin, o birleştirsin. Son parça oturunca cümleniz ortaya çıkar. Teklif için de, doğum günü için de.",
      "Üç kısa kelime", "164 × 152 × 10 mm", "Kalp ve çerçeve ayrı renk", ("Dokuz parça", "Ayaklı, siyah ve gül kurusu")),
}
SIRA = [1, 3, 4, 2, 8, 9, 10, 11, 12, 6, 7, 5, 16, 15, 13, 14]
REHBER = [("Ona ne alsam bilmiyorum", "En güvenli üçlü: ışık, çiçek, takı tabağı.", (1, 6, 14)), ("Erkek arkadaşım için", "Masada, arabada, cepte kullanacağı şeyler.", (13, 8, 9)),
          ("Evlenme teklif edeceğim", "Soruyu siz sorun, cümleyi ürün kursun.", (5, 16, 4)), ("Ayrı şehirlerdeyiz", "Mesafeyi küçültmez ama güzelleştirir.", (10, 12, 8)), ("Küçük ama düşünülmüş", "Bütçeyi zorlamadan kişiye özel.", (8, 15, 14))]

CSS = """
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:FG;color:#2A1518;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#F8F1E8}
.fr{font-family:FR;font-weight:600;letter-spacing:-.015em}img{display:block}
.hero{position:absolute;left:0;top:0;width:210mm;height:158mm;object-fit:cover}
.no{position:absolute;left:14mm;top:166mm;font-size:9.5pt;color:#B3121F;font-weight:600}
.ad{position:absolute;left:14mm;top:172mm;width:106mm}.ad h2{font-size:30pt;line-height:1.05}.ad .t{font-size:12.5pt;color:#B3121F;margin-top:2.4mm;line-height:1.35}.ad .m{font-size:10.6pt;line-height:1.55;margin-top:4mm;color:#4b3538}
.d{position:absolute;left:130mm;width:66mm}.d img{width:66mm;height:47mm;object-fit:cover;border-radius:2mm}.d p{font-size:8.4pt;color:#7b6265;margin-top:1.4mm}
.b{position:absolute;left:14mm;width:106mm;top:243mm;font-size:9.4pt;line-height:1.4}.b div{display:flex;padding:2.1mm 0;border-top:.25mm solid #e0cfc4}.b b{width:31mm;color:#7b6265;font-weight:400;flex:none}.b span{font-weight:600}
.alt{position:absolute;left:14mm;right:14mm;bottom:7.5mm;display:flex;justify-content:space-between;align-items:center;font-size:7.8pt;color:#9a8083}.alt img{height:5.4mm}
.k{background:#4A0C17;color:#F8F1E8}
"""


def sayfalar(g):
    P = []

    def im(k, j):
        return os.path.join(g, f"{k:02d}_{j}.jpg")

    def s(ic, sinif=""):
        P.append(f'<section class="s {sinif}">{ic}</section>')

    def alt():
        return f'<div class="alt"><img src="{LOGO}/boyde_yatay_acik.svg"><span>Sevgililer Günü 2027 · {len(P) + 1}</span></div>'
    s(f'''<img src="{im(1, 0)}" style="position:absolute;left:0;top:96mm;width:210mm;height:181mm;object-fit:cover">
      <div style="position:absolute;left:0;top:92mm;width:210mm;height:40mm;background:linear-gradient(#140708 12%,rgba(20,7,8,0))"></div><div style="position:absolute;left:0;top:232mm;width:210mm;height:46mm;background:linear-gradient(rgba(20,7,8,0),#140708 96%)"></div>
      <img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:12mm;top:14mm;height:20mm">
      <h1 class="fr" style="position:absolute;left:14mm;top:47mm;font-size:47pt;line-height:1.02">Üstünde<br>adınız yazsın.</h1>
      <p style="position:absolute;left:14mm;top:90mm;font-size:13pt;color:#e9cfc6">16 kişiye özel Sevgililer Günü hediyesi</p>
      <div style="position:absolute;left:14mm;right:14mm;bottom:11mm;display:flex;justify-content:space-between;font-size:10.5pt;color:#e9cfc6"><span>14 Şubat 2027, Pazar</span><span>{TEL} · {INSTA}</span></div>''', "gece")
    satir = "".join(f'''<div style="display:flex;align-items:center;gap:4mm;border-top:.25mm solid #e0cfc4;padding:3.6mm 0"><div style="width:62mm"><h3 class="fr" style="font-size:14pt;line-height:1.15">{a}</h3><p style="font-size:9.4pt;color:#7b6265;margin-top:1.2mm;line-height:1.35">{b}</p></div>''' +
                    "".join(f'<div style="width:36mm"><img src="{im(k, 0)}" style="width:36mm;height:28mm;object-fit:cover;border-radius:2mm"><p style="font-size:8pt;margin-top:1mm;font-weight:600">{U[k][0]}</p></div>' for k in q) + "</div>" for a, b, q in REHBER)
    s(f'''<h2 class="fr" style="position:absolute;left:14mm;top:20mm;font-size:32pt">Kime, ne alsam?</h2><p style="position:absolute;left:14mm;top:36mm;font-size:11.5pt;color:#4b3538">Beş durum, her biri için üç öneri.</p><div style="position:absolute;left:14mm;right:14mm;top:50mm">{satir}</div>{alt()}''')
    kk = "".join(f'<div style="width:43.2mm"><img src="{im(k, 0)}" style="width:43.2mm;height:40mm;object-fit:cover;border-radius:2mm"><p class="fr" style="font-size:10.5pt;margin-top:1.8mm">{U[k][0]}</p><p style="font-size:7.8pt;color:#7b6265;line-height:1.3;margin-top:.5mm">{U[k][1]}</p></div>' for k in SIRA)
    s(f'''<h2 class="fr" style="position:absolute;left:14mm;top:20mm;font-size:32pt">Hepsi bir arada</h2><div style="position:absolute;left:14mm;width:184mm;top:44mm;display:flex;flex-wrap:wrap;gap:5mm 3mm">{kk}</div>{alt()}''')
    for k in SIRA:
        ad, tek, m, bil, ol, rn, (d1, d2) = U[k]
        s(f'''<img class="hero" src="{im(k, 0)}"><div class="no">SG-{k:02d}</div><div class="ad" style="top:173mm"><h2 class="fr">{ad}</h2><p class="t">{tek}</p><p class="m">{m}</p></div>
          <div class="d" style="top:166mm"><img src="{im(k, 1)}"><p>{d1}</p></div><div class="d" style="top:223mm"><img src="{im(k, 2)}"><p>{d2}</p></div>
          <div class="b"><div><b>Sizden gereken</b><span>{bil}</span></div><div><b>Ölçü</b><span>{ol}</span></div><div><b>Renk</b><span>{rn}</span></div></div>{alt()}''')
    ad = "".join(f'<div style="display:flex;gap:7mm;padding:5mm 0;border-top:.25mm solid #7a3a42;font-size:13pt;line-height:1.4"><span class="fr" style="color:#EBA9A4;width:8mm">{i}</span><span>{t}</span></div>' for i, t in
                 enumerate(("Ürün kodunu yazın: SG-01 gibi.", "İsim, tarih, fotoğraf ya da ses kaydını gönderin.", "Çizimini gönderelim, onaylayınca basalım."), 1))
    s(f'''<img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:12mm;top:14mm;height:20mm"><h2 class="fr" style="position:absolute;left:14mm;top:52mm;font-size:40pt;line-height:1.05">Siz ismi verin,<br>gerisi bizde.</h2>
      <div style="position:absolute;left:14mm;width:140mm;top:96mm">{ad}</div>
      <p style="position:absolute;left:14mm;top:157mm;width:150mm;font-size:11.5pt;line-height:1.5;color:#e9cfc6">14 Şubat bu yıl pazara geliyor. Her parça tek tek hazırlandığı için siparişi son haftaya bırakmayın.</p>
      <div style="position:absolute;left:14mm;top:187mm"><p style="font-size:10pt;color:#e9cfc6">Telefon ve WhatsApp</p><p class="fr" style="font-size:28pt;margin:1mm 0 6mm">{TEL}</p><div style="display:flex;gap:18mm"><div><p style="font-size:10pt;color:#e9cfc6">Instagram</p><p class="fr" style="font-size:16pt;margin-top:1mm">{INSTA}</p></div><div><p style="font-size:10pt;color:#e9cfc6">Mağaza</p><p class="fr" style="font-size:16pt;margin-top:1mm">{WEB}</p></div></div></div>
      <p style="position:absolute;left:14mm;right:14mm;bottom:12mm;font-size:8pt;line-height:1.5;color:#c99a98">Görseller 3D tasarım çizimidir; basılan üründe renk, ölçü ve ayrıntı farklılık gösterebilir. Fotoğraflardaki yüzük, takı, telefon, saat, kulaklık ve anahtar ürüne dahil değildir. İsimler ve tarihler örnektir. Küçük parça içerir, 3 yaşından küçük çocuklar için uygun değildir.</p>''', "k")
    return P


def main():
    kay = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "gorsel")
    g = "/tmp/boyde_sevgili_pdf"
    os.makedirs(g, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(os.listdir(kay)):
        if f.endswith(".jpg"):
            Image.open(os.path.join(kay, f)).convert("RGB").save(os.path.join(g, f), quality=87, optimize=True)
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("FR", 600, "Fraunces-SemiBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    P = sayfalar(g)
    h = os.path.join(g, "katalog.html")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>BOYDE LABS · Sevgililer Günü 2027</title><style>{ff}{CSS}.gece{{background:#140708;color:#F8F1E8}}</style><body>{''.join(P)}</body></html>".replace('src="/', 'src="file:///'))
    pdf = os.path.join(OUT, "sevgililer_gunu_katalog.pdf")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    print(len(P), "sayfa", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
