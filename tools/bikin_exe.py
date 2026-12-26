"""Rakit BuatAntena.exe di Windows. Butuh Python 3.9+ dan: pip install pyinstaller

Jalankan: python tools/bikin_exe.py
"""
import tempfile
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent.parent
KERJA = Path(tempfile.gettempdir()) / "buat_antena"
# modul alat ini ikut sebagai file biasa, karena juga dijalankan oleh Python milik CST
MODUL = ("antena", "kegunaan", "buat_antena", "buat_array", "laporan", "run_cst", "cst_lama", "patch_calc", "patch_cp_calc")
DATA = [ROOT / "tools" / f"{m}.py" for m in MODUL] + [ROOT / "tools" / "aplikasi.html", ROOT / "tools" / "cst_lama.vbs"]

PyInstaller.__main__.run([
    "--noconfirm", "--clean", "--onefile", "--windowed", "--name", "BuatAntena", "--icon", str(ROOT / "docs" / "ikon.ico"),
    "--distpath", str(ROOT), "--workpath", str(KERJA), "--specpath", str(KERJA),
    *(x for m in MODUL for x in ("--exclude-module", m)),
    *(x for m in ("csv", "zipfile", "html", "traceback", "webbrowser") for x in ("--hidden-import", m)),
    *(x for f in DATA for x in ("--add-data", f"{f};tools")),
    "--add-data", f"{ROOT / 'macros'};macros", "--add-data", f"{ROOT / 'docs' / 'contoh'};docs/contoh",
    str(ROOT / "tools" / "aplikasi.py")])
