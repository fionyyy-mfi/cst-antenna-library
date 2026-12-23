"""Gambar hasil run_cst.py ke docs/. Jalankan dari root repo: python tools/plot_cst.py"""
import csv
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from run_cst import ar_db

BIRU, ORANYE, ABU = "#257de0", "#f47230", "#666666"


def s_db(path):
    d = np.loadtxt(path, comments="!")
    return d[:, 0], 20 * np.log10(np.hypot(d[:, 1], d[:, 2]))


def pita(f, db):
    """Pita -10 dB yang memuat S11 minimum -> (f_min, S11 min, f_bawah, f_atas)"""
    k = a = b = int(db.argmin())
    while a > 0 and db[a - 1] < -10:
        a -= 1
    while b < len(f) - 1 and db[b + 1] < -10:
        b += 1
    return f[k], db[k], f[a], f[b]


def rapikan(ax, **kw):
    ax.grid(lw=.6, color="#e7e7e7")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set(**kw)


if __name__ == "__main__":
    G = "results/06_patch_gnss_cp_1g575/06_run"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    for run, warna, lab in ((1, ORANYE, "Hitungan awal, Lp 63,35 mm"), (5, BIRU, "Setelah tuning, Lp 61,88 mm")):
        f, db = s_db(f"{G}{run}_S1_1.txt")
        a1.plot(f, db, color=warna, lw=2, label=lab)
        print(f"GNSS run {run}", pita(f, db), "S11 L1", db[abs(f - 1.57542).argmin()])
        b = list(csv.DictReader(open(f"{G}{run}_farfield.csv"), delimiter=";"))
        x = [float(re.search(r"f=([\d.]+)", r["monitor"])[1]) for r in b]
        ar = [ar_db(float(r["rhcp"]), float(r["lhcp"])) for r in b]
        a2.plot(x, ar, "o-", color=warna, lw=2, label=lab)
        print("  AR", dict(zip(x, np.round(ar, 2))), "gain dBic", [round(10 * np.log10(float(r["rhcp"])), 2) for r in b])
    a1.axhline(-10, color=ABU, lw=1, ls="--")
    a2.axhline(3, color=ABU, lw=1, ls="--")
    for ax in (a1, a2):
        ax.axvline(1.57542, color=ABU, lw=1, ls=":")
    rapikan(a1, xlim=(1.5, 1.65), xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
    rapikan(a2, ylim=(0, 25), xlabel="Frekuensi (GHz)", ylabel="Axial ratio arah tegak lurus (dB)")
    a1.set_title("Garis titik: GPS L1, 1,57542 GHz", loc="left", fontsize=10)
    a2.set_title("Garis putus: batas 3 dB", loc="left", fontsize=10)
    a2.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("docs/gnss_cp.png", dpi=150)

    fig, axs = plt.subplots(1, 3, figsize=(14, 4))
    A = "results/02_patch_array_1x4_2g4/02_run1_"
    for (i, j), warna, lab in (((1, 1), BIRU, "S11"), ((2, 2), "#0b8f6a", "S22"), ((2, 1), ORANYE, "S21, kopling")):
        f, db = s_db(f"{A}S{i}_{j}.txt")
        axs[0].plot(f, db, color=warna, lw=2, label=lab)
        print("array", i, j, pita(f, db), "maks", db.max(), "2,4 GHz", db[abs(f - 2.4).argmin()])
    rapikan(axs[0], xlim=(2.2, 2.6), xlabel="Frekuensi (GHz)", ylabel="dB")
    axs[0].legend(frameon=False)
    axs[0].set_title("02 Array 1x4", loc="left")
    for ax, nama, judul in ((axs[1], "05_vivaldi_antipodal_uwb/05", "05 Vivaldi"), (axs[2], "07_helix_aksial/07", "07 Helical")):
        f, db = s_db(f"results/{nama}_run1_S1_1.txt")
        ax.plot(f, db, color=BIRU, lw=2)
        ax.axhline(-10, color=ABU, lw=1, ls="--")
        rapikan(ax, xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
        ax.set_title(judul, loc="left")
        print(judul, pita(f, db), "437 MHz", db[abs(f - .437).argmin()])
    fig.tight_layout()
    fig.savefig("docs/s11_cst.png", dpi=150)

    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(14, 4))
    P = "results/09_patch_sband_cp_2g245/09_run2"
    f, db = s_db(f"{P}_S1_1.txt")
    a1.plot(f, db, color=BIRU, lw=2)
    print("S-band", pita(f, db), "2,245 GHz", db[abs(f - 2.245).argmin()])
    b = list(csv.DictReader(open(f"{P}_farfield.csv"), delimiter=";"))
    x = [float(re.search(r"f=([\d.]+)", r["monitor"])[1]) for r in b]
    ar = [ar_db(float(r["rhcp"]), float(r["lhcp"])) for r in b]
    a2.plot(x, ar, "o-", color=BIRU, lw=2)
    print("  AR", dict(zip(x, np.round(ar, 2))), "gain dBic", [round(10 * np.log10(float(r["rhcp"])), 2) for r in b])
    f, db = s_db("results/10_horn_konik_ku/10_run1_S1_1.txt")
    a3.plot(f, db, color=BIRU, lw=2)
    print("horn", pita(f, db), "maks", db.max())
    rapikan(a1, xlim=(2.1, 2.4), xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
    rapikan(a2, ylim=(0, 11), xlabel="Frekuensi (GHz)", ylabel="Axial ratio (dB)")
    rapikan(a3, xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
    a1.axhline(-10, color=ABU, lw=1, ls="--")
    a2.axhline(3, color=ABU, lw=1, ls="--")
    for ax in (a1, a2):
        ax.axvspan(2.2, 2.29, color=ORANYE, alpha=.12, lw=0)
    a1.set_title("09 Patch S-band (arsiran: 2,2 sampai 2,29 GHz)", loc="left", fontsize=10)
    a2.set_title("09 Patch S-band, arah tegak lurus", loc="left", fontsize=10)
    a3.set_title("10 Horn konik Ku", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig("docs/sband_horn.png", dpi=150)

    from buat_array import parameter, tembaga
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), width_ratios=[1.3, 1, 1.5])
    for nama, run, warna in (("11_array_1x2", "11_run2", ABU), ("13_array_1x4_satu_port", "13_run3", "#0b8f6a"),
                             ("12_array_2x2", "12_run3", ORANYE), ("14_array_2x4", "14_run2", BIRU)):
        f, db = s_db(f"results/{nama}/{run}_S1_1.txt")
        axs[0].plot(f, db, color=warna, lw=2, label=nama.split("_")[2])
    f, db = s_db("results/12_array_2x2/12_5g8_S1_1.txt")
    axs[1].plot(f, db, color=ORANYE, lw=2)
    axs[1].axvline(5.8, color=ABU, lw=1, ls=":")
    rapikan(axs[0], xlim=(2.25, 2.55), xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
    rapikan(axs[1], xlim=(5.5, 6.1), xlabel="Frekuensi (GHz)", ylabel="S11 (dB)")
    for ax in axs[:2]:
        ax.axhline(-10, color=ABU, lw=1, ls="--")
    axs[0].legend(frameon=False)
    axs[0].set_title("f0 = 2,4 GHz", loc="left", fontsize=10)
    axs[1].set_title("2x2, f0 diganti 5,8 GHz tanpa tuning", loc="left", fontsize=10)
    P = {}
    for k, v in parameter(2, 4):
        P[k] = eval(v, {"sqr": np.sqrt}, P)
    kotak = lambda c, w: axs[2].add_patch(plt.Rectangle((c[0], c[2]), c[1] - c[0], c[3] - c[2], color=w, lw=0))
    kotak((-P["Ws"] / 2, P["Ws"] / 2, P["ybawah"], P["yatas"]), "#cce3fd")
    logam, celah = tembaga(2, 4)
    for isi, w in (([x for x in logam if x[0].startswith("Patch")], BIRU), (celah, "#cce3fd"),
                   ([x for x in logam if not x[0].startswith("Patch")], BIRU)):
        for _, *c in isi:
            kotak([eval(e, {}, P) for e in c], w)
    axs[2].autoscale_view()
    axs[2].set_aspect("equal")
    axs[2].spines[["top", "right"]].set_visible(False)
    axs[2].set_xlabel("mm")
    axs[2].set_title("Geometri 2x4 di 2,4 GHz", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig("docs/array.png", dpi=150)
