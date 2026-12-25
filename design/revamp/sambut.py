"""Layar sambutan, masuk, dan daftar: laut malam dan Nyala yang bereaksi pada isian. Data di layar adalah contoh.

Gagasan: ruang di atas formulir adalah pemandangan, bukan ruang kosong. Tepi lembar isian berupa ombak terdekat, jadi
formulir terasa berada di depan laut yang sama. Nyala adalah satu-satunya sumber cahaya dan berpindah antarlayar.
"""

from dasar import IKON, VAR_TERANG, chips, ik, kolom, tbl, tulisan
from interaksi import LARUT, MORF, bendera, ke
from warna import FAJAR, MAWAR, NILA, PLUM, SUB, UNGU, langit
from warna import NAVY as MALAM

BIRU, NAVY, KUNING, MUDA, PUTIH = "#1f5fd1", "#0b2a66", "#ffb627", "#cfdfff", "#ffffff"
LAUT = ("oj", "ot")  # gradien ombak jauh dan ombak tengah
IKON["gembok"] = ("M5.500 10.500h13v9.500h-13Z", "M8 10.500V8a4 4 0 0 1 8 0v2.500M12 14.500v2")
IKON["surat"] = ("M3.500 5.500h17v13h-17Z", "M4 7l8 6 8-6")
IKON.setdefault("lihat", ("M3 12c2.500-4.500 5.500-6.500 9-6.500s6.500 2 9 6.500c-2.500 4.500-5.500 6.500-9 6.500S5.500 16.500 3 12Z", "M12 9.500a2.500 2.500 0 1 1 0 5 2.500 2.500 0 0 1 0-5Z"))


# ---------- Nyala ----------


def _mata(rasa):
    putih = "".join(f"<circle cx='{x}' cy='102' r='13' fill='{PUTIH}'/>" for x in (82, 118))
    if rasa in ("senang", "lirik"):
        dx, dy = (0, 0) if rasa == "senang" else (-4, 5)
        bola = "".join(f"<circle cx='{x + dx}' cy='{104 + dy}' r='7' fill='{NAVY}'/><circle cx='{x + 3 + dx}' cy='{101 + dy}' r='2.5' fill='{PUTIH}'/>" for x in (84, 116))
        return putih + bola + f"<path d='M90 122Q100 131 110 122' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>"
    if rasa == "tutup":  # kata sandi diketik: mata terpejam
        return f"<path d='M71 101Q82 112 93 101M107 101Q118 112 129 101' fill='none' stroke='{PUTIH}' stroke-width='5' stroke-linecap='round'/><path d='M94 125Q100 128 106 125' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>"
    if rasa == "girang":
        return f"<path d='M72 104Q82 92 92 104M108 104Q118 92 128 104' fill='none' stroke='{PUTIH}' stroke-width='5' stroke-linecap='round'/><path d='M87 118H113Q111 134 100 134T87 118Z' fill='{PUTIH}'/>"
    return putih + "".join(f"<circle cx='{x}' cy='99' r='6' fill='{NAVY}'/>" for x in (80, 116)) + f"<path d='M90 127Q96 121 101 126T112 126' fill='none' stroke='{PUTIH}' stroke-width='4' stroke-linecap='round'/>"


def nyala(w, rasa="senang", kacamata=False):
    """Topi berwarna muda karena latarnya selalu laut malam. Dosen memakai kacamata."""
    kc = f"<circle cx='82' cy='102' r='17' fill='none' stroke='{KUNING}' stroke-width='4'/><circle cx='118' cy='102' r='17' fill='none' stroke='{KUNING}' stroke-width='4'/><path d='M99 100Q100 98 101 100' fill='none' stroke='{KUNING}' stroke-width='4'/>" if kacamata else ""
    return (f"<svg width={w} height={w} viewBox='0 0 200 200'><circle cx='100' cy='164' r='30' fill='#ffe7b0'/>"
            f"<path d='M84 52Q78 26 62 22M116 52Q122 26 138 22' fill='none' stroke='#8f86f0' stroke-width='5' stroke-linecap='round'/><circle cx='62' cy='22' r='7' fill='{KUNING}'/><circle cx='138' cy='22' r='7' fill='{KUNING}'/>"
            f"<path d='M70 98C30 66 12 92 24 112C34 128 58 122 70 112Z' fill='url(#sayap)'/><path d='M130 98C170 66 188 92 176 112C166 128 142 122 130 112Z' fill='url(#sayap)'/><path d='M78 138Q100 190 122 138Z' fill='url(#lentera)'/>"
            f"<path d='M58 104C58 76 76 62 100 62S142 76 142 104C142 134 124 150 100 150S58 134 58 104Z' fill='url(#badan)'/>{_mata(rasa)}{kc}"
            f"<path d='M76 66V76Q100 66 124 76V66Z' fill='url(#topi)'/><path d='M100 34 148 54 100 72 52 54Z' fill='url(#topi)'/><path d='M142 57V82' fill='none' stroke='{KUNING}' stroke-width='4' stroke-linecap='round'/><circle cx='142' cy='86' r='6' fill='{KUNING}'/></svg>")


