"""Jalankan: python tools/test_buat_antena.py (tidak butuh CST)"""
import contextlib
import io
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import antena
import buat_antena as a
import laporan
import run_cst as r
from antena import BAHAN, luas, tebal_saran
from buat_array import nilai


def bahan(nama, f0, h=None):
    er, tand, tebal = BAHAN[nama]
    return {"nama": nama, "er": er, "tand": tand, "h": h or tebal_saran(er, tand, tebal, f0), "f0": f0}


def isi(macro, folder):
    m = Path(folder) / "x.bas"
    m.write_text(macro, encoding="utf-8")
    kode = r.baca_macro(m)
    teks = "\n".join(k for _, k in kode)
    assert teks.count("With ") == teks.count("End With")
    dikenal = set(re.findall(r'MakeSureParameterExists "(\w+)"', teks)) | {"sqr", "exp", "atn", "sin", "cos", "pi", "t"}
    for rumus in re.findall(r'\.(?:[XYZ]range|LineTo|Point|[A-Z]\w*Radius|[XYZ]center|SetP[12]|MonitorValue|Law[XYZ]) (.*)', teks):
        for n in re.findall(r"[A-Za-z_]\w*", rumus.replace('"False"', "")):
            assert n in dikenal, (n, rumus)
    return [j for j, _ in kode], teks


# semua jenis papan, semua bahan, banyak frekuensi
jadi = ditolak = 0
with TemporaryDirectory() as t:
    for jenis in (j for j in a.JENIS if j not in a.LOGAM):
        for nama in BAHAN:
            for f0 in (0.433, 0.915, 1.575, 2.4, 3.5, 5.8, 10, 12):
                d = a.rancang(jenis, f0, bahan(nama, f0), lhcp=nama == "FR4")
                if d["stop"]:
                    ditolak += 1
                    continue
                jadi += 1
                info = jenis, nama, f0
                P, pl = nilai(d["param"]), d["planar"]({})
                x0, x1, y0, y1 = pl["papan"]
                if jenis in a.PATCH and jenis != "1x1":  # semua patch harus ada dan tidak saling tumpang
                    n = eval(jenis.replace("x", "*"))
                    assert luas(pl["atas"][0]) > 0.8 * n * P["Wp"] * P["Lp"], info
                assert len(pl["atas"]) == 1, (info, "tembaga atas harus satu kepingan")
                for p in pl["atas"] + pl["bawah"]:
                    assert all(x0 - 1e-6 <= x <= x1 + 1e-6 and y0 - 1e-6 <= y <= y1 + 1e-6 for x, y in p), info
                assert min(y for _, y in pl["atas"][0]) < y0 + 1e-6, (info, "saluran catu harus sampai tepi papan")
                judul, teks = isi(d["macro"], t)
                assert f'.Epsilon "{BAHAN[nama][0]}"' in teks and f'"f0", "{f0}"' in teks and "farfield (x1)" in teks, info
                judul, teks = isi(antena.dengan_sma(d["macro"], P, pl), t)
                assert judul.index("konektor SMA") < judul.index("port 1") and teks.count(".PortNumber") == 1
    for f0 in (0.145, 0.437, 0.921, 2.4, 11.7, 30):
        for jenis in a.LOGAM:
            _, teks = isi(a.rancang(jenis, f0)["macro"], t)
            assert f'"f0", "{f0}"' in teks

    # macro yang sudah terbukti di CST harus kembali ke ukuran aslinya
    for d, berkas in ((antena.vivaldi(bahan("FR4", 2.34, 1.6)), "05_vivaldi_antipodal_uwb"), (antena.helical(0.437, 5), "07_helix_aksial"),
                      (antena.horn(11.7, 18), "10_horn_konik_ku"), (antena.sirkular(bahan("RT5880", 1.57542, 1.575)), "06_patch_gnss_cp_1g575"),
                      (antena.kawat("yagi", 0.921), "04_yagi3_921")):
        asli = nilai(re.findall(r'MakeSureParameterExists ""(\w+)"", ""([^"]+)""', (antena.MACRO / f"{berkas}.bas").read_text(encoding="utf-8")))
        P = nilai(d["param"])
        for k, v in asli.items():
            # Ct dan Wt patch GNSS sudah disetel di CST, jadi hanya didekati hitungan awal
            batas = 0.01 if k not in ("Ct", "Wt") or "gnss" not in berkas else 1
            assert abs(P[k] / v - 1) < batas, (berkas, k, P[k], v)

    # dari RHCP ke LHCP = cermin
    kiri, kanan = (antena.sirkular(bahan("RT5880", 2.4), s)["planar"]({})["atas"][0] for s in (True, False))
    bulat = lambda p: {(round(x, 4), round(y, 4)) for x, y in p}
    assert bulat(kiri) == {(-x, y) for x, y in bulat(kanan)} != bulat(kanan)

    # file cetak
    pl = antena.patch("2x2", bahan("RT5880", 2.4))["planar"]({})
    laporan.file_cetak(Path(t), "tes", pl)
    assert (Path(t) / "tes.dxf").read_text().count("POLYLINE") == 3 and (Path(t) / "tes_gerber.zip").stat().st_size > 500
