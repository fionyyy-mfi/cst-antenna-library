"""Jalankan: python tools/test_cst_lama.py (tidak butuh CST). Penghubung COM diganti proses kecil yang memakai aturan perintah yang sama."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import cst_lama
import run_cst

TIRUAN = r'''
import re, sys
from pathlib import Path
print("OK", flush=True)
log = open("log.txt", "w", encoding="utf-8")
for _ in sys.stdin:
    op, n, x, isi = Path("perintah.txt").read_bytes().decode("utf-16").split("\r\n", 3)
    log.write(f"{op} {n} {x}\n"); log.flush()
    if "SpecificHeat" in isi or "Thermal" in isi or "ZoomToStructure" in isi:
        print("GALAT perintah ini ditolak CST (1000)", flush=True); continue
    if op == "riwayat" and x == "rusak":
        print("GALAT perintah ini ditolak CST (1000)", flush=True); continue
    if op == "simpan" and x:
        Path(x).write_text("x")
    if op == "skrip":
        kode = Path(x).read_text()
        keluar = re.search(r'Open "(.*?)"', kode)[1]
        if "S-Parameters" in kode:
            port = int(re.search(r"For a = 1 To (\d+)", kode)[1])
            Path(keluar).write_text("".join(f"S{a},{b}; {f}; .1;-.2\n" for a in range(1, port + 1) for b in range(1, port + 1) for f in (2.3, 2.4, 2.5)))
        else:
            Path(keluar).write_text("monitor;abs;rhcp;lhcp;axial_ratio;error\nfarfield (x1); 5; 2; 2; 1;\n")
    print("OK", flush=True)
'''

with TemporaryDirectory() as t:
    skrip = Path(t) / "tiruan.py"
    skrip.write_text(TIRUAN, encoding="utf-8")
    cst_lama.perintah_vbs = lambda: [sys.executable, str(skrip)]
    de = cst_lama.DesignEnvironment.connect_to_any_or_new()
    macro = Path(t) / "uji.bas"
    macro.write_text((run_cst.ROOT / "macros" / "02_patch_array_1x4_2g4.bas").read_text(encoding="utf-8"), encoding="utf-8")
    with de.quiet_mode_enabled():
        h = run_cst.simulasi(de, cst_lama, macro, "uji_run1", buka=True)
    assert len(h["s"]) == 16 and h["s"]["S2,1"] == ([2.3, 2.4, 2.5], [complex(0.1, -0.2)] * 3), h["s"].keys()
    assert h["ff"][0]["abs"] == " 5" and (Path(t) / "uji_run1_S1_1.txt").exists()
    h["prj"].close()
    urutan = [b.split()[0] for b in (de.folder / "log.txt").read_text(encoding="utf-8").splitlines()]
    assert urutan[0] == "baru" and urutan[-1] == "tutup" and urutan.index("simpan") < urutan.index("jalan") < urutan.index("skrip"), urutan
    try:
        de.new_mws().add_to_history("rusak", "x")
        raise SystemExit("perintah yang ditolak CST harus dilaporkan")
    except RuntimeError as e:
        assert "rusak" in str(e) and "ditolak" in str(e), e
    de.tutup()
    assert de.p.returncode == 0
print("OK")
