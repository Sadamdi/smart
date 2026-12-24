"""Logo SMART: maskot Nyala (kunang-kunang bertoga) dan huruf "smart" yang digambar sendiri.

Jalankan: python buat_logo.py. Menulis SVG di folder ini dan pratinjau.png.
"""
import pathlib
import subprocess

SINI = pathlib.Path(__file__).resolve().parent
NAVY, BIRU, MUDA, KUNING, PUTIH = "#14206a", "#5b57d9", "#e2deff", "#ffb627", "#ffffff"
TOGA_MALAM = "#c9c3ff"  # toga di atas latar gelap


def gradien(nama, henti, x1=0.0, y1=0.0, x2=0.0, y2=1.0):
    return f"<linearGradient id='{nama}' x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}'>" + "".join(f"<stop offset='{o}' stop-color='{w}'/>" for o, w in henti) + "</linearGradient>"


GRADIEN = "<defs>" + gradien("nbadan", ((0, "#5f8dff"), (1, "#5a3fc0")), x2=.7) + gradien("nsayap", ((0, "#f1ecff"), (1, "#b9b1ff")), x2=.4) + gradien("nlentera", ((0, "#ffd36b"), (1, "#ff9a5c"))) + "</defs>"
LANGIT = "<defs>" + gradien("nlangit", ((0, "#14206a"), (.62, "#6a3fb0"), (1, "#c9588f"))) + "</defs>"


def nyala(rasa="senang", topi=NAVY):
    """Maskot pada kanvas 200 x 200."""
    mata = {
        "senang": f"<circle cx='82' cy='102' r='13' fill='{PUTIH}'/><circle cx='118' cy='102' r='13' fill='{PUTIH}'/><circle cx='85' cy='104' r='7' fill='{NAVY}'/><circle cx='115' cy='104' r='7' fill='{NAVY}'/><circle cx='88' cy='101' r='2.5' fill='{PUTIH}'/><circle cx='118' cy='101' r='2.5' fill='{PUTIH}'/><path d='M90 122Q100 131 110 122' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>",
        "girang": f"<path d='M72 104Q82 92 92 104M108 104Q118 92 128 104' fill='none' stroke='{PUTIH}' stroke-width='5' stroke-linecap='round'/><path d='M87 118H113Q111 134 100 134T87 118Z' fill='{PUTIH}'/>",
        "bingung": f"<circle cx='82' cy='104' r='12' fill='{PUTIH}'/><circle cx='118' cy='104' r='12' fill='{PUTIH}'/><circle cx='80' cy='100' r='6' fill='{NAVY}'/><circle cx='116' cy='100' r='6' fill='{NAVY}'/><path d='M90 126Q96 121 101 126T112 126' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>",
    }[rasa]
    return (
        f"{GRADIEN}<circle cx='100' cy='164' r='30' fill='#ffe7b0'/>"
        f"<path d='M84 52Q78 26 62 22M116 52Q122 26 138 22' fill='none' stroke='{BIRU}' stroke-width='5' stroke-linecap='round'/><circle cx='62' cy='22' r='7' fill='{KUNING}'/><circle cx='138' cy='22' r='7' fill='{KUNING}'/>"
        f"<path d='M70 98C30 66 12 92 24 112C34 128 58 122 70 112Z' fill='url(#nsayap)'/><path d='M130 98C170 66 188 92 176 112C166 128 142 122 130 112Z' fill='url(#nsayap)'/>"
        f"<path d='M78 138Q100 190 122 138Z' fill='url(#nlentera)'/>"
        f"<path d='M58 104C58 76 76 62 100 62S142 76 142 104C142 134 124 150 100 150S58 134 58 104Z' fill='url(#nbadan)'/>"
        f"{mata}"
        f"<path d='M76 66V76Q100 66 124 76V66Z' fill='{topi}'/><path d='M100 34 148 54 100 72 52 54Z' fill='{topi}' stroke='#9d92f2' stroke-width='3' stroke-linejoin='round'/>"
        f"<path d='M142 57V82' fill='none' stroke='{KUNING}' stroke-width='4' stroke-linecap='round'/><circle cx='142' cy='86' r='6' fill='{KUNING}'/>"
    )


# huruf tebal pejal gambar sendiri, satu warna. Ciri SMART: toga miring di atas "a" dan kunang-kunang yang terbang
# meninggalkan jejak titik menuju atas "t".
HURUF = [
    ("M58 37 48 56C38 50 25 49 25 55C25 62 63 57 63 81C63 97 49 106 31 106C19 106 8 103 0 98L10 79C20 85 38 88 38 82C38 75 1 80 1 56C1 41 15 32 33 32C43 32 51 33 58 37Z", 63),
    ("M0 104V34H26V39C31 34 37 32 44 32C53 32 60 36 64 43C69 36 77 32 86 32C103 32 114 44 114 62V104H87V66C87 54 70 54 70 66V104H44V66C44 54 26 54 26 66V104Z", 114),
    ("M37 32C58 32 76 48 76 69V104H53L51 99C46 103 41 106 34 106C14 106 0 90 0 69S16 32 37 32Z", 76),
    ("M0 104V34H27V43C32 35 41 31 53 33V59C39 56 27 61 27 76V104Z", 53),
    ("M9 14H36V34H55V58H36V76C36 83 43 85 55 81V102C31 111 9 103 9 79V58H0V34H9Z", 55),
]
CELAH = 6
AWAL = 10


def posisi():
    x, hasil = AWAL, []
    for _, lebar in HURUF:
        hasil.append(x)
        x += lebar + CELAH
    return hasil


