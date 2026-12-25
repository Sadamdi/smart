"""Beranda semua peran, Jelajah dengan bola dunia, Asisten, dan detail lengkap.

Gagasan: laut malam dan Nyala dari layar masuk ikut ke dalam aplikasi. Setiap halaman utama dibuka oleh pemandangan yang
sama, lalu lembar isi menutupinya. Data di layar adalah contoh."""

import math

import interaksi
import web
from bola import PUSAT, _D, _jalur, titik
from dasar import B, DN, IKON, bulatik, ik, lg, mini, tbl
from interaksi import LARUT, MORF, NAIK, bendera, ke, profil_ku
from mobil import nav
from sambut import BINTANG, GRADIEN, KUNING, LAUT, SUB, nyala, ombak, status, tempat, ufuk
from warna import GELAP, KARTU, UNGU, gr, langit
from warna import NAVY as NAVY_L

JUDUL = "Temukan beasiswa yang cocok untukmu"
NAVY = "#14206a"
IKON.update({"naik": ("", "M4 16l5.500-5.500 4 4L20 8M14.500 8H20v5.500"), "turun": ("", "m6 9.500 6 6 6-6"), "stop": ("M7 7h10v10H7Z", ""), "klip": ("", "M19 11.500 12 18.500a4.500 4.500 0 0 1-6.500-6.500l7.500-7.500a3 3 0 0 1 4.300 4.300L10 16")})


def laut_hero(w, h, cx, cy, r, bintang=BINTANG, air=74):
    """Laut di belakang hero: cahaya Nyala, dua ombak, pantulan. Lembar isi menutup bagian bawahnya."""
    cahaya = "".join(f"<circle cx='{cx}' cy='{cy}' r='{r * k:.0f}' fill='{c}' opacity='{o}'/>" for k, c, o in ((1.75, "#ff9dbd", .08), (1.3, "#ffc48a", .11), (.85, "#ffdf9e", .16)))
    pantul = "".join(f"<rect x='{cx - p / 2:.0f}' y='{h - air + 20 + i * 11}' width='{p}' height='4' rx='2' fill='{KUNING}' opacity='{o}'/>" for i, (p, o) in enumerate(((90, .5), (54, .35))))
    titik_ = "".join(f"<circle cx='{x}' cy='{y}' r='{s}' fill='{SUB}' opacity='.55'/>" for x, y, s in bintang)
    return f"<svg class=laut style='background-image:{langit(round((h - air) / h * 100))}' width={w} height={h} viewBox='0 0 {w} {h}'>{GRADIEN}{titik_}{ufuk(w, h - air)}{cahaya}{ombak(w, h - air, 9, 2.2, h, LAUT[0], .35)}{ombak(w, h - air + 26, 8, 1.8, h, LAUT[1], .7)}{pantul}</svg>"


def pil(d, aktif=0):
    return "<div class=pil3>" + "".join(f"<span class='{'on' if i == aktif else ''}'>{ik(n, 16)}<b>{v}</b> {t}</span>" for i, (n, v, t) in enumerate(d)) + "</div>"


def pintas(d):
    urut = [*KARTU.values()]
    return "<div class=pnt>" + "".join(ke(f"{(f'<i class=avk>{t2}</i>' if n == 'ava' else f'<i style={chr(34)}background-image:{urut[i % 3]}{chr(34)}>{ik(n, 16)}</i>')}<span>{t}</span>", tuju, MORF).replace("<div ", "<div class=pntk ", 1) for i, (n, t, tuju, t2) in enumerate(d)) + "</div>"


def cincin(ada, dari, s=52):
    """Tombol buka dengan cincin syarat: bagian emas adalah syarat yang sudah terpenuhi."""
    r = s / 2 - 3
    return (f"<span class=cnc style='width:{s}px;height:{s}px'><svg width={s} height={s} viewBox='0 0 {s} {s}'><circle cx='{s / 2}' cy='{s / 2}' r='{r}' fill='none' stroke='#ffffff' stroke-opacity='.35' stroke-width='3'/>"
            f"<path d='{_busur(s / 2, r, ada / dari)}' fill='none' stroke='{KUNING}' stroke-width='3' stroke-linecap='round'/></svg><i>{ik('panah', 20)}</i></span>")


def _busur(c, r, bagian):
    a = -math.pi / 2 + 2 * math.pi * min(bagian, .999)
    return f"M{c} {c - r}A{r} {r} 0 {int(bagian > .5)} 1 {c + r * math.cos(a):.1f} {c + r * math.sin(a):.1f}"


def besar(b, warna="malam", lebar=None):
    ekor = "<svg class=arus width=220 height=130 viewBox='0 0 220 130'><circle cx='196' cy='112' r='96' fill='#ffffff' opacity='.06'/><circle cx='196' cy='112' r='62' fill='#ffffff' opacity='.07'/><path d='M10 116Q50 88 90 116T170 116T250 116' fill='none' stroke='#ffffff' stroke-width='10' stroke-linecap='round' opacity='.1'/></svg>"
    isi = (f"{ekor}<div class=bsa><span class=lgk>{lg(b, 34)}</span><div class=isi><small>{b[2]}</small></div><span class=bsi>{ik('simpan', 18)}</span></div><h2>{b[1]}</h2>"
           f"<div class=bsb><div class=isi><span class=tgp>{ik('jam', 14)} {b[3]} hari lagi</span><small>{b[4]} dari {b[5]} syarat terpenuhi</small></div>{cincin(b[4], b[5])}</div>")
    return ke(isi, "Detail", MORF, f"width:{lebar}px" if lebar else "").replace("<div ", f"<div class='bsr glp' style='background-image:{KARTU[warna]}' ", 1)


def kepala_hero(judul, ket, tokoh, w=390, h=352, inisial="AD"):
    return (status() + laut_hero(w, h, 306, 180, 88) + tempat(tokoh, 226, 100, 160, "Nyala")
            + f"<div class=hrb>{ke(ik('cari', 20), 'Cari', MORF)}{ke(ik('lonceng', 20), 'Notifikasi', LARUT)}{profil_ku(inisial)}</div>" + tempat(f"<h1>{judul}</h1><p>{ket}</p>", 24, 104, 212, "", 0, "hrj"))


