"""Perkiraan kegunaan antena, tanpa internet: dicocokkan dengan tabel layanan radio, lalu jangkauannya dihitung dari link budget.

Angka di tabel adalah nilai umum untuk gambaran awal. Izin dan batas daya tiap pita tetap harus dicek ke aturan yang berlaku.
"""
import math
import re

from antena import C, lebar_pita, q_patch

# nama, f awal, f akhir (MHz), kanal minimal (MHz), polarisasi, arah, gain minimal (dBi), keterangan, link
# polarisasi: "sirkular", "linear"  | arah: "luas" (harus menerima dari banyak arah), "bebas", "tuju" (memang diarahkan)
# link: (daya pancar dBm, gain antena lawan dBi, kepekaan penerima dBm) atau None kalau hanya menerima atau perlu hitungan lain
LAYANAN = [
    ("Satelit cuaca Meteor (LRPT)", 137, 138, 0.15, "sirkular", "luas", -2, "Terima gambar awan langsung dari satelit.", None),
    ("Radio amatir 2 m", 144, 148, 0.025, "linear", "bebas", 0, "Komunikasi suara dan data, perlu izin amatir radio.", (37, 2, -118)),
    ("Radio kapal dan AIS", 156, 162.05, 0.05, "linear", "luas", 0, "Komunikasi kapal dan data posisi kapal.", (41, 3, -107)),
    ("LoRa 433 MHz", 433.05, 434.79, 0.125, "linear", "bebas", -3, "Sensor jarak jauh berdaya kecil.", (10, 2, -129)),
    ("Satelit CubeSat UHF", 435, 438, 0.025, "sirkular", "tuju", 10, "Stasiun bumi untuk telemetri satelit kecil, antenanya mengikuti satelit.", None),
    ("TV digital", 478, 694, 8, "linear", "tuju", 5, "Antena penerima siaran TV digital.", None),
    ("Seluler 900 MHz", 880, 960, 5, "linear", "bebas", 0, "Antena luar untuk modem atau router LTE.", (23, 15, -100)),
    ("LoRa dan IoT 920 MHz", 920, 923, 0.125, "linear", "bebas", -3, "Sensor, pelacak, dan telemetri jarak jauh.", (14, 2, -129)),
    ("RFID UHF", 920, 923, 0.25, "sirkular", "tuju", 4, "Pembaca tag barang. Jaraknya hanya beberapa meter.", None),
    ("ADS-B pesawat", 1089, 1091, 2, "linear", "luas", 0, "Terima posisi pesawat yang lewat.", None),
    ("GPS L5", 1166.45, 1186.45, 20, "sirkular", "luas", 0, "Penentuan posisi yang lebih teliti.", None),
    ("Radio astronomi hidrogen", 1420, 1421, 0.5, "linear", "tuju", 13, "Mengamati gas hidrogen di galaksi.", None),
    ("GPS L1", 1574.4, 1576.45, 2, "sirkular", "luas", 0, "Penentuan posisi: pelacak, drone, kendaraan.", None),
    ("Satelit Iridium", 1616, 1626.5, 1, "sirkular", "luas", 0, "Pesan dan telepon satelit.", None),
    ("Satelit cuaca HRPT", 1690, 1710, 3, "sirkular", "tuju", 18, "Gambar cuaca resolusi tinggi dari satelit.", None),
    ("Seluler 1800 MHz", 1710, 1880, 10, "linear", "bebas", 0, "Antena luar untuk modem atau router LTE.", (23, 17, -97)),
    ("Seluler 2100 MHz", 1920, 2170, 10, "linear", "bebas", 0, "Antena luar untuk modem atau router LTE.", (23, 17, -97)),
    ("Satelit S-band", 2200, 2290, 1, "sirkular", "tuju", 25, "Unduh data satelit kecil.", None),
    ("Seluler 2300 MHz", 2300, 2400, 10, "linear", "bebas", 0, "Antena luar untuk modem atau router LTE dan 5G.", (23, 17, -97)),
    ("WiFi 2,4 GHz", 2400, 2483.5, 20, "linear", "bebas", 0, "Jaringan WiFi, drone, dan kamera nirkabel.", (20, 2, -82)),
    ("Bluetooth dan Zigbee", 2400, 2483.5, 2, "linear", "luas", -5, "Perangkat rumah pintar dan sensor.", (4, 0, -95)),
    ("Sensor gerak 2,4 GHz", 2400, 2483.5, 1, "linear", "tuju", 5, "Deteksi gerakan orang di ruangan, misalnya orang jatuh.", None),
    ("5G 3,5 GHz", 3300, 3800, 40, "linear", "bebas", 0, "Jaringan 5G di banyak negara.", (23, 17, -92)),
    ("TV satelit C-band", 3700, 4200, 36, "linear", "tuju", 34, "Siaran TV satelit.", None),
    ("WiFi 5 GHz", 5150, 5825, 20, "linear", "bebas", 0, "WiFi cepat dan sambungan antargedung.", (23, 5, -79)),
    ("Radar satelit C-band (SAR)", 5355, 5455, 50, "linear", "tuju", 10, "Elemen atau kalibrator radar pemetaan seperti Sentinel-1.", None),
    ("Video drone 5,8 GHz", 5650, 5925, 20, "sirkular", "bebas", 0, "Gambar langsung dari drone.", (25, 2, -85)),
    ("Radar UWB", 3100, 10600, 500, "linear", "tuju", 3, "Radar tembus tanah atau dinding dan pencitraan jarak dekat.", None),
    ("Satelit X-band", 8025, 8400, 20, "sirkular", "tuju", 38, "Unduh citra satelit pengamat bumi.", None),
    ("Radar kapal", 9300, 9500, 20, "linear", "tuju", 25, "Radar navigasi kapal.", None),
    ("Radar gerak 10,5 GHz", 10500, 10550, 5, "linear", "tuju", 5, "Sensor gerak dan pengukur kecepatan.", None),
    ("TV satelit Ku-band", 10700, 12750, 36, "linear", "tuju", 33, "Siaran TV satelit dengan parabola kecil.", None),
    ("Internet satelit Ka-band", 17700, 20200, 50, "sirkular", "tuju", 33, "Internet satelit.", None),
    ("Radar gerak 24 GHz", 24000, 24250, 50, "linear", "tuju", 8, "Sensor jarak, gerak, dan pendeteksi orang.", None),
]
MARGIN = 10             # dB, cadangan untuk badan, posisi antena, dan sinyal yang naik turun
TINGGI = 2              # meter, tinggi kedua antena


