"""Buat macro array patch mikrostrip satu port yang frekuensinya bisa diubah lewat parameter f0.

Contoh: python tools/buat_array.py 2 2 macros/12_array_2x2.bas     (baris, kolom, keluaran)
Baris 1 atau 2, kolom 2 atau 4, atau 1 1 untuk patch tunggal. Untuk memilih bahan dan frekuensi lewat menu,
pakai BUAT_ANTENA.bat. Semua ukuran di macro ditulis sebagai rumus dari f0 dan h, jadi di CST
cukup ganti f0 di Parameter List lalu tekan F7. Substrat bawaan RT5880 (er 2,2).

Jaringan catu: patch dicatu saluran 100 ohm (inset), dua patch bertemu menjadi 50 ohm. Pasangan berikutnya
memakai transformer 1/4 lambda 70,7 ohm. Dua baris disambung saluran 50 ohm sepanjang satu lambda
sehingga sefase, lalu 25 ohm dinaikkan ke 50 ohm oleh transformer 35,4 ohm.
"""
import math
import re
import sys
from pathlib import Path

from patch_calc import microstrip_w

# Koreksi panjang patch hasil tuning CST 2025 di 2,4 GHz
KL = {(1, 1): 0.9899, (1, 2): 0.9733, (2, 2): 0.9705, (1, 4): 0.9780, (2, 4): 0.9776}
# ry: kedalaman inset / Lp. kW: penyempit patch, dipakai kalau impedansi tepinya terlalu rendah
RT5880 = {"nama": "Rogers RT-duroid 5880 (lossy)", "er": 2.2, "tand": 0.0009, "h": 1.575, "f0": 2.4, "ry": 0.2652, "kW": 1}
DASAR = Path(__file__).resolve().parent.parent / "macros" / "06_patch_gnss_cp_1g575.bas"


def rasio(z0, er):
    """Lebar saluran / h dan permitivitas efektifnya."""
    u = microstrip_w(z0, er, 1.0)
    ee = (er + 1) / 2 + (er - 1) / 2 / math.sqrt(1 + 12 / u) + (0.04 * (er - 1) / 2 * (1 - u) ** 2 if u < 1 else 0)
    return u, ee


def parameter(baris, kolom, b=RT5880):
    er = b["er"]
    lg = {z: f"299.792458/(f0*{math.sqrt(rasio(z, er)[1]):.4f})" for z in (35.36, 50, 70.71)}
    p = [("f0", str(b["f0"])), ("h", str(b["h"])), ("t", "0.035"), ("er", str(er)),
         ("kL", str(b.get("kL", KL[baris, kolom]))), ("kW", str(b["kW"])), ("ry", str(b["ry"])),
         ("lam0", "299.792458/f0"), ("Wp", "kW*lam0/2*sqr(2/(er+1))"),
         ("eeP", "(er+1)/2+(er-1)/2/sqr(1+12*h/Wp)"),
         ("dLp", "0.412*h*(eeP+0.3)*(Wp/h+0.264)/((eeP-0.258)*(Wp/h+0.8))"),
         ("Lp", "kL*(lam0/2/sqr(eeP)-2*dLp)"), ("y0", "ry*Lp"), ("g", "0.95*h"),
         ("w50", f"{rasio(50, er)[0]:.4f}*h")]
    if kolom == 1:
        return p + [("ybawah", "-(Lp/2+0.25*lam0)"), ("yatas", "Lp/2+0.15*lam0"), ("Ws", "Wp+0.3*lam0")]
    p += [("w100", f"{rasio(100, er)[0]:.4f}*h"), ("dx", "0.75*lam0"), ("s1", "0.1*lam0")]
    yj = "Lp/2+s1"
    if kolom == 4:
        p += [("w70", f"{rasio(70.71, er)[0]:.4f}*h"), ("Lt70", lg[70.71] + "/4"), ("s2", "0.08*lam0")]
        yj += "+s2"
    if baris == 2:
        p += [("w35", f"{rasio(35.36, er)[0]:.4f}*h"), ("Lt35", lg[35.36] + "/4"), ("dy", lg[50])]
    p += [("yj", f"-({yj})"), ("ybawah", "yj" + ("-Lt35" if baris == 2 else "") + "-0.15*lam0"),
          ("yatas", ("dy+" if baris == 2 else "") + "Lp/2+0.15*lam0"), ("Ws", f"{kolom}*dx")]
    return p


