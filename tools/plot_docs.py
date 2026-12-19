"""Buat gambar di docs/. Jalankan dari root repo: python tools/plot_docs.py"""
import re
from math import exp
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from cst_to_s1p import baca_s1p
from wire_nec import DIPOLE, YAGI, nec

INK, INK2, GRID, BIRU, ORANYE = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.edgecolor": "#c2c2c2", "grid.color": GRID, "axes.axisbelow": True})

# S11 patch, hasil CST
fig, ax = plt.subplots(figsize=(7.5, 4.4))
for run, warna in ((1, ORANYE), (2, BIRU)):
    f, s = baca_s1p(f"results/patch_2g4/patch_run{run}.s1p")
    db = 20 * np.log10(np.abs(s))
    k = db.argmin()
    ax.plot(f, db, color=warna, lw=2, label=f"Iterasi {run}: {f[k]:.3f} GHz, {db[k]:.1f} dB")
ax.axhline(-10, color=INK2, lw=1, ls="--")
ax.text(1.81, -11.6, "-10 dB", color=INK2, va="top")
ax.grid(lw=.6)
ax.spines[["top", "right"]].set_visible(False)
ax.set(xlim=(1.8, 3), ylim=(-42, 1), xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
ax.set_title("Patch 2,4 GHz: S11 sebelum dan sesudah tuning (CST)", loc="left")
ax.legend(frameon=False, loc="lower right")
fig.savefig("docs/s11_patch.png", dpi=150, bbox_inches="tight")

# pola azimuth dipole dan Yagi, NEC2
fig, ax = plt.subplots(figsize=(5.4, 5.4), subplot_kw={"projection": "polar"})
phi = np.radians(np.arange(0, 361, 5))
for nama, el, warna in (("Dipole", DIPOLE, ORANYE), ("Yagi 3 elemen", YAGI, BIRU)):
    g = nec(el, 921)[1][45]
    ax.plot(phi, np.maximum(np.append(g, g[0]), -20), color=warna, lw=2, label=f"{nama}, maks {g.max():.1f} dBi")
ax.set_rlim(-20, 10)
ax.set_rticks([-10, 0, 10])
ax.set_title("Gain bidang azimuth, 921 MHz (NEC2, dBi)", pad=18)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.06), ncols=2)
fig.savefig("docs/pola_921.png", dpi=150, bbox_inches="tight")


# geometri dibaca langsung dari macro, supaya gambar tidak beda dengan isinya
def isi(nama):
    t = Path("macros", nama).read_text().replace('""', '"')
    par = {}
    for k, v in re.findall(r'MakeSureParameterExists "(\w+)", "([^"]+)"', t):
        par[k] = eval(v, {"exp": exp, "__builtins__": {}}, par)
    return t, lambda e: eval(e, {"exp": exp, "__builtins__": {}}, par)


fig, axs = plt.subplots(1, 3, figsize=(13, 4), width_ratios=[1, 2.6, 1])
for ax, nama, judul in ((axs[0], "01_patch_2g4_inset.bas", "01 Patch"),
                        (axs[1], "02_patch_array_1x4_2g4.bas", "02 Array 1x4")):
    t, ev = isi(nama)
    for n, m, x0, x1, y0, y1 in re.findall(
            r'\.Name "(\w+)".*?\.Material "([^"]+)".*?\.Xrange "([^"]+)", "([^"]+)".*?\.Yrange "([^"]+)", "([^"]+)"',
            "".join(b for b in re.findall(r"With Brick.*?End With", t, re.S)), re.S):
        warna = "#cce3fd" if n in ("Ground", "Substrate") or m == "Vacuum" else BIRU
        ax.add_patch(plt.Rectangle((ev(x0), ev(y0)), ev(x1) - ev(x0), ev(y1) - ev(y0), color=warna, lw=0))
    ax.set_title(judul + " (tampak atas)", loc="left")
t, ev = isi("05_vivaldi_antipodal_uwb.bas")
W, T = ev("W"), ev("Lf+Lt")
axs[2].add_patch(plt.Rectangle((-W / 2, 0), W, T, color="#cce3fd", lw=0))
for blok, warna, lab in zip(re.findall(r"With Extrude.*?End With", t, re.S), (BIRU, ORANYE), ("atas", "bawah")):
    p = [(ev(a), ev(b)) for a, b in re.findall(r'\.(?:Point|LineTo) "([^"]+)", "([^"]+)"', blok)]
    axs[2].add_patch(plt.Polygon(p, color=warna, alpha=.85, lw=0, label=lab))
axs[2].legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.14), ncols=2)
axs[2].set_title("05 Vivaldi antipodal", loc="left")
for ax in axs:
    ax.autoscale_view()
    ax.set_aspect("equal")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("mm")
fig.savefig("docs/geometri.png", dpi=150, bbox_inches="tight")
