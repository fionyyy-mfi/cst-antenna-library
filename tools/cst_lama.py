"""Pengganti cst.interface dan cst.results untuk CST 2020 ke bawah, yang belum punya pustaka Python. Lewat COM, dengan cst_lama.vbs."""
import atexit
import contextlib
import locale
import os
import re
import subprocess
import tempfile
from pathlib import Path

# sifat panas dan mekanik bahan, dan perintah tampilan: tidak memengaruhi antena, dan sebagian tidak dikenal CST lama
TIDAK_PERLU = re.compile(r"^\s*(\.(SpecificHeat|Rho|Thermal\w+|MetabolicRate|BloodFlow|VoxelConvection|MechanicsType|YoungsModulus|PoissonsRatio)\b"
                         r"|Plot\.ZoomToStructure).*\n?", re.M)
TERBUKA = {}                                    # file .cst -> Proyek


def progid():
    """Nama COM milik CST di Windows ini, atau None. Kalau ada beberapa versi, dipilih yang 2020 ke bawah."""
    try:
        import winreg
    except ImportError:
        return None
    for akhiran in (*(f".{v}" for v in range(2020, 2009, -1)), ""):
        with contextlib.suppress(OSError):
            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "CSTStudio.Application" + akhiran))
            return "CSTStudio.Application" + akhiran
    return None


def perintah_vbs():
    return [str(Path(os.environ.get("SystemRoot", "C:\\Windows")) / "System32" / "cscript.exe"), "//nologo", "//E:vbscript",
            str(Path(__file__).with_name("cst_lama.vbs")), progid() or "CSTStudio.Application"]


class DesignEnvironment:
    def __init__(self):
        self.folder, self.nomor = Path(tempfile.mkdtemp(prefix="buat_antena_")), 0
        self.p = subprocess.Popen(perintah_vbs(), cwd=self.folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        atexit.register(self.tutup)
        self.balasan("membuka CST")

    connect_to_any_or_new = classmethod(lambda cls: cls())
    quiet_mode_enabled = contextlib.nullcontext     # sudah diatur di cst_lama.vbs

    def tutup(self):
        """Melepas CST tanpa menutup jendelanya."""
        with contextlib.suppress(OSError, subprocess.TimeoutExpired):
            self.p.stdin.close()
            self.p.wait(10)

    def balasan(self, apa):
        teks = self.p.stdout.readline().decode(locale.getpreferredencoding(False), "replace").strip()
        if teks != "OK":
            raise RuntimeError(f"CST gagal saat {apa}: " + (teks.replace("GALAT ", "", 1) or "penghubungnya berhenti. Pastikan VBScript aktif di Optional features Windows."))

    def kirim(self, op, nomor, x="", isi="", apa=None):
        (self.folder / "perintah.txt").write_bytes(f"{op}\r\n{nomor}\r\n{x}\r\n{isi}".encode("utf-16"))
        self.p.stdin.write(b"\n")
        self.p.stdin.flush()
        self.balasan(apa or op)

    def new_mws(self):
        self.nomor += 1
        self.kirim("baru", self.nomor, apa="membuat project")
        return Proyek(self, self.nomor)


class Proyek:
    def __init__(self, de, nomor):
        self.de, self.nomor, self.port, self.model3d = de, nomor, set(), self

    def add_to_history(self, judul, kode):
        self.port |= {int(n) for n in re.findall(r'\.PortNumber "(\d+)"', kode)}
        kode = TIDAK_PERLU.sub("", kode)
        if not kode.strip():
            return
        self.de.kirim("riwayat", self.nomor, judul, kode, apa=f"menjalankan \"{judul}\"")

    def run_solver(self):
        self.de.kirim("jalan", self.nomor, apa="menjalankan solver")

    def _execute_vba_code(self, kode):
        f = self.de.folder / "skrip.bas"
        f.write_text(kode + "\n", encoding=locale.getpreferredencoding(False))
        self.de.kirim("skrip", self.nomor, f, apa="membaca hasil")

    def save(self, file="", allow_overwrite=True):
        self.de.kirim("simpan", self.nomor, file, apa="menyimpan project")
        if file:
            TERBUKA[str(file)] = self

    def close(self):
        self.de.kirim("tutup", self.nomor, apa="menutup project")


def vba_s(port, keluaran):
    """VBA: tulis semua S-parameter sebagai 'S1,1;GHz;real;imag'."""
    return f'''Sub Main
Dim o As Object, f As String, n As String, i As Long, a As Integer, b As Integer
Open "{keluaran}" For Output As #1
On Error Resume Next
For a = 1 To {port}
For b = 1 To {port}
n = "S" & CStr(a) & "," & CStr(b)
f = ""
Set o = Nothing
f = Resulttree.GetFileFromTreeItem("1D Results\\S-Parameters\\" & n)
If f <> "" Then
Set o = Result1DComplex(f)
Else
Set o = Resulttree.GetResultFromTreeItem("1D Results\\S-Parameters\\" & n, "3D:RunID:0")
End If
If Not o Is Nothing Then
For i = 0 To o.GetN - 1
Print #1, n & ";" & Str(o.GetX(i)) & ";" & Str(o.GetYRe(i)) & ";" & Str(o.GetYIm(i))
Next i
End If
Next b
Next a
Close #1
End Sub'''


class ProjectFile:
    """Bagian cst.results yang dipakai run_cst.py: S-parameter saja."""

    def __init__(self, file, allow_interactive=True):
        prj = TERBUKA[file]
        keluar = prj.de.folder / "s.txt"
        keluar.unlink(missing_ok=True)
        prj._execute_vba_code(vba_s(max(prj.port, default=1), keluar))
        self.s = {}
        for b in keluar.read_text().splitlines() if keluar.exists() else ():
            n, *x = b.split(";")
            self.s.setdefault(n, []).append(tuple(map(float, x)))

    def get_3d(self):
        return self

    def get_tree_items(self):
        return [f"1D Results\\S-Parameters\\{n}" for n in self.s]

    def get_result_item(self, item):
        return Kurva(self.s[item.rsplit("\\", 1)[1]])


class Kurva:
    def __init__(self, titik):
        self.titik = titik

    def get_xdata(self):
        return [f for f, _, _ in self.titik]

    def get_ydata(self):
        return [complex(a, b) for _, a, b in self.titik]
