"""Jalankan: python tools/test_aplikasi.py (tidak butuh CST)"""
import http.client
import json
import os
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as t:
    os.environ["ANTENA_KELUARAN"] = t
    import aplikasi as a
    a.CST[0] = a.CST_LAMA[0] = None
    server = a.ThreadingHTTPServer(("127.0.0.1", 0), a.Layanan)
    port = server.server_port
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def minta(jalur, isi=None, **kepala):
        k = http.client.HTTPConnection("127.0.0.1", port)
        kepala = {"Host": f"127.0.0.1:{port}", **({"Content-Type": "application/json"} if isi is not None else {}), **kepala}
        k.request("GET" if isi is None else "POST", jalur, isi if isi is None or isinstance(isi, str) else json.dumps(isi), kepala)
        r = k.getresponse()
        return r.status, r.read().decode("utf-8")

    # semua pilihan di menu punya desain, gambar, dan pola
    for args in ("1x1 FR4 2.4", "2x2 FR4 2.44 pita=60 sma", "4x8 RT5880 5.8", "1x4 FR4 2.442 terpisah", "2x4 RT5880 2.442 terpisah", "sirkular RT5880 1.575 lhcp", "1x1 Lain 2.4 1.6 er=4.4 tand=0.02",
                 "cakram FR4 3.1", "vivaldi RO4003C 5", "dipole 0.921", "yagi 2,4", "helical 0.437 n=7", "horn 11.7 gain=15"):
        kode, isi = minta("/api/desain", {"args": args.split()})
        d = json.loads(isi)
        assert kode == 200 and d["ukuran"] and not d["masalah"] and max(g for _, g in d["pola"]) == 0 and (d["guna"]["daftar"] or d["guna"]["dekat"]), (args, isi[:200])
        assert bool(d["papan"]) != bool(d["param"]), args

    # isian salah ditolak dengan pesan pendek
    for args in ([], ["2x2", "FR4", "99"], ["2x2", "FR4", "abc"], ["3x3", "FR4", "2.4"], ["2x2", "FR4", "2.4", "1.6", "x&calc"], ["1x1", "FR4", "2.44", "pita=900"],
                 ["1x1", "FR4", "nan"], ["1x1", "Lain", "2.4", "1.6"], ["1x1", "FR4", "2.4", "terpisah"], [5]):
        kode, isi = minta("/api/desain", {"args": args})
        assert kode == 400 and 5 < len(json.loads(isi)["galat"]) < 300, (args, isi)

    # simpan tanpa simulasi, lalu muncul di daftar sebagai belum disimulasi
    nama = json.loads(minta("/api/simpan", {"args": ["2x2", "FR4", "2.4"]})[1])["folder"]
    assert {f.suffix for f in (Path(t) / nama).iterdir()} == {".bas", ".dxf", ".zip", ".txt"}
    daftar = json.loads(minta("/api/riwayat")[1])
    assert daftar[0]["folder"] == nama and daftar[0]["s11"] is None and any(x["contoh"] and x["s11"] == "-15.9 dB" for x in daftar)

    assert minta("/api/simulasi", {"args": ["2x2", "FR4", "2.4"]})[0] == 400, "tanpa CST tidak boleh mulai"
    lama = Path(t) / "CST Studio" / "AMD64"
    lama.mkdir(parents=True)
    (lama / "CST DESIGN ENVIRONMENT_AMD64.exe").write_text("")
    kode, isi = minta("/api/cst", {"folder": f'"{lama.parent}"'})
    assert kode == 400 and "2020" in isi, isi
    assert minta("/")[0] == 200 and minta("/laporan/contoh/2x2_RT5880_8GHz")[0] == 200 and minta("/laporan/..%2f..")[0] == 404

    # versi lain yang masih berjalan di port yang sama tidak boleh dibuka sebagai program ini
    dibuka, a.buka_jendela, a.PORT = [], (lambda url: dibuka.append(url) or "ada"), port
    assert a.main() == "ada" and dibuka == [f"http://127.0.0.1:{port}"]
    asli_awal, a.Layanan.do_GET = a.Layanan.do_GET, lambda s: s.kirim({"aplikasi": "buat-antena"})
    threading.Thread(target=a.main, daemon=True).start()
    for _ in range(50):
        if len(dibuka) > 1:
            break
        time.sleep(0.1)
    assert len(dibuka) == 2 and dibuka[1] != dibuka[0], dibuka
    a.Layanan.do_GET = asli_awal

    # halaman web lain tidak boleh memerintah aplikasi ini
    assert minta("/api/status", Host="jahat.com")[0] == 403
    assert minta("/api/simpan", {"args": ["1x1", "FR4", "2.4"]}, Origin="http://jahat.com")[0] == 403
    assert minta("/api/simpan", '{"args": ["1x1", "FR4", "2.4"]}', **{"Content-Type": "text/plain"})[0] == 400

    # simulasi dianggap selesai saat skripnya selesai, walau program lain (CST) masih memegang keluarannya
    palsu = Path(t) / "cst"
    (palsu / "python_cst_libraries" / "cst").mkdir(parents=True)
    a.CST[0], asli = str(palsu), a.subprocess.Popen
    skrip = ("import subprocess,sys,pathlib,os;f=pathlib.Path(os.environ['ANTENA_KELUARAN'])/'uji';f.mkdir();(f/'laporan.html').write_text('x');(f/'ringkasan.txt').write_text('Uji, 2.4 GHz');"
             "subprocess.Popen([sys.executable,'-c','import time;time.sleep(12)']);print('Folder: uji');print('Dipakai: run2')")
    a.subprocess.Popen = lambda _perintah, **k: asli([sys.executable, "-c", skrip], **k)
    assert minta("/api/simulasi", {"args": ["2x2", "FR4", "2.4"]})[0] == 200
    for _ in range(40):
        s = json.loads(minta("/api/status")[1])
        if not s["jalan"]:
            break
        time.sleep(0.2)
    assert not s["jalan"] and not s["gagal"] and s["pakai"] == "run2", s
    server.shutdown()
print("OK")
