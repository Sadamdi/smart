"""Logo SMART: maskot Nyala (kunang-kunang bertoga) dan huruf "smart" yang digambar sendiri.

Jalankan: python buat_logo.py. Menulis SVG di folder ini dan pratinjau.png.
"""
import pathlib
import subprocess

SINI = pathlib.Path(__file__).resolve().parent
NAVY, BIRU, MUDA, KUNING, PUTIH = "#0b2a66", "#1f5fd1", "#cfdfff", "#ffb627", "#ffffff"


def nyala(rasa="senang", topi=NAVY):
    """Maskot pada kanvas 200 x 200."""
    mata = {
        "senang": f"<circle cx='82' cy='102' r='13' fill='{PUTIH}'/><circle cx='118' cy='102' r='13' fill='{PUTIH}'/><circle cx='85' cy='104' r='7' fill='{NAVY}'/><circle cx='115' cy='104' r='7' fill='{NAVY}'/><circle cx='88' cy='101' r='2.5' fill='{PUTIH}'/><circle cx='118' cy='101' r='2.5' fill='{PUTIH}'/><path d='M90 122Q100 131 110 122' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>",
        "girang": f"<path d='M72 104Q82 92 92 104M108 104Q118 92 128 104' fill='none' stroke='{PUTIH}' stroke-width='5' stroke-linecap='round'/><path d='M87 118H113Q111 134 100 134T87 118Z' fill='{PUTIH}'/>",
        "bingung": f"<circle cx='82' cy='104' r='12' fill='{PUTIH}'/><circle cx='118' cy='104' r='12' fill='{PUTIH}'/><circle cx='80' cy='100' r='6' fill='{NAVY}'/><circle cx='116' cy='100' r='6' fill='{NAVY}'/><path d='M90 126Q96 121 101 126T112 126' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>",
    }[rasa]
    return (
        f"<circle cx='100' cy='164' r='30' fill='#ffe7b0'/>"
        f"<path d='M84 52Q78 26 62 22M116 52Q122 26 138 22' fill='none' stroke='{BIRU}' stroke-width='5' stroke-linecap='round'/><circle cx='62' cy='22' r='7' fill='{KUNING}'/><circle cx='138' cy='22' r='7' fill='{KUNING}'/>"
        f"<path d='M70 98C30 66 12 92 24 112C34 128 58 122 70 112Z' fill='{MUDA}'/><path d='M130 98C170 66 188 92 176 112C166 128 142 122 130 112Z' fill='{MUDA}'/>"
        f"<path d='M78 138Q100 190 122 138Z' fill='{KUNING}'/>"
        f"<path d='M58 104C58 76 76 62 100 62S142 76 142 104C142 134 124 150 100 150S58 134 58 104Z' fill='{BIRU}'/>"
        f"{mata}"
        f"<path d='M76 66V76Q100 66 124 76V66Z' fill='{topi}'/><path d='M100 34 148 54 100 72 52 54Z' fill='{topi}' stroke='#7ea2f0' stroke-width='3' stroke-linejoin='round'/>"
        f"<path d='M142 57V82' fill='none' stroke='{KUNING}' stroke-width='4' stroke-linecap='round'/><circle cx='142' cy='86' r='6' fill='{KUNING}'/>"
    )


def huruf(warna, titik=KUNING):
    """Tulisan 'smart' dari garis membulat, tinggi huruf 80, kanvas 430 x 130."""
    g = f"fill='none' stroke='{warna}' stroke-width='20' stroke-linecap='round' stroke-linejoin='round'"
    return (
        f"<g {g}>"
        "<path d='M68 46C58 34 20 34 20 54C20 74 68 66 68 88C68 108 28 108 14 96'/>"
        "<path d='M104 104V44M104 62C108 40 144 38 146 66V104M146 62C150 40 188 38 188 66V104'/>"
        "<path d='M270 74C270 34 214 34 214 74S270 114 270 74M270 44V104'/>"
        "<path d='M306 104V44M306 70C308 50 326 40 344 46'/>"
        "<path d='M376 22V86C376 104 390 108 406 102M360 46H402'/>"
        "</g>"
        f"<circle cx='406' cy='22' r='11' fill='{titik}'/><circle cx='406' cy='22' r='20' fill='{titik}' opacity='.28'/>"
    )


