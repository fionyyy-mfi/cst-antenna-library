"""Desain semua antena di menu BUAT_ANTENA. Tiap fungsi mengembalikan dict:

judul, f0, param [(nama, rumus)], macro, ukuran (fungsi P -> [(label, nilai)]), stop, awas, arah (theta, phi pancaran utama),
frek / cocok (parameter untuk penyetelan), pita (True untuk antena pita lebar), planar (tembaga untuk file cetak).
"""
import math
import re
from pathlib import Path

import buat_array
from buat_array import KL, KL_LAIN, L, brick, ganti_seksi, nilai, parameter, rasio, tembaga
from patch_calc import C, microstrip_w
from patch_cp_calc import KAL_L, panjang, patch_cp, q_dan_r

MACRO = Path(__file__).resolve().parent.parent / "macros"
# er, tan delta, tebal yang umum dijual (mm). Cek lagi dengan datasheet papan yang dibeli.
BAHAN = {
    "FR4": (4.3, 0.025, (0.4, 0.8, 1.0, 1.6, 3.2)),
    "RT5880": (2.2, 0.0009, (0.254, 0.508, 0.787, 1.575, 3.175)),
    "RO4003C": (3.55, 0.0027, (0.203, 0.508, 0.813, 1.524)),
    "RO4350B": (3.66, 0.0037, (0.254, 0.508, 0.762, 1.524)),
    "RO3003": (3.0, 0.001, (0.25, 0.51, 0.76, 1.52)),
}
KAL_R = 0.929           # R tepi patch: CST / model, dari patch RT5880 2,4 GHz
KAL_CP = 0.9768         # panjang patch sirkular: CST / model, dari macro 06


def q_patch(er, tand, h, f0):
    W = C / (2 * f0) * math.sqrt(2 / (er + 1))
    return q_dan_r(f0, er, h, tand, W, KAL_L * panjang(f0, er, h, W))


def lebar_pita(er, tand, h, f0, sirkular=False):
    """Perkiraan bandwidth patch (MHz): S11 < -10 dB, atau axial ratio < 3 dB untuk yang sirkular."""
    return (0.35 if sirkular else 0.667) * f0 * 1000 / q_patch(er, tand, h, f0)[0]


def tebal_saran(er, tand, pilihan, f0, pita=0, sirkular=False):
    """Papan paling tebal yang masih tipis secara listrik. Kalau pitanya kurang (MHz), papan berikutnya yang cukup, atau None."""
    cocok = [h for h in pilihan if h * math.sqrt(er) * f0 / C <= 0.033]
    saran = max(cocok) if cocok else min(pilihan)
    if not pita:
        return saran
    return next((h for h in sorted(pilihan) if h >= saran and h * math.sqrt(er) * f0 / C <= 0.06
                 and lebar_pita(er, tand, h, f0, sirkular) >= 1.05 * pita), None)


def isi_macro(berkas):
    s = (MACRO / berkas).read_text(encoding="utf-8").replace("\r\n", "\n")
    return s[s.index("\nOption Explicit"):]


def pasang_param(s, param):
    return ganti_seksi(s, "define parameters", L(*(f'MakeSureParameterExists "{k}", "{v}"' for k, v in param)))


def rentang(s, a, b):
    return ganti_seksi(s, "define frequency range", L(f'Solver.FrequencyRange "{a}*f0", "{b}*f0"', 'ChangeSolverType "HF Time Domain"'))


def monitor(s, faktor):
    return ganti_seksi(s, "monitor", "".join(
        L("With Monitor", "    .Reset", f'    .Name "farfield (x{k:g})"', '    .Domain "Frequency"', '    .FieldType "Farfield"',
          f'    .MonitorValue "{k:g}*f0"', "    .Create", "End With") for k in faktor))


def ganti_bahan(s, lama, er0, tand0, b):
    s = s.replace(lama, b["nama"])
    for a, c in ((f'.Epsilon ""{er0}""', f'.Epsilon ""{b["er"]}""'), (f'.TanD ""{tand0}""', f'.TanD ""{b["tand"]}""')):
        assert s.count(a) == 1, a
        s = s.replace(a, c)
    return s


def kepala(judul, status="dibuat lewat BUAT_ANTENA.bat"):
    return (f"'#Language \"WWB-COM\"\n' {judul}\n' Status: {status}. Satuan mm dan GHz.\n"
            "' Ganti frekuensi: ubah f0 di Parameter List, tekan F7. Jalankan di project CST MWS BARU yang kosong.\n")


def skala(nilai_mm_ghz):
    """Panjang yang berbanding terbalik dengan f0; masukan = panjang (mm) x frekuensi (GHz)."""
    return f"{nilai_mm_ghz:.5g}/f0"


def papan_wajar(P, awas, lebar, panjang_):
    if max(lebar, panjang_) > 600:
        awas.append("ukurannya lebih dari 60 cm, sulit dicetak.")


