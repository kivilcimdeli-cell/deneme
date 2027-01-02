"""BOYDE özgün ürün kataloğu (A4 PDF). Görseller: scripts/ozgun/cek.py -> boyde_labs/ozgun/gorsel/.

Kullanım: python3 scripts/ozgun/katalog.py [görsel klasörü]   -> boyde_labs/ozgun/katalog.pdf
"""
import os
import subprocess
import sys

from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(KOK, "boyde_labs", "ozgun")
LOGO = os.path.join(KOK, "boyde_labs", "logo")
FNT = os.path.join(KOK, "scripts", "fonts")
TEL, INSTA, WEB = "0546 475 45 08", "@boydelabs", "shopier.com/boyde"

KAT = [("Yiyecek Clicker'lar", "Tıklamalı, güler yüzlü, cebe sığar.", 1, 4, "#F9D9C6"), ("Kırtasiye Clicker'ları", "Okul sırasının yıldızları.", 5, 8, "#FBE7AE"),
       ("Kedi Severlere", "Kedi hastalarına özel üçlü.", 9, 11, "#E6DAF7"), ("Fidget Oyuncaklar", "Elde çevirmelik, masada sergilemelik.", 12, 19, "#D3DEEA"),
       ("Esnek Figürler", "Kıvrılır, poz verir, bir de işe yarar.", 20, 25, "#BFE6E1"), ("Oyunlu Anahtarlıklar", "Anahtara, çantaya, hediye paketine.", 26, 31, "#F3E8D3"),
       ("Yalnız BOYDE'de", "Kendi atölyemizin beş fikri.", 32, 36, "#CFE2C8")]

