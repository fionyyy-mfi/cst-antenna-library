"""Pilih jenis antena, bahan, dan frekuensi, lalu simulasikan di CST. Dipanggil oleh BUAT_ANTENA.bat.

Tanpa menu: BUAT_ANTENA.bat 2x2 FR4 2.4        (jenis bahan GHz, opsional tebal mm)
Project CST, S11, farfield, dan ringkasan disimpan di antena_buatan/<nama>/.
"""
import math
import re
import sys
import traceback
from pathlib import Path

from buat_array import KL, macro, nilai, parameter
from patch_calc import C
from patch_cp_calc import KAL_L, panjang, q_dan_r
from run_cst import model, simulasi

ROOT = Path(__file__).resolve().parent.parent
JENIS = {"1x1": "Microstrip, satu patch", "1x2": "Array 1x2", "2x2": "Array 2x2", "1x4": "Array 1x4", "2x4": "Array 2x4"}
# er, tan delta, tebal yang umum dijual (mm). Cek lagi dengan datasheet papan yang dibeli.
BAHAN = {
    "FR4": (4.3, 0.025, (0.4, 0.8, 1.0, 1.6, 3.2)),
    "RT5880": (2.2, 0.0009, (0.254, 0.508, 0.787, 1.575, 3.175)),
    "RO4003C": (3.55, 0.0027, (0.203, 0.508, 0.813, 1.524)),
    "RO4350B": (3.66, 0.0037, (0.254, 0.508, 0.762, 1.524)),
    "RO3003": (3.0, 0.001, (0.25, 0.51, 0.76, 1.52)),
}
KAL_R = 0.929           # R tepi: CST / model, dari patch RT5880 2,4 GHz
F_MIN, F_MAX = 0.3, 15.0


def rancang(jenis, nama, er, tand, h, f0):
    """-> bahan dan ukuran awal untuk buat_array, plus perkiraan efisiensi"""
    baris, kolom = map(int, jenis.split("x"))
    target = 50 if kolom == 1 else 100          # patch array dicatu saluran 100 ohm
    kw = 1.0
    while True:
        W = kw * C / (2 * f0) * math.sqrt(2 / (er + 1))
        _, eff, r = q_dan_r(f0, er, h, tand, W, KAL_L * panjang(f0, er, h, W))
        r *= KAL_R
        if r >= 1.15 * target or kw <= 0.5:
            break
        kw -= 0.05
    ry = math.acos(math.sqrt(min(target / r, 1))) / math.pi
    return {"nama": nama, "er": er, "tand": tand, "h": h, "f0": f0, "kL": KL[baris, kolom],
            "ry": round(max(ry, 0.03), 4), "kW": round(kw, 2)}, eff


def periksa(jenis, b):
    """-> (masalah yang menghentikan, peringatan)"""
    baris, kolom = map(int, jenis.split("x"))
    P = nilai(parameter(baris, kolom, b))
    lam, stop, awas = P["lam0"], [], []
    tipis = min(v for k, v in P.items() if re.fullmatch(r"w\d+", k))
    if tipis < 0.15:
        stop.append(f"saluran tersempit {tipis:.2f} mm, terlalu tipis untuk dicetak. Pakai papan lebih tebal atau er lebih kecil.")
    if kolom > 1 and P["dx"] - P["Wp"] < P["w50"] + 4 * b["h"]:
        stop.append("jarak antar patch terlalu rapat. Pakai papan lebih tipis.")
    if baris == 2 and P["dy"] - P["Lp"] - P["s1"] - P.get("s2", 0) < P["w100"] + 2 * b["h"]:
        stop.append("er terlalu besar untuk dua baris: saluran baris atas menabrak patch baris bawah.")
    if b["h"] * math.sqrt(b["er"]) / lam > 0.04:
        awas.append("papan cukup tebal untuk frekuensi ini, hasil bisa meleset. Pertimbangkan papan lebih tipis.")
    if b["kW"] < 1:
        awas.append(f"patch dipersempit menjadi {100 * b['kW']:.0f}% supaya impedansinya cocok.")
    if P["Ws"] > 600 or P["yatas"] - P["ybawah"] > 600:
        awas.append("papan lebih dari 60 cm, sulit dicetak.")
    return stop, awas


def tebal_saran(er, pilihan, f0):
    """Papan paling tebal yang masih tipis secara listrik: bandwidth terlebar tanpa banyak gelombang permukaan."""
    cocok = [h for h in pilihan if h * math.sqrt(er) * f0 / C <= 0.033]
    return max(cocok) if cocok else min(pilihan)


