"""Gambar promosi bertema Laut Senja: langit, laut, Nyala, dan tulisan. Diam (PNG) atau bergerak (MP4, WebP, GIF).

  python agents/tools/aset/poster.py keluar.png --judul "Temukan beasiswamu" --sub "Dalam dan luar negeri" --ukuran cerita
  python agents/tools/aset/poster.py keluar.mp4 --judul "Rekapan baru" --gerak sapa --detik 5 --ukuran persegi

Ukuran: og 1200x630, persegi 1080x1080, potret 1080x1350, cerita 1080x1920, spanduk 1600x600, atau LEBARxTINGGI.
Isi tulisan harus benar: jangan menulis angka atau janji yang tidak ada datanya.
"""
import argparse
import html
import pathlib
import sys

SINI = pathlib.Path(__file__).resolve().parent
AKAR = SINI.parents[2]
sys.path[:0] = [str(SINI), str(AKAR / "design/revamp")]
import nyala as N  # noqa: E402
from PIL import ImageFont  # noqa: E402
from render import bingkai, potret, simpan_gerak  # noqa: E402
from sambut import adegan  # noqa: E402
from dasar import tulisan  # noqa: E402

UKURAN = {"og": (1200, 630), "persegi": (1080, 1080), "potret": (1080, 1350), "cerita": (1080, 1920), "spanduk": (1600, 600)}
HURUF = "".join(f"@font-face{{font-family:PJS;font-weight:{b};src:url('{(AKAR / 'apps/mobile/assets/google_fonts' / f'PlusJakartaSans-{n}.ttf').as_uri()}')}}" for b, n in ((500, "Medium"), (800, "Bold")))


def baris(teks, nama, f, lebar):
    """Jumlah baris bila teks dilipat pada lebar itu."""
    if not teks:
        return 0
    huruf, n, kini = ImageFont.truetype(str(AKAR / f"apps/mobile/assets/google_fonts/PlusJakartaSans-{nama}.ttf"), round(f)), 1, ""
    for kata in teks.split():
        coba = f"{kini} {kata}".strip()
        if kini and huruf.getlength(coba) > lebar:
            n, kini = n + 1, kata
        else:
            kini = coba
    return n


def susun(w, h, judul, sub, logo):
    """Letak Nyala dan tulisan: berdampingan bila melebar, bertumpuk bila tinggi. Tinggi teks dihitung dulu supaya tidak tertutup Nyala."""
    lebar_mode = w > h * 1.25
    air, tw = round(h * (.24 if lebar_mode else .2)), round(w * (.5 if lebar_mode else .84))
    f, batas = (h * .125, h * .8) if lebar_mode else (w * .088, h * .46)
    while True:  # huruf dikecilkan sampai teksnya muat
        tinggi = (f * (2.6 * 130 / 430 + .5) if logo else 0) + baris(judul, "Bold", f, tw) * f * 1.12 + (f * .3 + baris(sub, "Medium", f * .42, tw) * f * .42 * 1.45 if sub else 0)
        if tinggi <= batas or f < 24:
            break
        f *= .94
    if lebar_mode:
        n = round(h * .62)
        return n, w - n - round(w * .05), round(h * .14), round(w * .06), round((h - tinggi) / 2), tw, round(f), "left", air
    ty = round(h * (.11 if h > w * 1.5 else .06))
    n = round(min(w * .62, h - air * .75 - ty - tinggi))
    return n, (w - n) // 2, round(ty + tinggi + (h - air * .75 - ty - tinggi - n) / 2), round(w * .08), ty, tw, round(f), "center", air


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("keluar")
    a.add_argument("--judul", required=True)
    a.add_argument("--sub", default="")
    a.add_argument("--ukuran", default="og")
    a.add_argument("--rasa", default="girang")
    a.add_argument("--pakai", default="")
    a.add_argument("--gerak", help=f"untuk hasil bergerak: {', '.join(N.GERAK)}")
    a.add_argument("--detik", type=float, default=4)
    a.add_argument("--fps", type=int, default=25)
    a.add_argument("--tanpa-logo", action="store_true")
    o = a.parse_args()
    w, h = UKURAN.get(o.ukuran) or map(int, o.ukuran.split("x"))
    n, nx, ny, tx, ty, tw, f, rata, air = susun(w, h, o.judul, o.sub, not o.tanpa_logo)
    bintang = [((i * 197) % w, (i * 83) % round(h * .5), 1.5 + i % 3) for i in range(1, 22)]
    pakai = tuple(p for p in o.pakai.split(",") if p)
    bergerak = not o.keluar.lower().endswith(".png")
    maskot = "" if bergerak else f"<div style='position:absolute;left:{nx}px;top:{ny}px;width:{n}px;height:{n}px'>{N.svg(N.gambar(o.rasa, pakai, True)).replace("width='200' height='200'", f"width='{n}' height='{n}'", 1)}</div>"
    logo = "" if o.tanpa_logo else f"<div style='margin-bottom:{round(f * .5)}px;{'display:flex;justify-content:center' if rata == 'center' else ''}'>{tulisan(round(f * 2.6), '#ffffff')}</div>"
    dasar = potret(
        f"<style>{HURUF}svg{{display:block}}</style><div style='position:relative;width:{w}px;height:{h}px;overflow:hidden;font-family:PJS'>"
        f"<div style='position:absolute;inset:0'>{adegan(w, h, nx + n // 2, ny + round(n * .55), round(n * .42), '', bintang, air)}</div>{maskot}"
        f"<div style='position:absolute;left:{tx}px;top:{ty}px;width:{tw}px;text-align:{rata};color:#fff'>{logo}<div style='font-weight:800;font-size:{f}px;line-height:1.12;letter-spacing:-.02em;text-wrap:balance'>{html.escape(o.judul)}</div>"
        f"<div style='font-weight:500;font-size:{round(f * .42)}px;line-height:1.45;margin-top:{round(f * .3)}px;color:#d5d6ff;text-wrap:balance'>{html.escape(o.sub)}</div></div></div>", w, h)
    if not bergerak:
        dasar.convert("RGB").save(o.keluar, optimize=True)
        print(o.keluar, (w, h))
        return
    s, ulang = N.urutan(o.gerak or "melayang", o.fps, True, pakai)
    luas = round(n * 260 / 200)  # bingkai gerak punya tepi kosong 30 satuan di tiap sisi
    nyala = bingkai(s, luas, 6)
    hasil = []
    for i in range(round(o.detik * o.fps)):
        k = dasar.copy()
        k.alpha_composite(nyala[i % len(nyala) if ulang else min(i, len(nyala) - 1)], (max(0, nx - (luas - n) // 2), max(0, ny - (luas - n) // 2)))
        hasil.append(k)
    simpan_gerak(hasil, o.keluar, o.fps, "#14206a")


if __name__ == "__main__":
    main()
