# CST Antenna Library

Kumpulan antena parametrik untuk CST Studio Suite, dibuat supaya mahasiswa Teknik Telekomunikasi bisa langsung buka, ubah parameter, dan belajar tuning.

![Geometri](docs/geometri.png)

## Daftar antena

| Macro | Antena | Frekuensi | Status |
|---|---|---|---|
| `01_patch_2g4_inset.bas` | Patch inset-fed, RT5880 | 2,4 GHz | Dimensi sudah disimulasi di CST 2025 |
| `02_patch_array_1x4_2g4.bas` | Array 1x4, satu port per elemen | 2,4 GHz | **Belum disimulasi** |
| `03_dipole_921.bas` | Dipole setengah gelombang | 921 MHz | Dimensi dicek dengan NEC2 |
| `04_yagi3_921.bas` | Yagi 3 elemen | 921 MHz | Dimensi dicek dengan NEC2 |
| `05_vivaldi_antipodal_uwb.bas` | Vivaldi antipodal, FR4 | target UWB | **Belum disimulasi**, titik awal optimasi |
| `06_patch_gnss_cp_1g575.bas` | Patch GNSS L1, polarisasi sirkular (sudut dipotong) | 1,575 GHz | **Belum disimulasi**, dimensi dari `patch_calc.py` |
| `07_helix_aksial.bas` | Helical mode aksial 5 lilitan + transformer 1/4 lambda | 437 MHz | **Belum disimulasi**, dimensi dari `helix_calc.py` |
| `08_patch_gnss_cp_sweep.bas` | Patch GNSS L1, polarisasi sirkular (sweep `Ct`: 3, 6, 9 mm) | 1,575 GHz | **Belum disimulasi**, varian sweep dari macro 06 |
| `tools/helix_calc.py` | Helical mode aksial (dimensi awal, rumus Kraus) | 437 MHz atau 2,4 GHz | Kalkulator dimensi awal (macro 437 MHz di `07_helix_aksial.bas`) |

File macro-nya sendiri belum dijalankan ulang di CST. Kalau ada baris yang error, buka issue dan sertakan pesan errornya.

## Hasil

### Patch 2,4 GHz (CST)

![S11 patch](docs/s11_patch.png)

| | Iterasi 1 | Iterasi 2 |
|---|---|---|
| Frekuensi resonansi | 2,383 GHz | 2,396 GHz |
| S11 minimum | -17,0 dB | -39,0 dB |
| Bandwidth -10 dB | 36,0 MHz | 34,8 MHz |
| Efisiensi total di 2,4 GHz | 80,3% | 88,6% |

Dimensi iterasi 2 (dipakai di macro): Wp 49,38, Lp 40,98, Wf 4,96, y0 14, g 1,5 mm. Bandwidth-nya belum menutup seluruh pita ISM 2,4 GHz (2400-2483,5 MHz).

### Dipole dan Yagi 921 MHz (NEC2)

![Pola radiasi](docs/pola_921.png)

| 921 MHz | Impedansi | S11 (50 ohm) | Gain | Front-to-back |
|---|---|---|---|---|
| Dipole | 71,9 - j0,2 ohm | -14,9 dB | 2,1 dBi | - |
| Yagi 3 elemen | 41,7 + j0,5 ohm | -20,8 dB | 7,6 dBi | 17,2 dB |

Model NEC2 memakai kawat tanpa rugi di ruang bebas, tanpa boom, balun, dan kabel. Hasil di dunia nyata akan bergeser.

## Catatan helical

`tools/helix_calc.py` menghitung keliling, jarak lilitan, panjang aksial, dan ground plane. Gain dan HPBW itu perkiraan dari rumus Kraus. Impedansi sekitar 140 ohm, jadi butuh transformer atau tuning di CST. Macro 437 MHz tersedia di `macros/07_helix_aksial.bas` (**Belum disimulasi**), dibuat dengan `AnalyticalCurve` + `SweepCurve` dan transformer strip 1/4 lambda.