def ukur(h, f0):
    f, s = h["s"]["S1,1"]
    db = [20 * math.log10(max(abs(x), 1e-6)) for x in s]
    k = min((i for i in range(len(f)) if abs(f[i] / f0 - 1) < 0.1), key=lambda i: db[i])
    n = a = c = min(range(len(f)), key=lambda i: abs(f[i] - f0))
    if db[n] < -10:
        while a > 0 and db[a - 1] < -10:
            a -= 1
        while c < len(f) - 1 and db[c + 1] < -10:
            c += 1
    gain = 10 * math.log10(max(float(h["ff"][0]["abs"]), 1e-9)) if h["ff"] else float("nan")
    return {"fmin": f[k], "smin": db[k], "s0": db[n], "bw": 1000 * (f[c] - f[a]), "gain": gain}


def tuning(sim, b, maks):
    """Geser kL untuk frekuensi, lalu ry untuk kecocokan impedansi. -> (parameter, ukuran, hasil) terbaik"""
    p, terbaik, acuan, faktor = {"kL": b["kL"], "ry": b["ry"]}, None, None, 1.2
    for i in range(1, maks + 1):
        try:
            h = sim(p, f"run{i}")
        except Exception:
            if terbaik is None:
                raise
            print("  Simulasi ini gagal, pakai hasil terbaik sebelumnya.")
            break
        u = ukur(h, b["f0"])
        print("  S11 {s0:.1f} dB di f0, minimum {smin:.1f} dB di {fmin:.4f} GHz, gain {gain:.1f} dBi".format(**u), flush=True)
        lama = terbaik
        if terbaik is None or u["s0"] < terbaik[1]["s0"]:
            terbaik = dict(p), u, h
            buang = lama
        else:
            buang = p, u, h
        if buang and buang[2].get("prj"):
            buang[2]["prj"].close()
        if u["s0"] <= -15:
            break
        if abs(u["fmin"] / b["f0"] - 1) > 0.0015:
            p = {**p, "kL": p["kL"] * u["fmin"] / b["f0"]}
        else:                                   # frekuensi sudah pas, impedansinya belum
            if acuan and u["smin"] > acuan[1]:
                p, faktor = {**p, "ry": acuan[0]}, 0.8
            else:
                acuan = p["ry"], u["smin"]
            p = {**p, "ry": min(max(p["ry"] * faktor, 0.02), 0.46)}
    return terbaik


def pilih(judul, daftar, bawaan):
    print(f"\n{judul}")
    kunci = list(daftar)
    for i, k in enumerate(kunci, 1):
        print(f"  {i}. {daftar[k]}")
    while True:
        j = input(f"Pilih 1-{len(kunci)} [{kunci.index(bawaan) + 1}]: ").strip()
        if not j:
            return bawaan
        if j.isdigit() and 1 <= int(j) <= len(kunci):
            return kunci[int(j) - 1]
        print("  Ketik nomornya saja.")


def angka(teks, kecil, besar, bawaan=None):
    while True:
        j = input(teks + (f" [{bawaan}]: " if bawaan else ": ")).strip().replace(",", ".")
        if not j and bawaan:
            return bawaan
        try:
            if kecil <= float(j) <= besar:
                return float(j)
        except ValueError:
            pass
        print(f"  Isi angka antara {kecil} dan {besar}.")


def tanya():
    jenis = pilih("Antena apa?", JENIS, "1x1")
    ket = {k: f"{k:8s} er {v[0]}, tan delta {v[1]}" for k, v in BAHAN.items()}
    nama = pilih("Bahan papan?", {**ket, "Lain": "Lainnya, isi sendiri"}, "FR4")
    f0 = angka("\nFrekuensi kerja (GHz), misalnya 2.4", F_MIN, F_MAX)
    if nama == "Lain":
        er, tand = angka("Konstanta dielektrik (er)", 1.05, 12), angka("Tan delta", 0, 0.1)
        return jenis, nama, er, tand, angka("Tebal papan (mm)", 0.1, 10), f0
    er, tand, tebal = BAHAN[nama]
    print(f"Tebal yang umum: {', '.join(map(str, tebal))} mm")
    return jenis, nama, er, tand, angka("Tebal papan (mm), Enter untuk saran", 0.1, 10, tebal_saran(er, tebal, f0)), f0


def dari_argumen(a):
    nama = next((k for k in BAHAN if k.lower() == a[1].lower()), None) if len(a) in (3, 4) else None
    if nama is None or a[0] not in JENIS:
        sys.exit(f"{__doc__}\nJenis: {', '.join(JENIS)}\nBahan: {', '.join(BAHAN)}")
    er, tand, tebal = BAHAN[nama]
    f0 = float(a[2].replace(",", "."))
    if not F_MIN <= f0 <= F_MAX:
        sys.exit(f"Frekuensi harus {F_MIN} sampai {F_MAX} GHz.")
    return a[0], nama, er, tand, float(a[3].replace(",", ".")) if len(a) == 4 else tebal_saran(er, tebal, f0), f0