# ---------- Laut ----------


GRADIEN = ("<defs>" + "".join(f"<linearGradient id='{i}' x1='0' y1='0' x2='{x}' y2='{y}'><stop offset='0' stop-color='{a}'/><stop offset='1' stop-color='{b}'/></linearGradient>" for i, x, y, a, b in
           (("oj", 0, 1, PLUM, NILA), ("ot", 0, 1, UNGU, MALAM), ("badan", .7, 1, "#5f8dff", "#5a3fc0"), ("sayap", .4, 1, "#f1ecff", "#b9b1ff"), ("lentera", 0, 1, "#ffd36b", "#ff9a5c"), ("topi", 1, 1, "#dcd8ff", "#a79cf5"))) + "</defs>")


def ufuk(w, y, tinggi=46):
    """Cahaya pink tipis di atas permukaan air."""
    return "".join(f"<ellipse cx='{w * .62:.0f}' cy='{y}' rx='{w * k:.0f}' ry='{tinggi * k * 1.3:.0f}' fill='{FAJAR}' opacity='{o}'/>" for k, o in ((.62, .1), (.44, .13), (.27, .16)))


def ombak(w, y, tinggi, puncak, dasar, warna, geser=0.0):
    warna = f"url(#{warna})" if warna in LAUT else warna
    p, x = w / puncak, -w / puncak * geser
    d = f"M{x:.1f} {y}"
    while x < w:
        d += f"Q{x + p / 4:.1f} {y - tinggi} {x + p / 2:.1f} {y}Q{x + p * 3 / 4:.1f} {y + tinggi} {x + p:.1f} {y}"
        x += p
    return f"<path d='{d}V{dasar}H{-p * geser:.1f}Z' fill='{warna}'/>"


def adegan(w, h, cx, cy, r, tepi="var(--bg)", bintang=(), air=84):
    """Langit, cahaya Nyala, dua ombak, pantulan cahaya, dan ombak terdekat yang menjadi tepi lembar."""
    cahaya = "".join(f"<circle cx='{cx}' cy='{cy}' r='{r * k:.0f}' fill='{c}' opacity='{o}'/>" for k, c, o in ((1.75, "#ff9dbd", .08), (1.3, "#ffc48a", .11), (.85, "#ffdf9e", .16)))
    pantul = "".join(f"<rect x='{cx - p / 2:.0f}' y='{h - air + 22 + i * 11}' width='{p}' height='4' rx='2' fill='{KUNING}' opacity='{o}'/>" for i, (p, o) in enumerate(((96, .5), (58, .35), (28, .22))))
    titik = "".join(f"<circle cx='{x}' cy='{y}' r='{s}' fill='{SUB}' opacity='.55'/>" for x, y, s in bintang)
    dekat = ombak(w, h - 14, 9, 1.5, h + 2, tepi, .2) if tepi else ""
    return f"<svg class=laut style='background-image:{langit(round((h - air) / h * 100))}' width={w} height={h} viewBox='0 0 {w} {h}'>{GRADIEN}{titik}{ufuk(w, h - air)}{cahaya}{ombak(w, h - air, 9, 2.2, h, LAUT[0], .35)}{ombak(w, h - air + 28, 9, 1.8, h, LAUT[1], .7)}{pantul}{dekat}</svg>"


BINTANG = ((22, 262, 1.8), (318, 108, 1.6), (352, 196, 1.3), (30, 306, 1.4), (360, 318, 1.8), (232, 66, 1.3))


def tempat(isi, x, y, w=None, nama="", putar=0, kelas=""):
    return f"<div class='tpt {kelas}' {f'data-nama={chr(39)}{nama}{chr(39)} data-putar={putar}' if nama else ''} style='left:{x}px;top:{y}px;{f'width:{w}px' if w else ''}'>{isi}</div>"