# ---------------------------------------------------------------- patch linear dan array
def rancang_patch(jenis, b0, seri=1):
    """Ukuran awal: ry dari impedansi tepi, kW kalau patch perlu dipersempit. -> (b, efisiensi)

    seri = banyaknya patch berderet pada satu saluran; impedansi tepinya tersambung paralel."""
    baris, kolom = map(int, jenis.split("x"))
    er, tand, h, f0 = b0["er"], b0["tand"], b0["h"], b0["f0"]
    target = 50 * seri if baris * kolom == 1 else 100   # patch array dicatu saluran 100 ohm
    kw = 1.0
    while True:
        W = kw * C / (2 * f0) * math.sqrt(2 / (er + 1))
        _, eff, r = q_dan_r(f0, er, h, tand, W, KAL_L * panjang(f0, er, h, W))
        r *= KAL_R
        if r >= 1.15 * target or kw <= 0.5:
            break
        kw -= 0.05
    ry = math.acos(math.sqrt(min(target / r, 1))) / math.pi
    return {**b0, "kL": KL.get((baris, kolom), KL_LAIN), "ry": round(max(ry, 0.03), 4), "kW": round(kw, 2)}, eff


def periksa_patch(jenis, b):
    baris, kolom = map(int, jenis.split("x"))
    P = nilai(parameter(baris, kolom, b))
    stop, awas = [], []
    tipis = min(v for k, v in P.items() if re.fullmatch(r"w\d+", k))
    if tipis < 0.15:
        stop.append(f"saluran tersempit {tipis:.2f} mm, terlalu tipis untuk dicetak. Pakai papan lebih tebal atau er lebih kecil.")
    if "dx" in P and P["dx"] - P["Wp"] < P["w50"] + 4 * b["h"]:
        stop.append("jarak antar patch terlalu rapat. Pakai papan lebih tipis.")
    if baris > 1 and P["dy"] + P["yj"] - P["Lp"] / 2 < P["w100"] + 2 * b["h"]:
        stop.append("saluran baris atas menabrak patch baris bawah. Kurangi baris atau kolom, atau pakai bahan dengan er lain.")
    if b["h"] * math.sqrt(b["er"]) / P["lam0"] > 0.04:
        awas.append("papan cukup tebal untuk frekuensi ini: pita lebih lebar, tapi hasil bisa lebih meleset dari hitungan.")
    if b["kW"] < 1:
        awas.append(f"patch dipersempit menjadi {100 * b['kW']:.0f}% supaya impedansinya cocok.")
    if b["tand"] > 0.01 and baris * kolom > 4:
        awas.append("bahan ini banyak rugi, jadi tambahan elemen banyak hilang di saluran catu. RT5880 atau RO3003 lebih cocok untuk array besar.")
    if baris * kolom > 32:
        awas.append(f"{baris * kolom} patch itu besar, jadi simulasinya bisa sangat lama dan butuh banyak RAM.")
    if baris > 4:
        awas.append("baris sebanyak ini membuat pita lebih sempit dan arah berkas bergeser kalau frekuensinya berubah.")
    papan_wajar(P, awas, P["Ws"], P["yatas"] - P["ybawah"])
    return stop, awas


def patch(jenis, b0):
    b, eff = rancang_patch(jenis, b0) if "ry" not in b0 else (b0, b0["eff"])
    b["eff"] = eff
    baris, kolom = map(int, jenis.split("x"))
    param = parameter(baris, kolom, b)
    stop, awas = periksa_patch(jenis, b)

    def ukuran(P):
        u = [("Patch (lebar x panjang)", f"{P['Wp']:.2f} x {P['Lp']:.2f} mm"), ("Kedalaman inset", f"{P['y0']:.2f} mm"),
             ("Celah inset", f"{P['g']:.2f} mm")]
        u += [(f"Lebar saluran {k[1:]} ohm", f"{v:.2f} mm") for k, v in P.items() if re.fullmatch(r"w\d+", k)]
        if "dx" in P:
            u.append(("Jarak patch", f"{P['dx']:.1f} mm mendatar" + (f", {P['dy']:.1f} mm tegak" if "dy" in P else "")))
        return u + [("Papan", f"{P['Ws']:.1f} x {P['yatas'] - P['ybawah']:.1f} mm, tebal {b['h']} mm")]

    def planar(p):
        Q = nilai([(k, p.get(k, v)) for k, v in param])
        ev = lambda e: eval(e, {"__builtins__": {}}, Q)
        logam, celah = tembaga(baris, kolom)
        op = [(1, *map(ev, k)) for n, *k in logam if n.startswith("Patch")] + [(-1, *map(ev, k)) for _, *k in celah]
        op += [(1, *map(ev, k)) for n, *k in logam if not n.startswith("Patch")]
        kotak = (-Q["Ws"] / 2, Q["Ws"] / 2, Q["ybawah"], Q["yatas"])
        return {"atas": kontur(op), "bawah": [persegi(*kotak)], "papan": kotak, "h": b["h"], "ybawah": Q["ybawah"]}

    nama = "Microstrip, satu patch" if baris * kolom == 1 else f"Array {jenis}"
    return {"judul": f"{nama}, {b['nama']}", "f0": b["f0"], "param": param, "b": b, "ukuran": ukuran, "stop": stop, "awas": awas,
            "macro": buat_array.macro(baris, kolom, b, "dibuat lewat BUAT_ANTENA.bat.").replace("farfield (f0)", "farfield (x1)"),
            "frek": "kL", "cocok": ("ry", 0.02, 0.46), "arah": (0, 0), "planar": planar,
            "info": f"Perkiraan efisiensi {100 * eff:.0f}%, bandwidth {lebar_pita(b['er'], b['tand'], b['h'], b['f0']):.0f} MHz"}