# no: ad, tek cümle, fark başlığı, fark metni, [3 özellik], (detay 1 yazısı, detay 2 yazısı), ölçü, logo yeri, kişiselleştirme
U = {
 1: ("Klik Mantı", "Basınca tıklayan, buhar sepetinde oturan minik mantı.", "Kafası değişir", "Sepetin içinde standart Klik Çekirdeği var. Üst kafa çıkar, serideki başka bir kafa takılır; müşteri bir taneyle yetinmez.",
     ["Mekanik tuş hissi ve sesi", "Üç yüz: gülen, mutlu, uykulu", "Çelik halkalı anahtarlık"], ("Kafa çıkar, çekirdek içeride", "Sepetin altında BOYDE simgesi"), "37 × 37 × 32 mm", "Sepetin önü ve altı", "Sepet yazısı"),
 2: ("Ruh Hâli Mantısı", "Dört yüzlü büyük mantı: çevirin, bugünkü hâlinizi gösterin.", "Dört yüz, tek mantı", "Mutlu, uykulu, kızgın, şaşkın. Mantı sepetinde döner; turuncu ok bugünün yüzünü gösterir. Masada mini bir duygu tabelası.",
     ["Döner gövde", "Ortasına basınca tıklar", "Ofis ve sınıf masası için"], ("Dört yüz yan yana", "Döner gövde sepetten kalkar"), "48 × 48 × 44 mm", "Sepetin altı", "“BUGÜN” yerine isim"),
 3: ("Sır Makaron", "Krema katmanı üç renk, içi gizli bölmeli makaron.", "İçine not saklanır", "Üst kabuk geçmelidir, içinden küçük bir bölme çıkar: not, bozuk para ya da minik bir hediye koyun. Üst üste dizilip kule olur.",
     ["Geçmeli gizli bölme", "Üst üste dizilir", "Pastel ve çikolata renkler"], ("Gizli bölme ve not", "Makaron kulesi"), "42 × 42 × 26 mm", "Üst kabuk", "Kabuğa isim ya da harf"),
 4: ("Üç Tık Patates", "Gülen kutuda patates; öndeki üç dilim ayrı ayrı tıklar.", "Üç ayrı tuş", "Öndeki üç patatesin her biri kendi tuşuna oturur ve ayrı tıklar. Üç parmakla ritim tutulur.",
     ["Üç bağımsız tuş", "Üç kutu, üç yüz", "Dik durur, devrilmez"], ("Üç tuşun içi", "Kutunun altında simge"), "29 × 17 × 49 mm", "Kutunun altı", "Kutu rengi"),
 5: ("Depo Kalem", "Silgisi tıklayan, gövdesi uç kutusu olan tombul kalem.", "Gerçekten işe yarar", "Bilezik çekilince gövde açılır, içinde yedek 0,7 uçlar taşınır. Silgi tuşu da tıklar: oyuncak değil, kalem kutusunun parçası.",
     ["İçinde uç saklama yeri", "Silgisi tıklar", "Altıgen gövde, yuvarlanmaz"], ("Gövde açılır, uçlar içeride", "Silgi tuşunda simge"), "20 × 18 × 74 mm", "Gövde yüzü ve silgi", "Gövdeye öğrenci adı"),
 6: ("İsim Tuşları", "Klavye tuşlarından isminiz; her harf ayrı tıklar.", "İsim yazılır", "Tuşlar tek tek birbirine geçer. Müşteri adını, takımını, sınıfını yazdırır. Raf için hazır isimler, sipariş için özel isim.",
     ["Geçmeli tek harf modüller", "Türkçe harfler: Ç, Ğ, İ, Ö, Ş, Ü", "Her tuş mekanik tıklar"], ("Modüller yandan geçer", "Tuş, çekirdek ve yuva"), "Harf başına 19 × 19 × 19 mm", "Son tuş BOYDE simgesi", "Tamamen isme özel"),
 7: ("Şapkalı Civciv", "Yumurtasından çıkan civciv; kabuğun tepesi şapkası.", "Yumurta kapanır", "Kabuğun üst yarısı şapka olarak takılır ya da kapanıp civcivi saklar. Kapalı yumurtayla sürpriz hediye olur.",
     ["Başına basınca tıklar", "Çıkarılabilir kabuk şapka", "Bahar ve bayram rafı için"], ("Şapka çıkar", "Kapalı yumurta ve civciv"), "34 × 37 × 46 mm", "Kapalı yumurtanın önü", "Kabuk rengi"),
 8: ("Hamam Kapibarası", "Köpüklü hamam tasında keyif yapan kapibara.", "Aksesuarı değişir", "Başındaki aksesuar takılıp çıkar: portakal, katlı havlu ya da ördek. Üçü birlikte gelir, koleksiyon hissi verir.",
     ["Üç başlık aksesuarı", "Basınca tıklar", "Türk hamamı teması"], ("Portakal, havlu, ördek", "Bakır renkli hamam tası"), "43 × 43 × 53 mm", "Tasın önü ve altı", "Tas rengi"),
 9: ("Minder Kedisi", "Üç katlı minderde oturan kedi; kuyruğu iş görür.", "Kuyruğu kalem tutar", "Kuyruğunun ucundaki halkaya kalem ya da şarj kablosu geçer. Sevimli olduğu için alınır, işe yaradığı için masada kalır.",
     ["Kalem ve kablo tutucu", "Minder katmanları marka renginde", "Sırtına basınca tıklar"], ("Kuyrukta kalem", "Kızgın yüz seçeneği"), "42 × 52 × 58 mm", "Minderin ön yüzü", "Mindere kedinin adı"),
 10: ("Ritim Pati", "Beş yastığın beşi de ayrı tıklayan kedi patisi.", "Beş ayrı tuş", "Dört parmak ve büyük yastık birbirinden bağımsız tıklar. Parmaklar için küçük bir ritim oyunu.",
      ["Beş bağımsız tuş", "Avuç içine oturur", "İki renkli gövde"], ("Beş tuş ve çekirdekleri", "Altında büyük simge"), "44 × 46 × 21 mm", "Alt yüz", "Alt yüze isim"),
 11: ("Halka Kedi", "Eklemli, uzun kedi; kuyruğu başına kilitlenir.", "Bileklik olur", "Kuyruk ucundaki klips başın altına takılınca kedi halka olur: çantaya, kaleme, bileğe geçer.",
      ["Tek seferde eklemli basılır", "Kuyruk klipsi", "İki renk boğum"], ("Halka hâli", "Başının arkasında simge"), "Boy 124 mm", "Başının arkası", "Uzunluk ve renk dizisi"),
 12: ("Katman Topu", "Yedi halkası ayrı ayrı dönen top.", "Her halka ayrı döner", "Üst ve alt tuştan tutup çevirin; her katman kendi hızında döner, ortadaki turuncu katman markanın imzasıdır.",
      ["Yedi bağımsız halka", "Parmak oyuklu kenar", "Masada kendi durur"], ("Halkalar açık", "Üst tuşta simge"), "Ø 45 × 50 mm", "Üst ve alt tuş", "Halka renk dizisi"),
 13: ("Sürprizli Ejderha Yumurtası", "Pullu yumurta açılır, içinden bebek ejderha çıkar.", "İçinden ejderha çıkar", "Yumurta ortadan açılır; içindeki yavru ayrı bir figürdür. Hangi renk çıkacağı sürpriz: seri toplatır.",
      ["Kilit halkalı kapak", "Üç renk yavru ejderha", "Yuvasında dik durur"], ("Yavru yuvasında", "Toplanacak üç yavru"), "47 × 47 × 60 mm", "Kilit halkası", "Halkaya doğum günü adı"),
 14: ("İsim Küpü", "Durmadan katlanan sekiz küp; her yüzde bir harf.", "Katladıkça yazı değişir", "Klasik sonsuz küpün yüzlerine isim, sınıf ya da firma adı işlenir. Her katlamada başka bir yüz görünür.",
      ["Sekiz küp, sonsuz katlama", "Kabartma harfler", "Kurumsal hediyeye uygun"], ("Katlanırken", "İsme özel örnek"), "Kapalı 34 × 34 × 34 mm", "Seçilen küplerin yüzü", "Bütün harfler"),
 15: ("Duyu Küpü", "Dört ayrı doku: nokta, tırtık, dalga, petek.", "Gözü kapalı oynanır", "Her küpün dokusu farklıdır; parmak ucu hangisi olduğunu bilir. Ders ve toplantı arasında sessiz oyun.",
      ["Dört kabartma doku", "Sessiz çalışır", "Sonsuz katlama"], ("Dört doku", "Kapalı hâli"), "Kapalı 35 × 35 × 35 mm", "Bir küpün yüzü", "Doku ve renk seçimi"),
 16: ("Kirpi Küre", "İki yarısı ters dönen yumuşak uçlu dikenli küre.", "Karanlıkta parlar", "İki yarı arasındaki siyah halka döner. Fosforlu filament seçeneğiyle gece lambası kapanınca kirpi parlar.",
      ["İki yarı bağımsız döner", "Yuvarlatılmış diken uçları", "Fosforlu seçenek"], ("Açılınca BOYDE halkası", "Karanlıkta parlayan sürüm"), "Ø 51 mm", "Döner halka", "Halkaya yazı"),
 17: ("Dişli Yüzük", "Altı gezegen dişlisi birlikte dönen parmak çarkı.", "Sökülür, takılır", "Dişliler yerinden çıkar, başka renkle değişir. Çocuk hem oynar hem dişlinin nasıl çalıştığını görür.",
      ["Gerçek gezegen dişli düzeni", "Değişen renkli dişliler", "Fen dersi için de uygun"], ("Parçaları", "Ortadaki dişlide simge"), "Ø 50 × 7 mm", "Orta dişli", "Orta dişliye harf"),
 18: ("Katman Kule", "Çevirdikçe burulan on yıldız katman.", "Logomuzun oyuncağı", "Kendi işaretimizden çıktı: üst üste katmanlar, en üstte turuncu. Tepedeki tuş çevrilince kule burulur, geri açılır.",
      ["On katman, tek mil", "Her açıda başka desen", "Masa süsü gibi durur"], ("Katmanlar arası", "Üstten desen"), "54 × 48 × 43 mm", "Tepe tuşu", "Katman renkleri"),
 19: ("Usta Vites", "H kapılı mini vites kutusu; plakası sizin.", "Plakası yazılır", "Önündeki plakaya isim, şehir ya da dükkân adı yazılır; topuz üç çeşittir. Sanayi esnafı ve araba tutkunu için.",
      ["1-2-3-4-5-R kapıları", "Üç değişen topuz", "Kişiye özel plaka"], ("Üç topuz: top, kısa, altıgen", "Vites kapıları"), "42 × 35 × 64 mm", "Topuzun üstü ve taban", "Plaka yazısı"),
 20: ("Kablocu Ahtapot", "Sekiz kolu masadaki kabloları tutan ahtapot.", "Kabloları toplar", "Kollarının ucu kanca gibi kıvrılır; şarj, kulaklık, fare kablosu yerinde durur. Masanın hem süsü hem düzeni.",
      ["Sekiz kablo kancası", "Eklemli kollar", "İki boy"], ("Kablolar kancada", "Arkasında simge"), "90 × 90 × 48 mm", "Başın arkası", "Renk eşleşmesi"),
 21: ("Uzayan Ejderha", "Sırtında katman plakaları olan eklemli ejderha.", "Boyu uzatılır", "Boğumlar geçmelidir. Beşli ek paketle ejderha uzar; çocuk harçlığıyla ejderhasını büyütür.",
      ["22 eklemli boğum", "Beşli uzatma paketi", "Ele, kola dolanır"], ("Kıvrılmış uzun sürüm", "Beşli ek boğum paketi"), "Boy 190 mm", "Ek boğumların üstü", "Boy ve renk"),
 22: ("Işıldayan Aksolotl", "Dallı solungaçlı, eklemli aksolotl.", "Solungacı parlar", "Solungaçlar ve kuyruk takıp çıkarılır. Fosforlu takım karanlıkta parlar, renkli takımlar karıştırılır.",
      ["Değişen solungaç takımı", "Fosforlu seçenek", "Çelik halkalı"], ("Karanlıkta", "Solungaçlar ayrılır"), "56 × 80 × 28 mm", "Başının üstü", "Solungaç rengi"),
 23: ("Mandal Köpekbalığı", "Ağzı gerçekten ısıran eklemli köpekbalığı.", "Ağzı mandal", "Çenesi yaylı mandaldır: not kâğıdı, cips paketi, fotoğraf tutar. Buzdolabına, panoya, masaya.",
      ["Not ve paket mandalı", "Eklemli kuyruk", "Üç renk"], ("Notu ısırır", "Çene açık"), "45 × 79 × 32 mm", "Başının üstü", "Renk"),
 24: ("Cetvel Yılan", "Her boğumu 1 santim olan yılan.", "Ölçü alır", "Düz uzatınca 16 santimlik cetvel, bükünce oyuncak. Boğumlar numaralı; kalem kutusuna sığar.",
      ["Boğum aralığı 10 mm", "1'den 16'ya numaralı", "Gökkuşağı ve marka renkleri"], ("Kıvrılınca oyuncak", "Düzleşince cetvel"), "Boy 200 mm, ölçü 16 cm", "Başının üstü", "Rakam yerine isim"),
 25: ("Kalem Tepesi Ahtapot", "Mini ahtapot; anahtarlık ve kalem başlığı.", "İki işi var", "Altındaki yuva kaleme geçer, halkası çantaya. Tek ürünle iki raf: kırtasiye ve anahtarlık.",
      ["Kalem yuvası", "Dört yüz ifadesi", "Çelik halka"], ("Kalem başlığı", "Arkasında simge"), "24 × 24 × 20 mm", "Başın arkası", "Yüz ve renk"),
 26: ("Skorlu XOX", "Karoları dönen cep XOX'i, skor sürgülü.", "Skoru da tutar", "Karolar döner, altındaki iki sürgü üçe kadar skor tutar; kavga çıkmaz.",
      ["Üç yüzlü karolar", "İki skor sürgüsü", "Kaybolacak parça yok"], ("Karo dönerken", "Pembe sürüm"), "58 × 68 × 10 mm", "Boş karo ve ön kenar", "Boş yüze kendi logonuz"),
 27: ("Resimli Bulmaca", "Sayı ya da resim: kaydırmalı cep bulmacası.", "Kendi logonuz bulmaca olur", "Karolar istenirse resim olur: okul arması, firma logosu, çocuğun adı. Tanıtım hediyesi olarak atılmaz, oynanır.",
      ["4 × 4 sayı ya da 3 × 3 resim", "Sıra renkleri ipucu verir", "Karolar düşmez"], ("Logo bulmacası: karışık ve çözülmüş", "Arkada büyük simge"), "59 × 59 × 8 mm", "Arka yüz ya da karolar", "Karolara firma logosu"),
 28: ("Harfli Jiroskop", "İç içe dört halka, ortada harfiniz.", "Ortası değişir", "Orta göbeğe harf, plaka kodu ya da simge gelir. Yassı durur, üfleyince döner.",
      ["Üç eksende döner", "Harf, rakam ya da simge", "Cepte yassı"], ("Yassı ve açık hâli", "Marka sürümü"), "48 × 55 × 8 mm", "Orta göbek", "Harf ya da şehir kodu"),
 29: ("Piknik Termosu", "Bardak kapaklı klasik termosun minisi.", "İçi boş, işe yarar", "Kapağı gerçekten bardak gibi çıkar, içi saklama bölmesidir: rulo not, küçük bir sır, minik bir hediye.",
      ["Açılan bardak kapak", "İçinde gizli bölme", "Üç bantlı marka deseni"], ("Kapak çıkar, içi bölme", "Marka sürümü"), "32 × 23 × 54 mm", "Gövdenin önü", "Gövdeye dükkân adı"),
 30: ("Karışan Hayvanlar", "On iki kafa, on iki gövde: 144 karışım.", "Kafalar değişir", "Bütün kafalar bütün gövdelere uyar. Panda gövdeli tilki, tilki gövdeli panda: çocuklar takas eder.",
      ["12 hayvan", "144 kafa-gövde karışımı", "Göğüste simge"], ("Panda ile tilki değişti", "Aslan, kurbağa, tavşan"), "29 × 25 × 39 mm", "Göğüs", "Sınıf seti, renk"),
 31: ("Üç Kademe Stres", "Yumuşaktan serte üç dokulu tutamak.", "Kademesi dizilir", "Üç halka birbirine geçer; sıra ve sayı size kalır. Sadece yumuşak, ya da üç sert: herkes kendi ayarını kurar.",
      ["Üç doku: hafif, orta, sert", "Geçmeli halkalar", "Çelik halka"], ("Halkalar ayrılır", "Tabanda simge"), "Ø 27 × 69 mm", "Taban", "Halka dizilişi"),
 32: ("NOZİ", "BOYDE'nin maskotu: 3D yazıcının nozulu, hayat bulmuş.", "Bizim karakterimiz", "Logomuzdaki nozul ve üç katman figür oldu. Başına basınca tıklar. Seriye her sezon yeni bir Nozi eklenebilir.",
      ["Marka maskotu, tıklar", "Turuncu katman logodaki gibi", "Koleksiyon serisi"], ("Klik çekirdeği üstünde", "Sırtında simge"), "43 × 32 × 41 mm", "Sırt ve taban", "Kurumsal renk"),
 33: ("Şekerli Çay", "İnce belli çay; yanındaki iki şeker tıklar.", "Şekerler tuş", "Bardağın kenarındaki iki küp şeker ayrı ayrı tıklar. Turistik eşya, kafe hediyesi ve çay tiryakisi için.",
      ["İki tıklayan küp şeker", "Çay, oralet, yeşil çay renkleri", "Tabağıyla tek parça durur"], ("Bardak ve tuşlar", "Tabağın altında simge"), "44 × 44 × 41 mm", "Tabağın altı", "Tabağa kafe adı"),
 34: ("Simit Çark", "Susamlı burma simit, ortasından tutup çevrilir.", "Dönen simit", "Ortadaki tutacağı parmakla tutun, simit fırıl fırıl dönsün. Yabancı müşterinin de tek bakışta anladığı bir İstanbul hatırası.",
      ["Burma gövde, kabartma susam", "Orta tutacaklı spinner", "Açık ve koyu simit"], ("Üç parça", "Üstten"), "Ø 57 × 15 mm", "Orta tutacak", "Ortaya fırın logosu"),
 35: ("Nazar Çarkı", "Halkaları iç içe dönen nazar boncuğu.", "Göz sizi izler", "Beyaz ve mavi halkalar bağımsız döner, bebek hep ortada kalır. Araba aynasına, çantaya, yeni dükkâna.",
      ["İç içe dönen halkalar", "Ayna ve çanta askısı", "Üç mavi tonu"], ("Kapalı ve dönerken", "Önden"), "50 × 57 × 11 mm", "Alt kenar yazısı ve göz bebeği", "Kenara isim ya da dükkân adı"),
 36: ("Kasa Önü Standı", "Dört askılı, üç basamaklı satış standı.", "Rafı hazır gelir", "Üç katman basamak ve logolu pano. Clicker'lar basamağa, anahtarlıklar askıya. Kasanın yanında kendi kendini satar.",
      ["Dört askı, üç basamak", "Panoya mağaza adı yazılır", "Sökülüp düz taşınır"], ("Boş stant", "Dolu basamaklar"), "150 × 78 × 126 mm", "Pano", "Panoya mağaza logosu"),
}
SET = [("Kırtasiye seti", "Depo Kalem, İsim Tuşları, Cetvel Yılan, Kalem Tepesi Ahtapot", (5, 6, 24, 25)), ("Kedi seti", "Minder Kedisi, Ritim Pati, Halka Kedi", (9, 10, 11)),
       ("Türkiye seti", "Şekerli Çay, Simit Çark, Nazar Çarkı, Hamam Kapibarası", (33, 34, 35, 8)), ("Masa düzeni seti", "Kablocu Ahtapot, Mandal Köpekbalığı, Minder Kedisi", (20, 23, 9)),
       ("Kurumsal hediye seti", "Resimli Bulmaca, İsim Küpü, Harfli Jiroskop, Usta Vites", (27, 14, 28, 19)), ("Tık seti", "Klik Mantı, Üç Tık Patates, Şapkalı Civciv, NOZİ", (1, 4, 7, 32))]

