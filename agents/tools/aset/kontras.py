"""Kontras warna token di mode terang dan gelap (WCAG): teks 4,5 banding 1, garis dan ikon 3 banding 1.

  python agents/tools/aset/kontras.py                    semua pasangan yang dipakai
  python agents/tools/aset/kontras.py "#ffb627" "#14206a"  satu pasangan
"""
import json
import pathlib
import sys

AKAR = pathlib.Path(__file__).resolve().parents[3]
TEKS = [(d, b) for d in ("navy", "ink", "muted", "primary") for b in ("surface", "card", "c1", "c2")] + [
    ("error", "card"), ("danger-ink", "error-soft"), ("ok", "ok-soft"), ("warn", "warn-soft"), ("info-ink", "info-soft"), ("on-hero", "hero-a"), ("on-hero", "hero-b"),
    ("on-hero-muted", "hero-a"), ("on-hero-muted", "hero-b"), ("on-aksi", "aksi-a"), ("on-aksi", "aksi-b"), ("tenggat", "malam-a"), ("tenggat", "malam-c"), ("on-hero", "malam-c")]
GARIS = [("line", "card"), ("line", "surface"), ("primary", "c3")]


def terang(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)
    return .2126 * r + .7152 * g + .0722 * b


def banding(a, b):
    x, y = sorted((terang(a), terang(b)), reverse=True)
    return (x + .05) / (y + .05)


if len(sys.argv) == 3:
    print(f"{banding(*sys.argv[1:]):.2f} banding 1")
    sys.exit()
warna, kurang = json.loads((AKAR / "design/token/smart-token.json").read_text(encoding="utf-8"))["warna"], 0
for batas, daftar in ((4.5, [*TEKS, *((("#ffffff"), f) for f in ("fill", "danger-fill"))]), (3, GARIS)):
    for d, b in daftar:
        for mode in ("terang", "gelap"):
            k = banding(d if d[0] == "#" else warna[d][mode], warna[b][mode])
            if k < batas:
                kurang += 1
                print(f"KURANG {d} di atas {b}, {mode}: {k:.2f}, perlu {batas}")
print("pasangan kurang:", kurang)
sys.exit(1 if kurang else 0)
