"""Memeriksa aset yang dipakai web dan HP. Jalankan dari mana saja: python agents/tools/aset/periksa_aset.py

GAGAL (kode keluar 1): SVG rusak, rujukan id yang hilang, fitur yang tidak digambar flutter_svg di aset HP, salinan logo yang
berbeda dengan sumbernya di design/logo, dan token warna yang belum dibangun ulang.
CATATAN: aset yang tidak disebut di kode, dan gambar besar.
"""
import json
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

AKAR = pathlib.Path(__file__).resolve().parents[3]
WEB, HP, LOGO = AKAR / "apps/web/public", AKAR / "apps/mobile/assets", AKAR / "design/logo"
TAK_DIDUKUNG = ("style", "filter", "foreignObject", "script", "animate", "animateTransform", "animateMotion")
gagal, catatan = [], []


def teks(p):
    return p.read_text(encoding="utf-8").replace("\r\n", "\n").strip()


sys.path.insert(0, str(LOGO))
import buat_logo  # noqa: E402

for akar, hp in ((WEB, False), (HP, True)):
    for p in akar.rglob("*.svg"):
        nama, isi = p.relative_to(AKAR).as_posix(), teks(p)
        try:
            pohon = ET.fromstring(isi)
        except ET.ParseError as e:
            gagal.append(f"{nama}: SVG rusak, {e}")
            continue
        if "viewBox" not in pohon.attrib:
            gagal.append(f"{nama}: tanpa viewBox, tidak bisa diperbesar dengan benar")
        ada = set(re.findall(r"\bid=[\"']([^\"']+)", isi))
        hilang = set(re.findall(r"url\(#([^)]+)\)|href=[\"']#([^\"']+)", isi))
        if hilang := {a or b for a, b in hilang} - ada:
            gagal.append(f"{nama}: merujuk id yang tidak ada: {', '.join(sorted(hilang))}")
        if hp and (tak := {e.tag.split('}')[-1] for e in pohon.iter()} & set(TAK_DIDUKUNG)):
            gagal.append(f"{nama}: flutter_svg tidak menggambar {', '.join(sorted(tak))}")
        resmi = buat_logo.BERKAS.get(p.name)
        if resmi and isi != resmi.strip():
            gagal.append(f"{nama}: berbeda dengan sumbernya. Bangun ulang dengan design/logo/buat_logo.py lalu salin")
    for p in akar.rglob("*"):
        if p.suffix.lower() in (".png", ".jpg", ".webp", ".gif") and p.stat().st_size > 300_000:
            catatan.append(f"{p.relative_to(AKAR).as_posix()}: {p.stat().st_size // 1024} KB, pertimbangkan WebP atau ukuran lebih kecil")

kode = "\n".join(teks(p) for d, pola in ((AKAR / "apps/web/src", "*.ts*"), (AKAR / "apps/web/src", "*.css"), (AKAR / "apps/mobile/lib", "*.dart"), (AKAR / "apps/web/public", "sw.js")) for p in d.rglob(pola))
for akar in (WEB, HP):
    for p in akar.rglob("*.svg"):
        # nama boleh disusun saat berjalan, jadi awalan sebelum angka atau tanda hubung juga dihitung dipakai
        if p.stem not in kode and re.split(r"[-\d]", p.stem)[0] + "-" not in kode and f"{p.parent.name}/$" not in kode and f"{p.parent.name}/${{" not in kode:
            catatan.append(f"{p.relative_to(AKAR).as_posix()}: tidak ditemukan di kode")

# keluaran token dibandingkan tanpa akhiran baris, karena salinan kerja Windows memakai CRLF
token = subprocess.run(["node", "--input-type=module", "-e", """
const m = await import(process.argv[1]); const d = m.bacaToken(); process.stdout.write(JSON.stringify([m.buatCss(d), m.buatDart(d)]));""", (AKAR / "design/token/bangun-token.mjs").as_uri()], capture_output=True, encoding="utf-8", cwd=AKAR)
if token.returncode:
    catatan.append("token warna tidak bisa diperiksa: " + token.stderr[:160])
else:
    for isi, tujuan in zip(json.loads(token.stdout), ("apps/web/src/app/token.css", "apps/mobile/lib/core/theme/token_warna.g.dart"), strict=True):
        if isi.strip() != teks(AKAR / tujuan):
            gagal.append(f"{tujuan}: belum dibangun ulang dari design/token/smart-token.json")

print(f"SVG diperiksa: {len(list(WEB.rglob('*.svg')))} web, {len(list(HP.rglob('*.svg')))} HP")
for g in gagal:
    print("GAGAL  ", g)
for c in catatan:
    print("CATATAN", c)
print("gagal:", len(gagal))
sys.exit(1 if gagal else 0)
