"""Rangka maskot Nyala: ekspresi, benda yang dibawa, dan gerak, keluar sebagai SVG, PNG, WebP, GIF, MP4, atau sprite.

  python agents/tools/aset/nyala.py daftar
  python agents/tools/aset/nyala.py gambar keluar.svg --rasa girang --pakai kacamata,buku
  python agents/tools/aset/nyala.py gambar keluar.png --rasa sedih --ukuran 512
  python agents/tools/aset/nyala.py gerak sapa keluar.webp --ukuran 256          WebP transparan, untuk web dan HP
  python agents/tools/aset/nyala.py gerak sorak keluar.mp4 --latar "#14206a" --ukuran 720
  python agents/tools/aset/nyala.py lembar keluar.png                            semua ekspresi dan benda
  python agents/tools/aset/nyala.py lembar keluar.png --gerak                    delapan bingkai tiap gerak
  python agents/tools/aset/nyala.py periksa                                      bentuk dasarnya masih sama dengan design/logo

Menambah ekspresi: _wajah(). Menambah benda: BENDA. Menambah gerak: GERAK (fungsi waktu 0 sampai 1 yang mengembalikan pose).
Bentuk dasar mengikuti design/logo/buat_logo.py; mengubah bentuk maskot harus dari sana dan butuh persetujuan pemilik proyek.
"""
import argparse
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from render import bingkai, di_atas, potret, simpan_gerak  # noqa: E402

AKAR = pathlib.Path(__file__).resolve().parents[3]
NAVY, KUNING, PUTIH, ANTENA, UNGU = "#14206a", "#ffb627", "#ffffff", "#5b57d9", "#5a55cf"
MUDA = "#c9c3ff"  # toga di atas latar gelap
TAU = math.tau
RASA = ("senang", "lirik", "tutup", "girang", "bingung", "kaget", "sedih", "kedip", "fokus", "tidur", "bangga")

DEFS = ("<defs>" + "".join(f"<linearGradient id='{i}' x1='0' y1='0' x2='{x}' y2='1'><stop offset='0' stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>" for i, x, a, b in
        (("nbadan", .7, "#5f8dff", "#5a3fc0"), ("nsayap", .4, "#f1ecff", "#b9b1ff"), ("nlentera", 0, "#ffd36b", "#ff9a5c"))) + "</defs>")


def _garis(d, tebal=4, warna=PUTIH):
    return f"<path d='{d}' fill='none' stroke='{warna}' stroke-width='{tebal}' stroke-linecap='round' stroke-linejoin='round'/>"


def _bulat(x, y, r, warna, lain=""):
    return f"<circle cx='{x:.2f}' cy='{y:.2f}' r='{r}' fill='{warna}'{lain}/>"


