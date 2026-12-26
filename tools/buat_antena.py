"""Hitung, simulasikan, dan setel antena di CST. Dipanggil oleh aplikasi.py (tampilan) atau BUAT_ANTENA.bat (perintah).

  BUAT_ANTENA.bat 2x2 FR4 2.4                 jenis (array: baris x kolom), bahan, GHz, lalu tebal papan (mm) kalau mau
  BUAT_ANTENA.bat 1x1 FR4 2.44 pita=83.5 sma  pita minimal (MHz), konektor SMA
  BUAT_ANTENA.bat 1x4 FR4 2.44 terpisah       tiap kolom punya port sendiri, untuk berkas yang bisa dibelokkan. 2x4 = 4 port, 2 patch per port
  BUAT_ANTENA.bat 1x1 FR4 2.4 teliti          setel sampai resonansinya pas di f0 (meleset paling banyak 0,05%)
  BUAT_ANTENA.bat 2x2 FR4 2.45 1.6 awal=2x2_FR4_2p4GHz   geser frekuensi, mulai dari hasil yang sudah ada
  BUAT_ANTENA.bat sirkular RT5880 1.575 lhcp  polarisasi sirkular, bawaannya RHCP
  BUAT_ANTENA.bat yagi 0.921                  dipole, yagi, helical (n=5), dan horn (gain=18) tanpa bahan
  BUAT_ANTENA.bat 1x1 Lain 2.4 1.6 er=4.4 tand=0.02   bahan sendiri
Project CST, S11, pola radiasi, laporan, dan file cetak disimpan di antena_buatan/<nama>/.
"""
import cmath
import csv
import json
import math
import os
import re
import sys
import traceback
import webbrowser
from pathlib import Path

import antena
from antena import BAHAN, lebar_pita, tebal_saran
from buat_array import nilai
from laporan import analisis, file_cetak, tulis
from run_cst import ar_db, korslet, model, simulasi, vba_pola, vba_pola_port

KELUARAN = Path(os.environ.get("ANTENA_KELUARAN") or Path(__file__).resolve().parent.parent / "antena_buatan")
UKURAN = (1, 2, 4, 6, 8, 10)                    # pilihan baris dan kolom
PATCH = tuple(f"{b}x{k}" for b in UKURAN for k in UKURAN)
TERPISAH = tuple(f"{b}x{k}" for b in UKURAN[:3] for k in UKURAN[1:])     # patch per port x jumlah port
TELITI = 0.0005          # selisih resonansi terhadap f0 yang dianggap pas
LOGAM = ("dipole", "yagi", "helical", "horn")   # tanpa papan
JENIS = (*PATCH, "sirkular", "cakram", "vivaldi", *LOGAM)


def batas_frek(jenis):
    return (0.1, 40) if jenis in LOGAM else (0.3, 15)


def rancang(jenis, f0, b=None, lhcp=False, n=5, gain=18, terpisah=False):
    if terpisah:
        return antena.patch_terpisah(jenis, b)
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


def ukur(h, d, pita=0, teliti=False):
    f, db = desibel(h)
    f0 = d["f0"]
    k = min((i for i in range(len(f)) if abs(f[i] / f0 - 1) < d.get("jendela", 0.1)), key=lambda i: db[i])
    fmin = f[k]
    if 0 < k < len(f) - 1:                      # puncak parabola tiga titik, lebih halus daripada jarak titik frekuensinya
        x, y, z = (10 ** (db[i] / 10) for i in (k - 1, k, k + 1))
        if x + z > 2 * y:
            fmin += (f[k + 1] - f[k]) * (x - z) / (x + z - 2 * y) / 2
    n = a = c = min(range(len(f)), key=lambda i: abs(f[i] - f0))
    if db[n] < -10:
        while a > 0 and db[a - 1] < -10:
            a -= 1
        while c < len(f) - 1 and db[c + 1] < -10:
            c += 1
    u = {"fmin": fmin, "smin": db[k], "s0": db[n], "f1": f[a], "f2": f[c], "bw": 1000 * (f[c] - f[a]), "mentok": a == 0 or c == len(f) - 1,
         "skor": max(v for x, v in zip(f, db) if x == f[n] or abs(x - f0) <= pita / 2000)}
    u["lulus"] = u["skor"] <= (-10 if pita else -15)
    if teliti:
        u["lulus"] = u["s0"] <= -20 and u["skor"] <= -10 and (not d["frek"] or abs(fmin / f0 - 1) <= TELITI)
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
            u["lulus"] = u["ar"] < (1 if teliti else 1.5) and u["s0"] < -10
    return u


