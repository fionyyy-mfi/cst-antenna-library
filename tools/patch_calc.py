"""Dimensi awal patch persegi panjang (transmission-line model, Balanis).

Contoh: python patch_calc.py 2.4 2.2 1.575
"""
import math
import sys

C = 299.792458  # mm * GHz


def patch(f, er, h):
    """f GHz, h mm -> (W, L) mm"""
    W = C / (2 * f) * math.sqrt(2 / (er + 1))
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 * h / W)
    dL = 0.412 * h * (ee + 0.3) * (W / h + 0.264) / ((ee - 0.258) * (W / h + 0.8))
    return W, C / (2 * f * math.sqrt(ee)) - 2 * dL


def microstrip_w(z0, er, h):
    """Lebar saluran mikrostrip (Hammerstad), mm"""
    A = z0 / 60 * math.sqrt((er + 1) / 2) + (er - 1) / (er + 1) * (0.23 + 0.11 / er)
    u = 8 * math.exp(A) / (math.exp(2 * A) - 2)
    if u > 2:
        B = 377 * math.pi / (2 * z0 * math.sqrt(er))
        u = 2 / math.pi * (B - 1 - math.log(2 * B - 1)
                           + (er - 1) / (2 * er) * (math.log(B - 1) + 0.39 - 0.61 / er))
    return u * h


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    f, er, h = map(float, sys.argv[1:])
    W, L = patch(f, er, h)
    print(f"Wp = {W:.2f} mm\nLp = {L:.2f} mm\nWf (50 ohm) = {microstrip_w(50, er, h):.2f} mm")
    print("Titik awal saja, lanjutkan tuning di CST.")