def status():
    return "<div class='stat putih'><b>09.41</b><i></i></div>"


# ---------- Perkenalan: tiga adegan yang memperagakan ----------


def ubin(kode, nama, x, y, putar=0, w=112):
    return tempat(f"{bendera(kode, 26)}<b>{nama}</b>", x, y, w, f"Ubin {nama}", putar, "ubin")


def contoh_syarat(x, y, w=226):
    d = [("cek", "IPK 3,62", "minimal 3,25", ""), ("cek", "Semester 5", "batas 7", ""), ("kurang", "Skor IELTS", "belum ada", "kr")]
    return tempat("<small>Contoh pemeriksaan</small>" + "".join(f"<div class='prs {k}'>{ik(i, 18)}<b>{a}</b><small>{b}</small></div>" for i, a, b, k in d), x, y, w, "Kartu syarat", 0, "ktk")


def contoh_tenggat(x, y, w=262):
    hari = "".join(f"<div class='{'kini' if t == 18 else ''}'><small>{h}</small><b>{t}</b></div>" for h, t in zip("SSRKJSM", range(14, 21), strict=True))
    return (tempat(f"<div class=mgg>{hari}</div>", x, y, w, "Pekan", 0, "ktk")
            + tempat(f"{ik('jam', 20)}<div class=isi><b>Tutup 3 hari lagi</b><small>Transkrip belum diunggah</small></div>", x + 26, y + 92, w - 6, "Pengingat", 0, "ktk pgt"))


PERKENALAN = [
    ("Beasiswa resmi dari banyak negara", "Nyala memantau laman penyelenggara, jadi kamu tidak perlu membukanya satu per satu."),
    ("Jelas kenapa sesuai untukmu", "Setiap syarat diperiksa dengan profilmu. Yang masih kurang juga ditunjukkan."),
    ("Ingat tenggat sebelum terlewat", "Simpan beasiswa, lalu SMART mengingatkan berkas dan batas waktunya."),
]


def peraga(i, x=0, y=0):
    if i == 0:
        return (tempat(nyala(168, "senang"), x + 111, y + 200, 168, "Nyala") + ubin("jp", "Jepang", x + 26, y + 150, -5) + ubin("fr", "Prancis", x + 238, y + 128, 5)
                + ubin("de", "Jerman", x + 262, y + 268, -4) + ubin("id", "Indonesia", x + 10, y + 286, 4, 124))
    if i == 1:
        return contoh_syarat(x + 28, y + 138) + tempat(nyala(150, "lirik"), x + 222, y + 243, 150, "Nyala")
    return contoh_tenggat(x + 98, y + 132) + tempat(nyala(150, "girang"), x + 14, y + 255, 150, "Nyala")


def mulai(i):
    def f():
        judul, ket = PERKENALAN[i]
        cx, cy = ((195, 338), (297, 366), (89, 378))[i]
        ujung = f"Mulai {i + 2}" if i < 2 else "Daftar: peran"
        titik = "<div class=ttk>" + "".join(f"<i class='{'on' if n == i else ''}'></i>" for n in range(3)) + "</div>"
        lewati = "" if i == 2 else ke("Lewati", "Daftar: peran", LARUT, "position:absolute;right:24px;top:58px;color:#fff;font-weight:600;font-size:14px")
        return (status() + adegan(390, 548, cx, cy, 92, bintang=BINTANG) + tempat(tulisan(104, PUTIH), 24, 54) + lewati + peraga(i)
                + f"<div class=bwh><h1>{judul}</h1><p>{ket}</p>{titik}{ke(tbl('Buat akun' if i == 2 else 'Lanjut', None, '', True), ujung, MORF)}<div style='height:10px'></div>{ke(tbl('Saya sudah punya akun', None, 'dua', True), 'Masuk', MORF)}</div>")
    return f


# ---------- Masuk dan daftar di HP ----------


def layar_auth(judul, ket, tinggi, tokoh, isi, w=200, kiri=95, balik=None):
    kepala = tempat(f"{tulisan(92, PUTIH)}<h1>{judul}</h1><p>{ket}</p>", 24, 54, 300, "", 0, "jdl")
    mundur = ke(ik("balik", 20), balik, MORF, "position:absolute;right:24px;top:54px;color:#fff") if balik else ""
    return (status() + adegan(390, tinggi, kiri + w / 2, tinggi - 62 - w * .42, w * .56, bintang=BINTANG[:5]) + kepala + mundur
            + tempat(tokoh, kiri, tinggi - 52 - w, w, "Nyala") + f"<div class=lbr3 style='top:{tinggi}px'>{isi}</div>")