def setel(sim, d, maks, pita=0, awal=None, teliti=False):
    """Ulangi simulasi sambil menggeser parameter. -> (parameter, ukuran, hasil) terbaik"""
    P, frek, cocok = nilai(d["param"]), d["frek"], d["cocok"]
    p = {k: (awal or {}).get(k, P[k]) for k in (frek, cocok and cocok[0]) if k}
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
        u = {**ukur(h, d, pita, teliti), "run": f"run{i}"}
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
        if abs(geser - 1) > (TELITI if teliti else 0.0015):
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


def port_terburuk(h):
    """Array berport banyak disetel memakai S11 terburuk di antara semua portnya, dan koplingnya dicatat."""
    sendiri = [h["s"][k] for k in h["s"] if len(set(k[1:].split(","))) == 1]
    h["s"]["S1,1"] = sendiri[0][0], [max((abs(x) for x in titik)) for titik in zip(*(s for _, s in sendiri))]
    return h


def baca_pola_port(prj, file, port):
    """-> {(port, bidang): [(sudut, E theta, E phi)]}, amplitudo dikuadratkan = gain realized"""
    model(prj)._execute_vba_code(vba_pola_port("farfield (x1)", port, file))
    E = {}
    for n, bidang, a, *k in csv.reader(file.open(), delimiter=";"):
        ta, tp, pa, pp = map(float, k)
        E.setdefault((int(n), bidang), []).append((float(a), cmath.rect(math.sqrt(max(ta, 0)), math.radians(tp)),
                                                   cmath.rect(math.sqrt(max(pa, 0)), math.radians(pp))))
    return E


def gabung(E, port, bidang, langkah):
    """Pola saat semua port dicatu sama besar dengan beda fase `langkah` derajat antar port, daya total tetap 1."""
    bobot = [cmath.rect(1 / math.sqrt(port), math.radians(langkah * n)) for n in range(port)]
    return [(titik[0][0], 10 * math.log10(max(sum(abs(sum(w * t[c] for w, t in zip(bobot, titik))) ** 2 for c in (1, 2)), 1e-9)))
            for titik in zip(*(E[n, bidang] for n in range(1, port + 1)))]


# ---------------------------------------------------------------- pilihan pengguna
def tebal_untuk_pita(jenis, nama, f0, pita):
    """Papan paling tipis yang memenuhi pita (MHz)."""
    er, tand, tebal = BAHAN[nama]
    cp = jenis == "sirkular"
    h = tebal_saran(er, tand, tebal, f0, pita, cp)
    if h is None:
        bisa = [t for t in tebal if t * math.sqrt(er) * f0 / antena.C <= 0.06] or [min(tebal)]
        sys.exit(f"Patch {nama} di {f0:g} GHz paling lebar sekitar {max(lebar_pita(er, tand, t, f0, cp) for t in bisa) / 1.05:.0f} MHz. "
              "Kecilkan pitanya, ganti bahan, atau pakai cakram atau Vivaldi.")
    return h


def dari_argumen(a):
    opsi = {k.lower(): v for k, _, v in (x.partition("=") for x in a if "=" in x)}
    kata = {x.lower() for x in a if x.lower() in ("sma", "lhcp", "rhcp", "sekali", "terpisah", "teliti")}
    lama = opsi.pop("awal", None)
    pos = [x for x in a if "=" not in x and x.lower() not in kata]
    salah = f"{__doc__}\nJenis: array baris x kolom ({', '.join(map(str, UKURAN))}), {', '.join(JENIS[len(PATCH):])}\nBahan: {', '.join(BAHAN)}"
    if set(opsi) - {"pita", "n", "gain", "er", "tand"} or not pos or pos[0].lower() not in JENIS:
        sys.exit(salah)
    jenis, b = pos[0].lower(), None
    if "terpisah" in kata and jenis not in TERPISAH:
        sys.exit("Port terpisah: 1, 2, atau 4 patch per port, dan 2, 4, 6, 8, atau 10 port.")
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
    if not 3 <= o.get("n", 5) <= 10 or not 12 <= o.get("gain", 18) <= 20 or not 0 <= o["pita"] <= 5000 or (
            tebal_isi is not None and not 0.1 <= tebal_isi <= 10):
        sys.exit("Batasnya: n 3 sampai 10, gain 12 sampai 20 dBi, pita sampai 5000 MHz, tebal 0,1 sampai 10 mm.")
    if jenis not in PATCH and jenis != "sirkular":
        o["pita"] = 0
    if jenis not in LOGAM:
        nama = next((k for k in (*BAHAN, "Lain") if k.lower() == pos[1].lower()), None)
        if nama is None:
            sys.exit(salah)
        if nama == "Lain":
            er, tand, h = o.get("er", 0), o.get("tand", 0), tebal_isi
            if not 1.05 <= er <= 12 or not 0 <= tand <= 0.1 or not h:
                sys.exit("Bahan sendiri butuh er 1,05 sampai 12, tan delta 0 sampai 0,1, dan tebal papan.")
        else:
            er, tand, tebal = BAHAN[nama]
            h = tebal_isi or (tebal_untuk_pita(jenis, nama, f0, o["pita"]) if o["pita"] else tebal_saran(er, tand, tebal, f0))
        b = {"nama": nama, "er": er, "tand": tand, "h": h, "f0": f0}
    return jenis, f0, b, {**o, "lhcp": "lhcp" in kata, "sma": "sma" in kata, "sekali": "sekali" in kata, "terpisah": "terpisah" in kata, "teliti": "teliti" in kata, "awal": lama}


