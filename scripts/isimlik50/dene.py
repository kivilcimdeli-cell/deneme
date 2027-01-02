"""Denetim ve hızlı çizim: python3 dene.py <çıktı klasörü> <genişlik> <örnek> <i/n> [no…]  (kat > 0 ise yalnız denetim: genişlik 0)"""
import importlib
import json
import os
import sys
import time
import traceback

import numpy as np

import ortak as O
import cizim

cizim.SAHNE.update({"gri": ("#CDD0D1", 1.0), "krem": ("#E2D9CB", 1.0), "pudra": ("#E3BFB6", 1.0), "buz": ("#B9C6CC", 1.0), "turuncu": ("#E98A5E", 1.0)})


def urun(k):
    for m in ("urun1", "urun2"):
        try:
            f = getattr(importlib.import_module(m), f"u{k:02d}", None)
        except ModuleNotFoundError:
            f = None
        if f:
            return f()
    raise KeyError(k)


def olcu(P):
    a, b = O.sinir([q for q in P if q.ad[0] != "~"])
    return [int(round(v)) for v in b - a]


def parca_say(P):
    """Basılan parçaların kaç ayrı gövde olduğu (havada kalan parça denetimi)."""
    from manifold3d import Manifold, Mesh, OpType
    M = [Manifold(Mesh(q.V.astype(np.float32), q.F.astype(np.uint32))) for q in P if q.ad[0] != "~"]
    kotu = [q.ad for q, m in zip([q for q in P if q.ad[0] != "~"], M) if m.is_empty()]
    return [round(x.volume() / 1000, 1) for x in Manifold.batch_boolean(M, OpType.Add).decompose()], kotu


def main():
    cikti, W, spp, dl = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    i, n = map(int, dl.split("/"))
    os.makedirs(cikti, exist_ok=True)
    for k in ([int(x) for x in sys.argv[5:]] or list(range(1, 51)))[i::n]:
        yol, t = os.path.join(cikti, f"{k:02d}.jpg"), time.time()
        if W and os.path.exists(yol):
            continue
        try:
            d = urun(k)
            o = olcu(d.pop("olcu", None) or d["P"])
            json.dump(o, open(os.path.join(cikti, f"{k:02d}.json"), "w"))
            if not W:
                print(f"{k:02d}", o, *parca_say(d["P"]), flush=True)
                continue
            d.setdefault("sahne", "gri")
            d.setdefault("bosluk", 1.22)
            cizim.ciz(yol=yol, W=W, H=int(W * 0.57), spp=spp, is_parcacigi=max(1, 4 // n), **d)
            print(f"{k:02d} {time.time() - t:.0f} s", o, file=sys.stderr, flush=True)
        except Exception:  # noqa: BLE001
            print(f"{k:02d} HATA", traceback.format_exc()[-700:], file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
