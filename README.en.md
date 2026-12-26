# CST Antenna Library

[Bahasa Indonesia](README.md)

Figure labels are in Indonesian.

A collection of parametric antennas for CST Studio Suite, made so that Telecommunication Engineering students can open them, change parameters, and learn tuning right away.

![Geometry](docs/geometri.png)

## Quick start: choose antenna, material, frequency

![The app window](docs/aplikasi.png)

1. Download `BuatAntena.exe` from [Releases](https://github.com/fionyyy-mfi/cst-antenna-library/releases) and double-click it. Nothing needs to be installed. The app is in Indonesian.
2. Choose the antenna, material, and frequency. The antenna drawing, dimensions, and estimated radiation direction update as you go.
   The **Cocok buat apa?** (what is it good for?) section matches the antenna against about 30 radio services (WiFi, LoRa, GPS, cellular, satellite, radar) and estimates the range.
3. At the end, choose **Simulasikan di CST** (simulate in CST) or **simpan desainnya saja** (only save the design).

Viewing and saving designs needs neither CST nor internet. Simulating needs Windows and CST Studio Suite 2021 or later (tested with version 2025). For older versions, choose **Versi CST: 2020 ke bawah** (2020 or earlier) in `BuatAntena.exe`. This route uses COM and has not been tested on CST 2020 or earlier. If it fails, save the design and run the `.bas` file from the Macros menu. The dimensions are tuned automatically in up to 5 simulations (6 for the circularly polarized patch), and the results go to an `antena_buatan` folder next to the app.

The gain estimate for patches and arrays is within 0.5 dB of the 8 CST simulations in this repo. The range estimate is rougher: a link budget with both antennas 2 m high and a 10 dB margin, not yet compared with field measurements. After a simulation, the list is recalculated from the CST results.

Windows may show a "Windows protected your PC" warning because the app is not signed. If you prefer, run it from source: download this repo and double-click `BUAT_ANTENA.bat` (needs CST). The app is built with `python tools/bikin_exe.py`.

| Antenna | Command name | Frequency | Design basis |
|---|---|---|---|
| Patch | `1x1` | 0.3 to 15 GHz | simulated in CST |
| Patch array, rows and columns can be 1, 2, 4, 6, 8, or 10 | for example `2x4` | 0.3 to 15 GHz | 1x2, 2x2, 1x4, 2x4 simulated in CST, other sizes not yet |
| Arrays with separate ports: 2, 4, 6, 8, or 10 ports x 1, 2, or 4 patches per port | `2x4 FR4 2.442 terpisah` (4 ports, 2 patches each) | 0.3 to 15 GHz | 1 patch per port simulated in CST (1x2, FR4), the rest only checked with a simple FDTD simulation on FR4 |
| Circularly polarized patch, RHCP or LHCP | `sirkular` | 0.3 to 15 GHz | macros 06 and 09, simulated in CST |
| Vivaldi, ultra-wideband | `vivaldi` | 0.3 to 15 GHz | scaled from macro 05, simulated in CST |
| Printed disc monopole, ultra-wideband | `cakram` | 0.3 to 15 GHz | formulas, not yet simulated in CST |
| Helical (RHCP), conical horn | `helical` `horn` | 0.1 to 40 GHz | scaled from macros 07 and 10, simulated in CST |
| Dipole, 3-element Yagi | `dipole` `yagi` | 0.1 to 40 GHz | scaled from macros 03 and 04, checked in NEC2 only |

"Simulated" refers to the original dimensions of each macro. Other material and frequency combinations are only verified by the simulation this tool runs.

From the command line: `BUAT_ANTENA.bat 2x2 FR4 2.4`, `BUAT_ANTENA.bat 1x1 FR4 2.44 pita=83.5 sma` (`pita` = bandwidth in MHz), or `BUAT_ANTENA.bat yagi 0.921`.

The results are in `antena_buatan/`:

- `laporan.html`: a one-page report (in Indonesian) with S11, radiation patterns in three planes, beamwidth, side lobe level, axial ratio (circularly polarized patch), and dimensions. It can be printed to PDF.
- `*_gerber.zip` and `*.dxf`: fabrication files for printed antennas, without drill holes. Review them before sending them to a manufacturer.
- The CST project, a `.bas` macro with the final dimensions, S11, and `ringkasan.txt`.

- Example result: 2x2 array, RO3003 0.76 mm, 3.8 GHz. S11 went from -10.1 dB to -24.5 dB after 5 automatic simulations, with 38 MHz bandwidth and 12.9 dBi gain.
- Examples on FR4: a single 3.2 mm patch at 2.44 GHz reached 78 MHz bandwidth and 3.6 dBi gain. A 1.6 mm 2x2 array at 2.4 GHz reached 91 MHz and 7.0 dBi. FR4 is lossy, so its gain is far below RT5880.
- CST versions other than 2025 have not been tested. If the tool fails in another version, the `.bas` files in `antena_buatan/` or `macros/` can still be pasted into the CST macro editor.
- Material properties are typical values. Check them against the datasheet of the board you buy, especially FR4, which varies between manufacturers.
- **Array feed:** choose **nyatu** (joined) for an array that works with a single cable, or **terpisah** (separate) to steer the beam. With separate ports, the columns are 0.5 wavelength apart and each has its own port, with 1, 2, or 4 patches in series. The report shows the broadside pattern and the patterns with +90° and -90° phase steps per port (about 30° to each side). The phase shifters and the combiner, such as a Wilkinson, are not included.
- **Setel lagi sampai pas (retune to the exact frequency):** if the resonance is slightly off, a button on the results page (or the word `teliti` in the command) retunes it to within 0.05% of the requested frequency. A fabricated antenna can still be off by 1 to 2% because of board material tolerance.
- **Geser frekuensi (shift the frequency):** on the results page, enter a new frequency to rebuild the same antenna there. The dimensions are scaled from the tuned result, with the same material and board thickness. Earlier results can be reopened from **Hasil sebelumnya**.
- An edge-launch SMA connector can be included in an extra simulation (the `sma` option). The model is generic, so check it against the connector you buy.
- For the Vivaldi and the disc monopole, the frequency you enter is the lower band edge.

## Antenna list

| Macro | Antenna | Frequency | Status |
|---|---|---|---|
| `01_patch_2g4_inset.bas` | Inset-fed patch, RT5880 | 2.4 GHz | Dimensions simulated in CST 2025 |
| `02_patch_array_1x4_2g4.bas` | 1x4 array, one port per element | 2.4 GHz | Simulated in CST 2025 |
| `03_dipole_921.bas` | Half-wave dipole | 921 MHz | Dimensions checked with NEC2 |
| `04_yagi3_921.bas` | 3-element Yagi | 921 MHz | Dimensions checked with NEC2 |
| `05_vivaldi_antipodal_uwb.bas` | Antipodal Vivaldi, FR4 | 2.34 to 9 GHz | S11 simulated in CST 2025, radiation pattern not yet |
| `06_patch_gnss_cp_1g575.bas` | GNSS L1 RHCP patch (square, truncated corners on two diagonal corners) | 1.57542 GHz | Simulated and tuned in CST 2025 |
| `07_helix_aksial.bas` | 5-turn axial-mode helix, RHCP + 1/4 lambda transformer | 437 MHz | Simulated in CST 2025, matching is still marginal |
| `08_patch_gnss_cp_sweep.bas` | Macro 06 + `Ct` sweep from 3 to 4.5 mm | 1.57542 GHz | The sweep block has not been run |
| `09_patch_sband_cp_2g245.bas` | S-band RHCP patch for a CubeSat downlink | 2.245 GHz | Simulated and tuned in CST 2025 |
| `10_horn_konik_ku.bas` | Conical horn for a GEO satellite downlink, 18 dBi target | 10.7 to 12.7 GHz | Simulated in CST 2025 |
| `11_array_1x2.bas` | 1x2 array, single port | **adjustable** (`f0`) | Simulated in CST 2025 at 2.4 GHz |
| `12_array_2x2.bas` | 2x2 array, single port | **adjustable** (`f0`) | Simulated in CST 2025 at 2.4 GHz and 5.8 GHz |
| `13_array_1x4_satu_port.bas` | 1x4 array, single port | **adjustable** (`f0`) | Simulated in CST 2025 at 2.4 GHz |
| `14_array_2x4.bas` | 2x4 array, single port | **adjustable** (`f0`) | Simulated in CST 2025 at 2.4 GHz |
| `tools/helix_calc.py` | Axial-mode helix (initial dimensions, Kraus formulas) | 437 MHz or 2.4 GHz | Initial dimension calculator (the 437 MHz macro is in `07_helix_aksial.bas`) |

Macros 02, 05, 06, 07, and 09 to 14 were run directly in CST 2025 through `JALANKAN_CST.bat`. If a line raises an error in another version, open an issue and include the error message.

## Results

### Circularly polarized GNSS L1 patch (CST)

![GNSS patch](docs/gnss_cp.png)

| At 1.57542 GHz | Initial calculation | After tuning |
|---|---|---|
| Patch side `Lp` | 63.35 mm | 61.88 mm |
| S11 | -2.5 dB | -25.0 dB |
| Axial ratio | 19.3 dB | 2.0 dB |
| RHCP realized gain | 0.2 dBic | 6.7 dBic |

The `patch_cp_calc.py` calculator was off by 2.4% on the patch side. The corner truncation `Ct` of 3.58 mm from the calculator was used as is. The S11 -10 dB band is 1.557 to 1.590 GHz, but the axial ratio is below 3 dB only from about 1.569 to 1.577 GHz (interpolated between 5 MHz points). So what limits this antenna is its polarization, not its matching. That width is enough for the L1 C/A signal, but the fabrication tolerance is tight.

### S-band patch and Ku-band horn (CST)

![S-band and horn](docs/sband_horn.png)

| | Result |
|---|---|
| S-band patch, 2.245 GHz | S11 -23 dB, axial ratio 1.0 dB, RHCP, realized gain 7.1 dBic |
| Ku horn, 10.7 / 11.7 / 12.7 GHz | Realized gain 17.5 / 18.1 / 18.2 dBi, S11 below -15 dB across the whole band |

- **S-band patch:** the length correction from the GNSS patch meant tuning took only 2 simulations, not 5. The S11 -10 dB band covers 2.218 to 2.278 GHz, while the axial ratio is below 3 dB only from about 2.239 to 2.254 GHz. So this antenna is for a single channel, not the whole 2.2 to 2.29 GHz band.
- **Horn:** the formula target is 18 dBi at 11.7 GHz, and the CST result is 18.1 dBi. The walls are modeled as lossless (PEC) and S11 uses the TE11 mode impedance, without a transition to a cable or another waveguide.

### Single-port arrays with an adjustable frequency (CST)

![Arrays](docs/array.png)

| Array (rows x columns) | f0 | S11 at f0 | -10 dB bandwidth | Realized gain |
|---|---|---|---|---|
| 1x2 | 2.4 GHz | -22.4 dB | 42 MHz | 10.6 dBi |
| 1x4 | 2.4 GHz | -20.0 dB | 34 MHz | 13.3 dBi |
| 2x2 | 2.4 GHz | -21.7 dB | 35 MHz | 13.8 dBi |
| 2x4 | 2.4 GHz | -30.2 dB | 35 MHz | 16.5 dBi |
| 2x2, only `f0` and `h` changed | 5.8 GHz | -17.2 dB | 104 MHz | 13.8 dBi |

- **Moving frequency without retuning:** the 2x2 tuned at 2.4 GHz resonates at 5.819 GHz when `f0` is set to 5.8 GHz, 0.3% off.
- **Each doubling of the number of patches adds about 2.7 to 3.2 dB of gain**, close to the theoretical 3 dB.
- The 2.4 GHz band (2400 to 2483.5 MHz) is not fully covered, because the substrate is thin.
- Gain is taken perpendicular to the patches. The radiation pattern, side lobes, and frequencies other than 2.4 and 5.8 GHz have not been checked.

### Array, Vivaldi, and helix (CST)

![CST S11](docs/s11_cst.png)

| | Result |
|---|---|
| 1x4 array | S11 below -23 dB at 2.4 GHz, coupling between adjacent elements -14.2 dB |
| Vivaldi | S11 below -10 dB from 2.34 to 9 GHz (upper limit of the simulation), with the smallest margin at -10.2 dB around 3.5 GHz |
| 437 MHz helix | Realized gain 11.3 dBic (Kraus formula: 12.7), axial ratio 2.3 dB, RHCP, S11 -10.1 dB |

### 2.4 GHz patch (CST)

![Patch S11](docs/s11_patch.png)

| | Iteration 1 | Iteration 2 |
|---|---|---|
| Resonant frequency | 2.383 GHz | 2.396 GHz |
| Minimum S11 | -17.0 dB | -39.0 dB |
| -10 dB bandwidth | 36.0 MHz | 34.8 MHz |
| Total efficiency at 2.4 GHz | 80.3% | 88.6% |

Iteration 2 dimensions (used in the macro): Wp 49.38, Lp 40.98, Wf 4.96, y0 14, g 1.5 mm. The bandwidth does not yet cover the whole 2.4 GHz ISM band (2400-2483.5 MHz).

### 921 MHz dipole and Yagi (NEC2)

![Radiation pattern](docs/pola_921.png)

| 921 MHz | Impedance | S11 (50 ohm) | Gain | Front-to-back |
|---|---|---|---|---|
| Dipole | 71.9 - j0.2 ohm | -14.9 dB | 2.1 dBi | - |
| 3-element Yagi | 41.7 + j0.5 ohm | -20.8 dB | 7.6 dBi | 17.2 dB |

The NEC2 model uses lossless wire in free space, without a boom, balun, or cable. Real-world results will shift.

## Helix notes

`tools/helix_calc.py` calculates the circumference, turn spacing, axial length, and ground plane. The gain and HPBW are estimates from the Kraus formulas. The impedance is about 140 ohm, so a transformer is needed. CST results at 437 MHz: gain 11.3 dBic, 1.4 dB below the estimate. S11 is only -10.1 dB, so the transformer still needs tuning. The macro is `macros/07_helix_aksial.bas`, built with `AnalyticalCurve` + `SweepCurve` and a 1/4 lambda strip transformer.

## How to compare results

This repo does not include `.cst` project files because they are binary and are only created in CST. You just run the macro and compare the results yourself:

1. Open CST, create a new empty MWS project, then open the VBA macro editor.
2. Paste the macro contents (for example `macros/06_patch_gnss_cp_1g575.bas`), then press F5. The parameters appear in the Parameter List.
3. Run the solver (Time Domain). Save the project.
4. Get S11 in one of two ways:
   - CST's built-in Touchstone export menu, or
   - `python tools/cst_to_s1p.py "NamaProject/Result/Storage.sdb" keluaran` for CST 2025 with 1 port.
5. Compare with the `.s1p` files in `results/`, or plot with `matlab/plot_s11.m`.

## Automated simulation

Double-click `JALANKAN_CST.bat` (Windows, CST 2025). Antennas that already have results are skipped; to rerun one, give its number, for example `JALANKAN_CST.bat 06`. The `tools/run_cst.py` script sends the macro to CST through its official Python interface, runs the solver, then saves the S-parameters and farfield to `results/`. The GNSS patch is tuned automatically: `Lp` for frequency, then `Ct` for axial ratio. If CST is installed in another folder, set the `CST_DIR` variable.

## Arrays with an adjustable frequency

Macros 11 to 14 use a single frequency parameter, `f0` (GHz). After running the macro:

1. Change `f0` in the Parameter List, then press F7. The patch size, element spacing, feed lines, board, solver frequency range, and farfield monitor all follow.
2. Above about 6 GHz, also change `h` to 0.787 mm so the substrate stays thin relative to the wavelength.
3. If the simulated resonance is off, multiply `kL` by `f_result / f0`.

The substrate stays RT5880 (er 2.2). Changing er through the parameters alone is not enough, because the line widths are calculated for that er. For other materials use `BUAT_ANTENA.bat`.

## How to use

1. Open CST and create a **new empty MWS** project.
2. Open the VBA macro editor from the **Macros** menu, then paste the contents of one of the files in `macros/`.
3. Run it with **F5**. The geometry, ports, and monitors are created through the history list.
4. Change the values in the **Parameter List**, then press F7 to rebuild.
5. Run the Time Domain Solver, then check S-Parameters and Farfield.

S11 is normalized to 50 ohm. Two older results in `results/` still use the port impedance (51.1 and 50.4 ohm); the difference is very small.

For the array, combine the farfields of the four ports with **Combine Results**. Apply a phase difference between ports to steer the beam.

## Exercises

1. **Patch:** change `Lp` by ±0.5 mm and watch the resonance shift. Then change `y0` and see its effect on the S11 depth.
2. **Change the substrate:** in the material block, change Epsilon to 4.3 and TanD to 0.025. Calculate `Wp`, `Lp`, `Wf` with `patch_calc.py 2.4 4.3 1.6`, set `h` to 1.6, then find `y0` with a parameter sweep. Compare the bandwidth and efficiency.
3. **Array:** check the coupling between elements (S21), then change the spacing `d` from 0.5 to 0.7 lambda (87.5 mm). The board width `Ws` follows `d`.
4. **Yagi:** add one director and note the gain increase.
5. **Vivaldi:** change `ri` (the curvature of the inner edge) and look for S11 < -10 dB over as wide a band as possible. The parameters `c1` and `c2` adjust themselves so that the arm tips stay at the board edge.

## Tools

```bash
pip install -r requirements.txt
python tools/patch_calc.py 2.4 2.2 1.575                       # f (GHz), er, h (mm)
python tools/patch_cp_calc.py 1.57542 2.2 1.575 0.0009        # RHCP patch: f, er, h, tan delta
python tools/cst_to_s1p.py "Project/Result/Storage.sdb" hasil  # S11 from a CST project to Touchstone
python tools/wire_nec.py                                       # check the dipole and Yagi
python tools/test_tools.py
python tools/test_aplikasi.py
python tools/test_kegunaan.py
```

Use Python 3.11 or newer so that PyNEC can be installed without compiling.

MATLAB users can open `matlab/plot_s11.m`. RF Toolbox is not needed.

## Software license

This repo contains only macros and result data, without the CST software. Use a campus license or the official student edition from Dassault Systèmes.
