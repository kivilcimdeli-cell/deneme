"""Piyasadan örnek ürünler (iç seçim kataloğu, A4 PDF): python3 scripts/sevgili/piyasa_katalog.py <indirilen görsel klasörü> [yurtdisi]
Görseller mağazalara aittir; repoya konmaz, müşteriye gösterilmez. Klasörde im/NNN, yd/NNN, y2/NNN, y3/NNN beklenir.
"yurtdisi" verilirse ikinci katalog (P55 ve sonrası, tamamı yabancı mağaza) üretilir."""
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
ETK = {"B": "3D baskı", "L": "3D baskı + LED", "U": "Uyarlamak gerekir", "F": "Yalnız fikir", "Z": "Zor 3D baskı"}
S1 = [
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
ONER1 = [("yd/004", "İsimli çiçek, 849 TL'ye satılıyor; çiçek, sap ve vazo ayrı ayrı basılabilir."), ("yd/000", "Listedeki Türk 3D baskı lambaların en pahalısı; fotoğraf işi talebin merkezinde."),
        ("im/091", "LED istemez, 18–24 cm. Yurt dışında on kadar mağazada aynı fikri gördüm."), ("im/010", "999 TL'ye satılıyor, elektronik yok, her gün kullanılıyor."),
        ("yd/021", "Uygun fiyatlı, küçük; tek tablaya çok sayıda sığar."), ("yd/024", "İki parça ve tek renk, LED yok; evlenme teklif edeceklere.")]
GL, PM, MF, UF = "GiftLab, ABD doları", "PhotoMoonLamp, ABD doları", "My3DFigure, ABD doları", "Urban Frames, Romanya"
S2 = [
 ("Çift figürleri", "Fotoğraftan modelleme ve çok renkli baskı ister, zahmetli grup.", [
  ("y2/036", "Çift figür anahtarlık", "Fotoğraftan iki minik figür", "29,95 $'dan", GL, "Z"),
  ("y2/211", "Şişeli çift anahtarlığı", "Figürün yanında mesaj şişesi", "29,95 $'dan", MF, "Z"),
  ("y2/221", "Kalp raflı buzdolabı figürü", "Mıknatıslı kalp rafta çift", "39,95 $'dan", MF, "Z"),
  ("y2/188", "Kabartma Sevgililer plaketi", "Kalp çerçevede kabartma çift", "29,95 $'dan", MF, "Z"),
  ("y2/183", "Cam fanusta çift", "Işıklı ahşap taban, isim yazılı", "51,95 $'dan", MF, "Z"),
  ("y2/186", "Müge çiçekli fanus", "Işıklı çiçekler arasında çift", "39,95 $'dan", MF, "Z"),
  ("y2/184", "Vitrin kutusunda çift", "Işıklı, küçük sahne", "45,95 $'dan", MF, "Z"),
  ("y2/182", "Cam küre gece lambası", "Kürenin içinde çift figürü", "49,95 $'dan", MF, "Z"),
  ("y2/201", "Oyuncak kutulu çift", "İsimli kutularıyla iki figür", "25,95 $'dan", MF, "Z")]),
 ("Romantik ışıklar", "Kalp, yıldız ve fotoğraf yine en sık görülen üçlü.", [
  ("y2/102", "Kalp biçimli ay lamba", "Fotoğraf işlenmiş, PLA baskı", "15,95 $'dan", PM, "L"),
  ("y2/126", "Kalp fotoğraf lambası", "Pleksi fotoğraf, isimli taban", "35,95 $", PM, "U"),
  ("y2/104", "Kristal kalp", "Cam içine işlenmiş fotoğraf", "85,95 $", PM, "U"),
  ("y2/053", "Çift kalp ışık kutusu", "Bir kalpte fotoğraf, birinde yazı", "75,95 $", GL, "L"),
  ("y2/100", "Kalp balonlu lamba", "Sonsuzluk işaretinde iki isim", "25,95 $", PM, "U"),
  ("y2/109", "Serçe parmak sözü", "Aynalı kalp ışık, iki isim", "25,95 $'dan", PM, "U"),
  ("y2/111", "Sokak tabelası ışığı", "İki isim aynı direkte", "29,95 $'dan", PM, "U"),
  ("y2/112", "İki burç bir arada", "Takımyıldızlarınız yan yana", "29,95 $'dan", PM, "U"),
  ("y2/153", "Yıldız projektörü", "Fotoğrafı tavana yansıtıyor", "35,95 $", PM, "U")]),
 ("İsim, harita ve tarih", "Kişiye özel ama figür kadar uğraştırmayan fikirler.", [
  ("y3/011", "Fotoğraflı iki isim", "İki yönden iki isim, yanında fotoğraf", "29,99 $", RS, "B"),
  ("y3/021", "Altın renkli iki isim", "Metalik görünüm, kutusuz", "27,99 $", RS, "B"),
  ("im/094", "Kristal içinde iki isim", "Cam blok, çevirince isim değişiyor", "29,99 $", RS, "U"),
  ("im/096", "Aynı kalbin iki yarısı", "İki şehrin haritası bir kalpte", "29,95 $", RS, "U"),
  ("im/099", "Tanıştığınız gecenin ayı", "Ay evresi, takvim ve fotoğraf", "42,99 $", RS, "U"),
  ("y2/262", "Kabartma şehir haritası", "PLA baskı, çerçeveli, duvara", "195 RON'dan", UF, "B"),
  ("y3/051", "Sapı isim olan gül", "Ahşap kesim, ayakta durur", "11,99 €", PD, "U"),
  ("y2/114", "Baş harfli ışık kutusu", "Harf, soyadı ve tarih", "29,95 $", PM, "L"),
  ("y2/052", "Neon isim lambası", "İsim ve kalp, pembe ışık", "79,95 $", GL, "U")]),
 ("Sarılan hayvanlar ve ahşap", "Çoğu düz parçalardan oluşuyor, 3D baskıya çevirmesi kolay.", [
  ("y2/090", "Sarılan ayılar yapbozu", "İki isim, ortada kırmızı kalp", "15,95 $'dan", GL, "U"),
  ("y2/091", "Kedi çifti yapbozu", "İki kedi, iki isim", "15,95 $'dan", GL, "U"),
  ("y2/097", "Tilki çifti yapbozu", "Kuyrukları kalbi sarıyor", "19,95 $'dan", GL, "U"),
  ("y2/092", "Avuç içinde kalp", "İki el, iki parçalı kalp", "15,95 $'dan", GL, "U"),
  ("y2/093", "Aşk ağacı", "Dallarda iki isim", "19,95 $'dan", GL, "U"),
  ("y3/049", "Panda çifti anahtarlık", "Yan yana gelince sarılıyorlar", "10,99 €", PD, "U"),
  ("y3/052", "İsimli aşk kutusu", "Mektup ve küçük hediye için", "19,99 €", PD, "U"),
  ("y2/160", "İki kademeli mumluk", "Birleşince kalp oluşuyor", "29,95 $", PM, "U"),
  ("y2/164", "Kedili takı ağacı", "Seramik tabanlı takı askısı", "15,95 $'dan", PM, "U")]),
 ("Müzik ve fotoğraflı anılar", "Hazır müzik modülü ya da baskılı fotoğraf gerekir.", [
  ("y2/134", "Mini plak çalar", "Kendi şarkınız, fotoğraf ve ışık", "19,95 $'dan", PM, "U"),
  ("y2/141", "Fotoğraflı müzik kutusu", "İstediğiniz şarkı ya da ses", "19,95 $", PM, "U"),
  ("y2/082", "Çalan şarkı plakası", "Fotoğraf ve kendi müziğiniz", "25,95 $", GL, "U"),
  ("y2/027", "Kaset buzdolabı mıknatısı", "Şarkı çalan karışık kaset", "19,95 $'dan", GL, "U"),
  ("y2/196", "Müzikli figür sahnesi", "Çift figürü ve mini stüdyo", "25,95 $'dan", MF, "Z"),
  ("y2/173", "Kollu fotoğraf kutusu", "Çevirdikçe fotoğraflar akıyor", "29,95 $'dan", PM, "U"),
  ("y2/063", "Bizim müzemiz", "Minik çerçevelerde fotoğraflar", "25,95 $'dan", GL, "U"),
  ("y2/072", "Katlanan foto küp", "Açıldıkça yeni fotoğraf", "15,95 $", GL, "U"),
  ("y2/080", "Fotoğraflı zekâ küpü", "Her yüzünde bir fotoğraf", "19,95 $", GL, "U")]),
 ("Çiçek, masa ve cep", "Hem kadına hem erkeğe, farklı bütçeler.", [
  ("y2/122", "Fanusta gül ve silüet", "Çiftin çizgi portresi, ışıklı", "29,95 $", PM, "U"),
  ("y2/124", "Film şeritli gül", "Güle sarılı fotoğraf şeridi", "37,95 $'dan", PM, "U"),
  ("y2/281", "Bonsai takvimi", "3D baskı, her gün masada", "50 lari", V3, "B"),
  ("y2/059", "Takvimli anahtarlık", "Özel gün kalple işaretli", "19,95 $'dan", GL, "U"),
  ("y2/041", "Bloklardan sevgili", "Blok figür, yanında fotoğraf", "39,95 $", GL, "Z"),
  ("y2/058", "Piksel çift portresi", "Küçük bloklardan duvar tablosu", "65,95 $'dan", GL, "B"),
  ("y3/001", "Devre kartı portresi", "Teknoloji seven sevgiliye", "52,99 $", RS, "U"),
  ("y3/075", "Formalı gece lambası", "İsim ve numara, futbol sevene", "34,99 €", PD, "U"),
  ("y2/010", "Yüzlü zar", "Komik, küçük hediye", "9,99 $'dan", GL, "U")]),
]
ONER2 = [("y2/090", "Düz ve kalın parçalar, LED yok, isim eklemesi kolay. 15,95 dolardan başlıyor."), ("y2/102", "Satıcı da 3D yazıcıyla, PLA'dan basıyor. Işık parçası almak gerekir."),
         ("y3/051", "İsim sapın içinde, düz basılır. Küçük bütçeye uygun."), ("y2/164", "İsim istemez, stoklu basılabilir. Dalların sağlamlığı denenmeli."),
         ("y2/063", "Minik çerçeveler basılır, fotoğraflar kâğıttan eklenir."), ("y2/281", "Satıcı 3D baskı olarak satıyor, erkeğe de gider. Çok parçalı, montaj ister.")]
SIG = {"y2/262": "object-position:88% 50%", "y3/051": "object-fit:contain;background:#fff", "y3/075": "object-position:50% 45%", "y3/011": "object-position:50% 0", "im/094": "object-position:50% 0",
       "yd/015": "object-fit:contain;background:#15233f", "yd/022": "object-fit:contain;background:#fff", "im/051": "object-fit:contain", "im/058": "object-position:50% 75%", "yd/016": "object-fit:contain;background:#15233f"}
CSS = """@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:FG;color:#231a1b;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}.fr{font-family:FR;font-weight:600;letter-spacing:-.01em}img{display:block}
.g{position:absolute;left:12mm;top:35mm;width:186mm;display:grid;grid-template-columns:repeat(3,58.6mm);gap:4.6mm 5.1mm}.c{height:79mm}.c .i{width:58.6mm;height:53mm;object-fit:cover;border-radius:2mm;background:#f3efea}
.c h3{font-size:11pt;line-height:1.15;margin-top:2mm}.c h3 span{color:#B3121F}.c p{font-size:8.6pt;line-height:1.3;color:#6a5c5d;margin-top:.7mm}.c .f{display:flex;justify-content:space-between;align-items:baseline;font-size:9.6pt;margin-top:1.2mm}.c .f b{font-weight:600}
.e{font-size:7.9pt;font-weight:600}.B{color:#1d7a46}.L{color:#a35a00}.U{color:#4b5fa8}.F{color:#B3121F}.Z{color:#7a3b8f}.kay{font-size:7.9pt;color:#8b7d7e;margin-top:.5mm}
.alt{position:absolute;left:12mm;right:12mm;bottom:6mm;display:flex;justify-content:space-between;align-items:center;font-size:7.8pt;color:#8b7d7e}.alt img{height:5.2mm}"""


def main():
    kay, g, yd = sys.argv[1], "/tmp/boyde_piyasa_pdf", "yurtdisi" in sys.argv
    S, ONER, n, cikti = (S2, ONER2, 54, "yurtdisi") if yd else (S1, ONER1, 0, "piyasa")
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
    for _, _, q in S:
        for u in q:
            n += 1
            no[u[0]], ad[u[0]] = f"P{n:02d}", u
    kap = "".join(f'<img src="{im(k)}" style="width:66mm;height:50mm;object-fit:cover">' for k in (("y2/188", "y2/090", "y2/126", "y2/122", "y2/183", "y2/104", "y2/164", "y3/011", "y2/134") if yd else
                  ("yd/004", "im/091", "yd/000", "yd/008", "im/064", "yd/024", "im/010", "im/078", "im/022")))
    bas = ("Yurt dışında<br>ne satılıyor?", f"Sevgiliye {top} hediye daha, hepsi yabancı mağazalardan. Kodlar ilk listenin devamı: P55–P{54 + top}.") if yd else (
        "Piyasada<br>ne satılıyor?", f"Sevgililer Günü için {top} hazır örnek, Türkiye ve yurt dışı. İçinden 5 ya da 6 ürün seçeceğiz.")
    not2 = "Mağazaların çoğu satış adedi yazmıyor; bunlar satışta olan ürünler, çok satanlar listesi değil. Fiyatlara kargo ve gümrük dahil değil." if yd else (
        "“Çok Satanlar” notu Hediye Kovanı'nın kendi sayfasından. “Harita aracı” hazır ürün değil, harita üreten bir site; satmadan önce lisans sayfasına bakılmalı.")
    son = '<b class="Z">Zor 3D baskı</b>: fotoğraftan modelleme ve çok renk ister.' if yd else '<b class="F">Yalnız fikir</b>: satıcı tasarımın kendisine özel olduğunu yazmış.'
    s(f'''<img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:10mm;top:13mm;height:19mm"><h1 class="fr" style="position:absolute;left:12mm;top:45mm;font-size:42pt;line-height:1.05">{bas[0]}</h1>
      <p style="position:absolute;left:12mm;top:84mm;font-size:13pt;color:#e9cfc6;width:170mm;line-height:1.4">{bas[1]}</p>
      <div style="position:absolute;left:3mm;top:112mm;width:204mm;display:grid;grid-template-columns:repeat(3,66mm);gap:3mm">{kap}</div>
      <p style="position:absolute;left:12mm;right:12mm;bottom:12mm;font-size:9pt;color:#c99a98;line-height:1.45">İç seçim kataloğu, 1 Ocak 2027. Görseller ve fiyatlar mağazaların kendi sayfalarından alındı.</p>''', "background:#3c0a13;color:#F8F1E8")
    for b, a, q in S:
        k = "".join(f'''<div class="c"><a href="{e(KAYNAK[u[0]])}"><img class="i" style="{SIG.get(u[0], '')}" src="{im(u[0])}"></a><h3 class="fr"><span>{no[u[0]]}</span> {e(u[1])}</h3><p>{e(u[2])}</p><div class="f"><b>{e(u[3])}</b><span class="e {u[5]}">{ETK[u[5]]}</span></div><div class="kay">{e(u[4])}</div></div>''' for u in q)
        s(f'<h2 class="fr" style="position:absolute;left:12mm;top:12mm;font-size:24pt">{e(b)}</h2><p style="position:absolute;left:12mm;top:24.5mm;font-size:10.5pt;color:#6a5c5d">{e(a)}</p><div class="g">{k}</div>{alt()}')
    o = "".join(f'''<div style="display:flex;gap:5mm;align-items:center;padding:2.6mm 0;border-top:.25mm solid #e5dcd6"><img src="{im(k)}" style="width:36mm;height:26mm;object-fit:cover;border-radius:2mm"><div><h3 class="fr" style="font-size:13.5pt"><span style="color:#B3121F">{no[k]}</span> {e(ad[k][1])}</h3><p style="font-size:10pt;line-height:1.4;color:#4b3f40;margin-top:1mm">{e(t)}</p></div></div>''' for k, t in ONER)
    s(f'''<h2 class="fr" style="position:absolute;left:12mm;top:12mm;font-size:24pt">Benim altı önerim</h2><div style="position:absolute;left:12mm;right:12mm;top:28mm">{o}</div>
      <div style="position:absolute;left:12mm;right:12mm;top:222mm;font-size:10pt;line-height:1.5"><h3 class="fr" style="font-size:13.5pt;margin-bottom:1.5mm">Etiketler ne demek?</h3>
      <p><b class="B">3D baskı</b>: yazıcıdan çıkar. <b class="L">3D baskı + LED</b>: ışık parçası almak gerekir. <b class="U">Uyarlamak gerekir</b>: satılan ürün pleksi, ahşap, cam ya da metal; fikri 3D baskıya çeviririz. {son}</p>
      <p style="margin-top:2mm">Seçtiklerini aynen kopyalamayız, kendi çizimimizi yaparız. {not2}</p></div>{alt()}''')
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in (("FR", 600, "Fraunces-SemiBold.ttf"), ("FG", 400, "Figtree_400Regular.ttf"), ("FG", 600, "Figtree_600SemiBold.ttf")))
    h = os.path.join(g, "k.html")
    with open(h, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>Piyasa örnekleri · Sevgililer Günü 2027</title><style>{ff}{CSS}</style><body>{''.join(P)}</body></html>".replace('src="/', 'src="file:///'))
    pdf = os.path.join(OUT, f"{cikti}_ornekleri.pdf")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + h], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    with open(os.path.join(OUT, f"{cikti}_kaynaklari.md"), "w") as f:
        f.write(f"# {'Yurt dışı' if yd else 'Piyasa'} örnekleri: kaynak bağlantıları (1 Ocak 2027)\n\n| No | Ürün | Fiyat | Mağaza | Tür | Sayfa |\n|---|---|---|---|---|---|\n" + "".join(f"| {no[k]} | {u[1]} | {u[3]} | {u[4]} | {ETK[u[5]]} | [aç]({KAYNAK[k]}) |\n" for k, u in ad.items()))
    print(len(P), "sayfa", top, "ürün", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    W = sys.argv[1]
    KAYNAK = {f"im/{r['i']:03d}": r["u"] for r in json.load(open(os.path.join(W, "urun.json")))}
    KAYNAK |= {f"yd/{i:03d}": r[0] for i, r in enumerate(json.load(open(os.path.join(W, "yd.json"))))}
    for y in ("y2", "y3"):
        if os.path.exists(os.path.join(W, y + ".json")):
            KAYNAK |= {f"{y}/{r['i']:03d}": r["u"] for r in json.load(open(os.path.join(W, y + ".json")))}
    KAYNAK["im/070b"] = KAYNAK["im/070"]
    main()