def tembaga(baris, kolom):
    """-> [(nama, x0, x1, y0, y1)] tembaga dan [(patch, x0, x1, y0, y1)] celah inset"""
    if kolom == 1:
        return ([("Patch11", "-Wp/2", "Wp/2", "-Lp/2", "Lp/2"), ("Masukan", "-w50/2", "w50/2", "ybawah", "-Lp/2+y0")],
                [("Patch11", "-w50/2-g", "w50/2+g", "-Lp/2", "-Lp/2+y0")])
    s, celah = [], []

    def datar(nama, x0, x1, y, w):
        s.append((nama, x0, x1, f"{y}-{w}/2", f"{y}+{w}/2"))

    def tegak(nama, x, y0, y1, w):
        s.append((nama, f"{x}-{w}/2", f"{x}+{w}/2", y0, y1))

    for b in range(baris):
        yb = "0" if b == 0 else "dy"
        y1 = f"{yb}-(Lp/2+s1)"
        for k in range(kolom):
            x = f"({k - (kolom - 1) / 2:g})*dx"
            n = f"{b + 1}{k + 1}"
            s.append((f"Patch{n}", f"{x}-Wp/2", f"{x}+Wp/2", f"{yb}-Lp/2", f"{yb}+Lp/2"))
            celah.append((f"Patch{n}", f"{x}-w100/2-g", f"{x}+w100/2+g", f"{yb}-Lp/2", f"{yb}-Lp/2+y0"))
            tegak(f"Catu{n}", x, f"{y1}-w100/2", f"{yb}-Lp/2+y0", "w100")
        if kolom == 2:
            datar(f"Datar{b + 1}", "-dx/2-w100/2", "dx/2+w100/2", y1, "w100")
        else:
            y2 = f"{yb}+yj"
            for sisi, a in (("Ka", ""), ("Ki", "-")):
                xs = sorted((f"{a}1.5*dx", f"{a}0.5*dx"), key=lambda e: float(e.split("*")[0]))
                datar(f"Datar{sisi}{b + 1}", f"{xs[0]}-w100/2", f"{xs[1]}+w100/2", y1, "w100")
                tegak(f"Turun{sisi}{b + 1}", f"{a}dx", f"{y2}-w70/2", f"{y1}+w100/2", "w50")
            datar(f"TrafoKa{b + 1}", "dx-Lt70", "dx", y2, "w70")
            datar(f"TrafoKi{b + 1}", "-dx", "-dx+Lt70", y2, "w70")
            datar(f"Tengah{b + 1}", "-dx+Lt70", "dx-Lt70", y2, "w100")
    if baris == 2:
        tegak("Batang", "0", "yj", "dy+yj", "w50")
        tegak("Trafo35", "0", "yj-Lt35", "yj", "w35")
        tegak("Masukan", "0", "ybawah", "yj-Lt35", "w50")
    else:
        tegak("Masukan", "0", "ybawah", "yj", "w50")
    return s, celah


def L(*x):
    return "".join('    s = s & "%s" & vbLf\n' % i.replace('"', '""') for i in x)


def brick(nama, bahan, x0, x1, y0, y1, z=("h", "h+t")):
    return L("With Brick", "    .Reset", f'    .Name "{nama}"', '    .Component "Antenna"', f'    .Material "{bahan}"',
             f'    .Xrange "{x0}", "{x1}"', f'    .Yrange "{y0}", "{y1}"', f'    .Zrange "{z[0]}", "{z[1]}"', "    .Create", "End With")


