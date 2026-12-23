"""Jalankan: python tools/test_buat_antena.py (tidak butuh CST)"""
import contextlib
import io
import math
from pathlib import Path
from tempfile import TemporaryDirectory

import buat_antena as a
import run_cst as r
from buat_array import macro, nilai, parameter, tembaga


def menyatu(kotak):
    """Semua kotak tembaga harus tersambung lewat bidang yang bersentuhan."""
    sisa, antre = set(range(1, len(kotak))), [0]
    while antre:
        x0, x1, y0, y1 = kotak[antre.pop()]
        kena = {i for i in sisa if min(x1, kotak[i][1]) - max(x0, kotak[i][0]) > -1e-9
                and min(y1, kotak[i][3]) - max(y0, kotak[i][2]) > -1e-9}
        sisa -= kena
        antre += kena
    return not sisa


jadi = ditolak = 0
with TemporaryDirectory() as d:
    for jenis in a.JENIS:
        bk = tuple(map(int, jenis.split("x")))
        for nama, (er, tand, tebal) in a.BAHAN.items():
            for f0 in (0.433, 0.915, 1.575, 2.4, 3.5, 5.8, 10, 12):
                b, eff = a.rancang(jenis, nama, er, tand, a.tebal_saran(er, tebal, f0), f0)
                assert 0 < eff < 1 and 0.02 < b["ry"] < 0.46
                if a.periksa(jenis, b)[0]:
                    ditolak += 1
                    continue
                jadi += 1
                P = nilai(parameter(*bk, b))
                logam, celah = tembaga(*bk)
                kotak = [[eval(e, {}, P) for e in k] for _, *k in logam]
                assert all(k[0] < k[1] and k[2] < k[3] for k in kotak), (jenis, nama, f0)
                assert menyatu(kotak), (jenis, nama, f0)
                assert all(-P["Ws"] / 2 <= k[0] and k[1] <= P["Ws"] / 2 and P["ybawah"] - 1e-9 <= k[2] and k[3] <= P["yatas"] for k in kotak)
                m = Path(d) / "x.bas"
                m.write_text(macro(*bk, b, "tes"), encoding="utf-8")
                isi = "\n".join(k for _, k in r.baca_macro(m))
                assert f'.Epsilon "{er}"' in isi and f'"f0", "{f0}"' in isi and "5880" not in isi.replace("RT5880", "") 
assert jadi > 150, (jadi, ditolak)


class Prj:
    terbuka = 0

    def __init__(self):
        Prj.terbuka += 1

    def close(self):
        Prj.terbuka -= 1


def tiruan(b, geser, r_tepi):
    def sim(p, _nama):
        fr = b["f0"] * geser * b["kL"] / p["kL"]
        fs = [b["f0"] * (0.8 + i * 0.0004) for i in range(1001)]
        z = [r_tepi * math.cos(math.pi * p["ry"]) ** 2 / (1 + 1j * 40 * (f / fr - fr / f)) for f in fs]
        return {"s": {"S1,1": (fs, [(x - 50) / (x + 50) for x in z])}, "ff": [{"abs": "5"}], "prj": Prj()}
    return sim


b, _ = a.rancang("1x1", "RT5880", 2.2, 0.0009, 1.575, 2.4)
for geser, tepi in ((0.97, 220), (1.03, 220), (0.98, 130), (1.0, 420), (0.96, 330)):
    with contextlib.redirect_stdout(io.StringIO()) as o:
        _, u, _ = a.tuning(tiruan(b, geser, tepi), b, 5)
    assert u["s0"] < -12, (geser, tepi, o.getvalue())
    assert Prj.terbuka == 1, "hanya project terbaik yang boleh tetap terbuka"
    Prj.terbuka = 0
print(f"OK ({jadi} kombinasi bisa dibuat, {ditolak} ditolak dengan alasan)")