def ajakan(tanya, aksi, tujuan):
    return ke(f"{tanya} <u class=tautan>{aksi}</u>", tujuan, LARUT, "text-align:center;margin-top:18px;font-size:13px")


def galat(teks):
    return f"<div class=galat>{ik('kurang', 18)}<span>{teks}</span></div>"


def sandi(isi="Kata sandimu", petunjuk=True, fokus=False):
    return f"<div class='kol {'fks' if fokus else ''}'><small>Kata sandi</small><div>{ik('gembok', 18)}<span class='isi {'ph' if petunjuk else ''}'>{isi}</span>{ik('lihat', 20)}</div></div>"


def masuk(keadaan="biasa"):
    rasa, isi = {"biasa": ("senang", kolom("Email", "nama@kampus.ac.id", "surat", True) + sandi()),
                 "email": ("lirik", kolom("Email", "adam@kampus.ac", "surat").replace("class=kol", "class='kol fks'") + sandi()),
                 "sandi": ("tutup", kolom("Email", "adam@kampus.ac.id", "surat") + sandi("••••••••", False, True)),
                 "galat": ("bingung", kolom("Email", "adam@kampus.ac.id", "surat") + sandi("••••••••", False) + galat("Email atau kata sandi salah."))}[keadaan]
    tuju = {"biasa": "Masuk: email", "email": "Masuk: sandi", "sandi": "Beranda", "galat": "Masuk: email"}[keadaan]
    return lambda: layar_auth("Halo lagi!", "Masuk untuk melihat tenggat dan rekomendasimu.", 474 if keadaan == "galat" else 530, nyala(208 if keadaan != "galat" else 176, rasa),
                              ke(isi, tuju, LARUT) + "<div style='height:8px'></div>" + ke(tbl("Masuk", None, "", True), "Beranda", LARUT) + ajakan("Belum punya akun?", "Daftar Akun Baru", "Daftar: peran"),
                              208 if keadaan != "galat" else 176, 91 if keadaan != "galat" else 107)


def peran(ikon, judul, ket, on, tujuan):
    return ke(f"<i>{ik(ikon, 26)}</i><b>{judul}</b><small>{ket}</small>{ik('cek', 18) if on else ''}", tujuan, MORF).replace("<div ", f"<div class='prn {'pilih' if on else ''}' ", 1)


def tahap(n):
    return "<div class=thp>" + "".join(f"<i class='{'on' if i < n else ''}'></i>" for i in range(2)) + "</div>"


def daftar_peran(dosen=False):
    return lambda: layar_auth("Kenalan dulu", "Langkah 1 dari 2: siapa kamu?", 528, nyala(208, "girang" if not dosen else "senang", dosen),
                              tahap(1) + "<div class=prns>" + peran("toga", "Mahasiswa atau umum", "S1 sampai S3", not dosen, "Daftar: peran") + peran("gedung", "Dosen", "Studi lanjut dan riset", dosen, "Daftar: peran dosen") + "</div>"
                              + ke(tbl("Lanjut", None, "", True), "Daftar: akun", MORF) + ajakan("Sudah punya akun?", "Masuk", "Masuk"), 208, 91)


def daftar_akun(salah=False):
    isi = kolom("Nama lengkap", "Sesuai KTP atau KTM", "orang", True) + kolom("Email", "nama@kampus.ac.id", "surat", True) + sandi("Minimal 8 karakter")
    return lambda: layar_auth("Hampir selesai", "Langkah 2 dari 2: buat akunmu.", 366 if salah else 424, nyala(132 if salah else 156, "bingung" if salah else "senang"),
                              tahap(2) + isi + (galat("Email ini sudah terdaftar. Silakan masuk.") if salah else "") + ke(tbl("Buat akun", None, "", True), "Sesudah mendaftar", LARUT) + ajakan("Sudah punya akun?", "Masuk", "Masuk"),
                              132 if salah else 156, 234 if salah else 214, "Daftar: peran")


# ---------- Web ----------

BINTANG_W = ((90, 300, 2), (540, 120, 2), (520, 330, 1.6), (56, 470, 1.6), (560, 480, 2), (420, 64, 1.5))