PINTAS = [("toga", "Jelajah", "Jelajah", ""), ("dunia", "Luar negeri", "Jelajah luar negeri", ""), ("simpan", "Tersimpan", "Tersimpan", ""), ("jam", "Tenggat", "Kalender", "")]


def wadah(judul, ket, tokoh, angka, chip, isi, aktif=None):
    inisial = chip[0][3] if chip[0][0] == "ava" else "AD"  # akun ada di kanan atas, bukan di pintasan
    chip = [c for c in chip if c[0] != "ava"]
    return kepala_hero(judul, ket, tokoh, inisial=inisial) + tempat(pil(angka), 20, 268) + f"<div class=lmb style='top:326px'>{pintas(chip)}{isi}</div>" + (nav(aktif) if aktif is not None else "")


def beranda(dosen=False):
    isi = "<div class=jd><b>Pilihan utama</b><div class=dl><span class=on>Dalam</span><span>Luar</span></div></div>" + besar(DN[0]) + besar(DN[1], "senja")
    chip = [("ava", "Akun", "Akun", "BS" if dosen else "AD"), *PINTAS]
    return wadah(JUDUL, "Lihat satu per satu beserta alasannya.", nyala(160, "girang" if not dosen else "senang", dosen), [("cek", 15, "Memenuhi"), ("naik", 80, "Hampir"), ("gembok", 41, "Belum")], chip, isi, 0)


def beranda_gulir():
    """Beranda setelah digulir: kepala mengecil, tombol tetap di kanan."""
    return ("<div class=kcl2>" + status() + f"<b>Pilihan utama</b><div class=hrb>{ik('cari', 20)}{ik('lonceng', 20)}{profil_ku()}</div></div><div style='height:66px'></div>" + besar(DN[1], "senja")
            + "<div class=jd><b>Tenggat terdekat</b><a>Semua</a></div>" + "".join(interaksi.web_baris(b) for b in B[:3]) + "<div class=jd><b>Tersimpan</b><a>Semua</a></div>" + interaksi.web_baris(B[3]) + nav(0))


def instansi():
    isi = ("<div class=jd><b>Perlu dilengkapi</b><a>38 dosen</a></div>" + mini("Jenjang target belum diisi", "21 dosen", bulatik("toga", "er")) + mini("NIDN belum diisi", "17 dosen", bulatik("kurang", "er"))
           + "<div class=jd><b>Jabatan fungsional</b></div><div class=kartu>" + "".join(f"<div style='margin-bottom:8px'><small>{t}, {n}</small><div class=prog><i style='width:{p}%'></i></div></div>" for t, n, p in [("Lektor", 42, 70), ("Asisten Ahli", 31, 52), ("Lektor Kepala", 12, 20)]) + "</div>")
    return wadah("Data dosen kampusmu, satu tempat", "Pantau siapa yang siap studi lanjut.", nyala(160, "senang", True), [("orang", 89, "Dosen"), ("cek", 51, "Lengkap"), ("toga", 37, "Target S3")],
                 [("ava", "Akun", "Akun", "AK"), ("orang", "Data dosen", "Data dosen", ""), ("unggah", "Unggah massal", "Unggah: pilih berkas", ""), ("tambah", "Tambah dosen", "Tambah dosen", "")], isi)


def admin():
    isi = ("<div class=jd><b>Perlu tindakan</b></div>" + "".join(mini(j, k, bulatik(n, c)) for n, c, j, k in [("cek", "er", "Antrean validasi", "12 perlu diperiksa"), ("dunia", "er", "Sumber pantauan", "3 gagal dipantau"), ("orang", "", "Pengajuan peran", "2 menunggu"), ("grafik", "", "Laporan sistem", "Ringkasan harian")]))
    return wadah("Jaga data beasiswa tetap akurat", "12 menunggu diperiksa hari ini.", nyala(160, "lirik"), [("cek", 584, "Terbit"), ("jam", 12, "Antre"), ("orang", 64, "Pengguna")],
                 [("ava", "Akun", "Akun", "AS"), ("cek", "Antrean", "Antrean admin", ""), ("dunia", "Sumber", "Sumber admin", ""), ("orang", "Pengajuan", "Pengajuan admin", "")], isi)


# ---------- Jelajah: bola dunia lebih dulu ----------

BENTUK = _D["bentuk"]
NEG = [("jp", 25), ("cn", 15), ("au", 29), ("in", 4), ("th", 9), ("id", 143)]
LUAR = [("se", 16), ("es", 9), ("tr", 14), ("it", 11), ("de", 27), ("gb", 38)]
PROV = [(106.8, -6.2, 71, "DKI Jakarta"), (110.2, -7.3, 18, "Jawa Tengah dan DIY"), (113.4, -7.9, 21, "Jawa Timur"), (115.6, -9.2, 4, "Bali"), (113.6, -1.4, 3, "Kalimantan Tengah"), (117.2, .8, 4, "Kalimantan Timur"), (120, -4.2, 3, "Sulawesi Selatan"), (123, .8, 2, "Gorontalo"), (98.8, 2.6, 2, "Sumatera Utara")]