def seksi(s, nama):
    b = s.index(f'    AddToHistory "{nama}"')
    a = s.rindex('    s = ""\n', 0, b)
    return a, s.index("\n", b) + 1


def patch_terpisah(jenis, b0):
    """Kolom patch berjarak 0,5 lambda, tiap kolom punya saluran dan port 50 ohm sendiri. Untuk berkas yang bisa dibelokkan.

    Patch dalam satu kolom berderet lewat saluran 1/2 lambda, jadi semuanya sefase dan impedansi tepinya paralel. Salurannya
    50 ohm: makin lebar, makin jauh resonansi lain yang patch-nya saling berlawanan fase."""
    m, n = map(int, jenis.split("x"))        # buat_antena.py membatasi m sampai 4: makin panjang deretnya, makin dekat resonansi lain
    b, eff = rancang_patch("1x1", b0, m)
    d = patch("1x1", {**b, "eff": eff})
    P1 = {k: v for k, v in d["param"] if k not in ("Ws", "yatas")}
    if m > 1:
        ee = rasio(50, b["er"])[1]
        P1.update(Ls=f"299.792458/(f0*{math.sqrt(ee):.4f})/2", dy="Lp+Ls")
    param = [*P1.items(), ("yatas", (f"{m - 1}*dy+" if m > 1 else "") + "Lp/2+0.15*lam0"), ("dx", "0.5*lam0"), ("Ws", f"{n - 1}*dx+Wp+0.3*lam0")]
    P = nilai(param)

    def kolom(x):
        """[(tanda, x0, x1, y0, y1)] satu keping tembaga, urut dari patch terbawah"""
        k = [(1, f"{x}-Wp/2", f"{x}+Wp/2", "-Lp/2", "Lp/2"), (-1, f"{x}-w50/2-g", f"{x}+w50/2+g", "-Lp/2", "-Lp/2+y0"),
             (1, f"{x}-w50/2", f"{x}+w50/2", "ybawah", "-Lp/2+y0")]
        for r in range(1, m):
            k += [(1, f"{x}-w50/2", f"{x}+w50/2", f"{r - 1}*dy+Lp/2", f"{r}*dy-Lp/2"), (1, f"{x}-Wp/2", f"{x}+Wp/2", f"{r}*dy-Lp/2", f"{r}*dy+Lp/2")]
        return k
    pusat = [f"({k - (n - 1) / 2:g})*dx" for k in range(n)]
    s = pasang_param(d["macro"][d["macro"].index("\nOption Explicit"):], param)
    geo = ""
    for i, x in enumerate(pusat, 1):
        for j, (tanda, *kotak) in enumerate(kolom(x)):
            nama = "Celah" if tanda < 0 else f"Patch{i}" if j == 0 else f"Bagian{i}{j}"
            geo += brick(nama, "Vacuum" if tanda < 0 else "Copper (annealed)", *kotak)
            if j:
                geo += L(f'Solid.{"Add" if tanda > 0 else "Subtract"} "Antenna:Patch{i}", "Antenna:{nama}"')
    s = ganti_seksi(s, "patch 1", geo)
    a, z = seksi(s, "port 1")
    port, semua = s[a:z], ""
    for i, x in enumerate(pusat, 1):
        q = port.replace('.PortNumber ""1""', f'.PortNumber ""{i}""').replace('"port 1"', f'"port {i}"')
        q, ganti = re.subn(r'\.Xrange ""[^\n]*?"" & vbLf', f'.Xrange ""{x}-(w50/2+4*h)"", ""{x}+(w50/2+4*h)""" & vbLf', q)
        assert ganti == 1 and f'""{i}""' in q
        semua += q + "\n"
    s = s[:a] + semua.rstrip("\n") + "\n" + s[z:]
    s, ganti = re.subn(r'\.StimulationPort ""\w+""', '.StimulationPort ""All""', s)
    assert ganti == 1
    stop, awas = list(d["stop"]), [a for a in d["awas"] if "60 cm" not in a]
    if P["dx"] < P["w50"] + 8 * b["h"] or P["dx"] - P["Wp"] < 2 * b["h"]:
        stop.append("patch terlalu rapat untuk papan setebal ini. Pakai papan lebih tipis.")
    if m > 1:
        awas.append("patch dalam satu port tersambung berderet, jadi pitanya bisa lebih sempit dan berkasnya sedikit bergeser kalau frekuensinya berubah.")
    awas.append("butuh phase shifter dan penggabung (misalnya Wilkinson) di luar antena. Ruginya belum dihitung.")
    papan_wajar(P, awas, P["Ws"], P["yatas"] - P["ybawah"])

    def planar(p):
        Q = nilai([(k, p.get(k, v)) for k, v in param])
        ev = lambda e: eval(e, {"__builtins__": {}}, Q)
        kotak = (-Q["Ws"] / 2, Q["Ws"] / 2, Q["ybawah"], Q["yatas"])
        return {"atas": kontur([(t, *map(ev, k)) for x in pusat for t, *k in kolom(x)]), "bawah": [persegi(*kotak)], "papan": kotak,
                "h": b["h"], "ybawah": Q["ybawah"]}

    def ukuran(P):
        u = d["ukuran"]({k: v for k, v in P.items() if k not in ("dx", "dy")})[:-1]
        if m > 1:
            u.append(("Saluran antar patch dalam satu port", f"{P['Ls']:.2f} mm"))
        return u + [("Jarak patch", f"{P['dx']:.1f} mm mendatar" + (f", {P['dy']:.1f} mm tegak" if m > 1 else "")),
                    ("Papan", f"{P['Ws']:.1f} x {P['yatas'] - P['ybawah']:.1f} mm, tebal {b['h']} mm")]

    judul = f"Array {jenis}, {n} port terpisah, {b['nama']}"
    return {**d, "judul": judul, "param": param, "macro": kepala(judul) + s, "stop": stop, "awas": awas, "planar": planar, "port": n, "ukuran": ukuran,
            "jendela": 0.06 if m > 1 else 0.1}      # resonansi lawan fase paling dekat sekitar 10% dari f0