def panel(judul, ket, tokoh, w=300, tambahan="", cx=300, cy=512):
    return (f"<div class=pnl>{adegan(600, 800, cx, cy, 170, None, BINTANG_W, 158)}" + tempat(tulisan(140, PUTIH), 56, 48) + tempat(f"<h1>{judul}</h1><p>{ket}</p>", 56, 128, 470, "", 0, "jdl")
            + (tambahan or tempat(tokoh, 300 - w / 2, 366, w, "Nyala")) + tempat("Rekomendasi membantu memilih, bukan jaminan diterima.", 56, 758, 480, "", 0, "kcl") + "</div>")


def w_masuk(keadaan="biasa"):
    rasa = {"biasa": "senang", "sandi": "tutup", "galat": "bingung"}[keadaan]
    isi = kolom("Email", "nama@kampus.ac.id" if keadaan == "biasa" else "adam@kampus.ac.id", "surat", keadaan == "biasa") + (sandi() if keadaan == "biasa" else sandi("••••••••", False, keadaan == "sandi"))
    return lambda: (panel("Halo lagi!", "Masuk untuk melihat tenggat dan rekomendasimu.", nyala(300, rasa))
                    + f"<div class=frm style='top:{214 if keadaan == 'galat' else 236}px'><h1>Masuk</h1><small>Gunakan email yang kamu daftarkan.</small><div style='height:24px'></div>{ke(isi, 'Masuk: sandi', LARUT)}"
                    + (galat("Email atau kata sandi salah.") if keadaan == "galat" else "") + ke(tbl("Masuk", None, "", True), "Beranda", LARUT) + ajakan("Belum punya akun?", "Daftar", "Daftar") + "</div>")


def w_daftar(dosen=False):
    judul, ket = PERKENALAN[1]
    atas = contoh_syarat(56, 330, 262) + tempat(nyala(256, "girang" if not dosen else "senang", dosen), 304, 402, 270, "Nyala")
    titik = tempat("<div class=ttk>" + "".join(f"<i class='{'on' if n == 1 else ''}'></i>" for n in range(3)) + "</div>", 56, 712)
    return lambda: (panel(judul, ket, "", 300, atas + titik, 432, 530)
                    + "<div class=frm style='top:56px'><h1>Buat akun</h1><small>Pilih peranmu, lalu isi data masuk.</small><div style='height:18px'></div><div class=prns>"
                    + peran("toga", "Mahasiswa atau umum", "S1 sampai S3", not dosen, "Daftar") + peran("gedung", "Dosen", "Studi lanjut dan riset", dosen, "Daftar: dosen") + "</div>"
                    + kolom("Nama lengkap", "Sesuai KTP atau KTM", "orang", True) + kolom("Email", "nama@kampus.ac.id", "surat", True) + sandi("Minimal 8 karakter") + sandi("Ketik sekali lagi").replace("<small>Kata sandi", "<small>Ulangi kata sandi")
                    + ke(tbl("Buat akun", None, "", True), "Sesudah mendaftar", LARUT) + ajakan("Sudah punya akun?", "Masuk", "Masuk") + "</div>")


HP = [("Masuk", "Mulai 1", mulai(0)), ("Masuk", "Mulai 2", mulai(1)), ("Masuk", "Mulai 3", mulai(2)), ("Masuk", "Masuk", masuk()), ("Masuk", "Masuk: email", masuk("email")), ("Masuk", "Masuk: sandi", masuk("sandi")),
      ("Masuk", "Masuk: galat", masuk("galat")), ("Masuk", "Daftar: peran", daftar_peran()), ("Masuk", "Daftar: peran dosen", daftar_peran(True)), ("Masuk", "Daftar: akun", daftar_akun()), ("Masuk", "Daftar: galat", daftar_akun(True))]
WEB = [("Masuk", "Masuk", w_masuk()), ("Masuk", "Masuk: sandi", w_masuk("sandi")), ("Masuk", "Masuk: galat", w_masuk("galat")), ("Masuk", "Daftar", w_daftar()), ("Masuk", "Daftar: dosen", w_daftar(True))]
NAMA = {n for _, n, _ in HP} | {"Mulai", "Pembuka"}

