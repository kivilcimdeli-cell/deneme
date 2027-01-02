# 50 farklı isimlik

Türk bayraklı masa isimliğinin (200 × 47 mm) alternatifleri: bayrak yerine logo, baş harf, şehir, imza; bayraksız sade
olanlar; iş gören, dönen, mesleğe özel masa isimlikleri; ofis ve ev kapısı; yaka, ekran, masa numarası, etiket, plaket.

- `isimlik_katalogu.pdf`: müşteriye verilen katalog (12 sayfa). `urunler.md`: numara, ölçü, açıklama. `gorsel/`: tek tek görseller.
- Modeller `scripts/isimlik50/urun1.py` (01–25) ve `urun2.py` (26–50). Hepsi bizim çizimimiz.
- Tek ürünü denetleme ve çizme: `python3 scripts/isimlik50/dene.py <klasör> <genişlik, 0 = yalnız ölçü> <örnek> 0/1 37`
- Katalog: `python3 scripts/isimlik50/katalog.py <çekim klasörü>`

## Baskıdan önce

Bunlar katalog çizimidir; hiçbiri henüz basılmadı. Seçilen ürünün 3MF'i hazırlanırken:

- 26, 28, 30, 37, 39: hareketli ya da sökülen parça var; boşluk payı verilip küçük bir deneme parçası basılmalı.
- 29: LED şerit, kablo yolu ve ışığı geçiren ön yüz ayrıca çizilecek.
- 40: Braille yazı ("oda 12") nokta ölçüsüyle birlikte bilen birine ya da bir görme engelliler derneğine okutulmadan satılmamalı.
- 09, 48: karekod örnekte @boydelabs sayfasına gider; basılan parça telefonla okutularak denenmeli.
- 44 zil düğmesinin, 47 ekranın, 23 telefonun ölçüsüne göre ayarlanır. 46 için mıknatıs yuvası açılacak.
