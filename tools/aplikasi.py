"""Tampilan BUAT_ANTENA: jendela aplikasi dengan server lokal kecil. Tanpa CST pun bisa untuk melihat dan menyimpan desain.

Dijalankan oleh BuatAntena.exe atau BUAT_ANTENA.bat tanpa perintah. Simulasi memakai Python bawaan CST.
"""
import glob
import hashlib
import json
import math
import os
import re
import runpy
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

EXE = getattr(sys, "frozen", False)
DASAR = Path(sys._MEIPASS) if EXE else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DASAR / "tools"))
WINDOWS = os.name == "nt"


def folder_keluaran():
    """Di samping program, atau di Documents kalau tidak boleh menulis di sana."""
    for f in ((Path(sys.executable).parent if EXE else DASAR) / "antena_buatan", Path.home() / "Documents" / "antena_buatan"):
        try:
            f.mkdir(parents=True, exist_ok=True)
            (f / ".tes").write_text("")
            (f / ".tes").unlink()
            return f
        except OSError:
            continue
    raise OSError("Tidak ada folder yang bisa ditulisi.")


KELUARAN = Path(os.environ.get("ANTENA_KELUARAN") or folder_keluaran())
os.environ["ANTENA_KELUARAN"] = str(KELUARAN)
KELUARAN.mkdir(parents=True, exist_ok=True)

from antena import BAHAN  # noqa: E402
from buat_antena import LOGAM, UKURAN, baca_perintah, dari_permintaan  # noqa: E402
from buat_array import nilai  # noqa: E402
from cst_lama import progid  # noqa: E402
from kegunaan import dari_hasil, kegunaan, sifat  # noqa: E402
from laporan import file_cetak  # noqa: E402

PORT = 8765
VERSI = "1.7.1"
# sidik isi program, supaya versi lama yang masih berjalan tidak dikira program yang sama
SIDIK = hashlib.sha256(b"".join(f.read_bytes() for f in sorted((DASAR / "tools").glob("*.*")) if f.suffix in (".py", ".html", ".vbs"))).hexdigest()[:12]
CONTOH = DASAR / "docs" / "contoh"
KERJA = {"proses": None, "baris": [], "judul": None, "f0": None, "folder": None, "pakai": None, "mulai": 0, "selesai": 0, "gagal": False}
KUNCI = threading.Lock()
TERAKHIR = [time.time()]


# ---------------------------------------------------------------- CST
def ada_cst(folder):
    return bool(folder) and (Path(folder) / "python_cst_libraries" / "cst" / "__init__.py").exists()


def cari_cst():
    """Folder AMD64 milik CST, atau None. Urutan sama dengan cari_cst.bat, ditambah folder yang pernah diisi pengguna."""
    catatan = KELUARAN / "folder_cst.txt"
    calon = [os.environ.get("CST_DIR"), catatan.read_text(encoding="utf-8").strip() if catatan.exists() else None]
    if WINDOWS:
        for d in "CDEFGHIJ":
            for pola in (f"{d}:/CST*", f"{d}:/Program Files/CST*", f"{d}:/Program Files (x86)/CST*"):
                calon += [f"{x}/AMD64" for x in sorted(glob.glob(pola), reverse=True)]
    return next((str(Path(c)) for c in calon if ada_cst(c)), None)


CST = [cari_cst()]
CST_LAMA = [progid()]                          # CST yang bisa dikendalikan lewat COM, untuk versi 2020 ke bawah