assert jadi > 380, (jadi, ditolak)

# array dengan port terpisah: satu keping tembaga dan satu port per kolom, tidak saling menyentuh
with TemporaryDirectory() as t:
    for jenis in a.TERPISAH:
        for nama in BAHAN:
            for f0 in (0.915, 2.442, 5.8):
                d, n, m = a.rancang(jenis, f0, bahan(nama, f0), terpisah=True), *map(int, jenis.split("x")[::-1])
                assert not d["stop"], (jenis, nama, f0, d["stop"])
                P = nilai(d["param"])
                pl, (judul, teks) = d["planar"]({}), isi(d["macro"], t)
                assert len(pl["atas"]) == n and all(luas(p) > 0.8 * m * P["Wp"] * P["Lp"] for p in pl["atas"])
                assert [j for j in judul if j.startswith("port ")] == [f"port {i + 1}" for i in range(n)]
                assert teks.count(".PortNumber") == n and '.StimulationPort "All"' in teks
                assert abs(nilai(d["param"])["dx"] - 299.792458 / f0 / 2) < 0.01
                laporan.file_cetak(Path(t), "tes", pl)
                assert (Path(t) / "tes.dxf").read_text().count("POLYLINE") == n + 2

# menggabungkan pola empat port ideal berjarak 0,5 lambda: 90 derajat per patch membelokkan berkas 30 derajat
E = {}
for n in range(1, 5):
    for bidang in ("XZ", "YZ"):
        fase = lambda s: math.pi * (n - 2.5) * math.sin(math.radians(s)) if bidang == "XZ" else 0
        E[n, bidang] = [(s, 0, 2 * complex(math.cos(fase(s)), math.sin(fase(s)))) for s in range(0, 360, 3)]
lurus = laporan.analisis({"XZ": a.gabung(E, 4, "XZ", 0)})
assert abs(lurus["gain"] - 10 * math.log10(16)) < 0.01 and abs(lurus["lebar"]["XZ"] - 26) < 1.5
for langkah, arah in ((90, -30), (-90, 30)):
    pola = dict(a.gabung(E, 4, "XZ", langkah))
    assert abs(pola[arah % 360] - 10 * math.log10(16)) < 0.01, (langkah, arah)
S = {"S1,1": ([1, 2], [0.1, 0.5]), "S2,1": ([1, 2], [0.9, 0.9]), "S2,2": ([1, 2], [0.3j, 0.2])}
assert a.port_terburuk({"s": S})["s"]["S1,1"] == ([1, 2], [0.3, 0.5])



# pita WiFi 2,4 GHz: FR4 harus naik ke 3,2 mm, dan target mustahil harus ditolak
er, tand, tebal = BAHAN["FR4"]
assert tebal_saran(er, tand, tebal, 2.44) == 1.6 and tebal_saran(er, tand, tebal, 2.44, 83.5) == 3.2
assert tebal_saran(er, tand, tebal, 2.44, 400) is None
assert tebal_saran(er, tand, tebal, 2.44, 10) == 1.6, "papan tidak boleh lebih tipis dari saran biasa"

# gabungan persegi: luas dan lubang
k = antena.kontur([(1, 0, 4, 0, 4), (-1, 1, 2, 1, 2), (1, 4, 6, 1, 2)])
assert len(k) == 2 and abs(sum(map(luas, k)) - 17) < 1e-9

# pola radiasi: cos^2 di atas papan -> lebar berkas 90 derajat, lobe belakang -20 dB
dBi = lambda x: 10 * math.log10(max(x, 1e-9))
bidang = [(s, dBi(10 * max(math.cos(math.radians(s)), 0) ** 2 + (0.1 if 135 < s < 225 else 0))) for s in range(0, 360, 3)]
i = laporan.analisis({"XZ": bidang, "XY": [(s, -10) for s in range(0, 360, 3)]})
assert abs(i["gain"] - 10) < 0.01 and i["bidang"] == "XZ" and abs(i["lebar"]["XZ"] - 90) < 1 and abs(i["lobe"] + 20) < 0.1 and "XY" not in i["lebar"]
i = laporan.analisis({"XY": [(s, 2.1) for s in range(0, 360, 3)]})
assert i["lebar"]["XY"] is None and i["lobe"] is None


# penyetelan otomatis dengan antena tiruan
class Prj:
    terbuka = 0

    def __init__(self):
        Prj.terbuka += 1

    def close(self):
        Prj.terbuka -= 1


def jalan(sim, d, maks, pita=0):
    Prj.terbuka = 0
    with contextlib.redirect_stdout(io.StringIO()) as o:
        p, u, _ = a.setel(sim, d, maks, pita)
    assert Prj.terbuka == 1, "hanya project terbaik yang boleh tetap terbuka"
    return p, u, o.getvalue()


