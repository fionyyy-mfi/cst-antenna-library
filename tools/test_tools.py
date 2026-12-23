"""Jalankan: python tools/test_tools.py"""
import struct
from pathlib import Path

import numpy as np

from cst_to_s1p import baca_blob, baca_s1p, ringkas
from patch_calc import microstrip_w, patch
from patch_cp_calc import patch_cp, q_dan_r

W, L = patch(2.4, 2.2, 1.575)
assert abs(W - 49.4) < 0.2 and abs(L - 41.3) < 0.3, (W, L)
assert abs(microstrip_w(50, 2.2, 1.575) - 4.85) < 0.1

f, s = np.array([1, 2, 3], "<f4"), np.array([.1, .2, .3, .4, .5, .6], "<f4")
x, v = baca_blob(struct.pack("<Q16x", 3) + f.tobytes() + s.tobytes())
assert x.tolist() == [1, 2, 3] and np.allclose(v, [.1 + .2j, .3 + .4j, .5 + .6j])

d = Path(__file__).parent.parent / "results" / "patch_2g4"
f0, smin, bw = ringkas(*baca_s1p(d / "patch_run2.s1p"))
assert abs(f0 - 2.3964) < 1e-3 and smin < -38 and 33 < bw < 37

# Model Q dibandingkan dengan Q dari bandwidth -10 dB hasil CST (selisih < 10%)
q_cst = (1.9250 - 1) / 1.9250**0.5 * f0 * 1000 / bw
assert abs(q_dan_r(f0, 2.2, 1.575, 0.0009, 49.38, 40.98)[0] / q_cst - 1) < 0.1
cp = patch_cp(1.57542, 2.2, 1.575, 0.0009)
assert abs(cp["Lp_mm"] - 63.35) < 0.05 and abs(cp["Ct_mm"] - 3.58) < 0.05
print("OK")