def jalankan(args, d, lama=False):
    skrip = str(DASAR / "tools" / "buat_antena.py")
    env = {**{k: v for k, v in os.environ.items() if not k.startswith(("_PYI", "PYTHON", "ANTENA_CST_LAMA"))}, "PYTHONIOENCODING": "utf-8", "ANTENA_APLIKASI": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    if WINDOWS and EXE:                         # supaya Python CST tidak memakai DLL milik exe ini
        import ctypes
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    if lama:                                    # CST lama tidak punya Python, jadi memakai Python program ini sendiri
        env["ANTENA_CST_LAMA"] = "1"
        perintah = [sys.executable, "--kerja"] if EXE else [sys.executable, "-u", skrip]
    else:
        env["PYTHONPATH"] = str(Path(CST[0]) / "python_cst_libraries")
        bat = Path(CST[0]) / "python" / "python.bat"
        perintah = [str(bat) if bat.exists() else "python", "-u", skrip]
    p = subprocess.Popen([*perintah, *args],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    KERJA.update(proses=p, baris=[], judul=d["judul"], f0=d["f0"], folder=None, pakai=None, mulai=time.time(), selesai=0, gagal=False)

    def baca():
        for b in p.stdout:
            teks = b.decode("utf-8", "replace").rstrip()
            if teks.startswith("Folder: "):
                KERJA["folder"] = teks[8:]
            elif teks.startswith("Dipakai: "):
                KERJA["pakai"] = teks[9:]
            elif teks.strip():
                KERJA["baris"].append(teks)

    def tunggu():
        # jangan menunggu keluarannya habis: CST yang dibuka oleh skrip tetap hidup dan ikut memegang pipanya
        kode = p.wait()
        pembaca.join(2)
        # python.bat milik CST tidak selalu meneruskan kode galat, jadi hasilnya juga diperiksa
        KERJA["gagal"] = kode != 0 or not KERJA["folder"] or not (KELUARAN / KERJA["folder"] / "laporan.html").exists()
        KERJA["selesai"] = time.time()
    pembaca = threading.Thread(target=baca, daemon=True)
    pembaca.start()
    threading.Thread(target=tunggu, daemon=True).start()


# ---------------------------------------------------------------- data untuk tampilan
def perkiraan_pola(jenis, P, o, belok=0):
    """Bentuk pancaran kasar dari rumus buku: [(sudut, dB)], 0 derajat = arah utama. Bukan hasil simulasi."""
    def berkas(lebar, belakang):
        n = math.log(0.5) / math.log(math.cos(math.radians(lebar / 2)))
        return lambda a: max(math.cos(a), 0) ** n + belakang

    if jenis in LOGAM or jenis in ("cakram", "vivaldi"):
        f = {"dipole": lambda a: (math.cos(math.pi / 2 * math.sin(a)) / max(abs(math.cos(a)), 1e-3)) ** 2,
             "cakram": lambda a: 1, "vivaldi": berkas(70, 0.05), "yagi": berkas(66, 0.06),
             "helical": berkas(104 / math.sqrt(o.get("n", 5)), 0.03),
             "horn": berkas(70 / (P["dm"] * P["f0"] / 299.792458), 0.003) if jenis == "horn" else None}[jenis]
    else:
        n = 1 if jenis == "sirkular" else int(jenis.split("x")[1])
        satu = berkas(85, 0.02)

        def f(a):
            u = math.pi * P.get("dx", 0) * P["f0"] / 299.792458 * math.sin(a) + math.radians(belok) / 2
            af = 1 if abs(math.sin(u)) < 1e-9 else math.sin(n * u) / (n * math.sin(u))
            return satu(a) * af * af
    g = [(a, f(math.radians(a))) for a in range(0, 360, 2)]
    puncak = max(v for _, v in g)
    return [(a, round(max(10 * math.log10(max(v / puncak, 1e-6)), -30), 2)) for a, v in g]


def desain(args):
    jenis, f0, b, o, d = dari_permintaan(args)
    P = nilai(d["param"])
    pl = d["planar"]({}) if d["planar"] and not d["stop"] else None
    return {"jenis": jenis, "judul": d["judul"], "f0": f0, "ukuran": d["ukuran"](P), "info": d["info"], "catatan": d["awas"], "masalah": d["stop"],
            "tebal": b and b["h"], "papan": pl and {k: pl[k] for k in ("atas", "bawah", "papan")},
            "port": d.get("port", 0), "belok": [perkiraan_pola(jenis, P, o, x) for x in (90, -90)] if d.get("port") else [],
            "param": {k: v for k, v in P.items() if jenis in LOGAM}, "pola": perkiraan_pola(jenis, P, o),
            "guna": None if d["stop"] else kegunaan(sifat(jenis, f0, b, o))}


def simpan(args):
    """Simpan desain hasil hitungan tanpa simulasi: macro, Gerber, DXF, dan ukurannya."""
    jenis, f0, b, _, d = dari_permintaan(args)
    if d["stop"]:
        sys.exit(" ".join(d["stop"]))
    dasar = re.sub(r"[^\w]+", "p", "_".join(["desain", jenis, *(["terpisah"] if d.get("port") else []), *([b["nama"]] if b else []), f"{f0:g}"])) + "GHz"
    folder, n = KELUARAN / dasar, 2
    while folder.exists():
        folder, n = KELUARAN / f"{dasar}_{n}", n + 1
    folder.mkdir()
    (folder / f"{folder.name}.bas").write_text(d["macro"], encoding="utf-8")
    if d["planar"]:
        file_cetak(folder, folder.name, d["planar"]({}))
    (folder / "ringkasan.txt").write_text("\n".join([
        f"{d['judul']}, {f0:g} GHz", "", "Ukuran hasil hitungan. BELUM disimulasi, frekuensinya bisa meleset beberapa persen.", "",
        *(f"{k:38s}{v}" for k, v in d["ukuran"](nilai(d["param"]))), "", *(f"CATATAN: {c}" for c in d["awas"])]) + "\n", encoding="utf-8")
    return folder.name


def kurva(folder):
    hasil = []
    for f in sorted(folder.glob("*_S1_1.txt"), key=lambda f: ("_sma_" in f.name, f.name)):
        titik = []
        for b in f.read_text(encoding="utf-8", errors="ignore").splitlines()[1:]:
            try:
                x, re_, im = map(float, b.split())
            except ValueError:                  # baris yang belum selesai ditulis
                continue
            titik.append((x, round(20 * math.log10(max(math.hypot(re_, im), 1e-6)), 2)))
        if titik:
            m = re.search(r"_run(\d+)_", f.name)
            hasil.append({"nama": f"Simulasi {m[1]}" if m else "Dengan SMA", "run": m and f"run{m[1]}", "titik": titik[::4]})
    return hasil


def baca_hasil(folder):
    """ringkasan.txt -> [(label, nilai)] bagian hasil simulasi, kosong kalau tidak ada"""
    f = folder / "ringkasan.txt"
    isi = f.read_text(encoding="utf-8", errors="ignore").splitlines() if f.exists() else []
    awal = next((i for i, b in enumerate(isi) if b.startswith("S11 di f0")), None)
    keluar = []
    for b in isi[awal:] if awal is not None else []:
        if not b.strip():
            break
        m = re.match(r"(.+?)\s*:\s+(.*)", b) if len(b) < 38 or b[37] != " " else re.match(r"(.{38})(.*)", b)
        if m:
            keluar.append((m[1].strip(), m[2].strip()))
    return keluar


def riwayat():
    daftar = []
    for induk, contoh in ((KELUARAN, False), (CONTOH, True)):
        for f in induk.iterdir() if induk.exists() else ():
            r = f / "ringkasan.txt"
            if r.exists():
                h = dict(baca_hasil(f))
                gain = next((v for k, v in h.items() if k.startswith("Gain")), None)
                daftar.append({"folder": f.name, "contoh": contoh, "judul": r.read_text(encoding="utf-8", errors="ignore").splitlines()[0],
                               "s11": h.get("S11 di f0"), "gain": gain and re.sub(r" dBi.*", " dBi", gain),
                               "laporan": (f / "laporan.html").exists(), "waktu": r.stat().st_mtime})
    return sorted(daftar, key=lambda x: (x["contoh"], -x["waktu"]))


def rincian(folder):
    """Semua yang ditampilkan di halaman hasil untuk satu folder yang sudah selesai."""
    hasil, p = baca_hasil(folder), baca_perintah(folder)
    r = {"folder": folder.name, "judul": (folder / "ringkasan.txt").read_text(encoding="utf-8").splitlines()[0].rsplit(",", 1)[0], "f0": None,
         "kurva": kurva(folder), "pakai": p["pakai"], "hasil": hasil, "args": p["args"], "meleset": None, "guna": None}
    try:
        jenis, f0, b, o, d = dari_permintaan(p["args"])
    except SystemExit:                          # hasil dari versi lama yang perintahnya tidak tercatat
        m = re.search(r"([\d.]+) GHz$", (folder / "ringkasan.txt").read_text(encoding="utf-8").splitlines()[0])
        return {**r, "args": [], "f0": float(m[1]) if m else None}
    m = re.match(r"([\d.]+) GHz", dict(hasil).get("Resonansi", ""))
    if m and d["frek"] and not d.get("pita") and not d.get("sirkular"):
        r["meleset"] = round(100 * (float(m[1]) / f0 - 1), 3)
    return {**r, "f0": f0, "guna": kegunaan(dari_hasil(sifat(jenis, f0, b, o), dict(hasil)))}


def status():
    p, f = KERJA["proses"], KERJA["folder"] and KELUARAN / KERJA["folder"]
    jalan = p is not None and not KERJA["selesai"]
    s = {"ada": p is not None, "jalan": jalan, "gagal": KERJA["gagal"], "judul": KERJA["judul"], "f0": KERJA["f0"], "folder": KERJA["folder"],
         "detik": int((KERJA["selesai"] or time.time()) - KERJA["mulai"]) if p else 0, "baris": KERJA["baris"][-60:],
         "kurva": kurva(f) if f else [], "pakai": KERJA["pakai"], "hasil": [], "args": [], "meleset": None, "guna": None}
    return {**s, **rincian(f), "pakai": KERJA["pakai"]} if p and not jalan and not KERJA["gagal"] else s


# ---------------------------------------------------------------- server
class Layanan(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def kirim(self, isi, jenis="application/json; charset=utf-8", kode=200):
        if not isinstance(isi, bytes):
            isi = json.dumps(isi, ensure_ascii=False).encode("utf-8")
        self.send_response(kode)
        self.send_header("Content-Type", jenis)
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def aman(self):
        """Hanya melayani jendela ini sendiri, bukan halaman web lain yang kebetulan terbuka di browser."""
        TERAKHIR[0] = time.time()
        tuan = self.headers.get("Host", "")
        asal = self.headers.get("Origin")
        if tuan == f"127.0.0.1:{self.server.server_port}" and asal in (None, f"http://{tuan}"):
            return True
        self.kirim({"galat": "Ditolak."}, kode=403)
        return False

    def do_GET(self):
        if not self.aman():
            return
        jalur = self.path.split("?")[0]
        if jalur == "/":
            return self.kirim((DASAR / "tools" / "aplikasi.html").read_bytes(), "text/html; charset=utf-8")
        if jalur == "/api/awal":
            return self.kirim({"aplikasi": "buat-antena", "versi": VERSI, "sidik": SIDIK, "bahan": BAHAN, "ukuran": UKURAN, "cst": CST[0], "cst_lama": bool(CST_LAMA[0]), "keluaran": str(KELUARAN)})
        if jalur == "/api/status":
            return self.kirim(status())
        if jalur == "/api/riwayat":
            return self.kirim(riwayat())
        if m := re.fullmatch(r"/api/hasil/([\w-]+)", jalur):
            if (KELUARAN / m[1] / "laporan.html").exists():
                return self.kirim({"jalan": False, "gagal": False, "baris": [], "detik": 0, **rincian(KELUARAN / m[1])})
        if m := re.fullmatch(r"/laporan/(contoh/)?([\w-]+)", jalur):
            f = (CONTOH if m[1] else KELUARAN) / m[2] / "laporan.html"
            if f.exists():
                return self.kirim(f.read_bytes(), "text/html; charset=utf-8")
        self.kirim({"galat": "Tidak ada."}, kode=404)

    def do_POST(self):
        if not self.aman():
            return
        try:
            if "application/json" not in self.headers.get("Content-Type", ""):
                raise ValueError("Permintaan tidak dikenali.")
            isi = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 10000)))
            args = isi.get("args", [])
            if not all(isinstance(a, str) and re.fullmatch(r"[\w.,=-]{1,40}", a) for a in args):
                raise ValueError("Isian hanya boleh angka dan pilihan yang tersedia.")
            self.kirim(self.kerjakan(self.path, isi, args))
        except SystemExit as e:                 # pesan dari pemeriksa isian
            pesan = str(e.code)
            self.kirim({"galat": pesan if len(pesan) < 300 else "Isian belum lengkap atau salah."}, kode=400)
        except (ValueError, OSError) as e:
            self.kirim({"galat": str(e)}, kode=400)

    def kerjakan(self, jalur, isi, args):
        if jalur == "/api/desain":
            return desain(args)
        if jalur == "/api/simpan":
            return {"folder": simpan(args)}
        if jalur == "/api/simulasi":
            with KUNCI:
                if KERJA["proses"] and not KERJA["selesai"]:
                    raise ValueError("Masih ada simulasi yang berjalan.")
                lama = isi.get("lama") is True
                if not (CST_LAMA if lama else CST)[0]:
                    raise ValueError("CST tidak ketemu di komputer ini.")
                *_, d = dari_permintaan(args)
                if d["stop"]:
                    raise ValueError(" ".join(d["stop"]))
                jalankan(args, d, lama)
            return {"ok": True}
        if jalur == "/api/cst":
            folder = str(isi.get("folder", "")).strip().strip('"')
            calon = next((x for x in (folder, os.path.join(folder, "AMD64")) if ada_cst(x)), None)
            if not calon:
                if any(Path(x).is_dir() and any(Path(x).glob("CST*DESIGN*ENVIRONMENT*.exe")) for x in (folder, os.path.join(folder, "AMD64")) if folder):
                    raise ValueError("Itu CST versi lama. Pilih Versi CST: 2020 ke bawah.")
                raise ValueError("Folder itu bukan folder CST. Contoh yang benar: D:\\CST\\AMD64")
            (KELUARAN / "folder_cst.txt").write_text(calon, encoding="utf-8")
            CST[0] = calon
            return {"cst": calon}
        if jalur == "/api/buka":
            nama = str(isi.get("folder", ""))
            f = KELUARAN / nama
            if not re.fullmatch(r"[\w-]+", nama) or not f.is_dir():
                raise ValueError("Folder itu tidak ada.")
            if WINDOWS:
                os.startfile(f)                 # noqa: S606
            return {"ok": True}
        raise ValueError("Tidak dikenali.")