def bola(w, h, cx, cy, r, lon, lat, pin, sorot="", berdata=()):
    j = {"": "", "ada": "", "sorot": ""}
    for k, p in BENTUK.items():
        j["sorot" if k == sorot else "ada" if k in berdata else ""] += "".join(_jalur(q, lon, lat, r, 0) for q in p)
    g = f"<g transform='translate({cx} {cy})'>" + "".join(f"<circle cx='0' cy='0' r='{r + a}' fill='#ff9dbd' opacity='{o}'/>" for a, o in ((26, .1), (12, .15)))
    g += f"<circle cx='0' cy='0' r='{r}' fill='url(#ot)'/><path d='{j['']}' fill='#6a62c6'/><path d='{j['ada']}' fill='#cdc6ff'/>" + (f"<path d='{j['sorot']}' fill='{KUNING}'/>" if j["sorot"] else "") + "</g>"
    letak = []
    for lo, la, teks, kelas in pin:
        x, y, z = titik(lo, la, lon, lat)
        if z > .1:
            letak.append([cx + x * r, cy - y * r, teks, kelas])
    for _ in range(40):  # label yang berdempetan saling menjauh sampai terbaca
        for i, a in enumerate(letak):
            for b in letak[i + 1:]:
                dx, dy = b[0] - a[0], b[1] - a[1]
                if abs(dx) < 38 and abs(dy) < 29:
                    g_y = (29 - abs(dy)) / 2 * (1 if dy >= 0 else -1)
                    a[1], b[1] = a[1] - g_y / 2, b[1] + g_y / 2
                    a[0], b[0] = a[0] - (1 if dx >= 0 else -1), b[0] + (1 if dx >= 0 else -1)
    p = "".join(f"<b class='pnb {kelas}' style='left:{x - 17:.0f}px;top:{y - 13:.0f}px'>{teks}</b>" for x, y, teks, kelas in letak)
    st = "".join(f"<circle cx='{x}' cy='{y}' r='{s}' fill='{SUB}' opacity='.55'/>" for x, y, s in ((30, 180, 1.8), (358, 168, 1.6), (24, 420, 1.4), (366, 402, 1.8)))
    return f"<svg class=laut style='background-image:{gr(180, (GELAP, 0), (NAVY_L, 45), (UNGU, 100))}' width={w} height={h} viewBox='0 0 {w} {h}'>{GRADIEN}{st}{g}</svg>{p}"


def lingkup(i):
    d = [("Semua", 584, "Jelajah"), ("Dalam negeri", 143, "Jelajah: dalam negeri"), ("Luar negeri", 441, "Jelajah luar negeri")]
    return "<div class=lgk3>" + "".join(ke(f"<b>{t}</b><small>{n}</small>", tuju, MORF).replace("<div ", f"<div class='{'on' if k == i else ''}' ", 1) for k, (t, n, tuju) in enumerate(d)) + "</div>"


def _pin(d, sorot=None):
    return [(*[v / 10 for v in PUSAT[k]], n, "ems" if k == sorot else "") for k, n in d]


def _kepala_j():
    return status() + tempat("<h1>Jelajah</h1>", 24, 54, 240, "", 0, "hrj") + f"<div class=hrb>{ke(ik('cari', 20), 'Cari', MORF)}{ik('saring', 20)}{profil_ku()}</div>"


def tempat_chip(d, tuju):
    return "<div class=pnt>" + "".join(ke(f"{depan}<span>{t}</span><small>{n}</small>", tuju if i == 0 else "Jelajah", MORF).replace("<div ", "<div class=pntk ", 1) for i, (depan, t, n) in enumerate(d)) + "</div>"


def jelajah(jenis=0):
    globe = {0: lambda: bola(390, 540, 195, 312, 142, 112, 8, _pin(NEG, "id"), "id", [k for k, _ in NEG]),
             1: lambda: bola(390, 540, 195, 312, 470, 112.5, -2.5, [(a, b, n, "ems" if n == 21 else "") for a, b, n, _ in PROV], "", ["id"]),
             2: lambda: bola(390, 540, 195, 312, 270, 12, 46, _pin(LUAR, "gb"), "gb", [k for k, _ in LUAR])}[jenis]()
    judul, ket, chip = [("584 beasiswa", "Indonesia dan 34 negara lain", [(bendera("id", 26), "Indonesia", 143), (bendera("us", 26), "Amerika Serikat", 39), (bendera("gb", 26), "Inggris", 38)]),
                        ("143 beasiswa dalam negeri", "Menurut kantor penyelenggaranya", [(ik("gedung", 18), "DKI Jakarta", 71), (ik("gedung", 18), "Jawa Timur", 21), (ik("gedung", 18), "Jawa Barat", 12)]),
                        ("441 beasiswa luar negeri", "34 negara tujuan", [(bendera("us", 26), "Amerika Serikat", 39), (bendera("gb", 26), "Inggris", 38), (bendera("au", 26), "Australia", 29)])][jenis]
    tuju = ["Jelajah: dalam negeri", "Jelajah: Jawa Timur", "Jelajah: Jepang"][jenis]
    return (globe + _kepala_j() + tempat(lingkup(jenis), 20, 104, 350)
            + f"<div class=lmb style='top:500px'><i class=gag></i><div class=jd style='margin:0 0 10px'><div><b>{judul}</b><small>{ket}</small></div>{ke(ik('daftar', 20), 'Pilih negara', NAIK, 'color:var(--pri)')}</div>{tempat_chip(chip, tuju)}{''.join(interaksi.web_baris(b) for b in ([B[1], interaksi.JP[0]] if jenis == 2 else [B[0], B[2]]))}</div>" + nav(2))


def jelajah_prov():
    return (bola(390, 350, 195, 215, 1900, 112.9, -7.4, [(112.6, -7.3, 21, "ems")], "", ["id"]) + _kepala_j()
            + f"<div class=lmb style='top:300px'><i class=gag></i><div class=terpilih style='margin:0 0 12px'>{bulatik('gedung')}<div class=isi><b>Jawa Timur</b><small>21 beasiswa, 3 segera tutup</small></div>{ke(ik('tutup', 20), 'Jelajah: dalam negeri', LARUT)}</div>"
            + "<div class=pnt><div class='pntk on'><span>Semua jenjang</span></div><div class=pntk><span>S1</span></div><div class=pntk><span>S2</span></div><div class=pntk><span>S3</span></div></div>" + "".join(interaksi.web_baris(b) for b in B) + "</div>" + nav(2))


# ---------- Asisten ----------