def resonator(f0, fr, z0, monitor=({"monitor": "farfield (x1)", "abs": "5", "rhcp": "5", "lhcp": "0"},)):
    fs = [f0 * (0.8 + i * 0.0004) for i in range(1001)]
    z = [z0 / (1 + 1j * 40 * (f / fr - fr / f)) for f in fs]
    return {"s": {"S1,1": (fs, [(x - 50) / (x + 50) for x in z])}, "ff": list(monitor), "prj": Prj()}


d = antena.patch("1x1", bahan("RT5880", 2.4))
kl0 = nilai(d["param"])["kL"]
for geser, tepi in ((0.97, 220), (1.03, 220), (0.98, 130), (1.0, 420), (0.96, 330)):
    _, u, log = jalan(lambda p, _: resonator(2.4, 2.4 * geser * kl0 / p["kL"], tepi * math.cos(math.pi * p["ry"]) ** 2), d, 5)
    assert u["s0"] < -12, (geser, tepi, log)

# setelan teliti: resonansi harus jatuh tepat di f0 walau titik awalnya meleset
for geser, tepi in ((0.97, 220), (1.02, 300), (1.004, 260)):
    Prj.terbuka = 0
    with contextlib.redirect_stdout(io.StringIO()) as log:
        p, u, _ = a.setel(lambda p, _: resonator(2.4, 2.4 * geser * (kl0 / p["kL"]) ** 0.9, tepi * math.cos(math.pi * p["ry"]) ** 2), d, 7, teliti=True)
    assert abs(u["fmin"] / 2.4 - 1) <= a.TELITI and u["s0"] <= -20, (geser, tepi, log.getvalue())

# geser frekuensi: perintahnya bisa dibaca ulang, dan kL-nya dibawa dari hasil lama
with TemporaryDirectory() as t:
    a.KELUARAN = Path(t)
    for args in ("2x2 FR4 2.4 1.6", "2x4 RO4003C 2.4 1.524 terpisah", "1x1 Lain 2.4 1.6 er=4.4 tand=0.02 pita=40", "sirkular RT5880 1.575 1.575 lhcp",
                 "helical 0.437 n=7", "horn 11.7 gain=15"):
        jenis, f0, b, o, _ = a.dari_permintaan(args.split())
        assert sorted(a.perintah(jenis, f0, b, o)) == sorted(args.split()), args
    lama = Path(t) / "2x4_terpisah_RO4003C_2p4GHz_2"
    lama.mkdir()
    d = a.dari_permintaan("2x4 RO4003C 2.4 1.524 terpisah".split())[-1]
    (lama / f"{lama.name}.bas").write_text(a.terapkan(d, {"kL": 0.97, "ry": 0.25})[0], encoding="utf-8")
    (lama / "ringkasan.txt").write_text("x\n\nResonansi                             2.3760 GHz, -20.0 dB\n", encoding="utf-8")
    assert a.baca_perintah(lama)["args"] == ["2x4", "RO4003C", "2.4", "1.524", "terpisah"]
    baru = a.dari_permintaan("2x4 RO4003C 2.437 1.524 terpisah".split())[-1]
    p = a.titik_awal(baru, lama.name)
    assert abs(p["kL"] - 0.97 * 2.376 / 2.4) < 1e-9 and p["ry"] == 0.25

d = antena.helical(0.437, 5)
for z in (25, 90):
    _, u, log = jalan(lambda p, _: resonator(0.437, 0.437, z * p["kW"]), d, 5)
    assert u["s0"] < -15, (z, log)

d = antena.sirkular(bahan("FR4", 2.4))
faktor = [float(x) for x in re.findall(r"farfield \(x([\d.]+)\)", d["macro"])]
for geser, sudut in ((0.985, 1.0), (1.02, 1.15), (1.0, 0.88), (0.97, 1.1)):
    def sim(p, _nama):
        ff = []
        for x in faktor:                        # komponen silang nol tepat di frekuensi dan potongan yang benar
            silang = abs(complex((x - geser / p["kL"]) * 12, (p["kC"] / sudut - 1) * 2))
            ff.append({"monitor": f"farfield (x{x:g})", "abs": "5", "rhcp": "5", "lhcp": str(5 * silang**2)})
        return resonator(2.4, 2.4 * geser / p["kL"], 60, ff)
    _, u, log = jalan(sim, d, 6)
    assert u["ar"] < 2 and u["kutub"] == "RHCP", (geser, sudut, log)

d = antena.cakram(bahan("FR4", 3.1))
for geser in (1.15, 0.8, 1.0):
    def sim(p, _nama):
        fs, bawah = [3.1 * (0.6 + 0.0034 * i) for i in range(1001)], 3.1 * geser / p["kL"]
        return {"s": {"S1,1": (fs, [0.2 if f >= bawah else 0.7 for f in fs])}, "ff": [], "prj": Prj()}
    _, u, log = jalan(sim, d, 5)
    assert 0.9 * 3.1 <= u["bawah"] <= 3.1, (geser, log)
print(f"OK ({jadi} kombinasi papan bisa dibuat, {ditolak} ditolak dengan alasan)")