def _wajah(rasa, buka=1.0, dx=0.0, dy=0.0):
    """Mata dan mulut. buka: 1 terbuka, 0 terpejam. dx dan dy menggeser bola mata."""
    def mata(r=13, bola=7, px=(85, 115), py=104, kilau=((88, 101), (118, 101)), hanya=(0, 1), cy=102):
        s = ""
        for i in hanya:
            x = (82, 118)[i]
            s += (f"<g transform='translate({x} {cy}) scale(1 {max(buka, .08):.3f}) translate({-x} {-cy})'>{_bulat(x, cy, r, PUTIH)}{_bulat(px[i] + dx, py + dy, bola, NAVY)}"
                  + (_bulat(kilau[i][0] + dx, kilau[i][1] + dy, 2.5, PUTIH) if kilau else "") + "</g>")
        return s
    senyum = _garis("M90 122Q100 131 110 122")
    if rasa == "senang":
        return mata() + senyum
    if rasa == "lirik":
        return mata(px=(80, 112), py=109, kilau=((83, 106), (115, 106))) + senyum
    if rasa == "tutup":
        return _garis("M71 101Q82 112 93 101M107 101Q118 112 129 101", 5) + _garis("M94 125Q100 128 106 125")
    if rasa == "girang":
        return _garis("M72 104Q82 92 92 104M108 104Q118 92 128 104", 5) + f"<path d='M87 118H113Q111 134 100 134T87 118Z' fill='{PUTIH}'/>"
    if rasa == "bingung":
        return mata(12, 6, (80, 116), 100, None, cy=104) + _garis("M90 126Q96 121 101 126T112 126")
    if rasa == "kaget":
        return mata(15, 5, (82, 118), 102, None) + f"<ellipse cx='100' cy='128' rx='6' ry='8' fill='{PUTIH}'/>"
    if rasa == "sedih":
        return mata(12, 7, (82, 118), 107, ((85, 104), (121, 104))) + _garis("M69 90Q76 84 84 84M131 90Q124 84 116 84") + _garis("M91 129Q100 121 109 129")
    if rasa == "kedip":
        return mata(hanya=(0,)) + _garis("M108 104Q118 94 128 104", 5) + senyum
    if rasa == "fokus":
        return mata(12, 7, (84, 116), 104) + _garis("M70 88L92 93M130 88L108 93", 5) + _garis("M93 125H107")
    if rasa == "tidur":
        return _garis("M72 104Q82 110 92 104M108 104Q118 110 128 104", 5) + f"<ellipse cx='100' cy='126' rx='4' ry='3.5' fill='{PUTIH}'/>"
    if rasa == "bangga":
        return _garis("M72 103Q82 95 92 103M108 103Q118 95 128 103", 5) + _garis("M88 119Q100 133 112 119")
    raise SystemExit(f"ekspresi tidak dikenal: {rasa}. Pilihan: {', '.join(RASA)}")


KACAMATA = _garis("M99 100Q100 98 101 100", 4, KUNING) + "".join(f"<circle cx='{x}' cy='102' r='17' fill='none' stroke='{KUNING}' stroke-width='4'/>" for x in (82, 118))