def _kepala_a(judul="Asisten", tuju="Daftar percakapan"):
    sumber = ke(ik("bintang", 13) + "<span>Otomatis</span>" + ik("turun", 13), "Pengaturan Asisten", NAIK)
    return f"<div class=ksa>{ke(ik('daftar', 20), tuju, LARUT)}<div class=isi><b>{judul}</b>{sumber}</div>{ke(ik('tambah', 20), 'Asisten: mulai', LARUT)}{ke(ik('titik', 20), 'Menu titik tiga', NAIK)}{profil_ku()}</div>"


def tulis(isi="Tulis pertanyaanmu", kirim="kirim", fokus=False):
    return f"<div class=tls><span class=lmp>{ik('klip', 20)}</span><span class='isi {'' if fokus else 'ph'}'>{isi}</span><i>{ik(kirim, 20)}</i></div><small class=pgk>Jawaban AI bisa keliru. Periksa laman resminya.</small>"


SARAN = [("bintang", "Beasiswa apa yang cocok untuk saya?"), ("jam", "Tenggat paling dekat minggu ini"), ("berkas", "Syarat lengkap Split-Site Masters Program (SSMP) di Inggris"), ("grafik", "Cara menaikkan peluang lolos")]


def saran(d, judul=""):
    return (f"<small class=srj>{judul}</small>" if judul else "") + "<div class=srn>" + "".join(ke(f"{ik(n, 18)}<span class=isi>{t}</span>{ik('panah', 16)}", "Asisten: menjawab", LARUT) for n, t in d) + "</div>"


def asisten_mulai():
    return (laut_hero(390, 372, 195, 214, 92) + status() + f"<div class=atl>{_kepala_a()}</div>" + tempat(nyala(178, "senang"), 106, 124, 178, "Nyala")
            + f"<div class=lmb style='top:342px'><h1 style='margin:2px 0 4px'>Mau tanya apa?</h1><p class=ket style='margin:0 0 14px'>Nyala menjawab dari data beasiswa di SMART.</p>{saran(SARAN)}"
            + ke(f"{ik('obrol', 18)}<span class=isi>Lanjutkan: Beasiswa Jepang</span>", "Asisten", LARUT).replace("<div ", "<div class=ljt ", 1) + "</div>" + tulis() + nav(4))


def _aku(t):
    return f"<div class=aku2>{t}</div>"


def _jawab(rasa, isi):
    return f"<div class=jwb><span>{nyala(38, rasa)}</span><div class=isi>{isi}</div></div>"


def asisten_menjawab():
    return ("<div class=atp>" + _kepala_a("Syarat SSMP") + "</div>" + _aku("Syarat lengkap Split-Site Masters Program (SSMP) di Inggris") + _jawab("lirik", "<b>Membaca data beasiswa</b><div class=ttk3><i></i><i></i><i></i></div>") + tulis("Tulis pertanyaanmu", "stop") + nav(4))


def _rujuk(b):
    return ke(f"{lg(b, 34)}<div class=isi><b>{b[1]}</b><small>{b[2]}</small></div>{ik('panah', 16)}", "Detail").replace("<div ", "<div class=rjk ", 1)


def asisten():
    isi = ("<p>Ada <b>2 beasiswa</b> dengan tenggat kurang dari 10 hari:</p><p>1. Beasiswa Unggulan, <b>3 hari lagi</b>. Tiga dari empat syarat sudah kamu penuhi, transkrip belum diunggah.</p><p>2. Australia Awards, <b>9 hari lagi</b>. Skor IELTS belum ada di profilmu.</p>"
           "<small class=srj>Dijawab dari 2 data ini</small>" + _rujuk(B[0]) + _rujuk(B[1]))
    return ("<div class=atp>" + _kepala_a("Tenggat dekat") + "</div>" + _aku("Tenggat paling dekat minggu ini") + _jawab("girang", isi) + "<div style='padding-left:48px'>" + saran([("berkas", "Buatkan daftar periksa berkas"), ("jam", "Susun jadwal sampai tenggat")], "Tanya lagi") + "</div>" + tulis() + nav(4))


def asisten_gagal():
    return ("<div class=atp>" + _kepala_a() + "</div>" + _jawab("bingung", "<b>Belum terkirim</b><small>Koneksi terputus. Pertanyaanmu kembali ke kotak ketik, tinggal kirim lagi.</small>")
            + tulis("Syarat lengkap Split-Site Masters Pro…", "kirim", True) + nav(4))


# ---------- Detail: selengkap laman resminya ----------

CN = ("CS", "Beasiswa Pemerintah Tiongkok (CSC)", "Kedutaan Besar Tiongkok di Jakarta", 52, 3, 5, "#b3261e")
MANFAAT = ["Biaya kuliah, asrama, uang saku, dan asuransi", "Tidak termasuk tiket pesawat internasional"]
SYARAT_CN = [("S1", "di bawah 25 tahun"), ("S2", "di bawah 35 tahun"), ("S3", "di bawah 40 tahun"), ("Bahasa", "HSK 3 atau 4 untuk program berbahasa Mandarin")]
JADWAL = [("Sampai 14 Februari 2027", "Daftar di campuschina.org, nomor agensi 3602", "kini"), ("15 Februari sampai 1 Maret", "Kedutaan meneruskan berkas ke CSC", ""), ("Juli sampai Agustus", "Hasil diumumkan", "")]


def _lipat(judul, isi, n=""):
    return f"<div class=kartu style='margin-bottom:12px'><div class=jd style='margin:0 0 8px'><b>{judul}</b><small>{n}</small></div>{isi}</div>"


def _daftar(d):
    return "".join(f"<div class=btr><i></i><span>{t}</span></div>" for t in d)


def _jadwal():
    return "<div class=jdw>" + "".join(f"<div class='{c}'><i></i><div class=isi><b>{t}</b><small>{k}</small></div></div>" for t, k, c in JADWAL) + "</div>"


