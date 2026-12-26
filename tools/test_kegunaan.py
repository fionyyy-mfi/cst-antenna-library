"""Jalankan: python tools/test_kegunaan.py (tidak butuh CST atau internet)"""
from kegunaan import LAYANAN, dari_hasil, jangkauan, kegunaan, sifat
from antena import BAHAN


def bahan(nama, h):
    return {"nama": nama, "er": BAHAN[nama][0], "tand": BAHAN[nama][1], "h": h}


# gain perkiraan dibandingkan dengan hasil CST
for jenis, nama, h, f0, cst in (("1x1", "FR4", 3.2, 2.44, 3.6), ("2x2", "FR4", 1.6, 2.4, 7.0), ("2x4", "FR4", 1.6, 2.4, 9.4), ("2x2", "RO3003", 0.76, 3.8, 12.9),
                                ("2x2", "RT5880", 0.787, 8, 13.9), ("1x2", "RT5880", 1.575, 2.4, 10.6), ("1x4", "RT5880", 1.575, 2.4, 13.3), ("2x4", "RT5880", 1.575, 2.4, 16.5)):
    g = sifat(jenis, f0, bahan(nama, h), {})["gain"]
    print(f"{jenis} {nama} {f0} GHz: perkiraan {g:.1f}, CST {cst} dBi")
    assert abs(g - cst) < 2, (jenis, nama, g, cst)


def cek(f1, f2, gain, pol):
    return {x["nama"]: x for x in kegunaan({"f1": f1, "f2": f2, "gain": gain, "pol": pol})["daftar"]}


assert all(a < b and k <= b - a for _, a, b, k, *_ in LAYANAN)
assert cek(1560, 1590, 6, "RHCP")["GPS L1"]["nilai"] == "cocok"
assert cek(1560, 1590, 6, "linear")["GPS L1"]["nilai"] == "bisa"
assert cek(1560, 1590, 6, "LHCP")["GPS L1"]["nilai"] == "kurang"
assert cek(1560, 1590, 14, "RHCP")["GPS L1"]["nilai"] == "kurang"
w = cek(2375, 2417, 10.6, "linear")
assert w["WiFi 2,4 GHz"]["nilai"] == "kurang" and w["WiFi 2,4 GHz"]["saran"] == 2.442 and w["Bluetooth dan Zigbee"]["nilai"] == "kurang", "17 MHz tidak cukup untuk satu kanal WiFi"
w = cek(2390, 2490, 7, "linear")["WiFi 2,4 GHz"]
assert w["nilai"] == "cocok" and w["saran"] is None and len(w["jangkauan"]) == 3
w = cek(2353, 2444, 7, "linear")["WiFi 2,4 GHz"]
assert w["nilai"] == "bisa" and w["saran"] == 2.442
assert "parabola" in cek(8000, 8500, 14, "RHCP")["Satelit X-band"]["alasan"]
k = kegunaan({"f1": 6900, "f2": 6950, "gain": 7, "pol": "linear"})
assert not any(x["skor"] for x in k["daftar"]) and k["dekat"]

# jangkauan: masuk akal, dan makin tinggi gain makin jauh
for f, link in ((921, (14, 2, -129)), (2442, (20, 2, -82)), (5500, (23, 5, -79))):
    a, b = [d for _, d in jangkauan(link, f, 2)], [d for _, d in jangkauan(link, f, 10)]
    print(f, [f"{x:.2f} km" for x in a])
    assert a == sorted(a, reverse=True) and all(y >= x for x, y in zip(a, b)) and a[0] < 12

s = dari_hasil({"f1": 1, "f2": 2, "gain": 3, "pol": "linear"}, {"Resonansi": "2.3971 GHz, -24.6 dB", "Bandwidth": "42 MHz (2.375 sampai 2.417 GHz)",
                                                           "Gain maksimum": "10.6 dBi (realized), bidang YZ 357°"})
assert (round(s["f1"]), round(s["f2"]), s["gain"]) == (2375, 2417, 10.6)
s = dari_hasil(s, {"Pita S11 < -10 dB": "2.90 GHz ke atas, dari f0 sampai 11.20 GHz atau lebih (batas simulasi)", "Polarisasi": "RHCP, axial ratio 1.2 dB di f0"})
assert (s["f1"], s["f2"], s["pol"]) == (2900, 11200, "RHCP")
print("OK")
