"""Jalankan macro di CST 2025 lewat antarmuka Python resminya, lalu simpan S-parameter dan farfield.

Dipanggil oleh JALANKAN_CST.bat. Project disimpan di cst_projects/, hasil di results/<nama>/.
Patch GNSS (macro 06) dituning otomatis: Lp untuk frekuensi, lalu Ct untuk axial ratio.
"""
import csv
import math
import re
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS, RESULTS = ROOT / "cst_projects", ROOT / "results"
F0 = 1.57542


def baca_macro(path):
    """Macro .bas -> [(judul, kode VBA)] seperti yang dikirim ke History List."""
    history, s = [], ""
    for no, baris in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        baris = baris.strip()
        if baris == 's = ""':
            s = ""
        elif m := re.fullmatch(r's = s & "((?:[^"]|"")*)"( & vbLf)?', baris):
            s += m[1].replace('""', '"') + ("\n" if m[2] else "")
        elif m := re.fullmatch(r'AddToHistory "(.*)", s', baris):
            history.append((m[1], s))
        elif baris.startswith("s = "):
            raise ValueError(f"{path.name}:{no} tidak dikenali: {baris}")
    return history


def ganti_param(history, param):
    keluar = []
    for judul, kode in history:
        for k, v in param.items():
            kode = re.sub(rf'(MakeSureParameterExists "{k}", )"[^"]*"', rf'\g<1>"{v:.4f}"', kode)
        keluar.append((judul, kode))
    return keluar


def vba_farfield(monitor, keluaran, arah=(0, 0)):
    """VBA: tulis gain realized, komponen RHCP/LHCP, dan axial ratio di arah (theta, phi)."""
    baris = ["Sub Main", "On Error Resume Next", f'Open "{keluaran}" For Output As #1',
             'Print #1, "monitor;abs;rhcp;lhcp;axial_ratio;error"', "Dim a As Double, r As Double, l As Double, x As Double"]
    for m in monitor:
        nama = f"{m} [1]"
        baris += ["a = 0: r = 0: l = 0: x = 0", "Err.Clear", f'SelectTreeItem "Farfields\\{nama}"',
                  'FarfieldPlot.SetPlotMode "realized gain"', 'FarfieldPlot.SetScaleLinear "True"', "FarfieldPlot.Plot"]
        for v, komponen in (("a", "Spherical abs"), ("r", "Spherical circular right abs"),
                            ("l", "Spherical circular left abs"), ("x", "Spherical circular axialratio")):
            baris.append(f'{v} = FarfieldPlot.CalculatePoint({arah[0]}, {arah[1]}, "{komponen}", "{nama}")')
        baris.append(f'Print #1, "{m};" & Str(a) & ";" & Str(r) & ";" & Str(l) & ";" & Str(x) & ";" & Err.Description')
    return "\n".join(baris + ["Close #1", "End Sub"])


def vba_pola(monitor, keluaran, langkah=3):
    """VBA: gain realized (linear) satu putaran penuh di bidang XZ, YZ, dan XY."""
    return f'''Sub Main
Dim a As Integer
Open "{keluaran}" For Output As #1
SelectTreeItem "Farfields\\{monitor} [1]"
FarfieldPlot.SetPlotMode "realized gain"
FarfieldPlot.SetScaleLinear "True"
FarfieldPlot.Plot
For a = 0 To 359 Step {langkah}
If a <= 180 Then
Print #1, "XZ;" & Str(a) & ";" & Str(FarfieldPlot.CalculatePoint(a, 0, "Spherical abs", "{monitor} [1]"))
Print #1, "YZ;" & Str(a) & ";" & Str(FarfieldPlot.CalculatePoint(a, 90, "Spherical abs", "{monitor} [1]"))
Else
Print #1, "XZ;" & Str(a) & ";" & Str(FarfieldPlot.CalculatePoint(360 - a, 180, "Spherical abs", "{monitor} [1]"))
Print #1, "YZ;" & Str(a) & ";" & Str(FarfieldPlot.CalculatePoint(360 - a, 270, "Spherical abs", "{monitor} [1]"))
End If
Print #1, "XY;" & Str(a) & ";" & Str(FarfieldPlot.CalculatePoint(90, a, "Spherical abs", "{monitor} [1]"))
Next a
Close #1
End Sub'''