def detail_lengkap():
    return ("<div class=kcl2>" + status() + f"<b>Beasiswa Pemerintah Tiongkok</b><div class=hrb>{ik('simpan', 20)}</div></div><div style='height:70px'></div>" + _lipat("Yang kamu dapat", _daftar(MANFAAT), "20 kursi")
            + _lipat("Syarat dari penyelenggara", "".join(f"<div class=bts><b>{a}</b><span>{b}</span></div>" for a, b in SYARAT_CN)) + _lipat("Jadwal", _jadwal())
            + _lipat("Berkas", _daftar(["Formulir CSC dan formulir kampus tujuan", "Ijazah dan transkrip yang dilegalisasi", "Rencana studi", "Lihat 10 berkas lainnya"]), "13 berkas") + f"<div class=dasar>{tbl('Laman resmi', 'dunia', 'dua')}{tbl('Saya akan daftar', 'cek', '', True)}</div>")


GANTI_HP = {"Beranda": beranda, "Beranda dosen": lambda: beranda(True), "Admin instansi": instansi, "Admin sistem": admin, "Jelajah": lambda: jelajah(0), "Jelajah luar negeri": lambda: jelajah(2), "Asisten": asisten, "Asisten: mulai": asisten_mulai}
M = "Mahasiswa"
HP = [(M, "Beranda: digulir", beranda_gulir), (M, "Jelajah: dalam negeri", lambda: jelajah(1)), (M, "Jelajah: Jawa Timur", jelajah_prov), (M, "Asisten: menjawab", asisten_menjawab), (M, "Asisten: gagal", asisten_gagal), (M, "Detail: lengkap", detail_lengkap)]
NAMA_HP = {n for _, n, _ in HP} | {"Beranda", "Beranda dosen", "Admin instansi", "Admin sistem", "Jelajah", "Jelajah luar negeri", "Asisten: mulai"}

# ---------- Web ----------

BW = ((60, 60, 2), (520, 40, 1.8), (640, 150, 1.6), (980, 70, 2), (470, 210, 1.5))


def w_hero(judul, ket, tokoh, angka, h=290):
    return (f"<div class=whr style='height:{h}px'>" + laut_hero(1056, h, 800, 140, 120, BW, 80) + tempat(tokoh, 680, 22, 236, "Nyala") + f"<div class=hrb>{ke(ik('cari', 20), 'Cari', LARUT)}{ke(ik('lonceng', 20), 'Notifikasi', LARUT)}</div>"
            + tempat(f"<h1>{judul}</h1><p>{ket}</p>", 36, 44, 480, "", 0, "hrj") + tempat(pil(angka), 34, 196) + "</div>")


def w_wadah(judul, ket, tokoh, angka, chip, isi):
    return w_hero(judul, ket, tokoh, angka) + f"<div class=wlm>{pintas(chip)}{isi}</div>"


def w_beranda(dosen=False):
    isi = ("<div class=grid><div style='flex:1.9'><div class=jd style='margin-top:4px'><b>Pilihan utama</b><div class=dl><span class=on>Dalam</span><span>Luar</span></div></div><div class=dua2>" + besar(DN[0]) + besar(DN[1], "senja") + besar(DN[2], "fajar") + besar(DN[3])
           + "</div></div><div style='flex:1'><div class=jd style='margin-top:4px'><b>Tenggat terdekat</b><a>Semua</a></div>" + "".join(interaksi.web_baris(b) for b in B) + "</div></div>")
    return w_wadah(JUDUL, "Lihat satu per satu beserta alasannya.", nyala(236, "senang" if dosen else "girang", dosen), [("cek", 15, "Memenuhi"), ("naik", 80, "Hampir memenuhi"), ("gembok", 41, "Belum memenuhi")], PINTAS[1:], isi)


def w_instansi():
    bar = "".join(f"<div style='margin-bottom:10px'><small>{t}, {n}</small><div class=prog><i style='width:{p}%'></i></div></div>" for t, n, p in [("Lektor", 42, 70), ("Asisten Ahli", 31, 52), ("Lektor Kepala", 12, 20), ("Guru Besar", 4, 8)])
    return w_wadah("Data dosen kampusmu, satu tempat", "Pantau siapa yang siap studi lanjut.", nyala(236, "senang", True), [("orang", 89, "Dosen"), ("cek", 51, "Profil lengkap"), ("toga", 37, "Target S3")],
                   [("orang", "Data dosen", "Data dosen", ""), ("unggah", "Unggah massal", "Unggah massal", ""), ("tambah", "Tambah dosen", "Tambah dosen", "")],
                   web.kol(web.kartu(bar, "Jabatan fungsional"), web.kartu(mini("Jenjang target belum diisi", "21 dosen", bulatik("toga", "er")) + mini("NIDN belum diisi", "17 dosen", bulatik("kurang", "er")), "Perlu dilengkapi")))


def w_admin():
    return w_wadah("Jaga data beasiswa tetap akurat", "12 menunggu diperiksa hari ini.", nyala(236, "lirik"), [("cek", 584, "Terbit"), ("jam", 12, "Antre"), ("orang", 64, "Pengguna")],
                   [("cek", "Antrean validasi", "Antrean validasi", ""), ("dunia", "Sumber", "Sumber", ""), ("orang", "Pengajuan peran", "Pengajuan peran", ""), ("grafik", "Laporan", "Laporan", "")],
                   web.kol(web.kartu(mini("Antrean validasi", "12 perlu diperiksa", bulatik("cek", "er")) + mini("Sumber gagal dipantau", "3 laman", bulatik("dunia", "er")) + mini("Pengajuan peran", "2 menunggu", bulatik("orang")), "Perlu tindakan"),
                           web.kartu("".join(f"<div style='margin-bottom:10px'><small>{t}, {n}</small><div class=prog><i style='width:{p}%'></i></div></div>" for t, n, p in [("Terbit", 584, 80), ("Kedaluwarsa", 913, 100), ("Ditolak", 447, 50)]), "Beasiswa menurut status")))


