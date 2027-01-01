# Sevgililer Günü 2027

16 kişiye özel hediye (SG-01 … SG-16); hepsi sıfırdan BOYDE çizimi. Seçimin dayanağı: `arastirma.md`.

- **Katalog:** `sevgililer_gunu_katalog.pdf`; görseller `gorsel/<no>_<0|1|2>.jpg`.
- **Modeller:** `scripts/sevgili/urunler.py` (isim, tarih, renk işlev parametresidir), araçlar `kit.py`, çekim `cizim.py`.
- **Veri:** `scripts/sevgili/veri.json`; yıldızlar d3-celestial (BSD), Türkiye sınırı world-atlas / Natural Earth.
  Yıldız haritası tarih (UTC), enlem ve boylamdan hesaplanır; `ephem` ile karşılaştırıldı, fark yarım dereceden az.
- **Durum:** modeller kapalı katıdır (manifold3d) ama deneme baskısı yapılmadı. 3MF'ten önce: LED yuvası ve kablo yolu
  (01, 03, 04), gül ve lale yapraklarının kalınlığı, puzzle ve anahtarlık geçme payı, iki isimde tabana değmeyen parça
  denetimi (İ, Ö, Ü noktaları), ayakların panoya birleşimi.

```bash
pip install bpy==5.3.1 manifold3d uharfbuzz fonttools segno scipy      # Python 3.13
python3 scripts/sevgili/cek.py boyde_labs/sevgililer_gunu/gorsel 1400 26 0/1     # var olanı atlar; 4 süreç: 0/4 … 3/4
python3 scripts/sevgili/katalog.py
```

## Piyasa örnekleri (iç seçim kataloğu)

54 hazır ürün, 12 mağaza; bağlantılar `piyasa_kaynaklari.md`. PDF mağaza görselleri içerdiği için repoya konmaz
(`.gitignore`) ve müşteriye gösterilmez. Üretici: `scripts/sevgili/piyasa_katalog.py`. Seçilen ürün kopyalanmaz, yeniden çizilir.

İkinci liste (P55–P108, 54 ürün, tamamı yabancı 7 mağaza): aynı betik `yurtdisi` ile çalışır, çıktı `yurtdisi_ornekleri.pdf`
(repoya konmaz), bağlantılar `yurtdisi_kaynaklari.md`.

Dördüncü liste (Y01–Y36): ilk üç katalog beğenilmedi, yerine dört yeni yön (sürprizli mekanik, solmayan çiçek, tasarım
lamba ve vazo, ucuz küçük ürün). Her üründe bulunan satış izi yazar. Üretici `scripts/sevgili/dort_yon.py <görsel klasörü>`,
çıktı `dort_yon_ornekleri.pdf` (repoya konmaz), bağlantılar `dort_yon_kaynaklari.md`.