def angka(x, d=1):
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".", ",") if d else f"{x:.0f}"


def ghz(mhz):
    return f"{angka(mhz / 1000, 3)} GHz" if mhz >= 1000 else f"{angka(mhz)} MHz"


def sifat(jenis, f0, b, o):
    """Perkiraan sebelum simulasi: {f1, f2 (MHz), gain (dBi), pol}. Gain dicocokkan dengan hasil CST patch dan array di repo ini."""
    f = f0 * 1000
    if jenis in ("cakram", "vivaldi"):
        return {"f1": f, "f2": f * 3, "gain": {"cakram": 2.5, "vivaldi": 6}[jenis], "pol": "linear"}
    if b is None:
        sisi, gain = {"dipole": (0.04, 2.1), "yagi": (0.025, 7), "helical": (0.1, 11.3 + 10 * math.log10(o.get("n", 5) / 5)),
                      "horn": (0.1, o.get("gain", 18))}[jenis]
        return {"f1": f * (1 - sisi), "f2": f * (1 + sisi), "gain": gain, "pol": "RHCP" if jenis == "helical" else "linear"}
    baris, kolom = map(int, jenis.split("x")) if jenis != "sirkular" else (1, 1)
    n = baris * kolom
    efisiensi = 10 * math.log10(q_patch(b["er"], b["tand"], b["h"], f0)[1])
    if o.get("terpisah"):                       # jarak 0,5 lambda, jadi sedikit lebih rendah daripada array biasa. Belum termasuk rugi luar
        catu, arah = 0, 6.6 + 10 * math.log10(n)
    else:
        catu = 1.6 * 27.3 * b["tand"] * math.log2(n) if n > 1 else 0
        arah = 7.9 + 10 * math.log10(n) if n > 1 else 5.4 + 5.5 / b["er"]
    bw = lebar_pita(b["er"], b["tand"], b["h"], f0, jenis == "sirkular")
    return {"f1": f - bw / 2, "f2": f + bw / 2, "gain": arah + efisiensi - catu,
            "pol": ("LHCP" if o.get("lhcp") else "RHCP") if jenis == "sirkular" else "linear"}


def jangkauan(link, f, gain):
    """-> [(tempat, km)] memakai redaman bebas, dua lintasan di atas tanah, dan jarak pangkat n di kota dan gedung"""
    pancar, lawan, peka = link
    boleh = pancar + gain + lawan - peka - MARGIN
    satu_m = 20 * math.log10(f) - 27.55
    bebas = 10 ** ((boleh - satu_m) / 20)
    tanah = 10 ** ((boleh + 40 * math.log10(TINGGI)) / 40)
    ufuk = 2 * 4120 * math.sqrt(TINGGI)
    return [("Lapangan terbuka", min(bebas, tanah, ufuk) / 1000), ("Di antara rumah", 10 ** ((boleh - satu_m) / 35) / 1000),
            ("Di dalam gedung", 10 ** ((boleh - satu_m) / 45) / 1000)]


def jarak(km):
    if km >= 1:
        return f"{angka(km, 1 if km < 10 else 0)} km"
    m = km * 1000
    return f"{round(m, -1) if m >= 100 else round(m):.0f} m"