def ganti_seksi(s, nama, isi):
    b = s.index(f'    AddToHistory "{nama}"')
    awal = '    s = ""\n'
    return s[:s.rindex(awal, 0, b) + len(awal)] + isi + s[b:]


def nilai(param):
    """Hitung semua parameter macro menjadi angka."""
    P = {}
    for k, v in param:
        P[k] = eval(v, {"sqr": math.sqrt, "__builtins__": {}}, P)
    return P


def macro(baris, kolom, b=RT5880, status="disimulasi di CST 2025 pada f0 = 2,4 GHz (kL sudah dituning), hasil di README."):
    CU, SUB = "Copper (annealed)", b["nama"]
    s = DASAR.read_text(encoding="utf-8")
    s = s[s.index("\nOption Explicit"):]
    s = ganti_seksi(s, "define parameters", L(*(f'MakeSureParameterExists "{k}", "{v}"' for k, v in parameter(baris, kolom, b))))
    s = s.replace(RT5880["nama"], SUB)
    for lama, baru in (('.Epsilon ""2.2""', f'.Epsilon ""{b["er"]}""'), ('.TanD ""0.0009""', f'.TanD ""{b["tand"]}""')):
        assert s.count(lama) == 1
        s = s.replace(lama, baru)
    s = ganti_seksi(s, "define frequency range", L('Solver.FrequencyRange "0.8*f0", "1.2*f0"', 'ChangeSolverType "HF Time Domain"'))
    s = ganti_seksi(s, "ground dan substrate", brick("Ground", CU, "-Ws/2", "Ws/2", "ybawah", "yatas", ("-t", "0"))
                    + brick("Substrate", SUB, "-Ws/2", "Ws/2", "ybawah", "yatas", ("0", "h")))
    logam, celah = tembaga(baris, kolom)
    geo = ""
    for nama, *kotak in logam:
        geo += brick(nama, CU, *kotak)
        for milik, *c in celah:
            if milik == nama:
                geo += brick("Celah", "Vacuum", *c) + L(f'Solid.Subtract "Antenna:{nama}", "Antenna:Celah"')
    geo += L(*(f'Solid.Add "Antenna:{logam[0][0]}", "Antenna:{n}"' for n, *_ in logam[1:]))
    s = ganti_seksi(s, "patch 1", geo)
    s = re.sub(r'\.Xrange ""0-\(Wf[^\n]*?"" & vbLf', '.Xrange ""-(w50/2+4*h)"", ""w50/2+4*h""" & vbLf', s)
    s = re.sub(r'\.Yrange ""-\(Lp/2\+Lt\+Lf\)[^\n]*?"" & vbLf', '.Yrange ""ybawah"", ""ybawah""" & vbLf', s)
    s = ganti_seksi(s, "monitor", L("With Monitor", "    .Reset", '    .Name "farfield (f0)"', '    .Domain "Frequency"',
                                    '    .FieldType "Farfield"', '    .MonitorValue "f0"', "    .Create", "End With"))
    assert not re.search(r"\bWf\b|\bCt\b|\bLf\b", s)
    return f"""'#Language "WWB-COM"
' Array patch {baris}x{kolom} (baris x kolom), satu port 50 ohm, {SUB}.
' GANTI FREKUENSI: ubah f0 (GHz) di Parameter List, tekan F7. Semua ukuran mengikuti.
' Status: {status}
' Untuk frekuensi jauh lebih tinggi pakai h lebih tipis. Kalau resonansi meleset, kalikan kL dengan f_hasil / f0.
' Dibuat oleh tools/buat_array.py. Jalankan di project CST MWS BARU yang kosong. Satuan mm dan GHz.
{s}"""


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in "12" or sys.argv[2] not in "124" or (sys.argv[2] == "1" and sys.argv[1] != "1"):
        sys.exit(__doc__)
    Path(sys.argv[3]).write_text(macro(int(sys.argv[1]), int(sys.argv[2])), encoding="utf-8")