# ---------------------------------------------------------------- patch polarisasi sirkular
def sirkular(b, lhcp=False):
    f0, h, er = b["f0"], b["h"], b["er"]
    d = patch_cp(f0, er, h, b["tand"])
    r = d["R_tepi_ohm"] * KAL_R
    zt = math.sqrt(50 * r)
    wt = microstrip_w(zt, er, h)
    param = [("f0", str(f0)), ("h", str(h)), ("t", "0.035"), ("kL", "1"), ("kC", "1"), ("Lp", f"kL*{d['Lp_mm'] * KAL_CP * f0:.5g}/f0"),
             ("Ct", f"kC*{d['Ct_mm'] * f0:.5g}/f0"), ("Wt", f"{wt:.4f}"), ("Lt", skala(d["Lt_mm"] * f0)), ("Wf", f"{d['Wf_mm']:.4f}"),
             ("Lf", skala(23.6)), ("Ws", "Lp+" + skala(75.8)), ("m", skala(31.5))]
    P = nilai(param)
    s = pasang_param(isi_macro("06_patch_gnss_cp_1g575.bas"), param)
    s = ganti_bahan(s, "Rogers RT-duroid 5880 (lossy)", "2.2", "0.0009", b)
    langkah = 0.2 / d["Q"]                      # tujuh titik farfield di sekitar f0 untuk membaca axial ratio
    s = monitor(rentang(s, 0.78, 1.22), [round(1 + i * langkah, 4) for i in range(-3, 4)])
    if lhcp:                                    # cerminkan kedua potongan sudut terhadap sumbu y
        a, c = '.Xrange ""Lp/2-Ct"", ""Lp/2""', '.Xrange ""-Lp/2"", ""-Lp/2+Ct""'
        assert s.count(a) == s.count(c) == 1
        s = s.replace(a, "#").replace(c, a).replace("#", c)
    stop, awas = [], []
    if min(wt, d["Wf_mm"]) < 0.15:
        stop.append("saluran terlalu tipis untuk dicetak. Pakai papan lebih tebal atau er lebih kecil.")
    if d["Ct_mm"] > 0.25 * P["Lp"]:
        stop.append("papan terlalu tebal atau terlalu rugi untuk cara potong sudut.")
    if h * math.sqrt(er) * f0 / C > 0.04:
        awas.append("papan cukup tebal untuk frekuensi ini: pita lebih lebar, tapi hasil bisa lebih meleset dari hitungan.")
    papan_wajar(P, awas, P["Ws"], P["Lp"] + P["Lt"] + P["Lf"] + P["m"])

    def planar(p):
        Q = nilai([(k, p.get(k, v)) for k, v in param])
        l, c, y1 = Q["Lp"] / 2, Q["Ct"], -Q["Lp"] / 2 - Q["Lt"]
        kiri = 1 if lhcp else -1
        x = sorted((kiri * l, kiri * (l - c)))
        op = [(1, -l, l, -l, l), (-1, *x, -l, -l + c), (-1, -x[1], -x[0], l - c, l),
              (1, -Q["Wt"] / 2, Q["Wt"] / 2, y1, -l), (1, -Q["Wf"] / 2, Q["Wf"] / 2, y1 - Q["Lf"], y1)]
        kotak = (-Q["Ws"] / 2, Q["Ws"] / 2, y1 - Q["Lf"], l + Q["m"])
        return {"atas": kontur(op), "bawah": [persegi(*kotak)], "papan": kotak, "h": h, "ybawah": kotak[2]}

    judul = f"Patch sirkular {'LHCP' if lhcp else 'RHCP'}, {b['nama']}"
    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "stop": stop, "awas": awas, "arah": (0, 0),
            "frek": "kL", "cocok": ("kC", 0.4, 1.8), "sirkular": "LHCP" if lhcp else "RHCP", "planar": planar,
            "ukuran": lambda P: [("Sisi patch", f"{P['Lp']:.2f} mm"), ("Potongan sudut (kotak)", f"{P['Ct']:.2f} mm, dua sudut diagonal"),
                       (f"Transformer {zt:.0f} ohm", f"{P['Wt']:.2f} x {P['Lt']:.2f} mm"), ("Saluran 50 ohm", f"{P['Wf']:.2f} mm"),
                       ("Papan", f"{P['Ws']:.1f} x {P['Lp'] + P['Lt'] + P['Lf'] + P['m']:.1f} mm, tebal {h} mm")],
            "info": f"Perkiraan efisiensi {100 * d['efisiensi']:.0f}%, pita axial ratio 3 dB {lebar_pita(er, b['tand'], h, f0, True):.0f} MHz"}


