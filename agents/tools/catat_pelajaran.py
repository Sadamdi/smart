"""Menambah satu pelajaran ke agents/PELAJARAN.md (ikut masuk repo publik, jadi tanpa nama server dan orang). Pakai: python agents/tools/catat_pelajaran.py "isi pelajaran" --tag web"""
import argparse
import datetime
import pathlib

BERKAS = pathlib.Path(__file__).resolve().parent.parent / "PELAJARAN.md"
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("isi")
p.add_argument("--tag", default="umum", help="web, hp, backend, data, desain, rilis, alat, dokumen")
a = p.parse_args()
lama = BERKAS.read_text(encoding="utf-8")
if a.isi.strip() in lama:
    raise SystemExit("Pelajaran ini sudah tercatat.")
BERKAS.write_text(f"{lama.rstrip()}\n- [{a.tag}] {a.isi.strip()} ({datetime.date.today().isoformat()})\n", encoding="utf-8", newline="\n")
print("dicatat di", BERKAS)
