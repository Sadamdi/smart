"""Ilustrasi thumbnail beasiswa dari sumber desain ke aset web dan mobile. Jalankan: python ekspor_gambar.py"""
import pathlib
import sys

AKAR = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "design/tema"))
from buat_tema2 import ART  # noqa: E402

WARNA = {"a1": "#2f6fe0", "a2": "#ffb627", "a3": "#cfdfff", "a4": "#0b2a66"}
for tujuan in (AKAR / "apps/web/public/gambar", AKAR / "apps/mobile/assets/gambar"):
    tujuan.mkdir(parents=True, exist_ok=True)
    for nama, isi in ART.items():
        for k, v in WARNA.items():
            isi = isi.replace(f"var(--{k})", v)
        if "xmlns=" not in isi:
            isi = isi.replace("<svg ", "<svg xmlns='http://www.w3.org/2000/svg' ", 1)
        (tujuan / f"{nama}.svg").write_text(isi, encoding="utf-8")
print(" ".join(sorted(ART)))