CSS = """
@page{size:210mm 297mm;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:SG;color:#121316;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#F4F1EA}
h1,h2,h3,.ub{font-family:UB;font-weight:700;letter-spacing:-.02em}
.ust{position:absolute;left:14mm;right:14mm;top:11mm;display:flex;justify-content:space-between;align-items:center;font-size:8.6pt;color:#5d6068}
.ust b{color:#FF5A1F;letter-spacing:.14em;margin-right:2.5mm}.ust img{height:8.6mm}
.hero{position:absolute;left:0;right:0;top:25mm;height:122mm}.hero img{width:100%;height:100%;object-fit:cover;display:block}
.kod{position:absolute;left:14mm;top:32mm;background:#121316;color:#F4F1EA;font-weight:700;font-size:10pt;padding:1.7mm 3.6mm;border-radius:2mm;letter-spacing:.05em}.kod i{color:#FF5A1F;font-style:normal}
.ad{position:absolute;left:14mm;top:153mm;width:112mm}.ad h2{font-size:23pt;line-height:1.08}.ad p{font-size:11pt;line-height:1.4;color:#3a3c42;margin-top:2.6mm}
.fark{position:absolute;left:14mm;top:190mm;width:104mm;background:#121316;color:#F4F1EA;border-radius:5mm;padding:6mm 6.5mm 6.5mm}
.fark small{color:#FF5A1F;font-weight:700;letter-spacing:.13em;font-size:7.6pt}.fark h3{font-size:14pt;margin:1.6mm 0 2mm;line-height:1.15}.fark p{font-size:9.6pt;line-height:1.46;color:#dedbd3}
.oz{position:absolute;left:14mm;top:243mm;width:104mm;list-style:none}.oz li{font-size:9.8pt;padding:1.75mm 0 1.75mm 7.5mm;position:relative;border-bottom:.25mm solid #d9d3c6}
.oz li:before{content:"";position:absolute;left:0;top:2.9mm;width:4.6mm;height:1.9mm;border-radius:1mm;background:#FF5A1F}
.det{position:absolute;right:14mm;width:66mm}.det img{width:66mm;height:50mm;object-fit:cover;border-radius:4mm;display:block}.det p{font-size:8.6pt;color:#5d6068;margin-top:1.5mm}
.olcu{position:absolute;left:14mm;right:14mm;bottom:12.5mm;display:flex;gap:4mm;border-top:.35mm solid #121316;padding-top:2.6mm}
.olcu div{flex:1}.olcu small{display:block;font-size:7pt;letter-spacing:.1em;color:#8B8E94;margin-bottom:.6mm}.olcu span{font-size:9pt;font-weight:600}
.alt{position:absolute;left:14mm;right:14mm;bottom:6mm;display:flex;justify-content:space-between;font-size:7.2pt;color:#8B8E94}
.koyu{background:#121316;color:#F4F1EA}
.kat{position:absolute;right:0;height:4.6mm;border-radius:2.3mm 0 0 2.3mm}
"""


