"""Pilih jenis antena, bahan, dan frekuensi, lalu simulasikan di CST. Dipanggil oleh BUAT_ANTENA.bat.

Tanpa menu:
  BUAT_ANTENA.bat 2x2 FR4 2.4                 jenis (array: baris x kolom), bahan, GHz, lalu tebal papan (mm) kalau mau
  BUAT_ANTENA.bat 1x1 FR4 2.44 pita=83.5 sma  pita minimal (MHz), konektor SMA
  BUAT_ANTENA.bat sirkular RT5880 1.575 lhcp  polarisasi sirkular, bawaannya RHCP
  BUAT_ANTENA.bat yagi 0.921                  dipole, yagi, helical (n=5), dan horn (gain=18) tanpa bahan
Project CST, S11, pola radiasi, laporan, dan file cetak disimpan di antena_buatan/<nama>/.
"""
import csv
import math
import re
import sys
import traceback
import webbrowser
from pathlib import Path

import antena
from antena import BAHAN, lebar_pita, tebal_saran
from buat_array import nilai
from laporan import analisis, file_cetak, tulis
from run_cst import ar_db, korslet, model, simulasi, vba_pola

ROOT = Path(__file__).resolve().parent.parent
BARIS, KOLOM = (1, 2, 4), (2, 4, 8)
PATCH = ("1x1", *(f"{b}x{k}" for b in BARIS for k in KOLOM))
LOGAM = ("dipole", "yagi", "helical", "horn")   # tanpa papan
JENIS = (*PATCH, "sirkular", "cakram", "vivaldi", *LOGAM)


def batas_frek(jenis):
    return (0.1, 40) if jenis in LOGAM else (0.3, 15)


def rancang(jenis, f0, b=None, lhcp=False, n=5, gain=18):
    if jenis in PATCH:
        return antena.patch(jenis, b)
    if jenis == "sirkular":
        return antena.sirkular(b, lhcp)
    if jenis in ("cakram", "vivaldi"):
        return getattr(antena, jenis)(b)
    return {"helical": lambda: antena.helical(f0, n), "horn": lambda: antena.horn(f0, gain)}.get(jenis, lambda: antena.kawat(jenis, f0))()


def terapkan(d, p):
    """Desain yang sama dengan parameter hasil penyetelan."""
    macro = d["macro"]
    for k, v in p.items():
        macro, n = re.subn(rf'(MakeSureParameterExists ""{k}"", "")[^"]*(?="")', rf"\g<1>{v:.4f}", macro)
        assert n == 1, k
    return macro, nilai([(k, f"{p[k]:.4f}" if k in p else v) for k, v in d["param"]])


# ---------------------------------------------------------------- membaca hasil
def desibel(h):
    f, s = h["s"]["S1,1"]
    return f, [20 * math.log10(max(abs(x), 1e-6)) for x in s]


