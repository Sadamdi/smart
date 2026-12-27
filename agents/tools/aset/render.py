"""Mengubah SVG dan HTML menjadi gambar, GIF, WebP, MP4, atau sprite. Dipakai alat aset lain, bisa juga dijalankan sendiri.

  python agents/tools/aset/render.py png berkas.svg --ukuran 48,192,512 [--latar "#14206a"]
  python agents/tools/aset/render.py ikon berkas.svg keluar.png      uji keterbacaan ikon 16 sampai 192 piksel, terang dan gelap
  python agents/tools/aset/render.py lembar folder keluar.png [POLA]  semua SVG dalam satu lembar

Butuh Pillow, Microsoft Edge atau Chrome (env PERAMBAN bila letaknya lain), dan ffmpeg untuk MP4.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

from PIL import Image

CARI = [os.environ.get("PERAMBAN", ""), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        *(shutil.which(n) or "" for n in ("microsoft-edge", "google-chrome", "chromium"))]
NAVY, BG = "#14206a", "#f7f6ff"


def peramban():
    p = next((c for c in CARI if c and pathlib.Path(c).exists()), None)
    if not p:
        raise SystemExit("Edge atau Chrome tidak ditemukan. Isi env PERAMBAN dengan jalurnya.")
    return p


def potret(isi, w, h, skala=1):
    """HTML menjadi gambar RGBA berlatar transparan."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        halaman, png = pathlib.Path(d) / "a.html", pathlib.Path(d) / "a.png"
        halaman.write_text(f"<!doctype html><meta charset=utf-8><style>html,body{{margin:0;background:transparent}}</style>{isi}", encoding="utf-8")
        subprocess.run([peramban(), "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/p", "--default-background-color=00000000", "--allow-file-access-from-files",
                        "--virtual-time-budget=3000", f"--force-device-scale-factor={skala}", f"--window-size={w},{h}", f"--screenshot={png}", halaman.as_uri()], capture_output=True, timeout=120)
        if not png.exists():
            raise SystemExit("Peramban tidak menghasilkan gambar.")
        return Image.open(png).convert("RGBA").copy()


