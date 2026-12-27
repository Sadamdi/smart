"""Ilustrasi thumbnail beasiswa dari sumber desain ke aset web dan mobile. Jalankan: python ekspor_gambar.py"""
import pathlib
import re
import sys

AKAR = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "design/tema"))
from buat_tema2 import ART  # noqa: E402

WARNA = {"a1": "#5a45b4", "a2": "#ffb627", "a3": "#dcd8ff", "a4": "#14206a"}
for tujuan in (AKAR / "apps/web/public/gambar", AKAR / "apps/mobile/assets/gambar"):
    tujuan.mkdir(parents=True, exist_ok=True)
    for nama, isi in ART.items():
        for k, v in WARNA.items():
            isi = isi.replace(f"var(--{k})", v)
        if "xmlns=" not in isi:
            isi = isi.replace("<svg ", "<svg xmlns='http://www.w3.org/2000/svg' ", 1)
        # sumbernya ditulis untuk HTML; berkas SVG yang berdiri sendiri adalah XML dan semua atributnya wajib bertanda kutip
        isi = re.sub(r"='[^']*'|=([^'\"\s>/]+)", lambda m: f"='{m[1]}'" if m[1] else m[0], isi)
        (tujuan / f"{nama}.svg").write_text(isi, encoding="utf-8")
print(" ".join(sorted(ART)))
