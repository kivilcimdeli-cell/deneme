"""Katalog çekimleri: python3 scripts/sevgili/cek.py <klasör> <genişlik> <örnek> <i/n> [ürün no…]  (var olan görseli atlar)"""
import os
import sys
import time
import traceback

import urunler
from cizim import ciz


def main():
    cikti, W, spp, dilim = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    kod = [int(k) for k in sys.argv[5:]] or range(1, 17)
    i, n = map(int, dilim.split("/"))
    os.makedirs(cikti, exist_ok=True)
    onceki = cekim = None
    for k, j in [(k, j) for k in kod for j in range(3)][i::n]:
        yol = os.path.join(cikti, f"{k:02d}_{j}.jpg")
        if os.path.exists(yol):
            continue
        t = time.time()
        try:
            if onceki != k:
                cekim, onceki = getattr(urunler, f"u{k:02d}")(), k
            w = W if j == 0 else int(W * 0.7)
            ciz(yol=yol, W=w, H=int(w * (0.86 if j == 0 else 0.8)), spp=spp, is_parcacigi=max(1, 4 // n), **cekim[j])
            print(f"{k:02d}_{j} {time.time() - t:.0f} s", file=sys.stderr, flush=True)
        except Exception:  # noqa: BLE001
            print(f"{k:02d}_{j} HATA", traceback.format_exc()[-400:], file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
