"""Cek dipole dan Yagi 921 MHz dengan NEC2 (pip install PyNEC)."""
import numpy as np
import PyNEC

R = 1.0  # jari-jari kawat, mm
DIPOLE = [(0, 151.3)]                          # (posisi x, panjang) mm, elemen pertama = driven
YAGI = [(0, 151), (-61, 157), (50, 133)]


def nec(elemen, f_mhz, seg=21):
    """-> (impedansi input, gain dBi [theta 2 deg, phi 5 deg])"""
    n = PyNEC.nec_context()
    g = n.get_geometry()
    for i, (x, L) in enumerate(elemen):
        g.wire(i + 1, seg, x / 1e3, 0, -L / 2e3, x / 1e3, 0, L / 2e3, R / 1e3, 1, 1)
    n.geometry_complete(0)
    n.gn_card(-1, 0, 0, 0, 0, 0, 0, 0)
    n.ex_card(0, 1, seg // 2 + 1, 0, 1.0, 0, 0, 0, 0, 0)
    n.fr_card(0, 1, f_mhz, 0)
    n.rp_card(0, 91, 72, 0, 5, 0, 0, 0, 0, 2, 5, 0, 0)
    return n.get_input_parameters(0).get_impedance()[0], n.get_radiation_pattern(0).get_gain()


def s11_db(z, z0=50):
    return 20 * np.log10(abs((z - z0) / (z + z0)))


if __name__ == "__main__":
    for nama, el in (("dipole", DIPOLE), ("yagi", YAGI)):
        for f in (915, 920, 921, 923, 928):
            z, G = nec(el, f)
            print(f"{nama} {f} MHz: Z = {z.real:.1f}{z.imag:+.1f}j ohm, S11 = {s11_db(z):.1f} dB, "
                  f"gain depan {G[45, 0]:.2f} dBi, belakang {G[45, 36]:.2f} dBi")