def svg(isi, w, h, latar=None, r=0):
    bg = f"<rect width='{w}' height='{h}' rx='{r}' fill='{latar}'/>" if latar else ""
    return f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>{bg}{isi}</svg>"


BERKAS = {
    "nyala.svg": svg(nyala(), 200, 200),
    "nyala-girang.svg": svg(nyala("girang"), 200, 200),
    "nyala-bingung.svg": svg(nyala("bingung"), 200, 200),
    "ikon.svg": svg(f"<g transform='translate(-12 -14) scale(1.12)'>{nyala()}</g>", 200, 200, MUDA, 46),
    "tulisan.svg": svg(huruf(NAVY), 430, 130),
    "logo.svg": svg(f"<g transform='translate(0 0) scale(.75)'>{nyala()}</g><g transform='translate(162 22)'>{huruf(NAVY)}</g>", 600, 160),
    "logo-gelap.svg": svg(f"<g transform='scale(.75)'>{nyala(topi='#a9c3ff')}</g><g transform='translate(162 22)'>{huruf(PUTIH)}</g>", 600, 160),
}


def animasi():
    """Nyala mengepak, berkedip, dan menyala; tulisan tergambar sekali. Diam bila pengguna mengurangi gerak."""
    css = ("<style>"
           ".sayap{animation:kepak .9s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 80%}.kanan{transform-origin:0% 80%;animation-name:kepak2}"
           "@keyframes kepak{50%{transform:rotate(9deg)}}@keyframes kepak2{50%{transform:rotate(-9deg)}}"
           ".sinar{animation:sinar 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes sinar{50%{transform:scale(1.35);opacity:.55}}"
           ".badan{animation:layang 2.4s ease-in-out infinite}@keyframes layang{50%{transform:translateY(-6px)}}"
           ".mata{animation:kedip 4s infinite;transform-box:fill-box;transform-origin:center}@keyframes kedip{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
           ".tulis path{stroke-dasharray:420;stroke-dashoffset:420;animation:tulis 1.1s cubic-bezier(.22,1,.36,1) forwards}@keyframes tulis{to{stroke-dashoffset:0}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}.tulis path{stroke-dashoffset:0}}</style>")
    n = nyala()
    n = n.replace("<circle cx='100' cy='164'", "<circle class='sinar' cx='100' cy='164'", 1)
    n = n.replace("<path d='M70 98", "<path class='sayap' d='M70 98", 1).replace("<path d='M130 98", "<path class='sayap kanan' d='M130 98", 1)
    mata = n[n.index("<circle cx='82'"):n.index("<path d='M90 122")]
    n = n.replace(mata, f"<g class='mata'>{mata}</g>")
    t = huruf(NAVY).replace("<g ", "<g class='tulis' ", 1)
    return svg(css + f"<g transform='scale(.75)'><g class='badan'>{n}</g></g><g transform='translate(162 22)'>{t}</g>", 600, 160)


def main():
    (SINI / "logo-animasi.svg").write_text(animasi(), encoding="utf-8")
    for nama, isi in BERKAS.items():
        (SINI / nama).write_text(isi, encoding="utf-8")
    kartu = "".join(f"<figure style='margin:0;padding:14px;border-radius:14px;background:{NAVY if 'gelap' in n else PUTIH}'>{s}</figure>" for n, s in BERKAS.items())
    kecil = "".join(f"<img src='ikon.svg' width={s}>" for s in (96, 48, 28))
    h = SINI / "pratinjau.html"
    h.write_text(f"<body style='margin:20px;background:#e6ecf8;display:flex;flex-wrap:wrap;gap:18px;align-items:center'>{kartu}<figure style='margin:0;display:flex;gap:16px;align-items:center'>{kecil}</figure>", encoding="utf-8")
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1400,640", f"--screenshot={SINI / 'pratinjau.png'}", h.as_uri()], capture_output=True, timeout=90)
    h.unlink()


if __name__ == "__main__":
    main()