def w_jelajah(jenis=0):
    g = {0: lambda: bola(1056, 400, 760, 210, 182, 112, 8, _pin(NEG, "id"), "id", [k for k, _ in NEG]),
         1: lambda: bola(1056, 400, 740, 200, 640, 113, -2.5, [(a, b, n, "ems" if n == 21 else "") for a, b, n, _ in PROV], "", ["id"]),
         2: lambda: bola(1056, 400, 760, 210, 330, 12, 47, _pin(LUAR, "gb"), "gb", [k for k, _ in LUAR])}[jenis]()
    j, k = [("584 beasiswa di seluruh dunia", "Putar bola dunia, lalu pilih titiknya."), ("143 beasiswa dalam negeri", "Titik menunjukkan kantor penyelenggaranya."), ("441 beasiswa di 34 negara", "Pilih negara tujuanmu.")][jenis]
    isi = "<div class=dua2>" + "".join(interaksi.web_baris(b) for b in ([B[1], *interaksi.JP[:3]] if jenis == 2 else [*B, *interaksi.JP[:2]] if not jenis else [B[0], B[2], B[3]])) + "</div>"
    return (f"<div class=whr style='height:400px'>{g}" + tempat(f"<h1>{j}</h1><p>{k}</p>", 36, 40, 330, "", 0, "hrj") + tempat(lingkup(jenis), 34, 208, 372) + tempat(f"{ik('cari', 18)}<span>Cari nama, kampus, atau negara</span>", 36, 290, 340, "", 0, "wcr") + "</div>"
            + "<div class=wlm><div class=pnt><div class='pntk on'><span>Semua jenjang</span></div><div class=pntk><span>S1</span></div><div class=pntk><span>S2</span></div><div class=pntk><span>S3</span></div><div class=pntk><span>Segera tutup</span></div></div>" + isi + "</div>")


def _sesi():
    return "<div class=wss>" + tbl("Percakapan baru", "tambah", "", True) + "<div style='height:12px'></div>" + "".join(ke(f"<b>{t}</b><small>{k}</small>", "Asisten", LARUT).replace("<div ", f"<div class='ses {'on' if i == 0 else ''}' ", 1) for i, (t, k) in enumerate([("Tenggat paling dekat", "Hari ini"), ("Syarat IPK LPDP", "Kemarin"), ("Berkas KIP Kuliah", "Minggu lalu")])) + "</div>"


def w_asisten_mulai():
    return (_sesi() + "<div class=wob>" + laut_hero(800, 330, 400, 176, 110, ((70, 60, 2), (610, 50, 1.8), (730, 180, 1.5), (180, 160, 1.4)), 80) + tempat(nyala(210, "senang"), 295, 56, 210, "Nyala")
            + f"<div class=lmb style='top:296px'><h1>Mau tanya apa?</h1><p class=ket style='margin:4px 0 16px'>Nyala menjawab dari data beasiswa di SMART.</p><div class=srn2>{saran(SARAN)}</div></div>" + tulis() + "</div>")


def w_asisten():
    isi = ("<p>Ada <b>2 beasiswa</b> dengan tenggat kurang dari 10 hari:</p><p>1. Beasiswa Unggulan, <b>3 hari lagi</b>. Tiga dari empat syarat sudah kamu penuhi, transkrip belum diunggah.</p><p>2. Australia Awards, <b>9 hari lagi</b>. Skor IELTS belum ada di profilmu.</p><small class=srj>Dijawab dari 2 data ini</small><div class=dua2>" + _rujuk(B[0]) + _rujuk(B[1]) + "</div>")
    return (_sesi() + "<div class=wob><div class=woi><div class=wok><b class=isi>Tenggat paling dekat</b>" + tbl("Otomatis", "bintang", "dua") + ik("titik", 20) + "</div>" + _aku("Tenggat paling dekat minggu ini") + _jawab("girang", isi) + "<div style='padding-left:48px' class=srn2>" + saran([("berkas", "Buatkan daftar periksa berkas"), ("jam", "Susun jadwal sampai tenggat")], "Tanya lagi") + "</div></div>" + tulis() + "</div>")


def w_detail():
    kiri = (f"<div class=whr style='height:190px'>{laut_hero(690, 190, 560, 100, 70, BW[:2], 60)}" + tempat(f"<div class=bsa style='gap:14px'><span class=lgk>{lg(CN, 52)}</span><div><h1 style='font-size:26px;line-height:32px'>{CN[1]}</h1><p>{CN[2]}</p></div></div>", 26, 44, 470, "", 0, "hrj") + tempat(nyala(140, "senang"), 520, 24, 140, "Nyala") + "</div><div style='height:14px'></div>"
            + _lipat("Yang kamu dapat", _daftar(MANFAAT), "20 kursi") + _lipat("Syarat dari penyelenggara", "".join(f"<div class=bts><b>{a}</b><span>{b}</span></div>" for a, b in SYARAT_CN))
            + _lipat("Berkas", _daftar(["Formulir CSC dan formulir kampus tujuan", "Ijazah dan transkrip yang dilegalisasi", "Rencana studi"]), "13 berkas"))
    kanan = web.kartu("<small>Tenggat</small><h1>14 Februari 2027</h1><small>52 hari lagi</small><div style='height:12px'></div>" + tbl("Saya akan daftar", "cek", "", True) + "<div style='height:8px'></div>" + tbl("Buka laman resmi", "dunia", "dua", True)) + "<div style='height:12px'></div>" + web.kartu(_jadwal(), "Jadwal") + "<div style='height:12px'></div>" + web.kartu(_daftar(["Daftar di campuschina.org", "Unggah 13 berkas", "Tunggu hasil seleksi kedutaan"]), "Cara mendaftar")
    return web.kol(kiri, kanan, lebar=[2.05, 1])


def U(menu, fn, jenis="umum", siapa=("AD", "Adam", "Mahasiswa")):  # noqa: N802
    return lambda: web.kerangka(jenis, menu, fn(), siapa)