def ukur(h, d, pita=0):
    f, db = desibel(h)
    f0 = d["f0"]
    k = min((i for i in range(len(f)) if abs(f[i] / f0 - 1) < 0.1), key=lambda i: db[i])
    n = a = c = min(range(len(f)), key=lambda i: abs(f[i] - f0))
    if db[n] < -10:
        while a > 0 and db[a - 1] < -10:
            a -= 1
        while c < len(f) - 1 and db[c + 1] < -10:
            c += 1
    u = {"fmin": f[k], "smin": db[k], "s0": db[n], "f1": f[a], "f2": f[c], "bw": 1000 * (f[c] - f[a]), "mentok": a == 0 or c == len(f) - 1,
         "skor": max(v for x, v in zip(f, db) if x == f[n] or abs(x - f0) <= pita / 2000)}
    u["lulus"] = u["skor"] <= (-10 if pita else -15)
    faktor = [(float(re.search(r"x([\d.]+)", b["monitor"])[1]), b) for b in h["ff"]]
    tengah = next((b for x, b in faktor if x == 1), None)
    u["gain"] = 10 * math.log10(max(float(tengah["abs"]), 1e-9)) if tengah else float("nan")
    if d.get("pita"):                           # batas bawah: mulai di sini S11 bertahan di bawah -10 dB
        u["bawah"] = next((f[i] for i in range(len(f)) if f[i] * 1.1 < f[-1]
                           and all(v < -10 for x, v in zip(f[i:], db[i:]) if x <= f[i] * 1.1)), None)
        u["skor"] = max(v for x, v in zip(f, db) if f0 <= x <= 1.5 * f0)
        u["lulus"] = bool(u["bawah"]) and 0.9 * f0 <= u["bawah"] <= f0
    titik = [(x, ar_db(float(b["rhcp"]), float(b["lhcp"]))) for x, b in faktor if float(b["rhcp"]) + float(b["lhcp"]) > 0]
    if d.get("sirkular") and tengah and titik:
        u["ar"], u["titik_ar"] = dict(titik).get(1, 99), titik
        u["kutub"] = "RHCP" if float(tengah["rhcp"]) > float(tengah["lhcp"]) else "LHCP"
        if len(titik) > 1:                      # patch: axial ratio lebih sulit daripada S11, jadi itu yang dinilai
            u["skor"] = u["ar"] + max(0, u["s0"] + 10)
            u["lulus"] = u["ar"] < 1.5 and u["s0"] < -10
    return u


def setel(sim, d, maks, pita=0):
    """Ulangi simulasi sambil menggeser parameter. -> (parameter, ukuran, hasil) terbaik"""
    P, frek, cocok = nilai(d["param"]), d["frek"], d["cocok"]
    p = {k: P[k] for k in (frek, cocok and cocok[0]) if k}
    cp_patch = d.get("sirkular") and frek
    terbaik, acuan, faktor, maju = None, None, 1.08 if cp_patch else 1.2, False
    if not p:
        maks = 1
    for i in range(1, maks + 1):
        try:
            h = sim(p, f"run{i}")
        except Exception:
            if terbaik is None:
                raise
            print("  Simulasi ini gagal, pakai hasil terbaik sebelumnya.")
            break
        u = ukur(h, d, pita)
        print("  S11 {s0:.1f} dB di f0, minimum {smin:.1f} dB di {fmin:.4f} GHz, gain {gain:.1f} dBi".format(**u)
              + (f", axial ratio {u['ar']:.1f} dB" if "ar" in u else ""), flush=True)
        buang = terbaik
        if terbaik is None or u["skor"] < terbaik[1]["skor"] or (u["lulus"] and not terbaik[1]["lulus"]):
            terbaik = dict(p), u, h
        else:
            buang = p, u, h
        if buang and buang[2].get("prj"):
            buang[2]["prj"].close()
        if u["lulus"]:
            break
        if d.get("pita"):                       # geser batas bawah pita sedikit di bawah f0
            if not u["bawah"]:
                break
            p = {**p, frek: p[frek] * u["bawah"] / (0.97 * d["f0"])}
            continue
        if cp_patch:
            if "titik_ar" not in u:
                print("  Farfield tidak terbaca, axial ratio tidak bisa disetel.")
                break
            geser, mutu = min(u["titik_ar"], key=lambda t: t[1])
        else:
            geser, mutu = (u["fmin"] / d["f0"], u["smin"]) if frek else (1, u["s0"])
        if abs(geser - 1) > 0.0015:
            p = {**p, frek: p[frek] * geser}
        elif not cocok:
            break
        else:                                   # frekuensi sudah pas, kecocokannya belum
            nama, kecil, besar = cocok
            if acuan is None and pita and u["s0"] < -15:
                faktor = 0.93                   # tinggal pitanya: inset sedikit lebih dangkal melebarkan pita
            if acuan and mutu > acuan[1]:
                p = {**p, nama: acuan[0]}       # memburuk: kembali, arah lain, langkah lebih kecil kalau optimum sudah terlewati
                faktor, maju = (1 / math.sqrt(faktor) if maju else 1 / faktor), True
            else:
                acuan, maju = (p[nama], mutu), acuan is not None
            p = {**p, nama: min(max(p[nama] * faktor, kecil), besar)}
    return terbaik