# Benda digambar di sekitar (0, 0), titik yang dipegang. Nilai kedua: tangan yang memegang, "k" kiri layar, "n" kanan, "dua" keduanya.
BENDA = {
    "buku": ("dua", f"<path d='M-30 -16Q-14 -24 0 -15Q14 -24 30 -16V12Q14 5 0 13Q-14 5 -30 12Z' fill='{PUTIH}'/><path d='M-30 12Q-14 5 0 13Q14 5 30 12V18Q14 11 0 19Q-14 11 -30 18Z' fill='#c14f8f'/>" + _garis("M0 -14V12", 2.5, "#b9b1ff") + _garis("M-22 -10Q-14 -14 -7 -10M-22 -3Q-14 -7 -7 -3M7 -10Q14 -14 22 -10M7 -3Q14 -7 22 -3", 2.5, "#9d92f2")),
    "laptop": ("dua", f"<rect x='-27' y='-24' width='54' height='35' rx='5' fill='{NAVY}'/><rect x='-22' y='-19' width='44' height='25' rx='2' fill='#dcd8ff'/>{_garis('M-14 -11H6M-14 -5H12M-14 1H0', 3, '#5a45b4')}<path d='M-34 11H34L30 18H-30Z' fill='#9d92f2'/>"),
    "surat": ("n", f"<rect x='-20' y='-14' width='40' height='28' rx='4' fill='{PUTIH}'/>" + _garis("M-17 -10 0 3 17 -10", 3, "#9d92f2") + _bulat(12, 9, 6, "#c14f8f")),
    "kaca": ("n", f"<path d='M6 8L17 21' stroke='{KUNING}' stroke-width='8' stroke-linecap='round' fill='none'/><circle cx='-4' cy='-4' r='15' fill='#eaf2ff' fill-opacity='.55' stroke='{PUTIH}' stroke-width='5'/>" + _garis("M-12 -7Q-10 -13 -4 -14", 3)),
    "medali": ("n", f"<path d='M-9 -20H9L4 -2H-4Z' fill='#c14f8f'/>{_bulat(0, 8, 13, KUNING)}{_bulat(0, 8, 8, '#ffd36b')}" + _garis("M-4 8L-1 11L5 5", 3)),
    "lonceng": ("n", f"<path d='M-13 8Q-13 -14 0 -15Q13 -14 13 8L17 12H-17Z' fill='{KUNING}'/>{_bulat(0, 16, 4.5, '#ff9a5c')}{_bulat(0, -17, 3, KUNING)}"),
    "bendera": ("n", f"<path d='M0 20V-26' stroke='{MUDA}' stroke-width='4' stroke-linecap='round' fill='none'/><path d='M2 -26H30L23 -17L30 -8H2Z' fill='{KUNING}'/>"),
    "ransel": ("n", f"<path d='M-8 -14Q0 -24 8 -14' fill='none' stroke='#c14f8f' stroke-width='4'/><rect x='-15' y='-14' width='30' height='32' rx='9' fill='#85409a'/><rect x='-10' y='2' width='20' height='11' rx='3' fill='{KUNING}'/>"),
}
MELAYANG = {  # tanda di samping kepala, tidak dipegang
    "tanya": f"<path d='M160 40Q160 28 171 28T182 40Q182 47 171 51V57' fill='none' stroke='{KUNING}' stroke-width='7' stroke-linecap='round'/>{_bulat(171, 69, 4.5, KUNING)}",
    "seru": f"<path d='M172 28V52' stroke='{KUNING}' stroke-width='8' stroke-linecap='round'/>{_bulat(172, 66, 5, KUNING)}",
    "centang": f"{_bulat(172, 46, 17, '#2f9e6e')}" + _garis("M164 46L170 52L181 40", 5),
    "zzz": _garis("M152 52H164L152 66H164M168 30H184L168 48H184", 5, MUDA),
}
PAKAI = ("kacamata", *BENDA, *MELAYANG)


def _lengan(x, y, tx, ty):
    """Lengan pendek dari sisi badan ke tangan."""
    lx, ly = (x + tx) / 2 + (6 if tx > 100 else -6), (y + ty) / 2 + 7
    return _garis(f"M{x} {y}Q{lx:.1f} {ly:.1f} {tx:.1f} {ty:.1f}", 10, UNGU) + _bulat(tx, ty, 7.5, "#7f9bff")