def img(g, k, j):
    return os.path.join(g, f"{k:02d}_{j}.jpg")


def sayfalar(g):
    n = [0]
    P = []

    def s(ic, sinif=""):
        n[0] += 1
        P.append(f'<section class="s {sinif}">{ic}</section>')

    def alt():
        return f'<div class="alt"><span>BOYDE LABS · Özgün Ürün Kataloğu 2027</span><span>{n[0] + 1:02d}</span></div>'
    kapak = "".join(f'<div style="position:absolute;left:{14 + (i % 3) * 61.6}mm;top:{152 + (i // 3) * 43}mm;width:58.8mm;height:40mm;border-radius:4mm;overflow:hidden"><img src="{img(g, k, j)}" style="width:100%;height:100%;object-fit:cover"></div>'
                    for i, (k, j) in enumerate(((32, 0), (1, 0), (34, 2), (30, 2), (20, 1), (35, 0))))
    kat = "".join(f'<div class="kat" style="top:{22 + i * 8}mm;width:{74 - i * 9}mm;background:{c}"></div>' for i, c in enumerate(("#FF5A1F", "#2a2c33", "#22242a", "#1b1d22")))
    s(f'''{kat}<img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:12mm;top:16mm;height:25mm">
      <p style="position:absolute;left:14mm;top:58mm;color:#FF5A1F;letter-spacing:.2em;font-size:9pt;font-weight:700">ÖZGÜN ÜRÜN KATALOĞU · 2027</p>
      <h1 style="position:absolute;left:14mm;top:66mm;font-size:44pt;line-height:1.04">Bizim<br>çizimimiz,<br>sizin <span style="color:#FF5A1F">rafınız.</span></h1>
      <p style="position:absolute;left:14mm;top:123mm;width:128mm;font-size:12pt;line-height:1.5;color:#cfccc4">36 ürün, 36 kendi tasarımımız. Her birinde bir fikir var: kalem tutan kuyruk, not saklayan makaron, cetvel olan yılan.</p>{kapak}
      <div style="position:absolute;left:14mm;right:14mm;bottom:12mm;display:flex;justify-content:space-between;font-size:10pt;color:#cfccc4"><span>Katman katman, size özel.</span><span>{TEL} · {INSTA}</span></div>''', "koyu")
    ilke = [("Klik Çekirdeği", "Bütün clicker'larda aynı standart çekirdek var. Kafalar birbirine uyar; seri büyüdükçe eski ürün de yenilenir.", (1, 1)),
            ("Üç katman", "Logomuzdaki üç katman ürünün gövdesine girer; en üstteki hep turuncu. Uzaktan bakan BOYDE olduğunu anlar.", (18, 0)),
            ("BOYDE yüzü", "Oval göz, küçük gülüş, turuncu yanak. Mantıdan ahtapota bütün karakterler aynı ailedendir.", (30, 2)),
            ("Baskıda logo", "Simge çıkartma değil, parçanın kendisi. Her üründe ayrı renkle kabartma basılır; istenirse sizin logonuz konur.", (10, 2))]
    kutu = "".join(f'<div style="position:absolute;left:{14 + (i % 2) * 93}mm;top:{78 + (i // 2) * 99}mm;width:89mm"><img src="{img(g, *q)}" style="width:89mm;height:57mm;object-fit:cover;border-radius:4mm"><h3 style="font-size:13pt;margin:3.4mm 0 1.6mm">{a}</h3><p style="font-size:9.7pt;line-height:1.47;color:#3a3c42">{b}</p></div>' for i, (a, b, q) in enumerate(ilke))
    s(f'''<div class="ust"><span><b>BOYDE TARZI</b>Ürünleri ayıran dört şey</span><img src="{LOGO}/boyde_yatay_acik.svg"></div>
      <h2 style="position:absolute;left:14mm;top:30mm;font-size:26pt;line-height:1.1;width:175mm">Önce fikir,<br>sonra ürün.</h2><p style="position:absolute;left:14mm;top:58mm;width:160mm;font-size:11pt;line-height:1.5;color:#3a3c42">Hazır model basmıyoruz. Bu katalogdaki her parça sıfırdan bizim çizimimiz; aynı dili konuşuyorlar ve yan yana durunca bir marka gibi görünüyorlar.</p>{kutu}{alt()}''')
    for b0, b1, bas in ((1, 19, "Ürünler 01–19"), (20, 36, "Ürünler 20–36")):
        kk = "".join(f'<div style="width:42.5mm"><img src="{img(g, k, 0)}" style="width:42.5mm;height:29mm;object-fit:cover;border-radius:2.6mm;display:block"><p style="font-size:7.8pt;font-weight:700;margin-top:1.2mm;line-height:1.2"><span style="color:#FF5A1F">BD-{k:02d}</span> {U[k][0]}</p><p style="font-size:7.1pt;color:#5d6068;line-height:1.25">{U[k][2]}</p></div>' for k in range(b0, b1 + 1))
        s(f'''<div class="ust"><span><b>BİR BAKIŞTA</b>{bas}</span><img src="{LOGO}/boyde_yatay_acik.svg"></div><h2 style="position:absolute;left:14mm;top:26mm;font-size:20pt">{bas}</h2>
          <div style="position:absolute;left:14mm;top:41mm;width:184mm;display:flex;flex-wrap:wrap;gap:4.6mm 4mm">{kk}</div>{alt()}''')
    for ki, (ka, ks, a, b, renk) in enumerate(KAT):
        for k in range(a, b + 1):
            ad, tek, fb, fm, oz, (d1, d2), ol, lo, ki_ = U[k]
            s(f'''<div class="ust"><span><b>{ki + 1:02d} / {len(KAT):02d}</b>{ka} · {ks}</span><img src="{LOGO}/boyde_yatay_acik.svg"></div>
              <div class="hero" style="background:{renk}"><img src="{img(g, k, 0)}"></div><div class="kod"><i>BD</i>-{k:02d}</div>
              <div class="ad"><h2>{ad}</h2><p>{tek}</p></div>
              <div class="fark"><small>FARKIMIZ</small><h3>{fb}</h3><p>{fm}</p></div>
              <ul class="oz">{"".join(f"<li>{o}</li>" for o in oz)}</ul>
              <div class="det" style="top:153mm"><img src="{img(g, k, 1)}"><p>{d1}</p></div><div class="det" style="top:212mm"><img src="{img(g, k, 2)}"><p>{d2}</p></div>
              <div class="olcu"><div><small>ÖLÇÜ</small><span>{ol}</span></div><div><small>LOGO YERİ</small><span>{lo}</span></div><div><small>KİŞİYE ÖZEL</small><span>{ki_}</span></div></div>{alt()}''')
    ss = "".join(f'<div style="position:absolute;left:14mm;top:{50 + i * 38.5}mm;width:182mm;height:35mm;background:#fff;border-radius:4mm;display:flex;align-items:center;padding:3mm;gap:2.4mm">' +
                 '<div style="width:66mm;padding:0 3mm"><h3 style="font-size:12.5pt">' + a + '</h3><p style="font-size:8.6pt;line-height:1.4;color:#5d6068;margin-top:1.4mm">' + b + '</p></div>' +
                 "".join(f'<img src="{img(g, k, 0)}" style="flex:1;min-width:0;height:29mm;object-fit:cover;border-radius:2.6mm">' for k in q) + '</div>' for i, (a, b, q) in enumerate(SET))
    s(f'''<div class="ust"><span><b>RAF SETLERİ</b>Birlikte satılan ürünler</span><img src="{LOGO}/boyde_yatay_acik.svg"></div><h2 style="position:absolute;left:14mm;top:28mm;font-size:24pt">Altı hazır set</h2>{ss}{alt()}''')
    adim = "".join(f'<div style="display:flex;gap:7mm;padding:4.6mm 0;border-top:.3mm solid #33353c;font-size:12pt"><b style="color:#FF5A1F">{i:02d}</b><span>{t}</span></div>' for i, t in
                   enumerate(("Ürün kodunu (BD-01 gibi), rengi ve adedi yazın.", "Logonuzu ya da yazılacak isimleri gönderin.", "Önce bir numune basalım, onayınızla seriye geçelim."), 1))
    kat = "".join(f'<div class="kat" style="bottom:{46 + (3 - i) * 8}mm;width:{74 - i * 0 + i * 12}mm;background:{c}"></div>' for i, c in enumerate(("#FF5A1F", "#8f8c86", "#4d4e53", "#26282e")))
    s(f'''<img src="{LOGO}/boyde_yatay_koyu.svg" style="position:absolute;left:12mm;top:16mm;height:25mm"><h1 style="position:absolute;left:14mm;top:62mm;font-size:34pt;line-height:1.08">Toptan sipariş<br>için <span style="color:#FF5A1F">yazın.</span></h1>
      <div style="position:absolute;left:14mm;top:100mm;width:150mm">{adim}</div>
      <div style="position:absolute;left:14mm;top:156mm;font-size:9pt;letter-spacing:.1em;color:#8B8E94;line-height:1">TELEFON / WHATSAPP<div style="font-family:UB;font-weight:700;color:#F4F1EA;font-size:19pt;letter-spacing:0;margin:2.6mm 0 7mm">{TEL}</div>INSTAGRAM<div style="font-family:UB;font-weight:700;color:#F4F1EA;font-size:14pt;letter-spacing:0;margin:2.6mm 0 7mm">{INSTA}</div>MAĞAZA<div style="font-family:UB;font-weight:700;color:#F4F1EA;font-size:14pt;letter-spacing:0;margin-top:2.6mm">{WEB}</div></div>{kat}
      <p style="position:absolute;left:14mm;right:14mm;bottom:13mm;font-size:8pt;line-height:1.5;color:#8B8E94">Bütün tasarımlar BOYDE LABS'e aittir. Görseller 3D tasarım çizimidir; basılan üründe renk, ölçü ve ayrıntı farklılık gösterebilir. Fosforlu ve özel renkler filament stokuna bağlıdır. Küçük parça içerir, 3 yaşından küçük çocuklar için uygun değildir.</p>''', "koyu")
    return P