SARI, AK, AS = ("BS", "Bu Sari", "Dosen"), ("AK", "Admin Kampus", "Admin instansi"), ("AS", "Admin", "Admin sistem")
GANTI_WEB = {"Beranda": U("Beranda", w_beranda), "Beranda dosen": U("Beranda", lambda: w_beranda(True), siapa=SARI), "Ringkasan instansi": U("Ringkasan", w_instansi, "instansi", AK), "Dashboard admin": U("Dashboard", w_admin, "admin", AS),
             "Jelajah": U("Jelajah", w_jelajah), "Jelajah luar negeri": U("Jelajah", lambda: w_jelajah(2)), "Asisten": U("Asisten", w_asisten), "Asisten: mulai": U("Asisten", w_asisten_mulai), "Detail": U("Jelajah", w_detail)}
WEB = [(M, "Jelajah: dalam negeri", U("Jelajah", lambda: w_jelajah(1)))]

ALUR = [
    ("Jelajah dari bola dunia", "Bola dunia tampil lebih dulu. Semua, Dalam negeri, atau Luar negeri dipilih di atasnya, dan bola berputar serta mendekat ke pilihannya. Dalam negeri memakai titik provinsi kantor penyelenggara",
     [("Jelajah", "Bola dunia, semua titik"), ("Jelajah: dalam negeri", "Bola mendekat ke Indonesia"), ("Jelajah: Jawa Timur", "Ketuk titik, daftar tersaring"), ("Jelajah luar negeri", "Bola menjauh, titik per negara"), ("Detail: lengkap", "Isi selengkap laman resminya")],
     [("Jelajah", "Bola dunia, semua titik"), ("Jelajah: dalam negeri", "Bola mendekat ke Indonesia"), ("Jelajah luar negeri", "Titik per negara"), ("Detail", "Isi selengkap laman resminya")]),
    ("Asisten bersama Nyala", "Kotak ketik langsung kosong begitu pesan terkirim. Bila gagal, pertanyaannya kembali ke kotak ketik",
     [("Asisten: mulai", "Pilih saran atau ketik"), ("Asisten: menjawab", "Nyala melirik, kotak ketik kosong"), ("Asisten", "Jawaban dan data yang dipakai"), ("Asisten: gagal", "Pertanyaan kembali ke kotak ketik")],
     [("Asisten: mulai", "Pilih saran atau ketik"), ("Asisten", "Jawaban dan data yang dipakai")]),
    ("Beranda semua peran", "Laut dan Nyala dari layar masuk ikut ke Beranda. Lembar isi menutup laut saat digulir",
     [("Beranda", "Mahasiswa"), ("Beranda: digulir", "Kepala mengecil"), ("Beranda dosen", "Dosen, Nyala berkacamata"), ("Admin instansi", "Admin instansi"), ("Admin sistem", "Admin sistem")],
     [("Beranda", "Mahasiswa"), ("Beranda dosen", "Dosen"), ("Ringkasan instansi", "Admin instansi"), ("Dashboard admin", "Admin sistem")]),
]