def buka_jendela(url):
    """Jendela aplikasi tanpa tab lewat Edge atau Chrome, kalau tidak ada lewat browser biasa."""
    dasar = [os.environ.get(k) for k in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData")]
    for sub in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
        for d in filter(None, dasar):
            if (Path(d) / sub).exists():
                return subprocess.Popen([str(Path(d) / sub), f"--app={url}", "--window-size=1280,860"])
    webbrowser.open(url)


def main():
    url = f"http://127.0.0.1:{PORT}"
    try:                                        # sudah terbuka: tampilkan lagi yang itu
        with urllib.request.urlopen(f"{url}/api/awal", timeout=1) as r:
            if json.load(r).get("sidik") == SIDIK:
                return buka_jendela(url)
    except (OSError, ValueError):
        pass
    ThreadingHTTPServer.allow_reuse_address = not WINDOWS   # di Windows opsi ini membolehkan dua program di satu port
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Layanan)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Layanan)
    url = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Buat Antena terbuka di {url}")
    if "--tanpa-jendela" not in sys.argv:
        buka_jendela(url)
    # halaman menyapa server tiap beberapa detik; setelah jendelanya ditutup, program ikut selesai
    diam, sapaan = 0, 0                         # dihitung per putaran, bukan jam, supaya tidak mati setelah laptop tidur
    while diam < 120 or (KERJA["proses"] and not KERJA["selesai"]):
        diam, sapaan = (diam + 1 if sapaan == TERAKHIR[0] else 0), TERAKHIR[0]
        time.sleep(2)


def kerja():
    """Bagian simulasi, dijalankan oleh exe ini sendiri sebagai proses kedua kalau CST-nya versi lama."""
    del sys.argv[1]
    if sys.stdout is None:
        sys.stdout = sys.stderr = open(1, "w", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    try:
        runpy.run_path(str(DASAR / "tools" / "buat_antena.py"), run_name="__main__")
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code)
        return 1 if e.code else 0
    return 0


if __name__ == "__main__":
    if "--kerja" in sys.argv[1:2]:
        sys.exit(kerja())
    if sys.stdout is None:                      # exe tanpa konsol
        sys.stdout = sys.stderr = open(os.devnull, "w")
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        if not (WINDOWS and EXE):
            raise
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, f"Buat Antena tidak bisa dibuka.\n\n{e}", "Buat Antena", 0x10)