def main():
    kaynak = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "gorsel")
    g = os.path.join("/tmp", "boyde_ozgun_pdf")
    os.makedirs(g, exist_ok=True)
    for f in sorted(os.listdir(kaynak)):                         # PDF için hafif kopya
        if f.endswith(".jpg"):
            Image.open(os.path.join(kaynak, f)).convert("RGB").save(os.path.join(g, f), quality=84, optimize=True)
    ff = "".join(f"@font-face{{font-family:{a};font-weight:{w};src:url(file://{FNT}/{d})}}" for a, w, d in
                 (("UB", 700, "Unbounded_700Bold.ttf"), ("SG", 400, "SpaceGrotesk_400Regular.ttf"), ("SG", 600, "SpaceGrotesk_600SemiBold.ttf"), ("SG", 700, "SpaceGrotesk_700Bold.ttf")))
    P = sayfalar(g)
    html = os.path.join(g, "katalog.html")
    with open(html, "w") as f:
        f.write(f"<!doctype html><html lang=tr><meta charset=utf-8><title>BOYDE LABS · Özgün Ürün Kataloğu 2027</title><style>{ff}{CSS}</style><body>{''.join(P)}</body></html>".replace('src="/', 'src="file:///'))
    pdf = os.path.join(OUT, "katalog.pdf")
    subprocess.run(["/opt/pw-browsers/chromium", "--headless", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + html],
                   check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    print(len(P), "sayfa", round(os.path.getsize(pdf) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