def gambar(rasa="senang", pakai=(), gelap=False, buka=1.0, dx=0.0, dy=0.0, x=0.0, y=0.0, miring=0.0, sx=1.0, sy=1.0, sayap=0.0, antena=0.0, sinar=1.0, redup=1.0,
           jumbai=0.0, kiri=None, kanan=None, goyang=0.0, tanda=1.0, belakang="", depan=""):
    """Isi SVG Nyala pada kanvas 200 x 200. kiri dan kanan: posisi tangan (x, y), None berarti tanpa tangan."""
    salah = [p for p in pakai if p not in PAKAI]
    if salah:
        raise SystemExit(f"benda tidak dikenal: {', '.join(salah)}. Pilihan: {', '.join(PAKAI)}")
    topi, ant = (MUDA, "#a79cf5") if gelap else (NAVY, ANTENA)
    benda = ""
    for p in pakai:
        if p in BENDA:
            pegang, bentuk = BENDA[p]
            if pegang == "dua":
                kiri, kanan, titik = kiri or (72, 160), kanan or (128, 160), (100, 157)
            else:
                kanan = kanan or (152, 128)
                titik = (kanan[0] + 6, kanan[1] - 8)
            benda += f"<g transform='translate({titik[0]:.1f} {titik[1]:.1f}) rotate({goyang:.1f})'>{bentuk}</g>"
    melayang = "".join(f"<g opacity='{tanda:.2f}' transform='translate(0 {(1 - tanda) * 8:.1f})'>{MELAYANG[p]}</g>" for p in pakai if p in MELAYANG)
    lengan = (_lengan(64, 124, *kiri) if kiri else "") + (_lengan(136, 124, *kanan) if kanan else "")
    dua = any(p in BENDA and BENDA[p][0] == "dua" for p in pakai)
    s = 9 + sayap
    badan = (
        f"<g transform='translate(100 164) scale({sinar:.3f}) translate(-100 -164)'>{_bulat(100, 164, 30, '#ffe7b0', f' opacity={chr(39)}{redup:.2f}{chr(39)}' if redup < 1 else '')}</g>"
        f"<g transform='rotate({antena:.2f} 100 60)'>{_garis('M84 52Q78 26 62 22M116 52Q122 26 138 22', 5, ant)}{_bulat(62, 22, 7, KUNING)}{_bulat(138, 22, 7, KUNING)}</g>"
        f"<path transform='rotate({s - 9:.2f} 70 106)' d='M70 98C30 66 12 92 24 112C34 128 58 122 70 112Z' fill='url(#nsayap)'/><path transform='rotate({9 - s:.2f} 130 106)' d='M130 98C170 66 188 92 176 112C166 128 142 122 130 112Z' fill='url(#nsayap)'/>"
        "<path d='M78 138Q100 190 122 138Z' fill='url(#nlentera)'/><path d='M58 104C58 76 76 62 100 62S142 76 142 104C142 134 124 150 100 150S58 134 58 104Z' fill='url(#nbadan)'/>"
        f"{_wajah(rasa, buka, dx, dy)}{KACAMATA if 'kacamata' in pakai else ''}"
        f"<path d='M76 66V76Q100 66 124 76V66Z' fill='{topi}'/><path d='M100 34 148 54 100 72 52 54Z' fill='{topi}' stroke='#9d92f2' stroke-width='3' stroke-linejoin='round'/>"
        f"<g transform='rotate({jumbai:.2f} 142 57)'>{_garis('M142 57V82', 4, KUNING)}{_bulat(142, 86, 6, KUNING)}</g>"
        + (benda + lengan if dua else lengan + benda))
    return f"{DEFS}{belakang}<g transform='translate({x:.2f} {y:.2f}) translate(100 150) rotate({miring:.2f}) scale({sx:.3f} {sy:.3f}) translate(-100 -150)'>{badan}{melayang}</g>{depan}"


def svg(isi, luas=0):
    """luas menambah ruang kosong di tepi, supaya gerak yang lebar tidak terpotong."""
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{-luas} {-luas} {200 + 2 * luas} {200 + 2 * luas}' width='{200 + 2 * luas}' height='{200 + 2 * luas}'>{isi}</svg>"


# ---------- Gerak: t berjalan 0 sampai 1. Gerak yang berulang harus sama di kedua ujungnya. ----------

def g(t, kali=1, geser=0.0):
    return math.sin(TAU * (t * kali + geser))


def halus(t, a, b):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def puncak(t, a, b):
    """0, naik ke 1 di tengah a dan b, kembali 0."""
    return math.sin(math.pi * min(1.0, max(0.0, (t - a) / (b - a))))


def kedip(t, di=.8, lama=.07):
    return 1 - puncak(t, di, di + lama)


def dasar(t, detik, sayap=1.1, tinggi=4):
    """Melayang pelan yang dipakai hampir semua gerak. Jumlah kepak bulat supaya sambungannya mulus."""
    n = max(1, round(detik * sayap))
    m = max(1, round(detik / 2.4))
    return dict(y=tinggi * g(t, m), sayap=9 * g(t, n), antena=2.5 * g(t, m, .2), sinar=1 + .14 * g(t, m, .1), jumbai=7 * g(t, m, .35), buka=kedip(t))