def dari_permintaan(a):
    """-> (jenis, f0, bahan, opsi, desain)"""
    jenis, f0, b, o = dari_argumen(a)
    return jenis, f0, b, o, rancang(jenis, f0, b, **{k: v for k, v in o.items() if k in ("lhcp", "n", "gain", "terpisah")})


def perintah(jenis, f0, b, o):
    """Perintah lengkap untuk mengulang desain ini, dengan tebal papan yang sama."""
    a = [jenis, *([b["nama"]] if b else []), f"{f0:g}", *([f"{b['h']:g}"] if b else [])]
    if b and b["nama"] == "Lain":
        a += [f"er={b['er']:g}", f"tand={b['tand']:g}"]
    a += [f"{k}={o[k]:g}" for k in ("n", "gain", "pita") if o.get(k)]
    return a + [k for k in ("lhcp", "terpisah") if o.get(k)]


def baca_perintah(folder):
    """-> {"args": perintah atau [], "pakai": nama simulasi yang dipakai atau None}. Hasil lama dibaca dari nama folder dan macronya."""
    f = folder / "perintah.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    m = re.fullmatch(r"(\d+x\d+)(_terpisah)?_(\w+?)_(\d+(?:p\d+)?)GHz(?:_\d+)?", folder.name)
    bas = folder / f"{folder.name}.bas"
    h = re.search(r'MakeSureParameterExists ""h"", ""([\d.]+)""', bas.read_text(encoding="utf-8")) if bas.exists() else None
    if not (m and h and m[3] in BAHAN):
        return {"args": [], "pakai": None}
    return {"args": [m[1], m[3], m[4].replace("p", "."), h[1], *(["terpisah"] if m[2] else [])], "pakai": None}