# ---------------------------------------------------------------- pita lebar
def poligon(nama, titik, z):
    return L("With Extrude", "    .Reset", f'    .Name "{nama}"', '    .Component "Antenna"', '    .Material "Copper (annealed)"',
             '    .Mode "Pointlist"', '    .Height "t"', '    .Twist "0.0"', '    .Taper "0.0"', f'    .Origin "0.0", "0.0", "{z}"',
             '    .Uvector "1.0", "0.0", "0.0"', '    .Vvector "0.0", "1.0", "0.0"', f'    .Point "{titik[0][0]}", "{titik[0][1]}"',
             *(f'    .LineTo "{x}", "{y}"' for x, y in titik[1:] + titik[:1]), "    .Create", "End With")


def cakram(b):
    """Monopole cakram cetak dengan ground sebagian. Skala dari cakram jari-jari 10 mm di FR4 dengan batas bawah sekitar 2,8 GHz."""
    f0, h, er = b["f0"], b["h"], b["er"]
    r = 29.5 * (5.7 / (er + 1)) ** 0.25
    wf = microstrip_w(50, er, h)
    param = [("f0", str(f0)), ("h", str(h)), ("t", "0.035"), ("kL", "1"), ("R", f"kL*{r:.5g}/f0"), ("Wf", f"{wf:.4f}"), ("Lg", "2*R"),
             ("gp", "0.03*R"), ("yc", "Lg+gp+R"), ("Ws", "4.2*R"), ("Ls", "yc+1.6*R"), ("af", "atn(Wf/2/sqr(R*R-Wf*Wf/4))")]
    # satu poligon: saluran catu lalu keliling cakram, mulai dan selesai di tepi saluran
    n = 60
    titik = [("-Wf/2", "0"), ("Wf/2", "0")] + [
        (f"R*sin(af+(2*pi-2*af)*{i / n:.6g})", f"yc-R*cos(af+(2*pi-2*af)*{i / n:.6g})") for i in range(n + 1)]
    s = isi_macro("05_vivaldi_antipodal_uwb.bas")
    s = ganti_bahan(s, "FR4", "4.3", "0.025", {**b, "nama": b["nama"]})
    s = monitor(rentang(pasang_param(s, param), 0.6, 4), (1, 2, 3))
    s = ganti_seksi(s, "substrate", brick("Substrate", b["nama"], "-Ws/2", "Ws/2", "0", "Ls", ("0", "h")))
    s = ganti_seksi(s, "lengan atas", poligon("Atas", titik, "h"))
    s = ganti_seksi(s, "lengan bawah", brick("Bawah", "Copper (annealed)", "-Ws/2", "Ws/2", "0", "Lg", ("-t", "0")))
    P = nilai(param)
    awas = ["f0 adalah batas BAWAH pita. Antena ini memancar ke hampir semua arah, jadi gain-nya rendah."]
    papan_wajar(P, awas, P["Ws"], P["Ls"])
    stop = ["saluran catunya terlalu lebar untuk frekuensi ini. Pakai papan lebih tipis."] if wf > 0.9 * P["R"] else []

    def planar(p):
        Q = nilai([(k, p.get(k, v)) for k, v in param])
        ev = lambda e: hitung(e, Q)
        kotak = (-Q["Ws"] / 2, Q["Ws"] / 2, 0, Q["Ls"])
        return {"atas": [[(ev(x), ev(y)) for x, y in titik]], "bawah": [persegi(kotak[0], kotak[1], 0, Q["Lg"])], "papan": kotak,
                "h": h, "ybawah": 0}

    judul = f"Monopole cakram pita lebar, {b['nama']}"
    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "stop": stop, "awas": awas, "arah": (0, 0),
            "frek": "kL", "cocok": None, "pita": True, "planar": planar, "info": "",
            "ukuran": lambda P: [("Jari-jari cakram", f"{P['R']:.2f} mm"), ("Panjang ground (sisi bawah)", f"{P['Lg']:.2f} mm"),
                       ("Celah cakram ke ground", f"{P['gp']:.2f} mm"), ("Saluran 50 ohm", f"{wf:.2f} mm"),
                       ("Papan", f"{P['Ws']:.1f} x {P['Ls']:.1f} mm, tebal {h} mm")]}


