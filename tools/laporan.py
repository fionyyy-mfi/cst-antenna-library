"""Laporan satu halaman (HTML + SVG) dan file cetak (Gerber, DXF) untuk BUAT_ANTENA. Tanpa pustaka tambahan."""
import html
import math
import zipfile

from antena import luas

BIRU, JINGGA, ABU, GARIS = "#2a6fbb", "#c8541a", "#5c6670", "#d9dee3"


# ---------------------------------------------------------------- pola radiasi
def analisis(pola):
    """pola {bidang: [(sudut, gain dBi)]} satu putaran penuh -> {gain, bidang, sudut, lebar {bidang: derajat atau None}, lobe}"""
    bidang = max(pola, key=lambda k: max(g for _, g in pola[k]))
    puncak = max(g for _, g in pola[bidang])
    lebar, lobe = {}, None
    for nama, titik in pola.items():
        g = [v for _, v in titik]
        n, langkah = len(g), 360 / len(g)
        k = max(range(n), key=g.__getitem__)
        if g[k] < puncak - 0.5:                 # bidang ini tidak memuat pancaran utama
            continue
        sisi, tepi = [], []
        for arah in (1, -1):
            i = next((i for i in range(1, n) if g[(k + arah * i) % n] <= g[k] - 3), None)
            if i is None:
                break
            a, b = g[(k + arah * (i - 1)) % n], g[(k + arah * i) % n]
            sisi.append((i - 1 + (a - g[k] + 3) / (a - b)) * langkah)
            while i < n and g[(k + arah * (i + 1)) % n] < g[(k + arah * i) % n]:
                i += 1                          # turun sampai lembah pertama = akhir lobe utama
            tepi.append(i)
        lebar[nama] = sum(sisi) if len(sisi) == 2 else None
        if len(tepi) == 2 and tepi[0] + tepi[1] < n:
            luar = max(g[(k + i) % n] for i in range(tepi[0], n - tepi[1] + 1)) - puncak
            lobe = luar if lobe is None else max(lobe, luar)
    sudut = max(pola[bidang], key=lambda t: t[1])[0]
    return {"gain": puncak, "bidang": bidang, "sudut": sudut, "lebar": lebar, "lobe": lobe}


# ---------------------------------------------------------------- gambar
def teks(x, y, isi, jangkar="middle", warna=ABU, ukuran=11):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{jangkar}" fill="{warna}" font-size="{ukuran}">{html.escape(str(isi))}</text>'


def bulat(rentang, n=5):
    kasar = rentang / n
    p = 10 ** math.floor(math.log10(kasar))
    return next(k * p for k in (1, 2, 2.5, 5, 10) if k * p >= kasar * 0.999)


