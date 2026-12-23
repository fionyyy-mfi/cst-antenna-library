"""Jalankan: python tools/test_run_cst.py (tidak butuh CST)"""
import contextlib
import io
from pathlib import Path

import run_cst as r

for m in Path(__file__).parent.parent.glob("macros/*.bas"):
    h = r.baca_macro(m)
    assert len(h) > 5 and all(k.strip() for _, k in h), m.name

assert abs(r.ar_db(1, 0)) < 1e-9                 # sirkular murni
assert abs(r.ar_db(9, 1) - 6.02) < 0.01          # amplitudo 3 banding 1


def tiruan(geser, ct_ideal, q=78):
    """Patch model cavity dua mode, pengganti CST."""
    def sim(p, _nama):
        f2 = r.F0 * 63.35 / p["Lp"] * geser / (1 + 1 / (2 * q))
        f1 = f2 * (1 + (p["Ct"] / ct_ideal) ** 2 / q)
        mode = [lambda f, x=x: 1 / (1 + 1j * q * (f / x - x / f)) for x in (f1, f2)]
        fs = [1.2 + i * 0.0008 for i in range(1001)]
        z = [mode[0](f) + mode[1](f) for f in fs]
        ff = []
        for f in (1.56, 1.565, 1.57, 1.57542, 1.58, 1.585, 1.59):
            a, b = mode[0](f), mode[1](f)
            ff.append({"monitor": f"farfield (f={f})", "rhcp": abs(a + 1j * b) ** 2, "lhcp": abs(a - 1j * b) ** 2})
        return {"s": {"S1,1": (fs, [(x - 1) / (x + 1) for x in z])}, "ff": ff}
    return sim


for kasus in ((1.0, 3.58), (1.008, 3.2), (0.992, 4.1), (1.005, 3.8)):
    with contextlib.redirect_stdout(io.StringIO()) as o:
        r.tuning_gnss(tiruan(*kasus))
    assert "Target tercapai" in o.getvalue() and "RHCP" in o.getvalue(), (kasus, o.getvalue())
print("OK")