def baca_pola(prj, file):
    """-> {bidang: [(sudut, dBi)]}, atau {} kalau CST tidak bisa membacanya"""
    try:
        model(prj)._execute_vba_code(vba_pola("farfield (x1)", file))
        pola = {}
        for bidang, a, g in csv.reader(file.open(), delimiter=";"):
            pola.setdefault(bidang, []).append((float(a), 10 * math.log10(max(float(g), 1e-9))))
        return pola if all(len(t) > 1 and max(g for _, g in t) > -60 for t in pola.values()) else {}
    except Exception:
        print("  Pola radiasi tidak terbaca:\n" + traceback.format_exc())
        return {}


# ---------------------------------------------------------------- menu
def pilih(judul, daftar):
    """Daftar mendatar, Enter = pilihan pertama."""
    kunci = list(daftar)
    print(f"\n{judul}\n  " + "   ".join(f"{i}. {daftar[k]}" for i, k in enumerate(kunci, 1)))
    while True:
        j = input("Pilih [1]: ").strip() or "1"
        if j.isdigit() and 1 <= int(j) <= len(kunci):
            return kunci[int(j) - 1]
        print(f"  Ketik nomor 1 sampai {len(kunci)}.")


def salah_satu(teks, boleh, bawaan):
    while True:
        j = input(f"{teks} ({', '.join(map(str, boleh))}) [{bawaan}]: ").strip() or str(bawaan)
        if j in map(str, boleh):
            return int(j)
        print(f"  Harus salah satu dari {', '.join(map(str, boleh))}.")


def angka(teks, kecil, besar, bawaan=None):
    while True:
        j = input(teks + (f" [{bawaan}]: " if bawaan is not None else ": ")).strip().replace(",", ".")
        if not j and bawaan is not None:
            return bawaan
        try:
            if kecil <= float(j) <= besar:
                return float(j)
        except ValueError:
            pass
        print(f"  Isi angka antara {kecil} dan {besar}.")


def tebal_untuk_pita(jenis, nama, f0, pita):
    """Papan paling tipis yang memenuhi pita (MHz), atau None setelah memberi tahu batasnya."""
    er, tand, tebal = BAHAN[nama]
    cp = jenis == "sirkular"
    h = tebal_saran(er, tand, tebal, f0, pita, cp)
    if h is None:
        bisa = [t for t in tebal if t * math.sqrt(er) * f0 / antena.C <= 0.06] or [min(tebal)]
        print(f"\nPatch {nama} di {f0:g} GHz paling lebar sekitar {max(lebar_pita(er, tand, t, f0, cp) for t in bisa) / 1.05:.0f} MHz. "
              "Kecilkan pitanya, ganti bahan, atau pakai cakram atau Vivaldi.")
    return h


def tanya_jenis():
    """-> (jenis, opsi)"""
    grup = pilih("Antena apa?", {"patch": "Patch", "array": "Array patch", "lebar": "Pita lebar", "logam": "Kawat, helical, horn"})
    if grup == "patch":
        p = pilih("Polarisasi?", {"1x1": "Linear", "rhcp": "Sirkular RHCP (GPS)", "lhcp": "Sirkular LHCP"})
        return ("1x1", {}) if p == "1x1" else ("sirkular", {"lhcp": p == "lhcp"})
    if grup == "array":
        print()
        baris = salah_satu("Jumlah baris", BARIS, 2)
        return f"{baris}x{salah_satu('Jumlah kolom', KOLOM, 2)}", {}
    if grup == "lebar":
        return pilih("Pancarannya?", {"cakram": "Segala arah (monopole cakram)", "vivaldi": "Terarah (Vivaldi)"}), {}
    jenis = pilih("Yang mana?", {"dipole": "Dipole", "yagi": "Yagi 3 elemen", "helical": "Helical", "horn": "Horn"})
    if jenis == "helical":
        return jenis, {"n": int(angka("Jumlah lilitan", 3, 10, 5))}
    return jenis, {"gain": angka("Gain yang dituju (dBi)", 12, 20, 18)} if jenis == "horn" else {}