def vba_pola_port(monitor, port, keluaran, langkah=3):
    """VBA: gain realized dan fase kedua komponen medan tiap port di bidang XZ dan YZ, untuk digabung dengan beda fase."""
    baris = ["Sub Main", "Dim a As Integer, k As Integer, t As Double, p As Double, b As String", f'Open "{keluaran}" For Output As #1']
    for n in range(1, port + 1):
        nama = f"{monitor} [{n}]"
        titik = [f'Str(FarfieldPlot.CalculatePoint(t, p, "Spherical linear {c}", "{nama}"))' for c in ("theta abs", "theta phase", "phi abs", "phi phase")]
        baris += [f'SelectTreeItem "Farfields\\{nama}"', 'FarfieldPlot.SetPlotMode "realized gain"', 'FarfieldPlot.SetScaleLinear "True"',
                  "FarfieldPlot.Plot", "For k = 0 To 1", f"For a = 0 To 359 Step {langkah}", 'b = "XZ"', 'If k = 1 Then b = "YZ"',
                  "t = a", "p = 90 * k", "If a > 180 Then", "t = 360 - a", "p = 90 * k + 180", "End If",
                  f'Print #1, "{n};" & b & ";" & Str(a) & ";" & ' + ' & ";" & '.join(titik), "Next a", "Next k"]
    return "\n".join(baris + ["Close #1", "End Sub"])


def model(prj):
    """Antarmuka 3D project. Di CST versi lama namanya modeler, bukan model3d."""
    return prj.model3d if hasattr(prj, "model3d") else prj.modeler


def korslet(cst):
    """True kalau mesh terlalu kasar sehingga CST menyatukan logam yang seharusnya terpisah."""
    log = cst.with_suffix("") / "Result" / "Model.log"
    return log.exists() and bool(re.search(r"Number of TST and special elements:\s*[1-9]", log.read_text(encoding="utf-8", errors="ignore")))


def simulasi(de, cst_results, macro, nama, param=None, buka=False, arah=(0, 0)):
    """-> {'s': {'S1,1': (f, S)}, 'ff': [baris csv], 'prj': project}

    buka=True: project dan hasil ditaruh di folder macro, dan project dibiarkan terbuka di CST.
    """
    history = ganti_param(baca_macro(macro), param or {})
    prj, selesai = de.new_mws(), False
    try:
        for judul, kode in history:
            model(prj).add_to_history(judul, kode)
        file = (macro.parent if buka else PROJECTS) / f"{nama}.cst"
        prj.save(str(file), allow_overwrite=True)
        t = time.time()
        model(prj).run_solver()
        print(f"  solver selesai, {time.time() - t:.0f} detik", flush=True)

        out = macro.parent if buka else RESULTS / macro.stem
        out.mkdir(parents=True, exist_ok=True)
        monitor = re.findall(r'\.Name "(farfield[^"]*)"', "\n".join(k for _, k in history))
        ff_csv = out / f"{nama}_farfield.csv"
        kode = vba_farfield(monitor, ff_csv, arah)
        jalankan = model(prj)._execute_vba_code   # dipakai juga oleh pustaka CST sendiri
        ff = []
        if monitor:
            try:
                jalankan(kode)
                ff = list(csv.DictReader(ff_csv.open(), delimiter=";"))
            except Exception:
                print("  farfield tidak terbaca:\n" + traceback.format_exc())
        prj.save()

        s = {}
        r3d = cst_results.ProjectFile(str(file), allow_interactive=True).get_3d()
        for item in r3d.get_tree_items():
            if m := re.fullmatch(r"1D Results\\S-Parameters\\(S\d+,\d+)", item):
                r = r3d.get_result_item(item)
                s[m[1]] = list(r.get_xdata()), [complex(v) for v in r.get_ydata()]
        for k, (f, y) in s.items():
            with open(out / f"{nama}_{k.replace(',', '_')}.txt", "w") as o:
                o.write(f"! {k} dari CST, acuan 50 ohm. Kolom: f_GHz real imag\n")
                o.writelines(f"{a:.6f} {b.real:.8f} {b.imag:.8f}\n" for a, b in zip(f, y))
        if not s:
            raise RuntimeError("S-parameter kosong, solver kemungkinan gagal. Lihat pesan di CST.")
        selesai = True
        return {"s": s, "ff": ff, "prj": prj}
    finally:
        if not (buka and selesai):
            prj.close()


def ar_db(rhcp, lhcp):
    """Axial ratio dari gain linear (daya), jadi diakar dulu menjadi amplitudo."""
    r, l = math.sqrt(rhcp), math.sqrt(lhcp)
    return 20 * math.log10((r + l) / max(abs(r - l), 1e-9))