def bagian(i, warna, titik=KUNING):
    """Satu huruf pada kanvas 430 x 130, agar bisa dianimasikan sendiri-sendiri."""
    x = posisi()[i]
    isi = f"<path transform='translate({x} 0)' d='{HURUF[i][0]}' fill='{warna}'/>"
    if i == 2:
        # lubang huruf "a" (warna latar lewat masker tidak didukung semua perender, jadi digambar putih atau navy)
        dalam = NAVY if warna == PUTIH else PUTIH
        isi += (f"<circle cx='{x + 37}' cy='69' r='12' fill='{dalam}'/>"
                f"<g transform='rotate(-11 {x + 36} 22)'><path d='M{x + 22} 24V33Q{x + 37} 27 {x + 52} 33V24Z' fill='{warna}'/>"
                f"<path d='M{x + 37} 5 {x + 68} 18 {x + 37} 30 {x + 6} 18Z' fill='{warna}'/>"
                f"<path d='M{x + 12} 20V37' fill='none' stroke='{titik}' stroke-width='4' stroke-linecap='round'/><circle cx='{x + 12}' cy='41' r='5.5' fill='{titik}'/></g>")
    return isi


def jejak(titik=KUNING):
    """Jejak titik dari atas "r" menuju kunang-kunang di atas "t"."""
    r, t = posisi()[3], posisi()[4]
    k = t + 62
    return (f"<path d='M{r + 30} 24C{r + 34} 6 {r + 58} 2 {r + 62} 14S{t + 48} 30 {k - 6} 20' fill='none' stroke='{titik}' stroke-width='5' stroke-linecap='round' stroke-dasharray='0.1 12'/>"
            f"<circle cx='{k + 4}' cy='18' r='17' fill='{titik}' opacity='.25'/>"
            f"<path d='M{k + 2} 12C{k - 8} -4 {k - 20} 6 {k - 4} 17ZM{k + 6} 12C{k + 16} -4 {k + 28} 6 {k + 12} 17Z' fill='#9d92f2'/>"
            f"<circle cx='{k + 4}' cy='18' r='9' fill='{titik}'/>")


def huruf(warna, titik=KUNING):
    """Tulisan 'smart', kanvas 430 x 130."""
    return jejak(titik) + "".join(bagian(i, warna, titik) for i in range(len(HURUF)))


def svg(isi, w, h, latar=None, r=0):
    bg = f"<rect width='{w}' height='{h}' rx='{r}' fill='{latar}'/>" if latar else ""
    return f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>{bg}{isi}</svg>"


BERKAS = {
    "nyala.svg": svg(nyala(), 200, 200),
    "nyala-girang.svg": svg(nyala("girang"), 200, 200),
    "nyala-bingung.svg": svg(nyala("bingung"), 200, 200),
    "ikon.svg": svg(f"{LANGIT}<rect width='200' height='200' rx='46' fill='url(#nlangit)'/><g transform='translate(4 4) scale(.96)'>{nyala(topi=TOGA_MALAM).replace(BIRU, '#a79cf5')}</g>", 200, 200),
    "tulisan.svg": svg(huruf(NAVY), 430, 130),
    "tulisan-putih.svg": svg(huruf(PUTIH), 430, 130),
    **{f"huruf-{i}.svg": svg(bagian(i, NAVY), 430, 130) for i in range(len(HURUF))},
    **{f"huruf-putih-{i}.svg": svg(bagian(i, PUTIH), 430, 130) for i in range(len(HURUF))},
    "jejak.svg": svg(jejak(), 430, 130),
    "logo.svg": svg(f"<g transform='translate(0 0) scale(.75)'>{nyala()}</g><g transform='translate(162 22)'>{huruf(NAVY)}</g>", 600, 160),
    "logo-gelap.svg": svg(f"<g transform='scale(.75)'>{nyala(topi=TOGA_MALAM)}</g><g transform='translate(162 22)'>{huruf(PUTIH)}</g>", 600, 160),
}


def animasi():
    """Nyala mengepak, berkedip, dan menyala; tulisan tergambar sekali. Diam bila pengguna mengurangi gerak."""
    css = ("<style>"
           ".sayap{animation:kepak .9s ease-in-out infinite;transform-box:fill-box;transform-origin:100% 80%}.kanan{transform-origin:0% 80%;animation-name:kepak2}"
           "@keyframes kepak{50%{transform:rotate(9deg)}}@keyframes kepak2{50%{transform:rotate(-9deg)}}"
           ".sinar{animation:sinar 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes sinar{50%{transform:scale(1.35);opacity:.55}}"
           ".badan{animation:layang 2.4s ease-in-out infinite}@keyframes layang{50%{transform:translateY(-6px)}}"
           ".mata{animation:kedip 4s infinite;transform-box:fill-box;transform-origin:center}@keyframes kedip{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
           ".tulis{animation:naik .6s cubic-bezier(.34,1.56,.64,1) both}@keyframes naik{from{transform:translateY(34px);opacity:0}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    n = nyala()
    n = n.replace("<circle cx='100' cy='164'", "<circle class='sinar' cx='100' cy='164'", 1)
    n = n.replace("<path d='M70 98", "<path class='sayap' d='M70 98", 1).replace("<path d='M130 98", "<path class='sayap kanan' d='M130 98", 1)
    mata = n[n.index("<circle cx='82'"):n.index("<path d='M90 122")]
    n = n.replace(mata, f"<g class='mata'>{mata}</g>")
    t = jejak() + "".join(f"<g class='tulis' style='animation-delay:{.2 + i * .09:.2f}s'>{bagian(i, NAVY)}</g>" for i in range(len(HURUF)))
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