def _melayang(t, d):
    return dasar(t, d)


def _terbang(t, d):
    return {**dasar(t, d, 4, 7), "miring": 7 + 2 * g(t), "sayap": 24 * g(t, round(d * 4)), "rasa": "girang", "jumbai": -18 + 6 * g(t, 2)}


def _sapa(t, d):
    a = halus(t, 0, .16) - halus(t, .84, 1)
    return {**dasar(t, d), "kanan": (148 + 14 * a + 9 * a * g(t, 4), 138 - 52 * a), "miring": -4 * a, "rasa": "girang" if .12 < t < .88 else "senang"}


def _lompat(t, d):
    n, u = puncak(t, .28, .72), puncak(t, .1, .3) + puncak(t, .7, .9)
    return {**dasar(t, d, 2.5, 0), "y": -30 * n, "sx": 1 + .1 * u - .05 * n, "sy": 1 - .12 * u + .07 * n, "rasa": "girang" if n > .05 else "senang", "jumbai": -26 * n, "sayap": 26 * g(t, 6) * n}


def _geleng(t, d):
    a = puncak(t, 0, 1)
    return {**dasar(t, d), "x": 7 * a * g(t, 3), "miring": 3 * a * g(t, 3), "rasa": "bingung", "jumbai": -14 * a * g(t, 3, -.1), "buka": 1}


def _angguk(t, d):
    a = puncak(t, .1, .45) + puncak(t, .5, .85)
    return {**dasar(t, d), "y": 5 * a, "sy": 1 - .05 * a, "sx": 1 + .03 * a, "rasa": "bangga"}


def _sorak(t, d):
    a = halus(t, 0, .1) - halus(t, .9, 1)
    keping = ""
    for i in range(18):  # kertas warna jatuh berulang
        f = (t + i * .137) % 1
        px, py = (i * 53) % 196 + 6 * g(t, 1, i * .2), -20 + 240 * f
        keping += f"<rect x='-3.5' y='-2' width='7' height='4' rx='1' fill='{(KUNING, '#c14f8f', '#9d92f2', '#5f8dff')[i % 4]}' opacity='{min(1, 6 * f, 6 * (1 - f)):.2f}' transform='translate({px:.1f} {py:.1f}) rotate({360 * ((t * (1 + i % 2) + i * .3) % 1):.0f})'/>"
    k = 6 * g(t, 4)
    return {**dasar(t, d, 2, 0), "y": -9 * abs(g(t, 2)) * a, "kiri": (52 - 8 * a, 138 - 58 * a + k * a), "kanan": (148 + 8 * a, 138 - 58 * a - k * a), "rasa": "girang", "belakang": keping, "sayap": 18 * g(t, 4)}


def _tidur(t, d):
    return {**dasar(t, d, .4, 2), "rasa": "tidur", "miring": 5, "pakai": ("zzz",), "tanda": .5 + .5 * g(t, 1, -.25), "sayap": -4 + 2 * g(t), "sinar": .85 + .06 * g(t), "redup": .65, "sy": 1 + .015 * g(t)}


def _kaget(t, d):
    a = halus(t, .1, .2) - halus(t, .82, 1)
    return {**dasar(t, d), "y": -14 * puncak(t, .1, .34), "rasa": "kaget" if .12 < t < .86 else "senang", "sx": 1 - .05 * a, "sy": 1 + .06 * a, "antena": 0, "pakai": ("seru",) if .12 < t < .86 else (), "tanda": a, "sayap": 16 * a, "buka": 1}


def _cari(t, d):
    return {**dasar(t, d), "pakai": ("kaca",), "kanan": (158 + 8 * g(t), 122 + 8 * g(t, 1, .25)), "dx": 3 + 2 * g(t), "dy": 1.5 * g(t, 1, .25), "miring": 3 * g(t), "rasa": "senang"}