def vivaldi(b):
    """Skala dari macro 05: FR4 1,6 mm, papan 80 x 100 mm, batas bawah 2,34 GHz."""
    f0, h = b["f0"], b["h"]
    wf = microstrip_w(50, b["er"], h)
    param = [("f0", str(f0)), ("h", str(h)), ("t", "0.035"), ("kL", "1"), ("sk", "kL*2.34/f0"), ("Wf", f"{wf:.4f}"), ("W", "80*sk"),
             ("Lf", "25*sk"), ("Lt", "75*sk"), ("ri", "0.05/sk"), ("Lo", "20*sk"), ("ro", "0.1837/sk"), ("Wg", "30*sk"),
             ("c1", "(W/2+Wf/2)/(exp(ri*Lt)-1)"), ("c2", "(W/2-Wf/2)/(exp(ro*Lo)-1)")]
    s = isi_macro("05_vivaldi_antipodal_uwb.bas")
    tepi = [[(x, y) for x, y in re.findall(r'\.(?:Point|LineTo) ""([^"]+)"", ""([^"]+)""', blok)]
            for blok in re.findall(r"With Extrude.*?End With", s, re.S)]
    s = monitor(rentang(pasang_param(ganti_bahan(s, "FR4", "4.3", "0.025", b), param), 0.45, 3.8), (1, 2, 3))
    P = nilai(param)
    awas = ["f0 adalah batas BAWAH pita. Pancaran ke arah bukaan (+y)."]
    papan_wajar(P, awas, P["W"], P["Lf"] + P["Lt"])
    stop = ["saluran catunya terlalu lebar untuk frekuensi ini. Pakai papan lebih tipis."] if wf > 0.35 * P["Wg"] else []

    def planar(p):
        Q = nilai([(k, p.get(k, v)) for k, v in param])
        atas, bawah = ([(hitung(x, Q), hitung(y, Q)) for x, y in t[:-1]] for t in tepi)
        return {"atas": [atas], "bawah": [bawah], "papan": (-Q["W"] / 2, Q["W"] / 2, 0, Q["Lf"] + Q["Lt"]), "h": h, "ybawah": 0}

    judul = f"Vivaldi antipodal, {b['nama']}"
    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "stop": stop, "awas": awas, "arah": (90, 90),
            "frek": "kL", "cocok": None, "pita": True, "planar": planar, "info": "",
            "ukuran": lambda P: [("Papan", f"{P['W']:.1f} x {P['Lf'] + P['Lt']:.1f} mm, tebal {h} mm"), ("Panjang tirus", f"{P['Lt']:.1f} mm"),
                       ("Saluran 50 ohm", f"{wf:.2f} mm"), ("Lebar ground di catuan", f"{P['Wg']:.1f} mm")]}


# ---------------------------------------------------------------- antena logam, tanpa papan
def kawat(jenis, f0):
    berkas, judul, asal = {"dipole": ("03_dipole_921.bas", "Dipole setengah gelombang", {"L": 151.3, "r": 1, "g": 2}),
                           "yagi": ("04_yagi3_921.bas", "Yagi 3 elemen",
                                    {"Lr": 157, "Ld": 151, "Ldir": 133, "sr": 61, "sd": 50, "r": 1, "g": 2})}[jenis]
    param = [("f0", str(f0)), ("kL", "1")] + [(k, f"kL*{v * 0.921:.5g}/f0" if k not in "rg" else skala(v * 0.921)) for k, v in asal.items()]
    s = monitor(rentang(pasang_param(isi_macro(berkas), param), 0.75, 1.3), (1,))
    nama = [("L", "Panjang total")] if jenis == "dipole" else [
        ("Lr", "Reflektor"), ("Ld", "Elemen catu"), ("Ldir", "Direktor"), ("sr", "Jarak reflektor ke catu"), ("sd", "Jarak catu ke direktor")]

    def ukuran(P):
        return [(n, f"{P[k]:.2f} mm") for k, n in nama] + [("Diameter kawat", f"{2 * P['r']:.2f} mm"), ("Celah catu", f"{P['g']:.2f} mm")]

    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "ukuran": ukuran, "stop": [], "arah": (90, 0),
            "awas": ["butuh balun kalau dicatu kabel koaksial. Boom dan penyangga tidak dimodelkan."], "frek": "kL", "cocok": None,
            "planar": None, "info": "Memancar " + ("ke segala arah mendatar." if jenis == "dipole" else "ke arah direktor (+x).")}