def tanya():
    """-> (jenis, f0, bahan, opsi)"""
    while True:
        jenis, o = tanya_jenis()
        o["pita"], b = 0, None
        if jenis not in LOGAM:
            nama = pilih("Bahan papan?", {**{k: k for k in BAHAN}, "Lain": "Lain"})
        batas = batas_frek(jenis)
        f0 = angka("\nBatas bawah pita (GHz)" if jenis in ("cakram", "vivaldi") else "\nFrekuensi (GHz)", *batas)
        if jenis not in LOGAM:
            if nama == "Lain":
                er, tand, h = angka("Konstanta dielektrik (er)", 1.05, 12), angka("Tan delta", 0, 0.1), angka("Tebal papan (mm)", 0.1, 10)
            else:
                er, tand, tebal = BAHAN[nama]
                h = tebal_saran(er, tand, tebal, f0)
            if input(f"\nTebal papan {h} mm. Enter = lanjut, 1 = atur tebal, pita, dan konektor SMA: ").strip() == "1":
                if jenis in PATCH or jenis == "sirkular":
                    o["pita"] = angka("Lebar pita minimal (MHz), 0 = bebas", 0, 5000, 0)
                if nama != "Lain":
                    if o["pita"]:
                        h = tebal_untuk_pita(jenis, nama, f0, o["pita"])
                        if h is None:
                            continue
                    h = angka(f"Tebal papan (mm), umumnya {', '.join(map(str, tebal))}", 0.1, 10, h)
                o["sma"] = input("Simulasikan juga dengan konektor SMA? y/Enter = tidak: ").strip().lower() == "y"
            b = {"nama": nama, "er": er, "tand": tand, "h": h, "f0": f0}
        return jenis, f0, b, o


def dari_argumen(a):
    opsi = {k.lower(): v for k, _, v in (x.partition("=") for x in a if "=" in x)}
    kata = {x.lower() for x in a if x.lower() in ("sma", "lhcp", "rhcp", "sekali")}
    pos = [x for x in a if "=" not in x and x.lower() not in kata]
    salah = f"{__doc__}\nJenis: {', '.join(JENIS)}\nBahan: {', '.join(BAHAN)}"
    if set(opsi) - {"pita", "n", "gain"} or not pos or pos[0].lower() not in JENIS:
        sys.exit(salah)
    jenis, b = pos[0].lower(), None
    try:
        desimal = lambda x: float(x.replace(",", "."))
        o = {k: (int if k == "n" else desimal)(v) for k, v in opsi.items()}
        o.setdefault("pita", 0)
        f0 = desimal(pos[1 if jenis in LOGAM else 2])
        tebal_isi = desimal(pos[3]) if jenis not in LOGAM and len(pos) > 3 else None
    except (ValueError, IndexError):
        sys.exit(salah)
    kecil, besar = batas_frek(jenis)
    if not kecil <= f0 <= besar:
        sys.exit(f"Frekuensi harus {kecil} sampai {besar} GHz.")
    if not 3 <= o.get("n", 5) <= 10 or not 12 <= o.get("gain", 18) <= 20 or (tebal_isi is not None and not 0.1 <= tebal_isi <= 10):
        sys.exit("Batasnya: n 3 sampai 10, gain 12 sampai 20 dBi, tebal 0,1 sampai 10 mm.")
    if jenis not in PATCH and jenis != "sirkular":
        o["pita"] = 0
    if jenis not in LOGAM:
        nama = next((k for k in BAHAN if k.lower() == pos[1].lower()), None)
        if nama is None:
            sys.exit(salah)
        er, tand, tebal = BAHAN[nama]
        h = tebal_isi or (tebal_untuk_pita(jenis, nama, f0, o["pita"]) if o["pita"] else tebal_saran(er, tand, tebal, f0))
        if h is None:
            sys.exit(1)
        b = {"nama": nama, "er": er, "tand": tand, "h": h, "f0": f0}
    return jenis, f0, b, {**o, "lhcp": "lhcp" in kata, "sma": "sma" in kata, "sekali": "sekali" in kata}