CSS = """
.hrj h1{color:#fff;font-size:27px;line-height:33px;margin:0 0 8px}.hrj p{color:#d5d6ff;font-size:13.5px;line-height:19px;margin:0}
.hrb{position:absolute;right:20px;top:48px;display:flex;gap:10px}.hrb>*{width:44px;height:44px;border-radius:22px;background:#2d3390;color:#fff;display:flex;align-items:center;justify-content:center;padding:12px}.hrb .pfl{width:44px;height:44px}
.pil3{display:flex;gap:7px}.pil3 span{display:flex;gap:5px;align-items:center;height:38px;border-radius:19px;padding:0 11px;background:#34348f;color:#e6e4ff;font-size:12.5px;white-space:nowrap}.pil3 span.on{background:#ffb627;color:#14206a}.pil3 b{font-size:15px}
.lmb{position:absolute;left:0;right:0;bottom:0;background:var(--bg);border-radius:28px 28px 0 0;padding:18px 20px 0}
.pnt{display:flex;gap:8px;margin:0 -20px 14px 0;width:700px}.pntk{display:flex;gap:8px;align-items:center;height:44px;border-radius:22px;background:var(--card);padding:0 14px 0 10px;font-size:13px;font-weight:600;white-space:nowrap;box-shadow:0 2px 10px rgba(28,24,96,.06)}.pntk svg{color:var(--a1)}.pntk>i:not(.avk){width:28px;height:28px;border-radius:14px;color:#fff;display:flex;align-items:center;justify-content:center}.pntk>i svg{color:#fff}.pntk.on{background:var(--pri);background-image:var(--tombol);color:var(--onpri)}.pntk small{font-weight:500}
.avk{width:28px;height:28px;border-radius:14px;background:var(--a3);display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;font-style:normal}
.dl{display:flex;background:var(--a3);border-radius:16px;padding:3px}.dl span{padding:6px 14px;border-radius:13px;font-size:12.5px;color:var(--sub);font-weight:600}.dl span.on{background:var(--card);color:var(--pri)}
.bsr{position:relative;border-radius:26px;padding:14px 16px 14px;margin-bottom:12px;background:var(--a3);color:var(--fg);overflow:hidden}.bsr.glp{background:#14206a;color:#fff}.bsr h2{font-size:19px;line-height:25px;margin:10px 0 8px;width:240px}.bsr small{color:inherit;opacity:.78}
.arus{position:absolute;right:0;bottom:0}.bsa{display:flex;gap:10px;align-items:center;position:relative}.lgk{background:#fff;border-radius:14px;padding:3px}.bsi{width:38px;height:38px;border-radius:19px;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center}.bsr:not(.glp) .bsi{background:var(--card)}
.bsb{display:flex;align-items:center;position:relative}.tgp{display:flex;gap:5px;align-items:center;font-size:13px;font-weight:700;margin-bottom:4px}.bsr.glp .tgp{color:#ffb627}
.cnc{position:relative;display:block;flex:none}.cnc svg{position:absolute;left:0;top:0}.cnc i{position:absolute;left:6px;top:6px;right:6px;bottom:6px;border-radius:30px;background:#ffb627;color:#14206a;display:flex;align-items:center;justify-content:center}.cnc i svg{position:static}
.kcl2{position:absolute;left:0;right:0;top:0;height:100px;background:#14206a;background-image:linear-gradient(100deg,#14206a 0%,#50359b 100%);color:#fff;border-radius:0 0 24px 24px;z-index:2}.kcl2>b{position:absolute;left:24px;top:58px;font-size:18px}.kcl2 .stat i{background:#fff}
.lgk3{display:flex;background:#10164f;border-radius:22px;padding:4px}.lgk3>div{flex:1;text-align:center;border-radius:18px;padding:7px 0;color:#d5d6ff}.lgk3 b{font-size:12.5px;display:block}.lgk3 small{color:inherit;font-size:11px;opacity:.8}.lgk3 .on{background:#ffb627;color:#14206a}
.pnb{position:absolute;min-width:34px;height:26px;border-radius:13px;background:#fff;color:#14206a;font-size:12px;display:flex;align-items:center;justify-content:center;border:2px solid #14206a}.pnb.ems{background:#ffb627;color:#2a1c00}
.ksa{display:flex;gap:10px;align-items:center}.ksa>div:not(.isi){width:42px;height:42px;border-radius:21px;background:var(--card);display:flex;align-items:center;justify-content:center;box-shadow:0 2px 10px rgba(28,24,96,.07)}.ksa .isi{text-align:left}.ksa .isi>b{font-size:17px;white-space:nowrap}.ksa .isi>div{display:inline-flex;gap:4px;align-items:center;font-size:12px;color:var(--sub);font-weight:600}
.atl{position:absolute;left:20px;right:20px;top:46px}.atl .ksa>div:not(.isi):not(:last-child){background:#2d3390;color:#fff}.atl .ksa .isi>b{color:#fff}.atl .ksa .isi>div{color:#d5d6ff}.atp{margin-bottom:18px}
.srn>div{display:flex;gap:12px;align-items:center;background:var(--card);border-radius:16px;padding:12px 14px;margin-bottom:8px;font-size:13.5px;font-weight:600;line-height:18px;box-shadow:0 2px 10px rgba(28,24,96,.05)}.srn svg{color:var(--a1)}.srj{margin:12px 0 7px;font-weight:600}
.ljt{display:flex;gap:10px;align-items:center;color:var(--pri);font-weight:700;font-size:13px;padding:6px 14px}
.tls{position:absolute;left:16px;right:16px;bottom:108px;height:54px;border-radius:27px;background:var(--card);border:1.5px solid var(--line);display:flex;gap:10px;align-items:center;padding:0 6px 0 16px;box-shadow:0 4px 18px rgba(28,24,96,.1)}.tls .ph{color:var(--sub)}.tls .lmp{color:var(--sub)}.tls>i{width:42px;height:42px;border-radius:21px;background:#ffb627;background-image:linear-gradient(180deg,#ffce54 0%,#ffae2e 100%);color:#14206a;display:flex;align-items:center;justify-content:center}.pgk{position:absolute;left:0;right:0;bottom:86px;text-align:center;font-size:11px}
.aku2{margin:0 0 16px auto;width:fit-content;max-width:280px;background:var(--pri);background-image:var(--tombol);color:var(--onpri);border-radius:20px 20px 5px 20px;padding:11px 15px}
.jwb{display:flex;gap:10px}.jwb p{margin-bottom:9px;line-height:21px}.jwb p b{display:inline;font-size:inherit}.ttk3{display:flex;gap:6px;margin-top:9px}.ttk3 i{width:8px;height:8px;border-radius:4px;background:var(--a1)}.ttk3 i+i{opacity:.6}.ttk3 i+i+i{opacity:.3}
.rjk{display:flex;gap:11px;align-items:center;background:var(--card);border-radius:16px;padding:9px 12px;margin-bottom:8px;box-shadow:0 2px 10px rgba(28,24,96,.05)}
.btr{display:flex;gap:10px;margin-bottom:7px;line-height:20px}.btr i{width:7px;height:7px;border-radius:4px;background:var(--a2);margin-top:7px;flex:none}.bts{display:flex;gap:12px;padding:8px 0;border-top:1px solid var(--line)}.bts b{width:62px;flex:none}
.dasar{background:var(--card);margin:0;left:0!important;right:0!important;bottom:0!important;padding:14px 20px 22px;border-radius:24px 24px 0 0;box-shadow:0 -6px 24px rgba(28,24,96,.12)}.jdw>div{display:flex;gap:12px;padding-bottom:12px}.jdw i{width:12px;height:12px;border-radius:6px;border:3px solid var(--a1);margin-top:4px;flex:none}.jdw .kini i{background:var(--a2);border-color:var(--a2)}
.whr{position:relative;overflow:hidden;border-radius:28px;background:#14206a;margin:0}.whr .laut{border-radius:28px}.whr .hrb{top:22px;right:24px}.whr .hrj h1{font-size:34px;line-height:41px}.whr .hrj p{font-size:15px}
.wlm{position:relative;margin-top:14px}.dua2{display:flex;flex-wrap:wrap;gap:12px}.dua2>div{width:calc(50% - 6px);margin-bottom:0}.wcr{display:flex;gap:10px;align-items:center;background:#2d3390;color:#d5d6ff;border-radius:24px;height:48px;padding:0 18px}
.wss{position:absolute;left:28px;top:22px;bottom:22px;width:216px}.ses{border-radius:14px;padding:10px 12px;margin-bottom:4px}.ses b{display:block}.ses.on{background:var(--a3)}
.wob{position:absolute;left:262px;right:28px;top:22px;bottom:22px;border-radius:28px;overflow:hidden;background:var(--bg)}.wob .tls{bottom:32px;left:24px;right:24px}.wob .pgk{bottom:8px}.woi{padding:0 24px}.wok{display:flex;gap:12px;align-items:center;margin-bottom:22px}.wok b{font-size:19px}.srn2 .srn{display:flex;flex-wrap:wrap;gap:10px}.srn2 .srn>div{width:calc(50% - 5px);margin:0}
"""
