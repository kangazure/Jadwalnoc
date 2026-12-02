#!/usr/bin/env python3
"""Lanjutkan rotasi shift NOC ke bulan berikutnya tanpa file xlsx.

Pemakaian:
    python3 scripts/lanjut_rotasi.py 2026-12     # tambahkan Desember 2026 ke public/jadwal.json

Aturan (dibaca dari jadwal November 2026):
  * Sandi selalu PAGI, libur setiap hari Senin.
  * Sore & malam dipegang bergantian oleh Yanto, Rufli, Rizky. Sore urut Yanto>Rufli>Rizky,
    malam urut Rizky>Yanto>Rufli. Tiap orang bertugas satu blok berurutan; panjang blok
    berulang 2,2,2,1 hari.
  * Orang ketiga (bukan sore/malam) bergantian per hari: libur, pagi, libur, pagi, libur, pagi, libur
    (siklus 7 hari mulai 1 Nov 2026; hari Senin selalu 'pagi' menggantikan Sandi).
Skrip memeriksa dulu bahwa aturan ini mereproduksi bulan yang sudah ada persis sama.
"""
import json, os, sys, datetime, calendar

ANCHOR = datetime.date(2026, 11, 1)
SORE = ["Yanto", "Rufli", "Rizky"]    # mulai 1 Nov: Yanto
MALAM = ["Rizky", "Yanto", "Rufli"]   # mulai 1 Nov: Rizky
PANJANG = [2, 2, 2, 1]
SIKLUS3 = ["L", "P", "L", "P", "L", "P", "L"]

def deret(urut, n):
    out, b = [], 0
    while len(out) < n:
        out += [urut[b % 3]] * PANJANG[b % 4]
        b += 1
    return out[:n]

def hari(tgl, sore, malam):
    n = (tgl - ANCHOR).days
    s, m = sore[n], malam[n]
    ketiga = ({"Yanto", "Rufli", "Rizky"} - {s, m}).pop()
    pagi, libur = ["Sandi"], []
    mode = SIKLUS3[n % 7]
    if tgl.weekday() == 0:                 # Senin: Sandi libur, orang ketiga pagi
        pagi, libur = [ketiga], ["Sandi"]
    elif mode == "P":
        pagi = [ketiga, "Sandi"]
    else:
        libur = [ketiga]
    return {"pagi": pagi, "sore": [s], "malam": [m], "libur": libur}

def bulan(y, m, sore, malam):
    n = calendar.monthrange(y, m)[1]
    return {str(d): hari(datetime.date(y, m, d), sore, malam) for d in range(1, n + 1)}

def tulis(data, path):
    """Tulis JSON dengan satu hari per baris agar mudah dibaca/diedit."""
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(", ", ": "))
    bagian = []
    for k in data:
        if k != "bulan":
            bagian.append(f' "{k}": ' + json.dumps(data[k], ensure_ascii=False, indent=1).replace("\n", "\n "))
    bl = []
    for bk, hari in data["bulan"].items():
        baris = ",\n".join(f'   "{d}": {j(v)}' for d, v in hari.items())
        bl.append(f'  "{bk}": {{\n{baris}\n  }}')
    bagian.append(' "bulan": {\n' + ",\n".join(bl) + "\n }")
    open(path, "w", encoding="utf-8").write("{\n" + ",\n".join(bagian) + "\n}\n")

def main(key):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "jadwal.json")
    data = json.load(open(path, encoding="utf-8"))
    y, m = map(int, key.split("-"))
    akhir = (datetime.date(y, m, calendar.monthrange(y, m)[1]) - ANCHOR).days + 1
    sore, malam = deret(SORE, akhir + 7), deret(MALAM, akhir + 7)
    # uji: reproduksi bulan yang sudah ada
    for k, v in data["bulan"].items():
        yy, mm = map(int, k.split("-"))
        if k != key and bulan(yy, mm, sore, malam) != v:
            sys.exit(f"Aturan tidak cocok dengan jadwal {k}; dibatalkan.")
    data["bulan"][key] = bulan(y, m, sore, malam)
    data["bulan"] = dict(sorted(data["bulan"].items()))
    tulis(data, path)
    print(f"OK {key}: {len(data['bulan'][key])} hari ditambahkan (cocok dengan bulan yang ada: {[k for k in data['bulan'] if k != key]})")

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