def nilai_layanan(s, L):
    """-> (skor 0 sampai 2, alasan, frekuensi saran dalam MHz atau None), atau None kalau frekuensinya tidak kena"""
    nama, f1, f2, kanal, pol, arah, butuh, _, _ = L
    kena = min(s["f2"], f2) - max(s["f1"], f1)
    if kena <= 0:
        return None
    skor, alasan, saran = 2, [], None
    if s["f1"] > f1 + 0.02 * (f2 - f1) or s["f2"] < f2 - 0.02 * (f2 - f1):
        bagian = 100 * kena / (f2 - f1)
        alasan.append(f"Pitanya baru kena {bagian:.0f}% ({ghz(max(s['f1'], f1))} sampai {ghz(min(s['f2'], f2))}).")
        skor = min(skor, 1)
        if kena < min(kanal, f2 - f1) * 0.999:
            alasan.append("Itu belum cukup untuk satu kanal.")
            skor = 0
        tengah = (f1 + f2) / 2
        if abs((s["f1"] + s["f2"]) / 2 - tengah) > 0.1 * (f2 - f1):
            saran = tengah
    if pol == "sirkular" and s["pol"] == "linear":
        alasan.append("Polarisasinya linear, jadi kehilangan sekitar 3 dB. Lebih pas yang sirkular.")
        skor = min(skor, 1)
    if pol == "sirkular" and s["pol"] == "LHCP" and "drone" not in nama:
        alasan.append("Arah putarannya LHCP, padahal layanan ini umumnya RHCP.")
        skor = 0
    if pol == "linear" and s["pol"] != "linear":
        alasan.append("Polarisasinya sirkular, jadi kehilangan sekitar 3 dB.")
        skor = min(skor, 1)
    kurang = butuh - s["gain"]
    if kurang > 0.5:
        alasan.append(f"Gain-nya kurang sekitar {kurang:.0f} dB" + (", jadi butuh parabola atau array jauh lebih besar." if butuh >= 18 else "."))
        skor = 0 if kurang > 3 else min(skor, 1)
    if arah == "luas" and s["gain"] > 9:
        alasan.append("Berkasnya sempit, padahal sinyalnya datang dari banyak arah.")
        skor = 0
    elif arah == "bebas" and s["gain"] > 9:
        alasan.append("Harus diarahkan ke lawan bicaranya.")
    return skor, " ".join(alasan), saran


def kegunaan(s):
    """-> {sifat, daftar [{nama, untuk, nilai, alasan, saran, jangkauan}], dekat [{nama, f}]}"""
    daftar = []
    for L in LAYANAN:
        n = nilai_layanan(s, L)
        if n:
            f = (max(s["f1"], L[1]) + min(s["f2"], L[2])) / 2
            gain = s["gain"] - (3 if (L[4] == "sirkular") != (s["pol"] != "linear") else 0)
            daftar.append({"nama": L[0], "untuk": L[7], "nilai": ("kurang", "bisa", "cocok")[n[0]], "skor": n[0], "alasan": n[1],
                           "saran": n[2] and round(n[2] / 1000, 3), "jangkauan": [(t, jarak(d)) for t, d in jangkauan(L[8], f, gain)] if L[8] and n[0] else []})
    daftar.sort(key=lambda x: -x["skor"])       # urutan tabel dipertahankan untuk skor yang sama
    dekat = []
    if not any(x["skor"] for x in daftar):
        f = math.sqrt(s["f1"] * s["f2"])
        for L in sorted(LAYANAN, key=lambda L: abs(math.log((L[1] + L[2]) / 2 / f))):
            tengah = (L[1] + L[2]) / 2
            geser = nilai_layanan({**s, "f1": s["f1"] / f * tengah, "f2": s["f2"] / f * tengah}, L)
            if geser and geser[0] and len(dekat) < 3:
                dekat.append({"nama": L[0], "f": round(tengah / 1000, 3)})
    return {"sifat": f"{ghz(s['f1'])} sampai {ghz(s['f2'])}, gain {angka(s['gain'], 0)} dBi, polarisasi {s['pol']}", "daftar": daftar, "dekat": dekat}


def dari_hasil(s, hasil):
    """Ganti perkiraan dengan angka hasil simulasi. hasil = {label: nilai} dari ringkasan.txt"""
    s, a = dict(s), lambda t: [float(x) for x in re.findall(r"-?\d+\.?\d*", t)]
    if "sampai" in hasil.get("Bandwidth", ""):
        s["f1"], s["f2"] = (1000 * x for x in a(hasil["Bandwidth"])[1:3])
    elif hasil.get("Bandwidth", "").startswith("0 "):
        s["f1"] = s["f2"] = 1000 * a(hasil["Resonansi"])[0]
    pita = hasil.get("Pita S11 < -10 dB", "")
    if "ke atas" in pita:
        s["f1"], s["f2"] = 1000 * a(pita)[0], 1000 * a(pita.split("sampai")[1])[0]
    gain = next((v for k, v in hasil.items() if k.startswith("Gain")), None)
    if gain:
        s["gain"] = a(gain)[0]
    if "Polarisasi" in hasil:
        s["pol"] = hasil["Polarisasi"].split(",")[0] if a(hasil["Polarisasi"])[0] <= 6 else "linear"
    return s
