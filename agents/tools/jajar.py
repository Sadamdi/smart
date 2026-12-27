"""Menjajarkan beberapa gambar layar menjadi satu untuk ditinjau. Pakai: python agents/tools/jajar.py keluar.png TINGGI a.png b.png"""
import sys

from PIL import Image

keluar, tinggi, *berkas = sys.argv[1:]
tinggi = int(tinggi)
gambar = [Image.open(b).convert("RGB") for b in berkas]
gambar = [g.crop((0, 0, g.width, min(g.height, int(g.width * 2.6)))) for g in gambar]
gambar = [g.resize((round(g.width * tinggi / g.height), tinggi)) for g in gambar]
kanvas = Image.new("RGB", (sum(g.width for g in gambar) + 12 * (len(gambar) - 1), tinggi), (128, 128, 128))
x = 0
for g in gambar:
    kanvas.paste(g, (x, 0))
    x += g.width + 12
kanvas.save(keluar)