def tuning_cp(sim, f0=F0, lp=63.35, ct=3.58):
    """Tuning patch polarisasi sirkular. sim(param, nama) -> hasil. Maksimal 6 simulasi."""
    arah, terbaik = 0.3, (float("inf"), 0)
    for i in range(1, 7):
        h = sim({"Lp": lp, "Ct": ct}, f"run{i}")
        f, s = h["s"]["S1,1"]
        s11 = 20 * math.log10(abs(s[min(range(len(f)), key=lambda k: abs(f[k] - f0))]))
        titik = [(float(re.search(r"f=([\d.]+)", b["monitor"])[1]), ar_db(float(b["rhcp"]), float(b["lhcp"])))
                 for b in h["ff"] if float(b["rhcp"]) + float(b["lhcp"]) > 0]
        if not titik:
            print(f"  S11 di f0 {s11:.1f} dB. Farfield kosong, tuning otomatis berhenti.")
            return
        fmin, armin = min(titik, key=lambda t: t[1])
        ar0 = min(titik, key=lambda t: abs(t[0] - f0))[1]
        kutub = min(h["ff"], key=lambda b: abs(float(re.search(r"f=([\d.]+)", b["monitor"])[1]) - f0))
        kutub = "RHCP" if float(kutub["rhcp"]) > float(kutub["lhcp"]) else "LHCP"
        print(f"  Lp={lp:.2f} Ct={ct:.2f}: {kutub}, S11 {s11:.1f} dB, AR {ar0:.1f} dB di f0, AR minimum {armin:.1f} dB di {fmin} GHz", flush=True)
        if ar0 < 1.5 and s11 < -10:
            print("  Target tercapai."); return
        if abs(fmin - f0) > 0.002 * f0:          # geser frekuensi dulu, bentuk belakangan
            lp *= fmin / f0
            continue
        if armin < terbaik[0]:
            terbaik = armin, ct
        else:                               # memburuk: balik ke titik terbaik, arah lain
            arah = -arah if i <= 3 else -arah / 2
        ct = terbaik[1] + arah
    print("  Batas 6 simulasi tercapai, pakai run dengan AR terkecil.")


def tuning_array(sim, lain=()):
    """Geser kL sampai resonansi jatuh di f0 = 2,4 GHz (maksimal 3 simulasi), lalu coba parameter `lain` tanpa tuning."""
    def ukur(param, nama, f0):
        h = sim(param, nama)
        f, s = h["s"]["S1,1"]
        db = [20 * math.log10(max(abs(x), 1e-6)) for x in s]
        k = min((i for i in range(len(f)) if abs(f[i] / f0 - 1) < 0.06), key=lambda i: db[i])
        d0 = db[min(range(len(f)), key=lambda i: abs(f[i] - f0))]
        gain = 10 * math.log10(max(float(h["ff"][0]["abs"]), 1e-9)) if h["ff"] else float("nan")
        print(f"  {param}: S11 minimum {db[k]:.1f} dB di {f[k]:.4f} GHz, S11 di f0 {d0:.1f} dB, gain {gain:.1f} dBi", flush=True)
        return f[k], d0

    kl, f0 = 0.9899, 2.4
    for i in range(1, 4):
        fmin, d0 = ukur({"kL": kl}, f"run{i}", f0)
        if abs(fmin / f0 - 1) < 0.0015 or i == 3:
            break
        kl *= fmin / f0
    for nama, param in lain:
        ukur({"kL": kl, **param}, nama, param["f0"])


def main():
    from cst.interface import DesignEnvironment
    import cst.results
    PROJECTS.mkdir(exist_ok=True)
    de = DesignEnvironment.connect_to_any_or_new()
    M = ROOT / "macros"
    antrean = [
        ("06_patch_gnss_cp_1g575", tuning_cp),
        ("09_patch_sband_cp_2g245", lambda sim: tuning_cp(sim, 2.245, 43.30, 2.90)),
        ("11_array_1x2", tuning_array),
        ("12_array_2x2", lambda sim: tuning_array(sim, [("5g8", {"f0": 5.8, "h": 0.787})])),
        ("13_array_1x4_satu_port", tuning_array), ("14_array_2x4", tuning_array),
        ("10_horn_konik_ku", None), ("02_patch_array_1x4_2g4", None),
        ("07_helix_aksial", None), ("05_vivaldi_antipodal_uwb", None)]
    pilih = sys.argv[1:]
    with de.quiet_mode_enabled():           # tanpa dialog yang menunggu diklik
        for nama, tuning in antrean:
            if pilih and nama[:2] not in pilih:
                continue
            if not pilih and list((RESULTS / nama).glob("*_S1_1.txt")):
                continue                        # sudah ada hasilnya; sebut nomornya untuk mengulang
            print(f"\n== {nama}", flush=True)
            macro = M / f"{nama}.bas"
            try:
                if tuning:
                    tuning(lambda p, r: simulasi(de, cst.results, macro, f"{nama[:2]}_{r}", p))
                else:
                    h = simulasi(de, cst.results, macro, f"{nama[:2]}_run1")
                    f, s = h["s"]["S1,1"]
                    k = min(range(len(s)), key=lambda i: abs(s[i]))
                    print(f"  S11 minimum {20 * math.log10(abs(s[k])):.1f} dB di {f[k]:.4f} GHz")
                    for b in h["ff"]:
                        print(f"  {b['monitor']}: gain sumbu z {10 * math.log10(max(float(b['abs']), 1e-9)):.1f} dBi")
            except Exception:
                print(f"  GAGAL, lanjut ke berikutnya:\n{traceback.format_exc()}", flush=True)


if __name__ == "__main__":
    main()