def bingkai(svgs, ukuran, kolom=8):
    """Banyak SVG dipotret sekali jalan sebagai kisi, lalu dipotong. Jauh lebih cepat daripada satu per satu."""
    hasil, per = [], kolom * max(1, 3200 // ukuran)
    for a in range(0, len(svgs), per):
        bagian = svgs[a:a + per]
        # id gradien dibuat unik per bingkai supaya tidak saling menimpa
        isi = "".join(f"<div style='width:{ukuran}px;height:{ukuran}px;overflow:hidden'>{unik(s, i)}</div>" for i, s in enumerate(bagian))
        baris = -(-len(bagian) // kolom)
        g = potret(f"<style>svg{{display:block;width:100%;height:100%}}</style><div style='display:grid;grid-template-columns:repeat({kolom},{ukuran}px)'>{isi}</div>", kolom * ukuran, baris * ukuran)
        hasil += [g.crop((i % kolom * ukuran, i // kolom * ukuran, (i % kolom + 1) * ukuran, (i // kolom + 1) * ukuran)) for i in range(len(bagian))]
    return hasil


def unik(svg, i):
    for nama in set(re.findall(r"\bid=['\"]([^'\"]+)['\"]", svg)):
        svg = re.sub(rf"(\bid=['\"]){re.escape(nama)}(['\"])", rf"\g<1>{nama}-{i}\2", svg).replace(f"url(#{nama})", f"url(#{nama}-{i})").replace(f"'#{nama}'", f"'#{nama}-{i}'")
    return svg


def di_atas(gambar, latar):
    k = Image.new("RGBA", gambar.size, latar)
    k.alpha_composite(gambar)
    return k


def simpan_gerak(daftar, keluar, fps, latar=None, ulang=True):
    """Menyimpan bingkai menurut akhiran nama: .gif, .webp, .mp4, atau .png (sprite beserta .json)."""
    keluar = pathlib.Path(keluar)
    keluar.parent.mkdir(parents=True, exist_ok=True)
    if latar:
        daftar = [di_atas(g, latar) for g in daftar]
    jenis = keluar.suffix.lower()
    if jenis == ".webp":
        daftar[0].save(keluar, save_all=True, append_images=daftar[1:], duration=round(1000 / fps), loop=0 if ulang else 1, quality=82, method=4)
    elif jenis == ".gif":
        def palet(g):  # GIF hanya punya transparan penuh atau pejal
            p = di_atas(g, "white").convert("RGB").quantize(255) if g.getextrema()[3][0] < 128 else g.convert("RGB").quantize(256)
            if g.getextrema()[3][0] < 128:
                p.paste(255, mask=g.getchannel("A").point(lambda v: 255 if v < 128 else 0))
            return p
        p = [palet(g) for g in daftar]
        tembus = {"transparency": 255} if daftar[0].getextrema()[3][0] < 128 else {}
        p[0].save(keluar, save_all=True, append_images=p[1:], duration=round(1000 / fps), disposal=2, **({"loop": 0} if ulang else {}), **tembus)
    elif jenis == ".mp4":
        w, h = (v // 2 * 2 for v in daftar[0].size)
        f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(keluar)], stdin=subprocess.PIPE)
        for g in daftar:
            f.stdin.write((g if latar else di_atas(g, NAVY)).convert("RGB").crop((0, 0, w, h)).tobytes())
        f.stdin.close()
        if f.wait():
            raise SystemExit("ffmpeg gagal")
    elif jenis == ".png":
        w, h = daftar[0].size
        kolom = min(8, len(daftar))
        s = Image.new("RGBA", (kolom * w, -(-len(daftar) // kolom) * h))
        for i, g in enumerate(daftar):
            s.paste(g, (i % kolom * w, i // kolom * h))
        s.save(keluar, optimize=True)
        keluar.with_suffix(".json").write_text(json.dumps({"lebar": w, "tinggi": h, "kolom": kolom, "jumlah": len(daftar), "fps": fps, "ulang": ulang}), encoding="utf-8")
    else:
        raise SystemExit("akhiran yang didukung: .webp .gif .mp4 .png")
    print(f"{keluar} {len(daftar)} bingkai, {keluar.stat().st_size // 1024} KB")


def baca(berkas):
    return re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", pathlib.Path(berkas).read_text(encoding="utf-8"), flags=re.S)


def uji_ikon(berkas, keluar):
    svg = baca(berkas)
    baris = ""
    for latar in ("#ffffff", BG, "#0b1033", "#000000"):
        baris += f"<div style='background:{latar};display:flex;gap:26px;align-items:center;padding:18px 24px'>" + "".join(
            f"<span style='width:{s}px;height:{s}px;flex:none;border-radius:{r};overflow:hidden'>{unik(svg, f'{latar[1:]}{s}{n}')}</span>" for n, (s, r) in enumerate(((16, 0), (24, 0), (32, 0), (48, 0), (96, 0), (192, 0), (96, "50%"), (96, "28%")))) + "</div>"
    potret(f"<style>svg{{display:block;width:100%;height:100%}}</style>{baris}", 860, 4 * 228).save(keluar)
    print(keluar, "kolom: 16 24 32 48 96 192, lalu bentuk lingkaran dan kotak membulat")


def lembar(folder, keluar, pola="."):
    f = sorted(p for p in pathlib.Path(folder).rglob("*.svg") if re.search(pola, p.name))
    if not f:
        raise SystemExit("tidak ada SVG yang cocok")
    isi = "".join(f"<figure style='margin:0;width:180px;font:12px system-ui;text-align:center'><div style='display:flex'>" + "".join(f"<div style='width:90px;height:90px;padding:10px;box-sizing:border-box;background:{b}'>{unik(baca(p), f'{i}{n}')}</div>" for n, b in enumerate(("#fff", "#0b1033"))) + f"</div>{p.name}</figure>" for i, p in enumerate(f))
    potret(f"<style>svg{{display:block;width:100%;height:100%}}</style><div style='display:flex;flex-wrap:wrap;gap:16px;padding:16px;background:#e4e4ee'>{isi}</div>", 1210, 16 + -(-len(f) // 6) * 126).save(keluar)
    print(keluar, len(f), "SVG")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="kerja", required=True)
    p = s.add_parser("png")
    p.add_argument("berkas")
    p.add_argument("--ukuran", default="512")
    p.add_argument("--latar")
    p.add_argument("--ke", help="folder tujuan, bawaan di sebelah berkasnya")
    p = s.add_parser("ikon")
    p.add_argument("berkas")
    p.add_argument("keluar")
    p = s.add_parser("lembar")
    p.add_argument("folder")
    p.add_argument("keluar")
    p.add_argument("pola", nargs="?", default=".")
    o = a.parse_args()
    if o.kerja == "png":
        b, svg = pathlib.Path(o.berkas), baca(o.berkas)
        kotak = [float(v) for v in re.search(r"viewBox=['\"]([^'\"]+)", svg)[1].split()]
        for u in map(int, o.ukuran.split(",")):
            t = round(u * kotak[3] / kotak[2])
            g = potret(f"<style>svg{{display:block;width:{u}px;height:{t}px}}</style>{svg}", u, t)
            ke = pathlib.Path(o.ke or b.parent) / f"{b.stem}-{u}.png"
            (di_atas(g, o.latar) if o.latar else g).save(ke, optimize=True)
            print(ke, g.size)
    elif o.kerja == "ikon":
        uji_ikon(o.berkas, o.keluar)
    else:
        lembar(o.folder, o.keluar, o.pola)