def helical(f0, lilitan):
    asal = {"Dh": 218.37, "S": 171.51, "rw": 2.5, "Dg": 514.52, "tg": 2, "Lt": 171.51, "Wt": 22.3, "ht": 10, "ts": 1, "h_feed": 15}
    param = [("f0", str(f0)), ("N", str(lilitan)), ("kW", "1")] + [
        (k, ("kW*" if k == "Wt" else "") + skala(v * 0.437)) for k, v in asal.items()]
    s = monitor(rentang(pasang_param(isi_macro("07_helix_aksial.bas"), param), 0.7, 1.35), (1,))
    P = nilai(param)
    judul = f"Helical {lilitan} lilitan, RHCP"
    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "stop": [], "arah": (0, 0), "sirkular": "RHCP",
            "awas": ["penyangga lilitan tidak dimodelkan."], "frek": None, "cocok": ("kW", 0.3, 2.5), "planar": None,
            "info": "Memancar searah sumbu lilitan (+z).",
            "ukuran": lambda P: [("Diameter lilitan", f"{P['Dh']:.1f} mm"), ("Jarak antar lilitan", f"{P['S']:.1f} mm"),
                       ("Panjang total", f"{lilitan * P['S']:.0f} mm"), ("Diameter kawat", f"{2 * P['rw']:.2f} mm"),
                       ("Diameter ground", f"{P['Dg']:.0f} mm"), ("Strip penyesuai (lebar x panjang)", f"{P['Wt']:.1f} x {P['Lt']:.1f} mm"),
                       ("Tinggi strip dari ground", f"{P['ht']:.2f} mm")]}


def horn(f0, gain):
    """Horn konik optimum: keliling mulut = 10^((G+2,82)/20) lambda."""
    dm = 10 ** ((gain + 2.82) / 20) / math.pi    # semua dalam lambda
    a, miring = 0.3513, dm**2 / 3
    lc = math.sqrt(miring**2 - dm**2 / 4) * (1 - 2 * a / dm)
    param = [("f0", str(f0)), ("a", skala(a * C)), ("Lg", skala(1.171 * C)), ("dm", skala(dm * C)), ("Lc", skala(lc * C)), ("tw", skala(0.078 * C))]
    s = monitor(rentang(pasang_param(isi_macro("10_horn_konik_ku.bas"), param), 0.915, 1.085), (1,))
    P = nilai(param)
    judul = f"Horn konik {gain:g} dBi"
    return {"judul": judul, "f0": f0, "param": param, "macro": kepala(judul) + s, "stop": [], "arah": (0, 0),
            "awas": ["dicatu waveguide lingkaran. Transisi ke kabel tidak dimodelkan."], "frek": None, "cocok": None, "planar": None,
            "info": "Memancar ke arah mulut (+z).",
            "ukuran": lambda P: [("Diameter dalam waveguide", f"{2 * P['a']:.2f} mm"), ("Panjang waveguide", f"{P['Lg']:.1f} mm"),
                       ("Diameter mulut", f"{P['dm']:.1f} mm"), ("Panjang corong", f"{P['Lc']:.1f} mm"), ("Tebal dinding", f"{P['tw']:.2f} mm")]}