def _baca(t, d):
    return {**dasar(t, d, .8, 3), "pakai": ("buku",), "dx": 3.5 * (2 * abs(2 * ((t * 3) % 1) - 1) - 1), "dy": 4, "goyang": 1.5 * g(t), "rasa": "senang"}


def _kerja(t, d):
    k = 3 * g(t, round(d * 4))
    return {**dasar(t, d, .8, 2), "pakai": ("laptop",), "kiri": (80, 168 + k), "kanan": (120, 168 - k), "rasa": "fokus", "dy": 3}


def _antar(t, d):
    m = 1 - halus(t, 0, .45)
    return {**dasar(t, d, 3, 5), "x": -190 * m, "miring": 10 * m, "pakai": ("surat",), "rasa": "girang" if t > .4 else "senang", "sayap": (22 * m + 9) * g(t, round(d * 3)), "goyang": 5 * g(t, 2)}


def _datang(t, d):
    m = 1 - halus(t, 0, .7)
    p = puncak(t, .62, .9)
    return {**dasar(t, d, 3), "y": 150 * m, "sy": 1 - .07 * p, "sx": 1 + .05 * p, "sinar": .4 + .6 * halus(t, .5, .95), "rasa": "girang" if t > .72 else "tutup"}


def _pikir(t, d):
    return {**dasar(t, d), "pakai": ("tanya",), "tanda": .6 + .4 * g(t, 1, -.25), "rasa": "bingung", "miring": 4 * g(t, 1), "kanan": (122, 142)}


GERAK = {  # nama: (fungsi, detik, berulang)
    "melayang": (_melayang, 4.8, True), "terbang": (_terbang, 1.6, True), "sapa": (_sapa, 2.4, True), "lompat": (_lompat, 1.4, True), "geleng": (_geleng, 1.6, True),
    "angguk": (_angguk, 1.8, True), "sorak": (_sorak, 2.4, True), "tidur": (_tidur, 3.6, True), "kaget": (_kaget, 2.0, True), "cari": (_cari, 3.0, True), "baca": (_baca, 4.0, True),
    "kerja": (_kerja, 2.4, True), "pikir": (_pikir, 2.8, True), "antar": (_antar, 2.2, False), "datang": (_datang, 1.6, False),
}


def urutan(nama, fps=20, gelap=False, pakai=(), detik=None, rasa=None):
    """Daftar SVG tiap bingkai."""
    if nama not in GERAK:
        raise SystemExit(f"gerak tidak dikenal: {nama}. Pilihan: {', '.join(GERAK)}")
    f, d, ulang = GERAK[nama]
    n = round((detik or d) * fps)
    hasil = []
    for i in range(n):
        p = f(i / (n if ulang else n - 1), detik or d)
        p["pakai"] = (*p.get("pakai", ()), *pakai)
        if rasa:
            p["rasa"] = rasa
        hasil.append(svg(gambar(gelap=gelap, **p), 30))
    return hasil, ulang


