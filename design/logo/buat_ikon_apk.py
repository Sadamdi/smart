"""Ikon peluncur Android dan favicon web dari maskot Nyala. Jalankan: python buat_ikon_apk.py"""
import pathlib
import subprocess
import tempfile

from PIL import Image

from buat_logo import BIRU, TOGA_MALAM, nyala, svg

SINI = pathlib.Path(__file__).resolve().parent
AKAR = SINI.parent.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def render(isi):
    with tempfile.TemporaryDirectory() as d:
        h, png = pathlib.Path(d) / "a.html", pathlib.Path(d) / "a.png"
        h.write_text(f"<body style='margin:0'>{isi}", encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/p", "--default-background-color=00000000",
                        "--window-size=1024,1024", f"--screenshot={png}", h.as_uri()], capture_output=True, timeout=240)
        return Image.open(png).convert("RGBA").copy()


def besar(isi):
    return isi.replace("width='200' height='200'", "width='1024' height='1024'", 1)


def main():
    penuh = render(besar((SINI / "ikon.svg").read_text(encoding="utf-8")))
    # lapisan depan ikon adaptif: maskot di zona aman, latar diberikan Android
    depan = render(besar(svg(f"<g transform='translate(36 36) scale(.64)'>{nyala(topi=TOGA_MALAM).replace(BIRU, '#a79cf5')}</g>", 200, 200)))
    res = AKAR / "apps/mobile/android/app/src/main/res"
    for nama, k in {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}.items():
        for berkas, gbr, dp in (("ic_launcher.png", penuh, 48), ("ic_launcher_foreground.png", depan, 108)):
            tujuan = res / f"mipmap-{nama}" / berkas
            ukuran = Image.open(tujuan).size if tujuan.exists() else (round(dp * k),) * 2
            gbr.resize(ukuran, Image.LANCZOS).save(tujuan)
    penuh.resize((64, 64), Image.LANCZOS).save(AKAR / "apps/web/src/app/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    penuh.resize((512, 512), Image.LANCZOS).save(SINI / "ikon-512.png")


if __name__ == "__main__":
    main()
