"""Çekimleri üretir: python3 scripts/ozgun/cek.py <çıktı klasörü> <genişlik> <örnek> <kaçta kaçı i/n> [kod ...]"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cizim import ciz  # noqa: E402

FON = {1: "#F9D9C6", 2: "#FBE7AE", 3: "#E6DAF7", 4: "#D3DEEA", 5: "#BFE6E1", 6: "#F3E8D3", 7: "#CFE2C8"}
UZUN = (5, 29, 31, 36)
KAT = [(1, 4, 1), (5, 8, 2), (9, 11, 3), (12, 19, 4), (20, 25, 5), (26, 31, 6), (32, 36, 7)]


def kategori(n):
    return next(k for a, b, k in KAT if a <= n <= b)


def urun(n):
    m = importlib.import_module("urunler_1" if n <= 10 else "urunler_2" if n <= 25 else "urunler_3")
    return getattr(m, f"u{n:02d}")()


def main():
    cikti, W, spp, dilim, kodlar = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], [int(k) for k in sys.argv[5:]] or range(1, 37)
    i, n = map(int, dilim.split("/"))
    os.makedirs(cikti, exist_ok=True)
    isler = [(k, j) for k in kodlar for j in range(3)][i::n]
    onceki, sahneler = None, None
    for k, j in isler:
        t = time.time()
        if os.path.exists(os.path.join(cikti, f"{k:02d}_{j}.jpg")):
            continue
        try:
            if onceki != k:
                sahneler, onceki = urun(k), k
            s = dict(sahneler[j])
            P = s.pop("P")
            w = W if j == 0 else int(W * 0.7)
            H = int(w * (0.581 if j == 0 and k in UZUN else 0.66 if j == 0 else 0.8))
            if j == 0 and k in UZUN:                          # uzun ürünler: sayfa kadrajıyla aynı oran, payı geniş
                s["bosluk"] = 1.2
            ciz(P, os.path.join(cikti, f"{k:02d}_{j}.jpg"), w, H, zemin=s.pop("zemin", FON[kategori(k)]), spp=spp, is_parcacigi=max(1, 4 // n), **s)
            print(f"{k:02d}_{j} {sum(len(p.F) for p in P)} yüz {time.time() - t:.0f} s", file=sys.stderr, flush=True)
        except Exception as e:  # noqa: BLE001
            import traceback
            print(f"{k:02d}_{j} HATA {e}", traceback.format_exc().splitlines()[-3:], file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