def lembar(keluar, gerak):
    def petak(isi, nama, latar="#24339b"):
        return f"<figure style='margin:0;width:150px;font:600 13px system-ui;text-align:center;color:#14206a'><div style='background:{latar};border-radius:16px;padding:8px'>{isi}</div>{nama}</figure>"
    if gerak:
        s = [urutan(nama, 20, True)[0] for nama in GERAK]
        semua = bingkai([x[round(i * (len(x) - 1) / 7)] for x in s for i in range(8)], 150)
        baris = [semua[i:i + 8] for i in range(0, len(semua), 8)]
        from PIL import Image, ImageDraw
        k = Image.new("RGBA", (8 * 150 + 90, len(baris) * 150), "#24339b")
        for j, (nama, b) in enumerate(zip(GERAK, baris, strict=True)):
            ImageDraw.Draw(k).text((8, j * 150 + 66), nama, fill="white")
            for i, x in enumerate(b):
                k.alpha_composite(x, (90 + i * 150, j * 150))
        k.save(keluar)
    else:
        from render import unik
        daftar = [(svg(gambar(r, gelap=True), 8), r) for r in RASA] + [(svg(gambar("senang", (p,), gelap=True), 8), p) for p in PAKAI]
        isi = "".join(petak(unik(s, i), n) for i, (s, n) in enumerate(daftar))
        potret(f"<style>svg{{display:block;width:100%;height:auto}}</style><div style='display:flex;flex-wrap:wrap;gap:12px;padding:14px;background:#f7f6ff'>{isi}</div>", 1148, 20 + -(-len(daftar) // 7) * 180).save(keluar)
    print(keluar)


def periksa():
    """Bentuk dasar rangka dibandingkan piksel demi piksel dengan SVG resmi di design/logo."""
    from PIL import ImageChops
    gagal = 0
    for rasa, berkas in (("senang", "nyala.svg"), ("girang", "nyala-girang.svg"), ("bingung", "nyala-bingung.svg")):
        a, b = bingkai([svg(gambar(rasa)), (AKAR / "design/logo" / berkas).read_text(encoding="utf-8")], 200)
        beda = sum(1 for v in ImageChops.difference(di_atas(a, "white"), di_atas(b, "white")).convert("L").tobytes() if v > 24)
        gagal += beda > 20
        print("OK   " if beda <= 20 else "BEDA ", rasa, f"{beda} piksel berbeda")
    for nama, (f, d, ulang) in GERAK.items():  # gerak berulang tidak boleh melompat di sambungannya
        if ulang and (loncat := [k for k, v in f(0, d).items() if isinstance(v, float) and abs(v - f(1, d)[k]) > .6]):
            gagal += 1
            print("SAMBUNGAN", nama, loncat)
    raise SystemExit(1 if gagal else 0)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="kerja", required=True)
    s.add_parser("daftar")
    s.add_parser("periksa")
    p = s.add_parser("lembar")
    p.add_argument("keluar")
    p.add_argument("--gerak", action="store_true")
    for nama in ("gambar", "gerak"):
        p = s.add_parser(nama)
        if nama == "gerak":
            p.add_argument("nama")
        p.add_argument("keluar")
        p.add_argument("--rasa")
        p.add_argument("--pakai", default="", help="dipisah koma")
        p.add_argument("--ukuran", type=int, default=256)
        p.add_argument("--gelap", action="store_true", help="toga muda, untuk latar gelap")
        p.add_argument("--latar", help="warna latar, bawaan transparan")
        p.add_argument("--fps", type=int, default=20)
        p.add_argument("--detik", type=float)
    o = a.parse_args()
    if o.kerja == "daftar":
        print("ekspresi:", ", ".join(RASA), "\nbenda:", ", ".join(PAKAI), "\ngerak:", ", ".join(f"{n} ({d} dtk{'' if u else ', sekali'})" for n, (_, d, u) in GERAK.items()))
    elif o.kerja == "periksa":
        periksa()
    elif o.kerja == "lembar":
        lembar(o.keluar, o.gerak)
    else:
        pakai = tuple(p for p in o.pakai.split(",") if p)
        if o.kerja == "gambar":
            hasil = svg(gambar(o.rasa or "senang", pakai, o.gelap))
            if o.keluar.endswith(".svg"):
                pathlib.Path(o.keluar).write_text(hasil, encoding="utf-8", newline="\n")
            else:
                x = bingkai([hasil], o.ukuran, 1)[0]
                (di_atas(x, o.latar) if o.latar else x).save(o.keluar)
            print(o.keluar)
        else:
            s, ulang = urutan(o.nama, o.fps, o.gelap, pakai, o.detik, o.rasa)
            simpan_gerak(bingkai(s, o.ukuran), o.keluar, o.fps, o.latar, ulang)


if __name__ == "__main__":
    main()
