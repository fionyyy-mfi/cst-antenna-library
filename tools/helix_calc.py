"""Dimensi awal antena helical mode aksial (rumus Kraus), untuk dipakai sebelum geometri di CST.

Contoh: python helix_calc.py 437   (input dalam MHz)
Output: keliling, jarak lilitan, ground plane, dan estimasi gain/HPBW/impedansi.
Ini titik awal saja. Tuning tetap di CST.
"""
import math
import sys

C = 299.792458  # mm * GHz


def helix(f_mhz, n_turns=5, c_over_lam=1.0, s_over_lam=0.25):
    lam = C / (f_mhz / 1000)         # mm, C dalam mm*GHz
    circ = c_over_lam * lam          # keliling lilitan
    d = circ / math.pi               # diameter helix
    spacing = s_over_lam * lam       # jarak antar lilitan
    length = n_turns * spacing       # panjang aksial
    ground = 0.75 * lam              # diameter ground plane (minimal)
    # Direktivitas perkiraan Kraus: D = 15 N (C/lam)^2 (S/lam)
    D = 15 * n_turns * c_over_lam**2 * s_over_lam
    gain_dbi = 10 * math.log10(D)
    hpbw = 52 / (c_over_lam * math.sqrt(n_turns * s_over_lam))  # derajat
    return {
        "lambda_mm": lam, "diameter_helix_mm": d, "keliling_mm": circ,
        "jarak_lilitan_mm": spacing, "panjang_aksial_mm": length,
        "ground_plane_mm": ground, "gain_dbi_perkiraan": gain_dbi,
        "hpbw_deg_perkiraan": hpbw, "impedansi_ohm_perkiraan": 140.0,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for k, v in helix(float(sys.argv[1])).items():
        print(f"{k:28s} {v:10.2f}")
    print("Titik awal saja. Impedansi 140 ohm perlu transformer 1/4 lambda atau tuning di CST.")
