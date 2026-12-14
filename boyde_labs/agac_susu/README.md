# Yılbaşı ağaç süsleri: satış görselleri

İki ürün var:
- **11'li set:** her figürden bir tane.
- **3'lü paket:** aynı figürden 3 adet (11 figürün her biri için ayrı ilan). Daha önceki tekli satışın yerine geçti.

## Fotoğraflar (`gercek/`, gerçekçi çekim)

Kullanıcı (4. tur): "3D render olduğu belli, daha gerçekçi olsun." `scripts/agac_susu_gercek.py` ile çekildi.

- **Figürler:** kesik görsellerden (`kesik/`) gerçek kalınlıkta (6 mm) 3B parçaya çevrildi.
  - Kenarlarda 0,2 mm katman izi ve katman katman pah var; üst yüzde figürün kendi görseli.
  - Kırmızı bükülü ip deliğin içinden geçip düğümleniyor.
- **Sahne:**
  - Beyaz mat zemin (her BOYDE ürününde olduğu gibi; kullanıcı istedi). Kodda meşe masa seçeneği de var.
  - Çam dalları, kozalaklar, cam toplar, kraft hediye kutusu.
  - Peri ışıkları; netlik dışında yuvarlak bokeh veriyor.
- **Işık ve kamera:**
  - Soldan pencere ışığı, alan derinliği.
  - Film greni ve hafif köşe kararması.
- **Çekimler:**
  - `set_*`: 11'li set (üstten, açılı ve karışık gruplar).
  - `uclu_<figür>`: 3'lü, açılı kare.
  - `uclu_<figür>_dikey`: 3'lü, üstten 1200 × 1800.

## Satış sayfaları

- **`agac_susu_reklam.zip` (11'li set):**
  - `shopier/`: 6 görsel (1200 × 1200) ve `aciklama.txt`.
  - `trendyol/`: 4 fotoğraf (1200 × 1800, yazısız) ve `ilan.txt`.
  - `instagram/`: gönderi ve hikaye.
- **`agac_susu_uclu.zip` (3'lü paket):** her figür için `<nn>_<figür>/` klasörü.
  - `shopier/`: 3 görsel ("3'LÜ PAKET" rozetli; sonuncusu "11'li set olarak da var") ve `aciklama.txt`.
  - `trendyol/`: 2 fotoğraf ve `ilan.txt`.

**Metinler (`METINLER.md`, `scripts/agac_susu_metin.py`):** dürüst ve şeffaf (kullanıcı istedi).
- Ölçü, gram, malzeme ve eklemler kullanıcının ürün tablosundan (`urun_bilgileri.md` / `.json`): ~50 mm boy
  (halka dahil), 32–47 mm en, 5,4–6,4 mm kalınlık, 3,0–4,2 g; çam ağacında 3 kat, kardan adamda yalnız kollar oynar.
- Fotoğraflar da bu ölçülerle çekilir (figürün eni ve kalınlığı tablodan).
- Kullanıcının doğrulaması gerekenler METINLER.md'nin başında.

```bash
python3 scripts/agac_susu_kes.py          # figürler kullanıcının görsellerinden (kaynak_set*.webp)
python3 scripts/agac_susu_gercek.py       # gerçekçi çekimler (~2 saat, 4 çekirdek); tek çekim: ... uclu_yildiz
python3 scripts/agac_susu_reklam.py       # 11'li set: Shopier, Trendyol, Instagram, zip
python3 scripts/agac_susu_uclu.py         # 3'lü paketler: Shopier, Trendyol, zip
```

`foto/` eski çekimleri tutar: beyaz zemin, düz yapıştırılmış figürler (`agac_susu_masa.py`).
