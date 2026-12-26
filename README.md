# CST Antenna Library

[English](README.en.md)

Kumpulan antena parametrik untuk CST Studio Suite, dibuat supaya mahasiswa Teknik Telekomunikasi bisa langsung buka, ubah parameter, dan belajar tuning. Materi ini dapat dipakai untuk mata kuliah Teknologi Antenna dan lanjutannya, free to use, jadi tolong baca readme nya untuk tahu bagaimana cara pakainya, enjoy.

![Geometri](docs/geometri.png)

## Cara cepat: pilih antena, bahan, frekuensi

![Tampilan aplikasi](docs/aplikasi.png)

1. Unduh `BuatAntena.exe` dari halaman [Releases](https://github.com/fionyyy-mfi/cst-antenna-library/releases), lalu klik dua kali. Tidak perlu memasang apa pun.
2. Pilih antena, bahan, dan frekuensi. Gambar antena, ukuran, dan perkiraan arah pancarannya langsung berubah.
   Bagian **Cocok buat apa?** mencocokkan antena dengan sekitar 30 layanan radio (WiFi, LoRa, GPS, seluler, satelit, radar) dan memperkirakan jangkauannya.
3. Di akhir, pilih **Simulasikan di CST** atau **simpan desainnya saja**.

Melihat dan menyimpan desain tidak butuh CST atau internet. Untuk simulasi, perlu Windows dan CST Studio Suite 2021 ke atas (diuji di versi 2025). Untuk CST yang lebih lama, pilih **Versi CST: 2020 ke bawah** di `BuatAntena.exe`. Cara ini lewat COM dan belum diuji di CST 2020 ke bawah. Kalau gagal, simpan desainnya lalu jalankan file `.bas`-nya lewat menu Macros. Ukurannya disetel otomatis sampai 5 simulasi (patch sirkular 6), dan hasilnya disimpan di folder `antena_buatan` di samping aplikasinya.

Perkiraan gain patch dan array berselisih paling besar 0,5 dB dari 8 simulasi CST di repo ini. Perkiraan jangkauan lebih kasar: hitungan link budget dengan kedua antena setinggi 2 m dan cadangan 10 dB, belum dibandingkan dengan pengukuran lapangan. Setelah simulasi, daftar kegunaannya dihitung ulang dari hasil CST.

Windows bisa menampilkan peringatan "Windows protected your PC" karena aplikasinya tidak ditandatangani. Kalau ragu, pakai kode sumbernya: unduh repo ini, lalu klik dua kali `BUAT_ANTENA.bat` (butuh CST). Aplikasinya dirakit dengan `python tools/bikin_exe.py`.

| Antena | Nama di perintah | Frekuensi | Dasar desain |
|---|---|---|---|
| Patch | `1x1` | 0,3 sampai 15 GHz | sudah disimulasi di CST |
| Array patch, baris dan kolom bisa 1, 2, 4, 6, 8, atau 10 | misalnya `2x4` | 0,3 sampai 15 GHz | 1x2, 2x2, 1x4, 2x4 sudah disimulasi di CST, ukuran lain belum |
| Array dengan port terpisah: 2, 4, 6, 8, atau 10 port x 1, 2, atau 4 patch per port | `2x4 FR4 2.442 terpisah` (4 port, 2 patch per port) | 0,3 sampai 15 GHz | 1 patch per port sudah disimulasi di CST (1x2, FR4), sisanya baru dicek dengan simulasi FDTD sederhana di FR4 |
| Patch sirkular RHCP atau LHCP | `sirkular` | 0,3 sampai 15 GHz | macro 06 dan 09, sudah disimulasi di CST |
| Vivaldi, pita sangat lebar | `vivaldi` | 0,3 sampai 15 GHz | skala macro 05, sudah disimulasi di CST |
| Monopole cakram, pita sangat lebar | `cakram` | 0,3 sampai 15 GHz | rumus, belum disimulasi di CST |
| Helical (RHCP), horn konik | `helical` `horn` | 0,1 sampai 40 GHz | skala macro 07 dan 10, sudah disimulasi di CST |
| Dipole, Yagi 3 elemen | `dipole` `yagi` | 0,1 sampai 40 GHz | skala macro 03 dan 04, baru dicek di NEC2 |

"Sudah disimulasi" berlaku untuk ukuran asal macronya. Kombinasi bahan dan frekuensi lain baru terbukti setelah simulasi yang dijalankan alat ini.

Lewat perintah: `BUAT_ANTENA.bat 2x2 FR4 2.4`, `BUAT_ANTENA.bat 1x1 FR4 2.44 pita=83.5 sma`, atau `BUAT_ANTENA.bat yagi 0.921`.

Hasilnya di `antena_buatan/`:

- `laporan.html`: satu halaman berisi S11, pola radiasi tiga bidang, lebar berkas, lobe samping, axial ratio (patch sirkular), dan ukuran. Bisa dicetak ke PDF.
- `*_gerber.zip` dan `*.dxf`: file cetak untuk antena di papan, tanpa lubang bor. Periksa lagi sebelum dikirim ke pabrik.
- Project CST, macro `.bas` dengan ukuran akhir, S11, dan `ringkasan.txt`.

- Contoh hasil: array 2x2, RO3003 0,76 mm, 3,8 GHz. Dari S11 -10,1 dB menjadi -24,5 dB setelah 5 simulasi otomatis, bandwidth 38 MHz, gain 12,9 dBi.
- Contoh di FR4: satu patch 3,2 mm di 2,44 GHz mendapat bandwidth 78 MHz dan gain 3,6 dBi. Array 2x2 1,6 mm di 2,4 GHz mendapat 91 MHz dan 7,0 dBi. FR4 banyak rugi, jadi gain-nya jauh di bawah RT5880.
- Versi CST selain 2025 belum diuji. Kalau alatnya gagal di versi lain, file `.bas` di `antena_buatan/` atau `macros/` tetap bisa ditempel ke editor macro CST.
- Sifat bahan memakai nilai umum. Cocokkan dengan datasheet papan yang dibeli, terutama FR4 yang bervariasi antar pabrik.
- **Saluran catu array:** pilih **nyatu** untuk array yang langsung dipakai dengan satu kabel, atau **terpisah** kalau berkasnya mau dibelokkan. Di pilihan terpisah, tiap kolom berjarak 0,5 lambda dan punya port sendiri, berisi 1, 2, atau 4 patch berderet. Laporannya menampilkan pola lurus dan pola saat beda fasenya +90° dan -90° per port (sekitar 30° ke tiap sisi). Phase shifter dan penggabungnya, misalnya Wilkinson, belum termasuk.
- **Setel lagi sampai pas:** kalau resonansinya sedikit meleset, tombol di halaman hasil (atau kata `teliti` di perintah) menyetel ulang sampai selisihnya paling banyak 0,05% dari frekuensi yang diminta. Antena yang dicetak tetap bisa meleset 1 sampai 2% karena toleransi bahan papan.
- **Geser frekuensi:** di halaman hasil, isi frekuensi baru untuk membuat ulang antena yang sama di frekuensi itu. Ukurannya diskalakan dari hasil yang sudah disetel, dengan bahan dan tebal papan yang sama. Hasil lama bisa dibuka lagi dari **Hasil sebelumnya**.
- Konektor SMA ujung papan bisa ikut disimulasikan (pilihan `sma`). Modelnya umum, jadi cocokkan dengan konektor yang dibeli.
- Untuk Vivaldi dan monopole cakram, frekuensi yang diisi adalah batas bawah pitanya.

## Daftar antena

| Macro | Antena | Frekuensi | Status |
|---|---|---|---|
| `01_patch_2g4_inset.bas` | Patch inset-fed, RT5880 | 2,4 GHz | Dimensi sudah disimulasi di CST 2025 |
| `02_patch_array_1x4_2g4.bas` | Array 1x4, satu port per elemen | 2,4 GHz | Disimulasi di CST 2025 |
| `03_dipole_921.bas` | Dipole setengah gelombang | 921 MHz | Dimensi dicek dengan NEC2 |
| `04_yagi3_921.bas` | Yagi 3 elemen | 921 MHz | Dimensi dicek dengan NEC2 |
| `05_vivaldi_antipodal_uwb.bas` | Vivaldi antipodal, FR4 | 2,34 sampai 9 GHz | S11 disimulasi di CST 2025, pola arah pancar belum |
| `06_patch_gnss_cp_1g575.bas` | Patch GNSS L1 RHCP (persegi, dua sudut diagonal dipotong) | 1,57542 GHz | Disimulasi dan dituning di CST 2025 |
| `07_helix_aksial.bas` | Helical mode aksial 5 lilitan RHCP + transformer 1/4 lambda | 437 MHz | Disimulasi di CST 2025, matching masih pas-pasan |
| `08_patch_gnss_cp_sweep.bas` | Macro 06 + sweep `Ct` 3 sampai 4,5 mm | 1,57542 GHz | Blok sweep belum dijalankan |
| `09_patch_sband_cp_2g245.bas` | Patch S-band RHCP untuk downlink CubeSat | 2,245 GHz | Disimulasi dan dituning di CST 2025 |
| `10_horn_konik_ku.bas` | Horn konik untuk downlink satelit GEO, target 18 dBi | 10,7 sampai 12,7 GHz | Disimulasi di CST 2025 |
| `11_array_1x2.bas` | Array 1x2, satu port | **bisa diatur** (`f0`) | Disimulasi di CST 2025 pada 2,4 GHz |
| `12_array_2x2.bas` | Array 2x2, satu port | **bisa diatur** (`f0`) | Disimulasi di CST 2025 pada 2,4 GHz dan 5,8 GHz |
| `13_array_1x4_satu_port.bas` | Array 1x4, satu port | **bisa diatur** (`f0`) | Disimulasi di CST 2025 pada 2,4 GHz |
| `14_array_2x4.bas` | Array 2x4, satu port | **bisa diatur** (`f0`) | Disimulasi di CST 2025 pada 2,4 GHz |
| `tools/helix_calc.py` | Helical mode aksial (dimensi awal, rumus Kraus) | 437 MHz atau 2,4 GHz | Kalkulator dimensi awal (macro 437 MHz di `07_helix_aksial.bas`) |

Macro 02, 05, 06, 07, dan 09 sampai 14 dijalankan langsung di CST 2025 lewat `JALANKAN_CST.bat`. Kalau ada baris yang error di versi lain, buka issue dan sertakan pesan errornya.

## Hasil

### Patch GNSS L1 polarisasi sirkular (CST)

![Patch GNSS](docs/gnss_cp.png)

| Di 1,57542 GHz | Hitungan awal | Setelah tuning |
|---|---|---|
| Sisi patch `Lp` | 63,35 mm | 61,88 mm |
| S11 | -2,5 dB | -25,0 dB |
| Axial ratio | 19,3 dB | 2,0 dB |
| Gain realized RHCP | 0,2 dBic | 6,7 dBic |

Kalkulator `patch_cp_calc.py` meleset 2,4% pada sisi patch. Potongan sudut `Ct` 3,58 mm dari kalkulator langsung dipakai. Pita S11 -10 dB adalah 1,557 sampai 1,590 GHz, tapi axial ratio di bawah 3 dB hanya sekitar 1,569 sampai 1,577 GHz (interpolasi antar titik 5 MHz). Jadi yang membatasi antena ini adalah polarisasinya, bukan matching. Lebar itu cukup untuk sinyal L1 C/A, tapi toleransi fabrikasinya sempit.

### Patch S-band dan horn Ku-band (CST)

![S-band dan horn](docs/sband_horn.png)

| | Hasil |
|---|---|
| Patch S-band, 2,245 GHz | S11 -23 dB, axial ratio 1,0 dB, RHCP, gain realized 7,1 dBic |
| Horn Ku, 10,7 / 11,7 / 12,7 GHz | Gain realized 17,5 / 18,1 / 18,2 dBi, S11 di bawah -15 dB di seluruh pita |

- **Patch S-band:** koreksi panjang dari patch GNSS membuat tuning cukup 2 simulasi, bukan 5. S11 -10 dB mencakup 2,218 sampai 2,278 GHz, sedangkan axial ratio di bawah 3 dB hanya sekitar 2,239 sampai 2,254 GHz. Jadi antena ini untuk satu kanal, bukan seluruh pita 2,2 sampai 2,29 GHz.
- **Horn:** target rumusnya 18 dBi di 11,7 GHz, hasil CST 18,1 dBi. Dinding dimodelkan tanpa rugi (PEC) dan S11 memakai impedansi mode TE11, tanpa transisi ke kabel atau waveguide lain.

### Array satu port dengan frekuensi yang bisa diatur (CST)

![Array](docs/array.png)

| Array (baris x kolom) | f0 | S11 di f0 | Bandwidth -10 dB | Gain realized |
|---|---|---|---|---|
| 1x2 | 2,4 GHz | -22,4 dB | 42 MHz | 10,6 dBi |
| 1x4 | 2,4 GHz | -20,0 dB | 34 MHz | 13,3 dBi |
| 2x2 | 2,4 GHz | -21,7 dB | 35 MHz | 13,8 dBi |
| 2x4 | 2,4 GHz | -30,2 dB | 35 MHz | 16,5 dBi |
| 2x2, hanya `f0` dan `h` diganti | 5,8 GHz | -17,2 dB | 104 MHz | 13,8 dBi |

- **Pindah frekuensi tanpa tuning ulang:** 2x2 yang dituning di 2,4 GHz beresonansi di 5,819 GHz ketika `f0` diganti 5,8 GHz, meleset 0,3%.
- **Setiap jumlah patch digandakan, gain naik sekitar 2,7 sampai 3,2 dB**, mendekati 3 dB teoretis.
- Pita 2,4 GHz (2400 sampai 2483,5 MHz) belum tertutup semua, karena substratnya tipis.
- Gain diambil di arah tegak lurus patch. Pola radiasi, side lobe, dan frekuensi selain 2,4 dan 5,8 GHz belum diperiksa.

### Array, Vivaldi, dan helical (CST)

![S11 CST](docs/s11_cst.png)

| | Hasil |
|---|---|
| Array 1x4 | S11 di bawah -23 dB di 2,4 GHz, kopling antar elemen bersebelahan -14,2 dB |
| Vivaldi | S11 di bawah -10 dB dari 2,34 sampai 9 GHz (batas atas simulasi), paling tipis -10,2 dB di sekitar 3,5 GHz |
| Helical 437 MHz | Gain realized 11,3 dBic (rumus Kraus: 12,7), axial ratio 2,3 dB, RHCP, S11 -10,1 dB |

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

`tools/helix_calc.py` menghitung keliling, jarak lilitan, panjang aksial, dan ground plane. Gain dan HPBW itu perkiraan dari rumus Kraus. Impedansi sekitar 140 ohm, jadi butuh transformer. Hasil CST di 437 MHz: gain 11,3 dBic, 1,4 dB di bawah perkiraan. S11 hanya -10,1 dB, jadi transformer masih perlu dituning. Macro-nya `macros/07_helix_aksial.bas`, dibuat dengan `AnalyticalCurve` + `SweepCurve` dan transformer strip 1/4 lambda.

## Cara membandingkan hasil

Repo ini nggak menyertakan file project `.cst` karena file itu biner dan hanya terbentuk di CST. Lo cukup jalankan macro-nya dan bandingin hasilnya sendiri:

1. Buka CST, buat project MWS baru yang kosong, lalu buka editor macro VBA.
2. Tempel isi macro (misalnya `macros/06_patch_gnss_cp_1g575.bas`), tekan F5. Parameter tampil di Parameter List.
3. Jalankan solver (Time Domain). Simpan project.
4. Ambil S11 dengan dua cara:
   - Menu ekspor Touchstone bawaan CST, atau
   - `python tools/cst_to_s1p.py "NamaProject/Result/Storage.sdb" keluaran` untuk CST 2025 dengan 1 port.
5. Bandingkan dengan `.s1p` di `results/`, atau plot dengan `matlab/plot_s11.m`.

## Simulasi otomatis

Klik dua kali `JALANKAN_CST.bat` (Windows, CST 2025). Antena yang sudah punya hasil dilewati; untuk mengulang, sebut nomornya, misalnya `JALANKAN_CST.bat 06`. Skrip `tools/run_cst.py` mengirim macro ke CST lewat antarmuka Python resminya, menjalankan solver, lalu menyimpan S-parameter dan farfield ke `results/`. Patch GNSS dituning otomatis: `Lp` untuk frekuensi, lalu `Ct` untuk axial ratio. Kalau CST terpasang di folder lain, atur variabel `CST_DIR`.

## Array dengan frekuensi yang bisa diatur

Macro 11 sampai 14 memakai satu parameter frekuensi, `f0` (GHz). Setelah macro dijalankan:

1. Ubah `f0` di Parameter List, lalu tekan F7. Ukuran patch, jarak elemen, saluran catu, papan, rentang frekuensi solver, dan monitor farfield ikut berubah.
2. Di atas sekitar 6 GHz, ubah juga `h` ke 0,787 mm supaya substratnya tetap tipis terhadap panjang gelombang.
3. Kalau resonansi hasil simulasi meleset, kalikan `kL` dengan `f_hasil / f0`.

Substratnya tetap RT5880 (er 2,2). Mengganti er tidak cukup lewat parameter, karena lebar saluran dihitung untuk er itu. Untuk bahan lain pakai `BUAT_ANTENA.bat`.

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
python tools/patch_cp_calc.py 1.57542 2.2 1.575 0.0009        # patch RHCP: f, er, h, tan delta
python tools/cst_to_s1p.py "Project/Result/Storage.sdb" hasil  # S11 dari project CST ke Touchstone
python tools/wire_nec.py                                       # cek dipole dan Yagi
python tools/test_tools.py
python tools/test_aplikasi.py
python tools/test_kegunaan.py
```

Pakai Python 3.11 atau lebih baru supaya PyNEC bisa dipasang tanpa compile.

Pengguna MATLAB bisa membuka `matlab/plot_s11.m`. Tidak perlu RF Toolbox.

## Lisensi software

Repo ini hanya berisi macro dan data hasil, tanpa software CST. Gunakan lisensi kampus atau edisi pelajar resmi dari Dassault Systèmes.
