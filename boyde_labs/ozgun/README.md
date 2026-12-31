# BOYDE özgün ürünler

Toptan kataloğundaki (2027) 31 ürün türü, MakerWorld modelleri kullanılmadan sıfırdan BOYDE tasarımı olarak yeniden
çizildi; 5 yeni ürün eklendi. Kodlar eşleşir: eski `BL-01` yerine `BD-01` … `BL-31` yerine `BD-31`; `BD-32`–`BD-36` yeni.

- **Katalog:** `katalog.pdf` (42 sayfa: kapak, BOYDE tarzı, bir bakışta, ürün başına bir sayfa, raf setleri, sipariş).
- **Görseller:** `gorsel/<no>_<0|1|2>.jpg` (0 ana çekim, 1–2 ayrıntı).
- **Modeller:** `scripts/ozgun/urunler_1.py` (01–10), `urunler_2.py` (11–25), `urunler_3.py` (26–36); araçlar `cekirdek.py`.

## Tasarım dili

- Üç katman, en üstteki turuncu (logodaki gibi); oval göz, turuncu yanak; BOYDE simgesi her üründe modelin parçası.
- Clicker'larda ortak **Klik Çekirdeği**: standart MX tipi klavye anahtarı, 14 × 14 mm yuva.

## Durum

Modeller katalog çizimidir; kapalı ağlardır ama **baskı için henüz hazırlanmadı**. 3MF'ten önce ürün ürün: geçme
payları, eklem boşlukları (0,3–0,4 mm), anahtar yuvası, duvar kalınlığı, tabla yönü, renk/nozul düzeni ve deneme baskısı.

## Yeniden üretmek

```bash
pip install bpy==5.3.1 scikit-image manifold3d uharfbuzz fonttools      # Python 3.13
python3 scripts/ozgun/cek.py boyde_labs/ozgun/gorsel 1300 18 0/1        # var olan görseli atlar; 4 süreç: 0/4 … 3/4
python3 scripts/ozgun/katalog.py
```
