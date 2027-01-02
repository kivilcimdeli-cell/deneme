# Ramazan Bayramı 2027

Ramazan 8 Şubat Pazartesi başlıyor, arife 8 Mart, bayram 9–11 Mart (haber sitelerindeki Diyanet takvimi; resmî sayfa ayrıca açılmadı).

- `ramazan_bayrami_katalogu.pdf`: müşteriye verilen katalog, 30 ürün. `urunler.md`: numara, ölçü, açıklama. `gorsel/`: tek tek görseller.
- Modeller: `scripts/bayram30/bayram.py` (hepsi bizim çizimimiz). Denetim ve çizim: `python3 scripts/bayram30/dene.py <klasör> <genişlik, 0 = ölçü> <örnek> 0/1 16`
- Katalog: `python3 scripts/bayram30/katalog.py <çekim klasörü>`
- Piyasadaki Ramazan takvimleri (iç kullanım, 54 örnek): `takvim_kaynaklari.md`; PDF mağaza görselleri içerdiği için depoya girmez. Üretim: `python3 scripts/bayram30/takvim_piyasa.py <görsel klasörü>`

## Ürünleri neye göre seçtik

Satış adedi yayımlanmıyor; elimizdeki en iyi iz yorum sayısı ve sayfalarda öne çıkanlar. Kesin "en çok satan" listesi değildir.

| Görülen | Kaynak | Katalogda |
|---|---|---|
| Kapaklı hurma tabağı, yaklaşık 1.600 yorum (sayı satıcının toplamı olabilir) | [Etsy, 3D baskı Ramazan](https://www.etsy.com/market/ramadan_3d_printed_decor) | 12 |
| Ramazan geri sayım takvimi dosyası, yaklaşık 5.200 yorum (sayı satıcının toplamı olabilir) | [Etsy, 3D baskı](https://www.etsy.com/market/islamic_3d_prints) | 11, 13 |
| İsimli hilal süsü (yaklaşık 315 yorum), cami fener kutusu (yaklaşık 223) | [Etsy, 3D Ramazan süsü](https://www.etsy.com/market/3d_ramadan_decor) | 09, 17, 18, 20 |
| Işıklı "Hoş geldin Ramazan" yazıları ve sarkıtlar | [Trendyol Ramazan süsleri](https://www.trendyol.com/ramazan-susleri-y-s84583), [ışıklı süs](https://www.trendyol.com/isikli-ramazan-susu-y-s84570) | 16, 18, 19 |
| Bayramda en çok ikramlık şeker ve çikolata aranıyor | [Trendyol bayram şekeri](https://www.trendyol.com/ramazan-bayrami-sekeri-y-s287966) | 01–05, 08 |
| Harçlık zarfında çocuğun adı öne çıkıyor; isimli kumbara satılıyor | [GZT](https://www.gzt.com/gundem/bayram-harcligi-zarfi-nasil-hazirlanir-el-yapimi-kreatif-zarf-modelleri-4024880), [idefix](https://www.idefix.com/myk-hediye-ve-sanat-atolyesi-kisiye-ozel-nostaljik-radyo-gorunumlu-kumbara-cocuklar-icin-eglenceli-ve-anlamli-hediye-p-11001460) | 06, 07, 09 |
| Firmalar logolu küçük eşya ve isimli bayram çikolatası veriyor (hediye kartı satan bir firmanın yazısı, taraflı olabilir) | [Multinet](https://multinet.com.tr/blog/insan-kaynaklari/bayram-motivasyonu-calisanlariniza-ramazan-bayrami-hediyesi) | 21–25 |

Masa mahyası (16), bonbon harçlık kutusu (06) ve ilk orucum madalyası (10) bizim fikrimiz; satış izi aranmadı.

## Baskıdan önce

Hiçbiri henüz basılmadı, bunlar katalog çizimidir.

- 02, 06, 07, 11, 13, 16, 21, 23: kapak, çekmece, takılan parça ya da yuva var; boşluk payıyla küçük deneme basılmalı. 07'ye para çıkarma kapağı eklenecek.
- 16–19: LED, kablo yolu ve ışığı geçiren yüz ayrıca çizilecek.
- 11, 16, 20: ölçüsü büyük, parçalı basılabilir. 11'in baskısı uzun sürer.
- 01–05, 12, 21, 23: baskı katmanları gıda kabı değildir; açık yiyecek için kâğıt ya da cam kâse. 12 bu yüzden iç kâseyle satılmalı.
- 09, 13, 24, 29: küçük parça; 3 yaş altına verilmez. 05 şişe yuvası kolonya şişesine göre ayarlanır (örnek 50 mm çap).
- 25: karekod örnekte @boydelabs sayfasına gider, basınca telefonla denenmeli.