# ---------------------------------------------------------------- konektor SMA
def dengan_sma(macro, P, pl):
    """Ganti port tepi papan dengan konektor SMA ujung papan (coax PTFE 50 ohm) dan port di ujung coax."""
    h, t, y = pl["h"], P["t"], pl["ybawah"]
    zc, yo = h + t + 0.635, y - 0.5              # pin menumpang di atas saluran; badan mundur 0,5 mm supaya tidak korslet
    yp = yo - 8

    def kotak(n, x0, x1, y0, y1, z0, z1):
        return brick(n, "PEC", *(f"{v:.4f}" for v in (x0, x1, y0, y1)), (f"{z0:.4f}", f"{z1:.4f}")).replace('""Antenna""', '""SMA""')

    def silinder(n, bahan, r, y0, y1):
        return L("With Cylinder", "    .Reset", f'    .Name "{n}"', '    .Component "SMA"', f'    .Material "{bahan}"', f'    .OuterRadius "{r}"',
                 '    .InnerRadius "0"', '    .Axis "y"', f'    .Yrange "{y0:.4f}", "{y1:.4f}"', '    .Xcenter "0"', f'    .Zcenter "{zc:.4f}"',
                 '    .Segments "0"', "    .Create", "End With")

    bahan = L("With Material", "    .Reset", '    .Name "PTFE"', '    .Folder ""', '    .FrqType "all"', '    .Type "Normal"',
              '    .SetMaterialUnit "GHz", "mm"', '    .Epsilon "2.08"', '    .Mu "1.0"', '    .TanD "0.0004"', '    .TanDFreq "10.0"',
              '    .TanDGiven "True"', '    .TanDModel "ConstTanD"', '    .Colour "0.9", "0.9", "0.9"', "    .Create", "End With")
    geo = kotak("Badan", -3.175, 3.175, yp, yo, min(-t - 1, zc - 3.175), zc + 3.175)
    geo += silinder("Isolator", "PTFE", 2.05, yp, yo) + L('Solid.Insert "SMA:Badan", "SMA:Isolator"')
    geo += silinder("Pin", "PEC", 0.635, yp, y + 2) + L('Solid.Insert "SMA:Isolator", "SMA:Pin"')
    geo += kotak("Solder", -0.5, 0.5, y, y + 2, h + t, zc) + L('Solid.Add "SMA:Pin", "SMA:Solder"')
    for n, s in (("Kaki1", 1), ("Kaki2", -1)):
        geo += kotak(n, *sorted((s * 2.2, s * 3.175)), yo, y + 4, -t - 1, -t) + L(f'Solid.Add "SMA:Badan", "SMA:{n}"')
    # tanpa ini sel mesh lebih besar daripada celah coax, sehingga pin dianggap korslet ke badan
    geo += L(*(f'Solid.SetMeshStepWidth "SMA:{n}", "0.35", "1", "0.35"' for n in ("Pin", "Isolator")))
    # sel dekat model paling besar sekitar 2 mm; di frekuensi rendah mesh bawaan terlalu kasar untuk konektor sekecil ini
    rapat = min(max(15, math.ceil(C / (1.2 * P["f0"]) / 2)), 120)
    geo += L("With MeshSettings", '    .SetMeshType "Hex"', f'    .Set "StepsPerWaveNear", "{rapat}"', "End With")
    awal = '    s = ""\n'
    k = macro.index('    AddToHistory "port 1"')
    i = macro.rindex(awal, 0, k)
    port = macro[i:k]
    for sumbu, (a, b) in (("X", (-2.3, 2.3)), ("Y", (yp, yp)), ("Z", (zc - 2.3, zc + 2.3))):
        port, n = re.subn(rf'\.{sumbu}range ""[^\n]*?"" & vbLf', f'.{sumbu}range ""{a:.4f}"", ""{b:.4f}""" & vbLf', port, count=1)
        assert n == 1
    return (macro[:i] + awal + bahan + '    AddToHistory "define material: PTFE", s\n\n' + awal + geo
            + '    AddToHistory "konektor SMA", s\n\n' + port + macro[k:])


# ---------------------------------------------------------------- geometri bantu
def hitung(rumus, P):
    return eval(rumus, {"exp": math.exp, "sin": math.sin, "cos": math.cos, "pi": math.pi, "__builtins__": {}}, P)


def persegi(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def kontur(op):
    """Gabungkan persegi (+1 tambah, -1 potong, berurutan) menjadi garis tepi. Luar berlawanan jarum jam, lubang searah."""
    xs = sorted({round(v, 6) for o in op for v in o[1:3]})
    ys = sorted({round(v, 6) for o in op for v in o[3:5]})
    isi = set()
    for tanda, x0, x1, y0, y1 in op:
        sel = {(i, j) for i in range(len(xs) - 1) if x0 - 1e-6 <= xs[i] and xs[i + 1] <= x1 + 1e-6
               for j in range(len(ys) - 1) if y0 - 1e-6 <= ys[j] and ys[j + 1] <= y1 + 1e-6}
        isi = isi | sel if tanda > 0 else isi - sel
    sisi = {}
    for i, j in isi:                            # tembaga selalu di kiri arah jalan
        for a, b, tetangga in (((i, j), (i + 1, j), (i, j - 1)), ((i + 1, j), (i + 1, j + 1), (i + 1, j)),
                               ((i + 1, j + 1), (i, j + 1), (i, j + 1)), ((i, j + 1), (i, j), (i - 1, j))):
            if tetangga not in isi:
                sisi.setdefault(a, []).append(b)
    hasil = []
    while sisi:
        awal = kini = next(iter(sisi))
        jalan = []
        while True:
            jalan.append(kini)
            kini_baru = sisi[kini].pop()
            if not sisi[kini]:
                del sisi[kini]
            kini = kini_baru
            if kini == awal:
                break
        n = len(jalan)
        sudut = [p for k, p in enumerate(jalan) if not (jalan[k - 1][0] == p[0] == jalan[(k + 1) % n][0]
                                                        or jalan[k - 1][1] == p[1] == jalan[(k + 1) % n][1])]
        hasil.append([(xs[i], ys[j]) for i, j in sudut])
    return hasil


def luas(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
