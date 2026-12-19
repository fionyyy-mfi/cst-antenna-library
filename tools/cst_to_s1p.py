"""Ambil S1,1 dari project CST yang sudah disimulasi, tanpa membuka CST.

Contoh: python cst_to_s1p.py "Project/Result/Storage.sdb" keluaran
Menghasilkan keluaran_run1.s1p, keluaran_run2.s1p, ... (satu file per Run ID)

shortcut: format Storage.sdb tidak didokumentasikan CST dan baru dicek di CST 2025
dengan 1 port; untuk versi lain pakai menu ekspor Touchstone bawaan CST.
"""
import sqlite3
import struct
import sys
from pathlib import Path

import numpy as np


def baca_blob(blob):
    n, = struct.unpack_from("<Q", blob)
    if len(blob) != 24 + 12 * n:
        raise ValueError("format blob tidak dikenal")
    a = np.frombuffer(blob, "<f4", offset=24)
    return a[:n].astype(float), a[n::2].astype(float) + 1j * a[n + 1::2]


def baca_s11(sdb):
    """-> {run_id: (f_GHz, S11 kompleks)}"""
    db = sqlite3.connect(Path(sdb).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        q = ("SELECT h.choice, d.bData FROM SigHeader h JOIN SigData4 d USING (sig_id) "
             "WHERE h.name = 'cS1(1)1(1).sig' AND h.choice > 0 ORDER BY h.choice")
        return {run: baca_blob(b) for run, b in db.execute(q)}
    finally:
        db.close()


def tulis_s1p(path, f, s, z0=50):
    with open(path, "w") as o:
        o.write(f"! S11 dari CST; kalau normalisasi 50 ohm dimatikan, acuannya impedansi port\n# GHz S RI R {z0}\n")
        o.writelines(f"{x:.6f} {v.real:.8f} {v.imag:.8f}\n" for x, v in zip(f, s))


def baca_s1p(path):
    """Pembaca minimal untuk file buatan skrip ini (GHz, RI)."""
    d = np.loadtxt(path, comments=("!", "#"))
    return d[:, 0], d[:, 1] + 1j * d[:, 2]


def ringkas(f, s):
    db = 20 * np.log10(np.abs(s))
    k = int(db.argmin())
    a = b = k
    if db[k] < -10:
        while a > 0 and db[a - 1] < -10:
            a -= 1
        while b < len(f) - 1 and db[b + 1] < -10:
            b += 1
    return f[k], db[k], (f[b] - f[a]) * 1000


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    hasil = baca_s11(sys.argv[1])
    if not hasil:
        sys.exit("Tidak ada S1,1 tersimpan. Jalankan simulasinya dulu.")
    for run, (f, s) in hasil.items():
        tulis_s1p(f"{sys.argv[2]}_run{run}.s1p", f, s)
        print("run %d: %.4f GHz, S11 %.1f dB, BW -10 dB %.1f MHz" % (run, *ringkas(f, s)))