def susun_hasil(d, u, info, pita):
    hasil = [("S11 di f0", f"{u['s0']:.1f} dB")]
    if d.get("pita"):
        atas = f"{u['f2']:.2f} GHz" + (" atau lebih (batas simulasi)" if u["mentok"] else "")
        hasil.append(("Pita S11 < -10 dB", f"{u['bawah']:.2f} GHz ke atas, dari f0 sampai {atas}" if u["bawah"] else "tidak ada"))
    else:
        hasil += [("Resonansi", f"{u['fmin']:.4f} GHz, {u['smin']:.1f} dB"),
                  ("Bandwidth", f"{u['bw']:.0f} MHz ({u['f1']:.3f} sampai {u['f2']:.3f} GHz{', dibatasi rentang simulasi' if u['mentok'] else ''})" if u["bw"] else "0 MHz")]
    if pita:
        cukup = u["f1"] <= d["f0"] - pita / 2000 and u["f2"] >= d["f0"] + pita / 2000
        if "titik_ar" in u:                     # patch sirkular: axial ratio juga harus < 3 dB sampai tepi pita
            t, tepi = u["titik_ar"], pita / 2000 / d["f0"]
            cukup = cukup and all(min(t, key=lambda x: abs(x[0] - 1 - s * tepi))[1] < 3 for s in (-1, 1))
        hasil.append((f"Target pita {pita:g} MHz", "tercapai" if cukup else "belum tercapai"))
    if "ar" in u:
        hasil.append(("Polarisasi", f"{u['kutub']}, axial ratio {u['ar']:.1f} dB di f0"))
    if info:
        hasil.append(("Gain maksimum", f"{info['gain']:.1f} dBi (realized), bidang {info['bidang']} {info['sudut']:.0f}°"))
        hasil += [(f"Lebar berkas bidang {k}", f"{v:.0f}°" if v else "segala arah") for k, v in info["lebar"].items()]
        if info["lobe"] is not None:
            hasil.append(("Lobe samping atau belakang", f"{info['lobe']:.1f} dB dari puncak"))
    else:
        hasil.append(("Gain di arah utama", f"{u['gain']:.1f} dBi (realized)"))
    return hasil