def titik_awal(d, nama):
    """Parameter terakhir dari folder hasil sebelumnya. Karena semua ukuran ikut f0, kL yang sama juga berlaku untuk f0 baru;
    yang dikoreksi hanya sisa meleset hasil itu terhadap f0-nya sendiri."""
    folder = KELUARAN / nama
    if not re.fullmatch(r"[\w-]+", nama) or not (folder / f"{nama}.bas").exists():
        sys.exit("Hasil sebelumnya tidak ketemu.")
    ada = dict(re.findall(r'MakeSureParameterExists ""(\w+)"", ""([^"]+)""', (folder / f"{nama}.bas").read_text(encoding="utf-8")))
    p = {k: float(ada[k]) for k in (d["frek"], d["cocok"] and d["cocok"][0]) if k and k in ada}
    m = re.search(r"^Resonansi\s+([\d.]+) GHz", (folder / "ringkasan.txt").read_text(encoding="utf-8"), re.M)
    if m and d["frek"] in p and not d.get("sirkular"):      # yang sirkular disetel dari axial ratio, bukan dari S11
        p[d["frek"]] *= float(m[1]) / float(ada["f0"])
    return p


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
    jenis, f0, b, o, d = dari_permintaan(sys.argv[1:])
    print(f"\n{d['judul']}, {f0:g} GHz")
    papan = dict(d["ukuran"](nilai(d["param"]))).get("Papan")
    for x in filter(None, (papan and f"Papan {papan}", d["info"])):
        print(" ", x)
    for a in d["awas"]:
        print("CATATAN:", a)
    if d["stop"]:
        sys.exit("TIDAK BISA DIBUAT: " + " ".join(d["stop"]))
    port = d.get("port", 0)
    if o.get("sma") and (not d["planar"] or port):
        print("CATATAN: konektor SMA hanya untuk antena di papan dengan satu port, jadi dilewati.")
        o["sma"] = False
    awal = titik_awal(d, o["awal"]) if o["awal"] else None
    maks = 1 if o.get("sekali") else 7 if o["teliti"] else 4 if port else 6 if jenis == "sirkular" else 5

    dasar = re.sub(r"[^\w]+", "p", "_".join([jenis, *(["terpisah"] if port else []), *([b["nama"]] if b else []), f"{f0:g}"])) + "GHz"
    folder, n = KELUARAN / dasar, 2
    while folder.exists():                      # project lama mungkin masih terbuka di CST
        folder, n = KELUARAN / f"{dasar}_{n}", n + 1
    folder.mkdir(parents=True)
    print(f"Folder: {folder.name}")
    berkas = folder / f"{folder.name}.bas"
    berkas.write_text(d["macro"], encoding="utf-8")

    if os.environ.get("ANTENA_CST_LAMA"):
        import cst_lama as pembaca
        from cst_lama import DesignEnvironment
    else:
        import cst.results as pembaca
        from cst.interface import DesignEnvironment
    print("\nMembuka CST dan menjalankan solver. Jangan tutup CST.", flush=True)
    de = DesignEnvironment.connect_to_any_or_new()
    catatan, s_sma = list(d["awas"]), None
    with de.quiet_mode_enabled():
        def sim(q, r):
            h = simulasi(de, pembaca, berkas, f"{folder.name}_{r}", q, buka=True, arah=d["arah"])
            return port_terburuk(h) if port else h
        p, u, h = setel(sim, d, maks, o["pita"], awal, o["teliti"])
        print(f"Dipakai: {u['run']}", flush=True)
        (folder / "perintah.json").write_text(json.dumps({"args": perintah(jenis, f0, b, o), "pakai": u["run"]}), encoding="utf-8")
        belok = []
        if port:
            pola, info = {}, None
            try:
                print("Menggabungkan pola semua port.", flush=True)
                E = baca_pola_port(h["prj"], folder / "pola_tiap_port.csv", port)
                lurus = {k: gabung(E, port, k, 0) for k in ("XZ", "YZ")}
                info = analisis(lurus)
                pola = {f"{k}, lurus": v for k, v in lurus.items()}
                for langkah in (90, -90):
                    t = gabung(E, port, "XZ", langkah)
                    belok.append((langkah, analisis({"XZ": t})))
                    pola[f"XZ, fase {langkah:+d}°"] = t
                kiri, kanan = (math.sin(math.radians(i["sudut"])) for _, i in belok)
                if kiri * kanan > -0.03:        # harus ke dua sisi yang berlawanan
                    raise RuntimeError("arah beloknya tidak masuk akal, fase medan dari CST kemungkinan tidak terbaca")
            except Exception:
                belok, pola, info = [], {}, None
                catatan.append("pola gabungan tidak terbaca. Gabungkan manual lewat Combine Results di CST.")
                print("  Pola gabungan tidak terbaca:\n" + traceback.format_exc())
        else:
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
                hs = simulasi(de, pembaca, sma, sma.stem, buka=True, arah=d["arah"])
                hs["prj"].close()
                if korslet(folder / f"{sma.stem}.cst"):
                    raise RuntimeError("mesh di sekitar konektor terlalu kasar, pin dan badan SMA dianggap korslet")
                s_sma = list(zip(*desibel(hs)))
                us = ukur(hs, d, o["pita"])
                print("  S11 {s0:.1f} dB di f0, minimum {smin:.1f} dB di {fmin:.4f} GHz".format(**us), flush=True)
            except Exception:
                print("  Simulasi SMA gagal, hasil utama tetap dipakai:\n" + traceback.format_exc())
                catatan.append("simulasi dengan konektor SMA gagal.")
                for f in folder.glob("*_sma_S1_1.txt"):
                    f.unlink()                  # jangan sampai kurva yang salah ikut ditampilkan
        try:
            model(h["prj"])._execute_vba_code('Sub Main\nSelectTreeItem "1D Results\\S-Parameters\\S1,1"\nEnd Sub')
        except Exception:
            pass                                # hanya memilih tampilan
    hasil = susun_hasil(d, u, info, o["pita"])
    if port:
        for langkah, i in belok:
            a = i["sudut"] - 360 if i["sudut"] > 180 else i["sudut"]
            hasil.append((f"Belok, beda fase {langkah:+d}° per port", f"arah {a:+.0f}°, gain {i['gain']:.1f} dBi"
                          + (f", lobe lain {i['lobe']:.1f} dB" if i["lobe"] is not None else "")))
        f, s = h["s"]["S2,1"]
        hasil.append(("Kopling port bersebelahan", f"{20 * math.log10(max(abs(s[min(range(len(f)), key=lambda k: abs(f[k] - f0))]), 1e-6)):.1f} dB"))
        catatan.append("S11 di sini memakai port yang terburuk. Gain dihitung dengan semua port dicatu sama besar, tanpa rugi phase shifter dan penggabung.")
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
    print(f"\nUkuran dan grafik ada di laporan. Semua file: {folder}")
    if not os.environ.get("ANTENA_APLIKASI"):   # dari aplikasi, laporannya dibuka di sana
        webbrowser.open(laporan.as_uri())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDibatalkan.")
    except Exception:
        traceback.print_exc()
        sys.exit("\nGAGAL. Salin pesan di atas kalau mau minta bantuan.")