def grafik(deret, ymin, ymax, xlabel, ylabel, batas=None, tanda=(), judul=""):
    """deret [(nama, warna, [(x, y)])] -> SVG garis"""
    W, H, l, r, t, b = 640, 270, 52, 14, 26, 40
    xs = [x for *_, d in deret for x, _ in d]
    x0, x1 = min(xs), max(xs)
    X = lambda x: l + (x - x0) / (x1 - x0) * (W - l - r)
    Y = lambda y: t + (ymax - y) / (ymax - ymin) * (H - t - b)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(judul)}">']
    ly = bulat(ymax - ymin)
    for i in range(math.ceil(ymin / ly - 1e-9), math.floor(ymax / ly + 1e-9) + 1):
        o.append(f'<path d="M{l} {Y(i * ly):.1f}H{W - r}" stroke="{GARIS}"/>' + teks(l - 7, Y(i * ly) + 4, f"{i * ly:g}", "end"))
    lx = bulat(x1 - x0, 7)
    for i in range(math.ceil(x0 / lx - 1e-9), math.floor(x1 / lx + 1e-9) + 1):
        o.append(teks(X(i * lx), H - b + 17, f"{i * lx:.6g}"))
    if batas is not None:
        o.append(f'<path d="M{l} {Y(batas):.1f}H{W - r}" stroke="{ABU}" stroke-dasharray="5 4"/>')
    for x, nama in tanda:
        o.append(f'<path d="M{X(x):.1f} {t}V{H - b}" stroke="{ABU}" stroke-dasharray="2 3"/>' + teks(X(x), t - 5, nama))
    for i, (nama, warna, d) in enumerate(deret):  # svg di dalam svg memotong garis di tepi grafik
        o.append(f'<svg x="{l}" y="{t}" width="{W - l - r}" height="{H - t - b}" viewBox="{l} {t} {W - l - r} {H - t - b}"><polyline fill="none" stroke="{warna}" stroke-width="2" points="' + " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in d) + '"/></svg>')
        if len(deret) > 1:
            y = H - b - 10 - 16 * (len(deret) - 1 - i)
            o.append(f'<path d="M{l + 10} {y}h18" stroke="{warna}" stroke-width="2"/>' + teks(l + 34, y + 4, nama, "start"))
    o.append(teks((l + W - r) / 2, H - 5, xlabel) + teks(l, 11, ylabel, "start"))
    return "".join(o) + "</svg>"


def polar(nama, titik, puncak):
    """Pola satu bidang, skala 30 dB dari gain puncak, 0 derajat di atas."""
    R, cx, cy = 88, 120, 122
    o = [f'<svg viewBox="0 0 240 246" role="img" aria-label="Pola radiasi bidang {nama}">']
    for k in (1, 2, 3):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{R * k / 3:.1f}" fill="none" stroke="{GARIS}"/>')
        o.append(teks(cx + 3, cy - R * k / 3 + 11, f"{puncak - 30 + 10 * k:.0f}", "start", ukuran=9))
    for a in range(0, 360, 30):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        o.append(f'<path d="M{cx} {cy}L{cx + R * s:.1f} {cy - R * c:.1f}" stroke="{GARIS}"/>')
        if a % 90 == 0:
            o.append(teks(cx + (R + 15) * s, cy - (R + 12) * c + 4, f"{a}°", ukuran=10))
    p = " ".join(f"{cx + R * max(0, 1 + (g - puncak) / 30) * math.sin(math.radians(a)):.1f},"
                 f"{cy - R * max(0, 1 + (g - puncak) / 30) * math.cos(math.radians(a)):.1f}" for a, g in titik)
    o.append(f'<polygon points="{p}" fill="{BIRU}" fill-opacity=".12" stroke="{BIRU}" stroke-width="2" stroke-linejoin="round"/>')
    return "".join(o) + teks(cx, 243, f"Bidang {nama}, dBi") + "</svg>"


def denah(pl):
    x0, x1, y0, y1 = pl["papan"]
    s = 300 / max(x1 - x0, y1 - y0)
    d = lambda p: "M" + "L".join(f"{(x - x0) * s + 5:.2f} {(y1 - y) * s + 5:.2f}" for x, y in p) + "Z"
    W, H = (x1 - x0) * s + 10, (y1 - y0) * s + 10
    return (f'<svg viewBox="0 0 {W:.0f} {H + 20:.0f}" style="max-height:300px" role="img" aria-label="Denah tembaga">'
            f'<path d="{d([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])}" fill="#eef3ea" stroke="{ABU}"/>'
            f'<path d="{"".join(map(d, pl["bawah"]))}" fill="{JINGGA}" fill-opacity=".22"/>'
            f'<path d="{"".join(map(d, pl["atas"]))}" fill="{BIRU}" fill-opacity=".85"/>'
            + teks(W / 2, H + 14, f"{x1 - x0:.1f} x {y1 - y0:.1f} mm") + "</svg>")


def tulis(file, d, hasil, s11, sma, ar, pola, info_pola, pl, catatan):
    """hasil dan d['ukuran'] = [(label, nilai)]; s11, sma, ar = [(GHz, dB)] atau None"""
    baris = lambda isi: "".join(f"<tr><th>{html.escape(a)}</th><td>{html.escape(b)}</td></tr>" for a, b in isi)
    seri = [("Port tepi papan" if sma else "S11", BIRU, s11)] + ([("Dengan konektor SMA", JINGGA, sma)] if sma else [])
    bawah = max(-50, 10 * math.floor(min(y for *_, k in seri for _, y in k) / 10))
    o = [f"<section class=dua><div><h2>Hasil simulasi</h2><table>{baris(hasil)}</table></div>"
         f"<div><h2>Ukuran</h2><table>{baris(d['ukuran'])}</table></div></section>",
         "<section class=grafik><div><h2>S11</h2>", grafik(seri, bawah, 0, "Frekuensi (GHz)", "dB", -10, [(d["f0"], f"f0 {d['f0']:g} GHz")], "S11"), "</div>"]
    if ar:
        o += ["<div><h2>Axial ratio</h2>", grafik([("AR", BIRU, ar)], 0, 12, "Frekuensi (GHz)", "dB", 3, [(d["f0"], "f0")], "Axial ratio"), "</div>"]
    if pl:
        o += ["<div class=denah><h2>Denah tembaga</h2>", denah(pl),
              "<p class=kecil>Biru = sisi atas, jingga muda = sisi bawah, dilihat dari atas.</p></div>"]
    if catatan:
        o += ["<div><h2>Catatan</h2><ul>", *(f"<li>{html.escape(c[0].upper() + c[1:])}</li>" for c in catatan), "</ul></div>"]
    o.append("</section>")
    if pola:
        o += ["<h2>Pola radiasi</h2><section class=tiga>", *(polar(n, t, info_pola["gain"]) for n, t in pola.items()), "</section>",
              "<p class=kecil>Bidang XZ dan YZ: 0° = arah +z (tegak lurus papan). Bidang XY: 0° = +x, 90° = +y. "
              "Lingkaran luar = gain puncak, tiap lingkaran 10 dB.</p>"]
    file.write_text(f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{html.escape(d['judul'])} {d['f0']:g} GHz</title><style>
body{{font:14px/1.45 "Segoe UI",Arial,sans-serif;color:#1c2329;background:#fff;max-width:760px;margin:24px auto;padding:0 20px}}
h1{{font-size:22px;margin:0 0 4px}}h2{{font-size:15px;margin:18px 0 6px}}p{{margin:4px 0}}ul{{margin:4px 0;padding-left:20px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:3px 8px 3px 0;border-bottom:1px solid {GARIS};vertical-align:top}}
th{{font-weight:400;color:{ABU}}}td{{font-variant-numeric:tabular-nums}}svg[role]{{width:100%;height:auto;font-family:inherit}}
.dua{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:0 28px}}.tiga{{display:grid;grid-template-columns:repeat(3,1fr)}}
.kecil{{color:{ABU};font-size:12px}}
@media print{{@page{{size:A4;margin:11mm}}body{{margin:0;padding:0;max-width:none;font-size:11px}}h2{{margin:9px 0 3px;break-after:avoid}}
.grafik{{display:grid;grid-template-columns:1fr 1fr;gap:0 20px}}
.grafik>div,svg{{break-inside:avoid}}.denah svg{{max-height:190px!important}}}}
</style></head><body><h1>{html.escape(d['judul'])}, {d['f0']:g} GHz</h1><p class=kecil>Simulasi CST. Belum diukur.</p>
{''.join(o)}</body></html>""", encoding="utf-8")


# ---------------------------------------------------------------- file cetak
def gerber(fungsi, daerah=(), garis=()):
    t = lambda p: f"X{round(p[0] * 1e6)}Y{round(p[1] * 1e6)}"
    o = ["G04 BUAT_ANTENA*", f"%TF.FileFunction,{fungsi}*%", "%FSLAX46Y46*%", "%MOMM*%", "%ADD10C,0.100000*%", "G01*"]
    for p in sorted(daerah, key=luas, reverse=True):     # lubang (luas negatif) digambar terakhir
        o += ["%LPD*%" if luas(p) > 0 else "%LPC*%", "G36*", t(p[0]) + "D02*", *(t(q) + "D01*" for q in p[1:] + p[:1]), "G37*"]
    for p in garis:
        o += ["%LPD*%", "D10*", t(p[0]) + "D02*", *(t(q) + "D01*" for q in p[1:] + p[:1])]
    return "\n".join(o + ["M02*", ""])


def dxf(lapisan):
    o = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for nama, daftar in lapisan:
        for p in daftar:
            o += ["0", "POLYLINE", "8", nama, "66", "1", "70", "1", "10", "0", "20", "0"]
            for x, y in p:
                o += ["0", "VERTEX", "8", nama, "10", f"{x:.6f}", "20", f"{y:.6f}"]
            o += ["0", "SEQEND", "8", nama]
    return "\n".join(o + ["0", "ENDSEC", "0", "EOF", ""])


def file_cetak(folder, nama, pl):
    """Tulis <nama>.dxf dan <nama>_gerber.zip, satuan mm, pojok kiri bawah papan di (0, 0)."""
    x0, x1, y0, y1 = pl["papan"]

    def geser(p, ccw=False):
        p = [(x - x0, y - y0) for x, y in p]
        return p[::-1] if ccw and luas(p) < 0 else p
    lubang = len(pl["atas"]) > 1                 # kontur tunggal selalu tembaga, arahnya diseragamkan
    atas, bawah = [geser(p, not lubang) for p in pl["atas"]], [geser(p, True) for p in pl["bawah"]]
    papan = [geser([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])]
    (folder / f"{nama}.dxf").write_text(dxf((("ATAS", atas), ("BAWAH", bawah), ("PAPAN", papan))), encoding="ascii")
    with zipfile.ZipFile(folder / f"{nama}_gerber.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{nama}.gtl", gerber("Copper,L1,Top", atas))
        z.writestr(f"{nama}.gbl", gerber("Copper,L2,Bot", bawah))
        z.writestr(f"{nama}.gko", gerber("Profile,NP", garis=papan))
