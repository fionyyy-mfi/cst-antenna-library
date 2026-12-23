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
        r.tuning_cp(tiruan(*kasus))
    assert "Target tercapai" in o.getvalue() and "RHCP" in o.getvalue(), (kasus, o.getvalue())

# Array: kL harus konvergen ke resonansi 2,4 GHz, dan f0 serta kL benar-benar masuk ke macro
def array_tiruan(p, _nama):
    f0 = p.get("f0", 2.4)
    fr = f0 * 1.01 * 0.9899 / p["kL"]
    fs = [f0 * (0.8 + i * 0.0004) for i in range(1001)]
    return {"s": {"S1,1": (fs, [1 - 0.95 / (1 + 1j * 45 * (f / fr - fr / f)) for f in fs])}, "ff": [{"abs": "16"}]}


with contextlib.redirect_stdout(io.StringIO()) as o:
    r.tuning_array(array_tiruan, [("5g8", {"f0": 5.8, "h": 0.787})])
baris = o.getvalue().splitlines()
assert len(baris) == 3 and "di 2.40" in baris[1] and "gain 12.0" in baris[1] and "5.8" in baris[2], baris
isi = dict(r.ganti_param(r.baca_macro(Path(__file__).parent.parent / "macros" / "12_array_2x2.bas"), {"f0": 5.8, "kL": 1}))
assert '"f0", "5.8000"' in isi["define parameters"] and '"kL", "1.0000"' in isi["define parameters"]
print("OK")