## Cara membandingkan hasil

Repo ini nggak menyertakan file project `.cst` karena file itu biner dan hanya terbentuk di CST. Lo cukup jalankan macro-nya dan bandingin hasilnya sendiri:

1. Buka CST, buat project MWS baru yang kosong, lalu buka editor macro VBA.
2. Tempel isi macro (misalnya `macros/06_patch_gnss_cp_1g575.bas`), tekan F5. Parameter tampil di Parameter List.
3. Jalankan solver (Time Domain). Simpan project.
4. Ambil S11 dengan dua cara:
   - Menu ekspor Touchstone bawaan CST, atau
   - `python tools/cst_to_s1p.py "NamaProject/Result/Storage.sdb" keluaran` untuk CST 2025 dengan 1 port.
5. Bandingkan dengan `.s1p` di `results/`, atau plot dengan `matlab/plot_s11.m`.

Hasil dari macro 06 belum ada di `results/` karena belum dibandingkan dengan simulasi lengkap. Kalau lo menjalankan dan mau menambahkannya, taruh di `results/cp_gnss_1g575/` dengan nama file yang jelas, lalu tulis angkanya di README.

## Cara pakai

1. Buka CST, buat project **MWS baru yang kosong**.
2. Buka editor macro VBA dari menu **Macros**, lalu tempel isi salah satu file di `macros/`.
3. Jalankan dengan **F5**. Geometri, port, dan monitor terbentuk lewat history list.
4. Ubah angka di **Parameter List**, tekan F7 untuk rebuild.
5. Jalankan Time Domain Solver, lalu cek S-Parameters dan Farfield.

S11 dinormalisasi ke 50 ohm. Dua hasil lama di `results/` masih memakai impedansi port (51,1 dan 50,4 ohm), bedanya sangat kecil.

Untuk array, gabungkan farfield keempat port lewat **Combine Results**. Beri beda fase antar port untuk mengarahkan beam.

## Latihan

1. **Patch:** ubah `Lp` ±0,5 mm, lihat pergeseran resonansi. Lalu ubah `y0`, lihat efeknya ke kedalaman S11.
2. **Ganti substrat:** di blok material, ubah Epsilon jadi 4,3 dan TanD jadi 0,025. Hitung `Wp`, `Lp`, `Wf` dengan `patch_calc.py 2.4 4.3 1.6`, set `h` 1,6, lalu cari `y0` lewat parameter sweep. Bandingkan bandwidth dan efisiensinya.
3. **Array:** cek kopling antar elemen (S21), lalu ubah jarak `d` dari 0,5 ke 0,7 lambda (87,5 mm). Lebar papan `Ws` mengikuti `d`.
4. **Yagi:** tambah satu direktor, catat kenaikan gain-nya.
5. **Vivaldi:** ubah `ri` (kelengkungan tepi dalam) dan cari S11 < -10 dB selebar mungkin. Parameter `c1` dan `c2` menyesuaikan sendiri agar ujung lengan tetap di tepi papan.

## Alat bantu

```bash
pip install -r requirements.txt
python tools/patch_calc.py 2.4 2.2 1.575                       # f (GHz), er, h (mm)
python tools/cst_to_s1p.py "Project/Result/Storage.sdb" hasil  # S11 dari project CST ke Touchstone
python tools/wire_nec.py                                       # cek dipole dan Yagi
python tools/test_tools.py
```

Pakai Python 3.11 atau lebih baru supaya PyNEC bisa dipasang tanpa compile.

Pengguna MATLAB bisa membuka `matlab/plot_s11.m`. Tidak perlu RF Toolbox.

## Lisensi software

Repo ini hanya berisi macro dan data hasil, tanpa software CST. Gunakan lisensi kampus atau edisi pelajar resmi dari Dassault Systèmes.