ALUR = ("Kenalan, masuk, dan daftar", "Layar awal memperagakan manfaat. Nyala melirik saat email diketik, memejam saat kata sandi diketik, bingung saat galat, dan berkacamata untuk dosen",
        [("Layar pembuka", "Aplikasi dibuka"), ("Mulai 1", "Geser atau tekan Lanjut"), ("Mulai 2", "Syarat tercentang satu per satu"), ("Mulai 3", "Tekan Buat akun"), ("Daftar: peran", "Pilih peran"), ("Daftar: peran dosen", "Nyala berkacamata"),
         ("Daftar: akun", "Isi data, tekan Buat akun"), ("Daftar: galat", "Bila email sudah terpakai, tekan Masuk"), ("Masuk", "Ketuk kolom email"), ("Masuk: email", "Nyala melirik ke tulisan"), ("Masuk: sandi", "Nyala memejamkan mata"), ("Masuk: galat", "Bila salah, ulangi"), ("Beranda", "Berhasil masuk")],
        [("Layar pembuka", "Situs dibuka"), ("Daftar", "Pilih peran, isi data"), ("Daftar: dosen", "Nyala berkacamata"), ("Masuk", "Isi email"), ("Masuk: sandi", "Nyala memejamkan mata"), ("Masuk: galat", "Bila salah, ulangi"), ("Beranda", "Berhasil masuk")])

CSS = """
.laut{position:absolute;left:0;top:0;background-color:var(--a4)}.stat.putih{color:#fff;z-index:2}.stat.putih i{background:#fff}.tpt{position:absolute}
.jdl h1{color:#fff;font-size:30px;line-height:36px;margin:16px 0 6px}.jdl p{color:#d5d6ff;font-size:14px;margin:0;max-width:270px}.kcl{color:#d5d6ff;font-size:13px}
.ubin{display:flex;gap:9px;align-items:center;background:#fff;color:#151a4a;border-radius:14px;height:44px;padding:0 12px;font-size:13px}
.ktk{background:#fff;color:#151a4a;border-radius:20px;padding:14px}.ktk small{color:#5d608a;font-size:12px}.prs{display:flex;gap:9px;align-items:center;margin-top:10px;font-size:14px;color:#178a55}.prs b{color:#151a4a;font-size:14px}.prs small{margin-left:auto}.prs.kr{color:#b36b00}
.mgg{display:flex;gap:4px}.mgg>div{flex:1;text-align:center;padding:6px 0;border-radius:11px}.mgg small{display:block}.mgg b{font-size:14px}.mgg .kini{background:#ffb627}.mgg .kini small{color:#2a1c00}
.pgt{display:flex;gap:11px;align-items:center;background:#ffb627;color:#2a1c00}.pgt b{display:block;font-size:14px}.pgt small{color:#4a3500}
.bwh{position:absolute;left:24px;right:24px;bottom:26px}.bwh h1{font-size:25px;line-height:31px;margin:0 0 8px}.bwh p{color:var(--sub);font-size:14px;line-height:21px;margin:0;height:42px}
.ttk{display:flex;gap:7px;margin:18px 0 16px}.ttk i{width:8px;height:8px;border-radius:4px;background:var(--line)}.ttk i.on{width:26px;background:var(--pri);background-image:var(--tombol)}.pnl .ttk i{background:#6a5cc0}.pnl .ttk i.on{background:#ffb627}
.lbr3{position:absolute;left:0;right:0;bottom:0;padding:8px 24px 0;background:var(--bg)}.fks>div{border:2px solid var(--pri)!important}
.thp{display:flex;gap:6px;margin:0 0 16px}.thp i{flex:1;height:5px;border-radius:3px;background:var(--line)}.thp i.on{background:var(--pri);background-image:var(--tombol)}
.prns{display:flex;gap:12px;margin-bottom:16px}.prn{flex:1;position:relative;background:var(--card);border:2px solid var(--line);border-radius:18px;padding:14px}.prn i{display:block;color:var(--pri);margin-bottom:8px}.prn b{display:block;font-size:14px;line-height:19px}.prn small{display:block;margin-top:3px}.prn.pilih{border-color:var(--pri);background:var(--a3)}.prn>svg{position:absolute;right:12px;top:14px;color:var(--pri)}
.galat+div{margin-top:12px}
.pnl{position:absolute;left:0;top:0;width:600px;height:800px;overflow:hidden;background:var(--a4)}.pnl .jdl h1{font-size:40px;line-height:46px;margin:0 0 12px}.pnl .jdl p{font-size:16px;line-height:25px;max-width:420px}
.frm{position:absolute;left:740px;width:400px}.frm>h1{font-size:30px;margin:0 0 4px}
"""
