"""Pratinjau cepat layar yang namanya cocok, tanpa membangun FigCraft. Pakai: python pratinjau.py POLA hp|web keluaran.png [gelap]"""
import pathlib
import re
import subprocess
import sys

import alur
import mobil
import web
from bangun import EDGE
from dasar import CSS, VAR_GELAP, VAR_TERANG

pola, jenis, keluar = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]).resolve()
var = VAR_GELAP if len(sys.argv) > 4 else VAR_TERANG
gaya = ";".join(f"--{k}:{v}" for k, v in var.items())
daftar = [(n, f) for _, n, f in (mobil if jenis == "hp" else web).LAYAR if re.search(pola, n)]
isi = "".join(f"<div class='layar {jenis}' style='{gaya};position:relative;overflow:hidden;flex:none'>{'' if jenis == 'web' or n in mobil.TANPA_STATUS else mobil.status()}{f()}</div>" for n, f in daftar)
h = keluar.with_suffix(".html")
h.write_text(f"<!doctype html><meta charset=utf-8><link rel=stylesheet href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'><style>{CSS}{mobil.CSS}{web.CSS}{alur.CSS}body{{margin:12px;background:#889;display:flex;flex-wrap:wrap;gap:14px}}</style>{isi}", encoding="utf-8")
kolom = 4 if jenis == "hp" else 2
lebar, tinggi = ((390, 844) if jenis == "hp" else (1280, 800))
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=8000", f"--force-device-scale-factor={1 if jenis == 'hp' else .7}",
                f"--window-size={kolom * (lebar + 14) + 24},{-(-len(daftar) // kolom) * (tinggi + 34) + 24}", f"--screenshot={keluar}", h.as_uri()], capture_output=True, timeout=120)
print([n for n, _ in daftar])