def ukuran(jenis, b):
    P = nilai(parameter(*map(int, jenis.split("x")), b))
    baris = [f"Patch       : {P['Wp']:.2f} x {P['Lp']:.2f} mm (lebar x panjang), inset {P['y0']:.2f} mm, celah {P['g']:.2f} mm",
             "Saluran     : " + ", ".join(f"{k[1:]} ohm = {v:.2f} mm" for k, v in P.items() if re.fullmatch(r"w\d+", k)),
             f"Papan       : {P['Ws']:.0f} x {P['yatas'] - P['ybawah']:.0f} mm, tebal {b['h']} mm"]
    if "dx" in P:
        baris.append(f"Jarak patch : {P['dx']:.1f} mm" + (f" mendatar, {P['dy']:.1f} mm tegak" if "dy" in P else ""))
    return "\n".join(baris)


def main():
    print("=== BUAT ANTENA DI CST ===")
    while True:
        jenis, nama, er, tand, h, f0 = dari_argumen(sys.argv[1:]) if len(sys.argv) > 1 else tanya()
        b, eff = rancang(jenis, nama, er, tand, h, f0)
        stop, awas = periksa(jenis, b)
        print(f"\n{JENIS[jenis]}, {nama} (er {er}), {f0} GHz\n{ukuran(jenis, b)}\nPerkiraan efisiensi patch {100 * eff:.0f}%")
        for a in awas:
            print("CATATAN:", a)
        if not stop:
            break
        print("TIDAK BISA DIBUAT:", " ".join(stop))
        if len(sys.argv) > 1:
            sys.exit(1)
    maks = 5
    if len(sys.argv) == 1 and input("\nEnter = mulai dan setel otomatis (maks 5 simulasi), 1 = sekali simulasi saja: ").strip() == "1":
        maks = 1

    dasar = re.sub(r"[^\w]+", "p", f"{jenis}_{nama}_{f0:g}") + "GHz"
    folder, n = ROOT / "antena_buatan" / dasar, 2
    while folder.exists():                      # project lama mungkin masih terbuka di CST
        folder, n = ROOT / "antena_buatan" / f"{dasar}_{n}", n + 1
    folder.mkdir(parents=True)
    berkas = folder / f"{folder.name}.bas"
    berkas.write_text(macro(*map(int, jenis.split("x")), b, "dibuat lewat BUAT_ANTENA.bat."), encoding="utf-8")

    from cst.interface import DesignEnvironment
    import cst.results
    print("\nMembuka CST dan menjalankan solver. Jangan tutup CST.", flush=True)
    de = DesignEnvironment.connect_to_any_or_new()
    with de.quiet_mode_enabled():
        p, u, hasil = tuning(lambda q, r: simulasi(de, cst.results, berkas, f"{folder.name}_{r}", q, buka=True), b, maks)
        model(hasil["prj"])._execute_vba_code('Sub Main\nSelectTreeItem "1D Results\\S-Parameters\\S1,1"\nEnd Sub')
    b.update({k: round(v, 4) for k, v in p.items()})
    berkas.write_text(macro(*map(int, jenis.split("x")), b, "disimulasi lewat BUAT_ANTENA.bat."), encoding="utf-8")
    teks = (f"{JENIS[jenis]}, {nama} (er {er}, tan delta {tand}), {f0} GHz\n{ukuran(jenis, b)}\n\n"
            "S11 di f0   : {s0:.1f} dB\nResonansi   : {fmin:.4f} GHz, {smin:.1f} dB\nBandwidth   : {bw:.0f} MHz (S11 < -10 dB)\n"
            "Gain        : {gain:.1f} dBi (realized, tegak lurus patch)\n".format(**u))
    (folder / "ringkasan.txt").write_text(teks, encoding="utf-8")
    print(f"\n=== HASIL ===\n{teks}")
    if u["s0"] > -10:
        print("S11 belum di bawah -10 dB. Di CST, ubah ry (kecocokan) atau kL (frekuensi), tekan F7, lalu simulasi lagi.")
    print(f"Project terbuka di CST. Semua file ada di {folder}")
    input("Tekan Enter untuk menutup jendela ini (CST tetap dipakai).")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan.")
    except Exception:
        traceback.print_exc()
        sys.exit("\nGAGAL. Salin pesan di atas kalau mau minta bantuan.")
