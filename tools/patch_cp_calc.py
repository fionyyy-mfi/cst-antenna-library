"""Dimensi awal patch persegi polarisasi sirkular (dua sudut diagonal dipotong kotak).

Contoh: python patch_cp_calc.py 1.57542 2.2 1.575 0.0009
Model cavity: potongan total dS/S = 1/(2Q) membuat dua mode diagonal berbeda fase 90 derajat.
KAL_L adalah koreksi panjang dari hasil CST patch 2,4 GHz (results/patch_2g4/patch_run2.s1p).
Ini titik awal. Axial ratio tetap harus dicek di CST.
"""
import math
import sys

from patch_calc import C, microstrip_w

MU0, ETA0, SIGMA_CU = 4e-7 * math.pi, 376.730, 5.8e7


def panjang(f, er, h, W):
    """Panjang resonansi (mm) untuk lebar W tertentu."""
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / W)
    dL = 0.412 * h * (ee + 0.3) * (W / h + 0.264) / ((ee - 0.258) * (W / h + 0.8))
    return C / (2 * f * math.sqrt(ee)) - 2 * dL


KAL_L = 40.98 / panjang(2.3964, 2.2, 1.575, 49.38)


def q_dan_r(f, er, h, tand, W, L):
    """Q total, efisiensi radiasi, dan R di tepi patch linear (ohm). Gelombang permukaan diabaikan."""
    k0h = 2 * math.pi * f / C * h
    k0W, k0L = 2 * math.pi * f / C * W, 2 * math.pi * f / C * L
    # Radiasi: rumus Jackson dkk. untuk patch di substrat tipis
    c1 = 1 - 1 / er + 0.4 / er**2
    a2, a4, b2 = -0.16605, 0.00761, -0.09142
    p = (1 + a2 / 10 * k0W**2 + (a2**2 + 2 * a4) * 3 / 560 * k0W**4
         + b2 / 5 * k0L**2 + a2 * b2 / 70 * k0W**2 * k0L**2)
    q_rad = 3 / 16 * er / (p * c1) * (L / W) / (h * f / C)
    rs = math.sqrt(math.pi * f * 1e9 * MU0 / SIGMA_CU)
    q_c = ETA0 * k0h / (2 * rs)
    q = 1 / (1 / q_rad + 1 / q_c + tand)
    r = 2 * (2 * math.pi * f * 1e9) * MU0 * (h * 1e-3) * q * L / (math.pi**2 * W)
    return q, q / q_rad, r


def patch_cp(f, er, h, tand):
    L = C / (2 * f * math.sqrt(er))
    for _ in range(50):
        q, eff, r = q_dan_r(f, er, h, tand, L, L)
        # Mode yang tidak kena potongan harus sedikit di bawah f0
        L = KAL_L * panjang(f / (1 + 1 / (2 * q)), er, h, L)
    ct = math.sqrt(L * L / (4 * q))          # dua kotak: 2 Ct^2 = S/(2Q)
    r_cp = r / 2                             # dua mode, masing-masing setengah daya, 45 derajat
    zt = math.sqrt(50 * r_cp)
    wt = microstrip_w(zt, er, h)
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / wt)
    if wt < h:
        ee += (er - 1) / 2 * 0.04 * (1 - wt / h) ** 2
    return {"Lp_mm": L, "Ct_mm": ct, "Wt_mm": wt, "Lt_mm": C / (4 * f * math.sqrt(ee)),
            "Wf_mm": microstrip_w(50, er, h), "Q": q, "efisiensi": eff,
            "R_tepi_ohm": r_cp, "Zt_ohm": zt}


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    for k, v in patch_cp(*map(float, sys.argv[1:])).items():
        print(f"{k:12s} {v:8.3f}")
    print("Titik awal saja, cek axial ratio dan S11 di CST.")