def main():
    print("=== BUAT ANTENA DI CST ===")
    while True:
        jenis, f0, b, o = dari_argumen(sys.argv[1:]) if len(sys.argv) > 1 else tanya()
        d = rancang(jenis, f0, b, **{k: v for k, v in o.items() if k in ("lhcp", "n", "gain")})
        print(f"\n{d['judul']}, {f0:g} GHz")
        papan = dict(d["ukuran"](nilai(d["param"]))).get("Papan")
        for x in filter(None, (papan and f"Papan {papan}", d["info"])):
            print(" ", x)
        for a in d["awas"]:
            print("CATATAN:", a)
        if not d["stop"]:
            break
        print("TIDAK BISA DIBUAT:", " ".join(d["stop"]))
        if len(sys.argv) > 1:
            sys.exit(1)
    if o.get("sma") and not d["planar"]:
        print("CATATAN: konektor SMA hanya untuk antena di papan, jadi dilewati.")
    maks = 1 if o.get("sekali") else 6 if jenis == "sirkular" else 5

    dasar = re.sub(r"[^\w]+", "p", "_".join([jenis, *([b["nama"]] if b else []), f"{f0:g}"])) + "GHz"
    folder, n = ROOT / "antena_buatan" / dasar, 2
    while folder.exists():                      # project lama mungkin masih terbuka di CST
        folder, n = ROOT / "antena_buatan" / f"{dasar}_{n}", n + 1
    folder.mkdir(parents=True)
    berkas = folder / f"{folder.name}.bas"
    berkas.write_text(d["macro"], encoding="utf-8")

    from cst.interface import DesignEnvironment
    import cst.results
    print("\nMembuka CST dan menjalankan solver. Jangan tutup CST.", flush=True)
    de = DesignEnvironment.connect_to_any_or_new()
    catatan, s_sma = list(d["awas"]), None
    with de.quiet_mode_enabled():
        p, u, h = setel(lambda q, r: simulasi(de, cst.results, berkas, f"{folder.name}_{r}", q, buka=True, arah=d["arah"]), d, maks, o["pita"])
        pola = baca_pola(h["prj"], folder / "pola_radiasi.csv")
        info = analisis(pola) if pola else None
        p = {k: round(v, 4) for k, v in p.items()}
        akhir, P = terapkan(d, p)
        berkas.write_text(akhir, encoding="utf-8")
        d["ukuran"] = d["ukuran"](P)
        pl = d["planar"](p) if d["planar"] else None
        if pl:
            file_cetak(folder, folder.name, pl)
        if pl and o.get("sma"):
            print("Simulasi dengan konektor SMA.", flush=True)
            sma = folder / f"{folder.name}_sma.bas"
            sma.write_text(antena.dengan_sma(akhir, P, pl), encoding="utf-8")
            try:
                hs = simulasi(de, cst.results, sma, sma.stem, buka=True, arah=d["arah"])
                hs["prj"].close()
                if korslet(folder / f"{sma.stem}.cst"):
                    raise RuntimeError("mesh di sekitar konektor terlalu kasar, pin dan badan SMA dianggap korslet")
                s_sma = list(zip(*desibel(hs)))
                us = ukur(hs, d, o["pita"])
                print("  S11 {s0:.1f} dB di f0, minimum {smin:.1f} dB di {fmin:.4f} GHz".format(**us), flush=True)
            except Exception:
                print("  Simulasi SMA gagal, hasil utama tetap dipakai:\n" + traceback.format_exc())
                catatan.append("simulasi dengan konektor SMA gagal.")
        try:
            model(h["prj"])._execute_vba_code('Sub Main\nSelectTreeItem "1D Results\\S-Parameters\\S1,1"\nEnd Sub')
        except Exception:
            pass                                # hanya memilih tampilan
    hasil = susun_hasil(d, u, info, o["pita"])
    if s_sma:
        hasil.append(("S11 di f0 dengan SMA", f"{us['s0']:.1f} dB"))
    if u["s0"] > -10:
        catatan.append("S11 belum di bawah -10 dB di f0.")
    if "ar" in u and u["ar"] > 3:
        catatan.append("axial ratio di atas 3 dB, polarisasinya belum benar-benar sirkular.")
    if "kutub" in u and u["kutub"] != d["sirkular"]:
        catatan.append(f"polarisasi yang keluar {u['kutub']}, padahal dirancang {d['sirkular']}.")
    ar = [(x * f0, a) for x, a in u.get("titik_ar", [])]
    teks = "\n".join([f"{d['judul']}, {f0:g} GHz", "", *(f"{k:38s}{v}" for k, v in hasil), "", *(f"{k:38s}{v}" for k, v in d["ukuran"]),
                      "", *(f"CATATAN: {c}" for c in catatan)]) + "\n"
    (folder / "ringkasan.txt").write_text(teks, encoding="utf-8")
    laporan = folder / "laporan.html"
    tulis(laporan, d, hasil, list(zip(*desibel(h))), s_sma, ar if len(ar) > 1 else None, pola, info, pl, catatan)
    print("\n=== HASIL ===")
    for k, v in hasil:
        print(f"{k:28s}{v}")
    print(f"\nUkuran dan grafik ada di laporan yang baru terbuka. Semua file: {folder}")
    webbrowser.open(laporan.as_uri())
    input("Tekan Enter untuk menutup jendela ini (CST tetap dipakai).")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan.")
    except Exception:
        traceback.print_exc()
        sys.exit("\nGAGAL. Salin pesan di atas kalau mau minta bantuan.")
