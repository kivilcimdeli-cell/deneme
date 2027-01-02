"""Ramazan Bayramı ürünleri, denetim ve çizim: python3 dene.py <klasör> <genişlik, 0 = yalnız ölçü> <örnek> <i/n> [no…]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "isimlik50"))
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("dene50", os.path.join(sys.path[0], "dene.py"))
D = importlib.util.module_from_spec(_s)
_s.loader.exec_module(D)
import bayram  # noqa: E402

D.cizim.SAHNE.update({"yesil": ("#B4C2B0", 1.0), "mavi": ("#B3C3D1", 1.0), "kum": ("#DCCBB0", 1.0)})
D.urun = lambda k: getattr(bayram, f"u{k:02d}")()
if __name__ == "__main__":
    if len(sys.argv) < 6:
        sys.argv += [str(k) for k in range(1, 31)]
    D.main()
