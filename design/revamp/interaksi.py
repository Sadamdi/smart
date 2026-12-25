"""Layar interaksi: cari, negara, tumpukan kartu, panduan, foto profil, luring, privasi. Data di layar adalah contoh.

Atribut data-ke="Layar tujuan|transisi|arah|ms|easing" pada elemen dibaca bangun.py menjadi titik tekan pada halaman
prototipe FigCraft. data-geser sama, tetapi pemicunya seretan.
"""

import mobil
import web
from bola import bola
from dasar import B, DN, art, bulatik, chips, ik, jd, kolom, mini, saklar, tbl
from mobil import atas, kepala, nav

PUSH = "push|left|300|easeOut"
BALIK = "push|right|240|easeOut"
NAIK = "moveIn|bottom|280|easeOut"
TURUN = "moveOut|bottom|220|easeIn"
LARUT = "dissolve|left|180|easeOut"
MORF = "smartAnimate|left|320|gentle"


def ke(isi, tujuan, gerak=PUSH, gaya="", geser=False):
    return f"<div data-ke='{tujuan}|{gerak}' {'data-geser=1' if geser else ''} style='{gaya}'>{isi}</div>"


# ---------- Bendera (bentuk sederhana, digambar sendiri) ----------
_TEGAK = {"be": ("#111", "#fdda24", "#ef3340"), "fr": ("#0055a4", "#fff", "#ef4135"), "ie": ("#169b62", "#fff", "#ff883e")}
_DATAR = {"de": ("#111", "#d00", "#ffce00"), "nl": ("#ae1c28", "#fff", "#21468b"), "hu": ("#ce2939", "#fff", "#477050"), "id": ("#e70011", "#fff")}


def bendera(k, w=44):
    h = round(w * .68)
    if k in _TEGAK:
        d = "".join(f"<rect x='{i * w / 3}' y='0' width='{w / 3 + .4}' height='{h}' fill='{c}'/>" for i, c in enumerate(_TEGAK[k]))
    elif k in _DATAR:
        n = len(_DATAR[k])
        d = "".join(f"<rect x='0' y='{i * h / n}' width='{w}' height='{h / n + .4}' fill='{c}'/>" for i, c in enumerate(_DATAR[k]))
    elif k == "jp":
        d = f"<rect width='{w}' height='{h}' fill='#fff'/><circle cx='{w / 2}' cy='{h / 2}' r='{h * .3}' fill='#bc002d'/>"
    elif k == "fi":
        d = f"<rect width='{w}' height='{h}' fill='#fff'/><rect x='{w * .28}' width='{w * .16}' height='{h}' fill='#002f6c'/><rect y='{h * .38}' width='{w}' height='{h * .24}' fill='#002f6c'/>"
    elif k == "us":
        d = f"<rect width='{w}' height='{h}' fill='#fff'/>" + "".join(f"<rect y='{i * h / 7}' width='{w}' height='{h / 13}' fill='#b22234'/>" for i in range(7)) + f"<rect width='{w * .42}' height='{h * .54}' fill='#3c3b6e'/>"
    elif k == "eu":
        d = f"<rect width='{w}' height='{h}' fill='#039'/>" + "".join(f"<circle cx='{w / 2 + x * h * .32}' cy='{h / 2 + y * h * .32}' r='{h * .05}' fill='#fc0'/>" for x, y in [(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7)])
    elif k == "au":
        d = f"<rect width='{w}' height='{h}' fill='#00247d'/><rect y='{h * .2}' width='{w * .5}' height='{h * .12}' fill='#fff'/><rect x='{w * .2}' width='{w * .08}' height='{h * .52}' fill='#fff'/><rect y='{h * .23}' width='{w * .5}' height='{h * .06}' fill='#cf142b'/><circle cx='{w * .75}' cy='{h * .28}' r='1.6' fill='#fff'/><circle cx='{w * .7}' cy='{h * .7}' r='1.6' fill='#fff'/><circle cx='{w * .86}' cy='{h * .55}' r='1.6' fill='#fff'/>"
    else:  # gb
        d = f"<rect width='{w}' height='{h}' fill='#012169'/><rect x='{w * .4}' width='{w * .2}' height='{h}' fill='#fff'/><rect y='{h * .33}' width='{w}' height='{h * .34}' fill='#fff'/><rect x='{w * .44}' width='{w * .12}' height='{h}' fill='#c8102e'/><rect y='{h * .4}' width='{w}' height='{h * .2}' fill='#c8102e'/>"
    return f"<span class=bdr style='width:{w + 2}px;height:{h + 2}px'><svg width={w} height={h} viewBox='0 0 {w} {h}'>{d}</svg></span>"


NEGARA = [("us", "Amerika Serikat", 52), ("au", "Australia", 31), ("be", "Belgia", 28), ("gb", "Inggris", 27), ("jp", "Jepang", 9), ("fr", "Prancis", 16), ("de", "Jerman", 13), ("nl", "Belanda", 15), ("fi", "Finlandia", 9), ("hu", "Hungaria", 2)]
JP = [("MX", "MEXT Research Student", "Pemerintah Jepang", 18, 4, 5, "#a11d33"), ("JK", "JASSO Student Exchange", "JASSO", 26, 3, 4, "#0f766e"), ("UT", "UTRIP Summer Internship", "University of Tokyo", 40, 4, 4, "#1d4ed8"), ("AD", "ADB Japan Scholarship", "Asian Development Bank", 52, 3, 5, "#334155")]


def strip(aktif=None):
    d = f"<div class='ngr {'on' if aktif is None else ''}'><i>{ik('dunia', 24)}</i><small>Semua</small><em>230</em></div>"
    for k, n, j in NEGARA[:4]:
        d += f"<div class='ngr {'on' if aktif == k else ''}'><i>{bendera(k, 34)}</i><small>{n.split()[0]}</small><em>{j}</em></div>"
    return f"<div class=ngrs>{d}</div>"


def pilih_tampilan(aktif):
    opsi = [("kartu2", "Kartu", "Rekomendasi, kartu"), ("daftar", "Daftar", "Rekomendasi, daftar")]
    return "<div class=segi>" + "".join(ke(f"{ik(i, 18)}<b>{t}</b>", tuju, LARUT).replace("<div ", f"<div class='{'on' if t == aktif else ''}' ", 1) for i, t, tuju in opsi) + "</div>"


# ---------- Kartu bertumpuk ----------


def logo_besar(b, w=84):
    return f"<span class=lgb style='width:{w}px;height:{w}px;color:{b[6]}'>{b[0]}</span>"


def muka(b, alasan=True, cap=""):
    a = "".join(f"<div class='alasan {c}'>{ik(n, 16)}<span>{t}</span></div>" for n, c, t in [("cek", "", "Bidangmu, Informatika, termasuk prioritas"), ("cek", "", "IPK 3,62 di atas batas 3,25"), ("kurang", "kr", "Transkrip belum diunggah")]) if alasan else ""
    return (f"<div class=gbr2>{logo_besar(b)}<span class=stempel style='left:10px;top:10px;font-size:11px'>{b[4]} dari {b[5]} syarat</span>{cap}</div><small>{b[2]}</small><h1>{b[1]}</h1>{a}" + chips([f"{b[3]} hari lagi", "S1", "Dalam negeri"], 9))


def tumpuk(depan, berikut, ketiga, putar=0, x=0, cap=""):
    bel = lambda b, k: f"<div class='bel {k}'><span>{b[0]}</span><b>{b[1]}</b><small>{b[3]} hari</small></div>"  # noqa: E731
    return (f"<div class=tpk>{bel(ketiga, 'b2')}{bel(berikut, 'b1')}"
            f"<div class=muka data-putar='{putar}' data-nama='Kartu {depan[0]}' data-ke='Kartu: digeser|{MORF}' data-geser=1 style='left:{x}px'>{muka(depan, True, cap)}</div></div>")


def aksi_kartu(tuju="Kartu: digeser"):
    return ("<div class=geserb>" + ke(f"<span>{ik('balik', 26)}</span><small>Lewati</small>", "Kartu: berikutnya", MORF) + ke(f"<span class=besar>{ik('simpan', 30)}</span><small>Simpan</small>", tuju, MORF)
            + ke(f"<span>{ik('panah', 26)}</span><small>Detail</small>", "Detail") + "</div>")


def profil_ku(inisial="AD"):
    """Foto profil berbingkai kuning, selalu paling kanan atas di setiap tab, menuju Akun."""
    return ke(f"<span class=pfl>{inisial}</span>", "Akun", MORF, "padding:0;background:none")


def kepala_rek(aktif="Kartu"):
    """Judul dan titik tiga saja. Wilayah, urutan, dan bentuk Kartu atau Daftar ada di titik tiga."""
    return ("<div class=bar style='margin-bottom:4px;gap:4px'><h1>Untukmu</h1>" + ke(ik("titik", 22), "Rekomendasi: atur", NAIK, "width:40px;height:40px;display:flex;align-items:center;justify-content:center;color:var(--pri)")
            + f"<span class=isi></span><span class=bulat>{ik('lonceng')}</span><span style='width:4px'></span>{profil_ku()}</div>" + ke("<small style='margin:-6px 0 12px;font-size:13px'>Dalam negeri, paling sesuai</small>", "Rekomendasi: atur", NAIK) + chips(["Semua 136", "Memenuhi 15", "Hampir 80"]).replace("class=cip", "class=cip style='margin:0 0 14px;flex-wrap:nowrap'"))


def _pilihan(judul, opsi, aktif):
    return f"<small style='margin:14px 0 8px;font-weight:600'>{judul}</small><div class=opsi>" + "".join(f"<div class='{'on' if i == aktif else ''}'>{ik(n, 20)}<b>{t}</b>{ik('cek', 18) if i == aktif else ''}</div>" for i, (n, t) in enumerate(opsi)) + "</div>"


def rek_atur():
    return (rekomendasi() + "<div class=tirai></div><div class=lbr><i class=gag></i><h2>Atur rekomendasi</h2>" + _pilihan("Wilayah", [("gedung", "Dalam negeri"), ("dunia", "Luar negeri")], 0)
            + _pilihan("Urutkan", [("bintang", "Paling sesuai"), ("jam", "Tenggat terdekat")], 0) + _pilihan("Tampilan", [("kartu2", "Kartu"), ("daftar", "Daftar")], 0) + "<div style='height:18px'></div>" + ke(tbl("Terapkan", None, "", True), "Rekomendasi, kartu", LARUT) + "</div>")


def rekomendasi():
    return kepala_rek("Kartu") + tumpuk(DN[0], DN[1], DN[2]) + "<small class=hit>Kartu 1 dari 12</small>" + aksi_kartu() + nav(1)


def kartu_geser():
    return kepala_rek("Kartu") + tumpuk(DN[0], DN[1], DN[2], 9, 110, "<span class=cap>Simpan</span>") + "<small class=hit>Kartu 1 dari 12</small>" + aksi_kartu("Kartu: berikutnya") + nav(1)


def kartu_berikut():
    return kepala_rek("Kartu") + tumpuk(DN[1], DN[2], DN[3]) + "<small class=hit>Kartu 2 dari 12</small>" + aksi_kartu() + nav(1) + f"<div class=snek>{ik('simpan', 18)}<span class=isi>Beasiswa Unggulan disimpan</span>" + ke("<b>Urungkan</b>", "Rekomendasi, kartu", MORF) + "</div>"


def rek_daftar():
    d = "".join(ke(web_baris(b), "Detail") for b in DN)
    return kepala_rek("Daftar") + d + nav(1)


def rek_habis():
    return (kepala_rek() + "<div style='height:50px'></div>" + mobil.kosong("bintang", "Semua kartu sudah kamu lihat", "4 disimpan, 8 dilewati. Kartu baru muncul saat ada beasiswa yang sesuai.", "Lihat yang disimpan")
            + "<p class=tautan style='text-align:center;margin-top:18px'>Tampilkan lagi yang dilewati</p>" + nav(1))


def web_baris(b):
    from dasar import baris
    return baris(b)


def panduan(no, judul, isi, gambar, berikut, tombol="Lanjut"):
    titik = "".join(f"<i class='{'on' if i == no else ''}'></i>" for i in range(1, 4))
    return (rekomendasi() + f"<div class=tirai></div>{gambar}<div class=pand><div class=ttk style='margin:0 0 12px;justify-content:flex-start'>{titik}</div><h2>{judul}</h2><p>{isi}</p>"
            f"<div class=pandb>{ke('Lewati panduan', 'Rekomendasi, kartu', LARUT, 'flex:1;color:var(--sub);font-weight:600')}{ke(tbl(tombol), berikut, LARUT)}</div></div>")


def tangan(arah, kata, warna):
    p = "M4 18H92M78 6l14 12-14 12" if arah == "kanan" else "M96 18H8M22 6 8 18l14 12"
    return (f"<div class=isyarat><svg width=100 height=36 viewBox='0 0 100 36'><path d='{p}' fill='none' stroke='{warna}' stroke-width='5' stroke-linecap='round' stroke-linejoin='round'/></svg>"
            f"<span class=jari></span><b style='background:{warna}'>{kata}</b></div>")


def tutor1():
    return panduan(1, "Geser ke kanan untuk menyimpan", "Kartu di belakangnya langsung naik. Yang disimpan masuk ke Tersimpan dan tenggatnya masuk Kalender.", tangan("kanan", "Simpan", "#178a55"), "Panduan 2")


def tutor2():
    return panduan(2, "Geser ke kiri untuk melewati", "Yang dilewati tidak hilang. Kamu bisa memunculkannya lagi di akhir tumpukan.", tangan("kiri", "Lewati", "#5b6b8c"), "Panduan 3")


def tutor3():
    sorot = f"<div class=sorot style='left:12px;right:auto;top:40px'><div class=bar style='margin:0;min-height:0;gap:4px'><h1>Untukmu</h1>{ik('titik', 22)}</div></div>"
    return panduan(3, "Atur dari titik tiga", "Ganti wilayah dan urutan kapan saja. Lebih suka daftar? Ubah tampilannya di Pengaturan.", sorot, "Rekomendasi, kartu", "Mulai")


# ---------- Beranda ke Cari ----------


def beranda():
    return (kepala("Adam", "AD") + "<div style='height:14px'></div>" + ke(mobil.cari(), "Cari", MORF)
            + f"<div class=hero><div><b>Satu berkas lagi</b><p>Unggah transkrip untuk Beasiswa Unggulan</p>{tbl('Unggah', 'unggah')}</div>{art('buku', 132)}</div>"
            + mobil.kategori([("toga", "S1"), ("dunia", "Luar negeri"), ("uang", "Penuh"), ("jam", "Segera")]) + jd("Tenggat terdekat") + ke(web_baris(B[0]), "Detail") + ke(web_baris(B[1]), "Detail") + nav(0))


def papan_ketik():
    b = "".join("<div>" + "".join(f"<i>{c}</i>" for c in r) + "</div>" for r in ("qwertyuiop", "asdfghjkl", "zxcvbnm"))
    return f"<div class=ketik>{b}<div><i style='width:190px'>spasi</i><i class=cr>Cari</i></div></div>"


def kotak_cari(teks="", kembali="Beranda"):
    isi = f"<span style='color:var(--fg)'>{teks}</span>" if teks else "<span>Nama, kampus, atau negara</span>"
    return "<div class=kcari>" + ke(f"<span class=bulat>{ik('balik')}</span>", kembali, MORF) + f"<div class='cari fokus'>{ik('cari', 20)}{isi}{ik('tutup', 18) if teks else ''}</div></div>"


def cari_buka():
    baru = "".join(f"<div class=rw>{ik('jam', 18)}<span class=isi>{t}</span>{ik('tutup', 16)}</div>" for t in ("beasiswa jepang", "lpdp"))
    neg = "".join(ke(f"{bendera(k, 26)}<span>{n}</span>", "Jelajah: Jepang" if k == "jp" else "Jelajah luar negeri").replace("<div ", "<div class=ngc ", 1) for k, n in [("jp", "Jepang"), ("au", "Australia"), ("gb", "Inggris"), ("de", "Jerman")])
    return kotak_cari() + "<h3>Terakhir dicari</h3>" + baru + "<h3>Negara tujuan</h3><div class=ngcs>" + neg + "</div><h3>Jenjang</h3>" + chips(["S1", "S2", "S3", "Pascadoktoral"], 9) + ke("", "Cari: hasil", LARUT, "position:absolute;left:0;right:0;bottom:0;height:250px") + papan_ketik()


def cari_hasil():
    d = "".join(ke(web_baris(b), "Detail") for b in JP[:3])
    return kotak_cari("jepang") + ke(f"{bendera('jp', 34)}<div class=isi><b>Semua beasiswa di Jepang</b><small>9 beasiswa</small></div>{ik('panah', 18)}", "Jelajah: Jepang").replace("<div ", "<div class=mini ", 1) + "<h3>Paling dekat dengan yang kamu ketik</h3>" + d + papan_ketik()


# ---------- Jelajah negara ----------


BERDATA = {"us", "au", "be", "gb", "jp", "fr", "de", "nl", "fi", "hu", "kr", "cn", "sg", "sa", "tr", "tw", "my", "bn", "in", "nz", "ca", "se", "at", "it", "es", "th"}
PIN_ASIA = [("jp", 9), ("cn", 21), ("sa", 9), ("au", 31), ("bn", 14), ("in", 9)]


def bola_negara(ukuran, terbang=False):
    """Bola dunia, tombol perbesar, dan negara yang sedang di tengah. Saat terbang, busur emas menuju negara yang diketuk."""
    if terbang:
        b = bola(ukuran, 132, 24, BERDATA, [("jp", 9)], "jp", ("id", "jp"))
        ket = f"{bendera('jp', 30)}<div class=isi><b>Menuju Jepang</b><small>9 beasiswa</small></div>"
    else:
        b = ke(bola(ukuran, 112, 14, BERDATA, PIN_ASIA), "Bola dunia: terbang", MORF)
        ket = f"{bendera('jp', 30)}<div class=isi><b>Jepang</b><small>9 beasiswa</small></div>{ik('panah', 18)}"
    ket = f"<div class=bket>{ket}</div>" if terbang else ke(ket, "Bola dunia: terbang", MORF).replace("<div ", "<div class=bket ", 1)
    zum = f"<div class=bzum><span>{ik('tambah', 20)}</span><span>{ik('minus', 20)}</span></div>"
    return f"<div class=bwadah>{b}<div class=bbaris>{ket}{zum}</div></div>"


def jelajah_ln(terbang=False):
    return (atas("Jelajah", "simpan", False) + ke(mobil.cari("Cari nama, kampus, atau negara"), "Cari", MORF) + "<div class=tab><span>Dalam negeri</span><span class=on>Luar negeri</span></div>"
            + bola_negara(290, terbang) + f"<div class=jd><b>Negara tujuan</b>{ke('Lihat 35 negara', 'Pilih negara', NAIK, 'color:var(--a1);font-weight:700;font-size:13px')}</div>" + strip() + "<div style='height:14px'></div>" + ke(web_baris(JP[0]), "Detail") + nav(2))


def pilih_negara():
    d = "".join((ke if k == "jp" else lambda i, *a: f"<div>{i}</div>")(f"{bendera(k, 34)}<b class=isi>{n}</b><small>{j}</small>", "Jelajah: Jepang", TURUN).replace("<div", "<div class=bngr", 1) for k, n, j in NEGARA)
    return jelajah_ln() + f"<div class=tirai></div><div class=lbr style='top:120px'><i class=gag></i><h2>Pilih negara</h2><div style='height:12px'></div><div class=cari style='border:1px solid var(--line);height:46px'>{ik('cari', 18)}<span>Cari negara</span></div><div style='height:8px'></div>{d}</div>"


def jelajah_jp():
    return (atas("Jelajah", "simpan", False) + mobil.cari("Cari di Jepang") + f"<div class=terpilih>{bendera('jp', 44)}<div class=isi><b>Jepang</b><small>9 beasiswa, terdekat 18 hari lagi</small></div>"
            + ke(ik("tutup", 20), "Jelajah luar negeri", LARUT) + "</div>" + chips(["Semua jenjang", "S1", "S2", "S3"]) + "".join(ke(web_baris(b), "Detail") for b in JP) + nav(2))


# ---------- Asisten: satu tempat sumber ----------


def sumber(buka=False):
    s = f"<div class=smb>{ik('berkas', 16)}<b class=isi>2 sumber</b>{ik('panah', 16)}</div>"
    return s if buka else ke(s, "Asisten: sumber", NAIK)


def chat():
    return (atas("Asisten", "titik", False) + "<div class='gel aku'>Beasiswa apa yang tenggatnya dekat?</div>"
            "<div class=gel>Ada 2 yang tutup kurang dari 10 hari:<br><br><b>1. Beasiswa Unggulan</b>, 3 hari lagi. Kurang transkrip.<br><b>2. Australia Awards</b>, 9 hari lagi. Kurang skor IELTS." + sumber() + "</div>"
            + f"<div class=asal>{ik('dunia', 14)}<small>Dijawab server</small></div>" + f"<div class=tulis><span class=isi>Tanya soal beasiswa</span><i>{ik('kirim', 20)}</i></div>" + nav(4))


def chat_mulai():
    return (atas("Asisten", "titik", False) + "<div class=mulai>" + ke(tbl("Mulai bertanya", "obrol"), "Asisten", LARUT, "display:inline-block")
            + "<small>Tanyakan syarat, tenggat, atau berkas beasiswa.</small>" + ke("<b>Lanjutkan: Beasiswa Jepang</b>", "Asisten", LARUT) + ke("<b>Lihat riwayat</b>", "Daftar percakapan") + "</div>"
            + chips(["Beasiswa apa yang tenggatnya dekat?"], 9) + f"<div class=tulis><span class=isi>Tulis pertanyaanmu</span><i>{ik('kirim', 20)}</i></div>" + nav(4))


def chat_sumber():
    return chat() + f"<div class=tirai></div><div class=lbr>{ke('<i class=gag></i>', 'Asisten', TURUN)}<h2>Sumber jawaban</h2><p class=ket style='margin:4px 0 12px'>Data yang dipakai untuk menjawab</p>" + ke(web_baris(B[0]), "Detail") + ke(web_baris(B[1]), "Detail") + mini("Profil akademikmu", "IPK, jenjang, bidang", bulatik("orang"), None) + "</div>"


# ---------- Foto profil ----------


def orang_foto(s=96):
    return f"<span class=foto style='width:{s}px;height:{s}px'><svg width={s} height={s} viewBox='0 0 96 96'><circle cx='48' cy='48' r='48' fill='#cfdfff'/><path d='M14 96c2-22 16-32 34-32s32 10 34 32Z' fill='#1f5fd1'/><circle cx='48' cy='40' r='18' fill='#e9b98f'/><path d='M29 38c0-14 8-20 19-20s19 6 19 20c-6-2-10-8-12-10-6 6-18 6-26 10Z' fill='#2a1c14'/></svg></span>"


def akun(foto=False):
    dep = orang_foto(72) if foto else "<span class=ava style='width:72px;height:72px;border-radius:36px;font-size:22px'>AD</span>"
    m = "".join(mini(j, k, bulatik(n)) for n, j, k in [("orang", "Profil akademik", "Lengkap 80 persen"), ("berkas", "Dokumen saya", "6 berkas"), ("simpan", "Tersimpan dan persiapan", "4 beasiswa"), ("bintang", "Memori Pintar", "Yang diingat asisten")])
    return (atas("Akun") + "<div class=kartu><div class=kep>" + ke(f"<div style='position:relative'>{dep}<span class=kam>{ik('kamera', 16)}</span></div>", "Foto: pilih", NAIK)
            + "<div class=isi><b style='font-size:17px'>Adam</b><small>Mahasiswa, Teknik Informatika</small></div></div><div class=prog><i style='width:80%'></i></div><small>Isi skor bahasa agar rekomendasi lebih tepat</small></div><div style='height:14px'></div>" + m
            + ke(mini("Privasi dan keamanan", "Data terenkripsi", bulatik("perisai", "ok")), "Privasi"))


def foto_pilih():
    return akun() + "<div class=tirai></div><div class=lbr><i class=gag></i><h2>Foto profil</h2><div style='height:10px'></div>" + ke(mini("Ambil foto", "Buka kamera", bulatik("kamera")), "Foto: atur") + ke(mini("Pilih dari galeri", "JPG, PNG, atau WebP sampai 5 MB", bulatik("gambar")), "Foto: atur") + mini("Hapus foto", "Kembali ke inisial", bulatik("kurang", "er"), None) + "</div>"


def foto_atur():
    return (atas("Atur foto") + f"<div class=potong>{orang_foto(290)}</div><div class=geserz><small>Kecil</small><div class=rel><i></i></div><small>Besar</small></div>"
            f"<div class=mini style='box-shadow:none'>{bulatik('perisai', 'ok')}<div class=isi><b>Disimpan terenkripsi</b><small>Lokasi dan data kamera dibuang dari foto</small></div></div><div class=bawah>{ke(tbl('Pakai foto ini', 'cek', '', True), 'Akun, dengan foto')}</div>")


# ---------- Luring dan sinkron ----------


def pita(jenis, teks, aksi="", tujuan=""):
    ikon = {"luring": "luring", "sinkron": "putar", "ok": "cek", "bentrok": "kurang"}[jenis]
    isi = f"{ik(ikon, 18)}<span class=isi>{teks}</span><b>{aksi}</b>"
    return (ke(isi, tujuan, NAIK) if tujuan else f"<div>{isi}</div>").replace("<div", f"<div class='pita {jenis}'", 1)


def b_luring(p):
    return lambda: (kepala("Adam", "AD") + "<div style='height:12px'></div>" + p() + mobil.cari() + f"<div class=hero><div><b>Satu berkas lagi</b><p>Unggah transkrip untuk Beasiswa Unggulan</p>{tbl('Unggah', 'unggah')}</div>{art('buku', 132)}</div>" + jd("Tenggat terdekat") + web_baris(B[0]) + web_baris(B[1]) + web_baris(B[2]) + nav(0))


luring = b_luring(lambda: pita("luring", "Luring. Data per 23 Des, 08.10", "2 menunggu", "Antrean perubahan"))
menyinkron = b_luring(lambda: pita("sinkron", "Tersambung lagi. Mengirim 2 perubahan"))
tersinkron = b_luring(lambda: pita("ok", "Semua tersimpan. 6 beasiswa baru", "Lihat", "Jelajah luar negeri"))
bentrok_b = b_luring(lambda: pita("bentrok", "1 data berbeda di dua perangkat", "Periksa", "Dua versi"))


def antrean():
    return (luring() + "<div class=tirai></div><div class=lbr><i class=gag></i><h2>Menunggu dikirim</h2><p class=ket style='margin:4px 0 12px'>Tersimpan aman di ponsel dan dikirim sendiri saat tersambung.</p>"
            + mini("IPK menjadi 3,70", "Profil, 10 menit lalu", bulatik("orang"), "tutup") + mini("Simpan Beasiswa Unggulan", "2 menit lalu", bulatik("simpan"), "tutup") + ke(tbl("Coba sambungkan", "putar", "dua", True), "Menyinkronkan", LARUT) + "</div>")


def dua_versi():
    v = lambda j, n, k, on: f"<div class='kartu versi {'pilih' if on else ''}'><small>{j}</small><b>{n}</b><small>{k}</small></div>"  # noqa: E731
    return (atas("Pilih data yang benar") + "<p class=ket style='margin:0 0 16px'>IPK diubah di ponsel ini dan di web saat ponsel luring. Yang lain sudah digabung sendiri.</p><h3>IPK</h3>"
            f"<div style='display:flex;gap:12px'>{v('Di ponsel ini', '3,70', 'Hari ini, 09.12', 1)}{v('Di web', '3,65', 'Hari ini, 08.47', 0)}</div><div class=bawah>{ke(tbl('Pakai 3,70', 'cek', '', True), 'Tersinkron', LARUT)}</div>")


def privasi():
    d = [("perisai", "Terkunci di server", "Profil, percakapan, memori, dokumen, dan foto dienkripsi AES-256"), ("luring", "Terkunci di ponsel", "Data luring dienkripsi, kuncinya di Android Keystore"), ("bintang", "Dibaca asisten seperlunya", "Dibuka sesaat untuk menjawab. Nama, email, dan nomor disamarkan")]
    return (atas("Privasi dan keamanan") + "".join(mini(j, k, bulatik(n, "ok"), None) for n, j, k in d) + f"<h3>Kendalimu</h3><div class=mini><div class=isi><b>Pakai memori saat menjawab</b><small>Matikan bila tidak ingin data pribadi dipakai</small></div>{saklar(True)}</div>"
            + mini("Unduh semua dataku", "Berkas JSON", bulatik("unggah")) + mini("Hapus akun dan data", "Tidak dapat dibatalkan", bulatik("kurang", "er")))


HP = [
    ("Mahasiswa", "Cari", cari_buka), ("Mahasiswa", "Cari: hasil", cari_hasil), ("Mahasiswa", "Bola dunia: terbang", lambda: jelajah_ln(True)), ("Mahasiswa", "Pilih negara", pilih_negara), ("Mahasiswa", "Jelajah: Jepang", jelajah_jp),
    ("Mahasiswa", "Panduan 1", tutor1), ("Mahasiswa", "Panduan 2", tutor2), ("Mahasiswa", "Panduan 3", tutor3), ("Mahasiswa", "Kartu: digeser", kartu_geser), ("Mahasiswa", "Kartu: berikutnya", kartu_berikut),
    ("Mahasiswa", "Rekomendasi, daftar", rek_daftar), ("Mahasiswa", "Rekomendasi: atur", rek_atur), ("Mahasiswa", "Asisten: mulai", chat_mulai), ("Mahasiswa", "Asisten: sumber", chat_sumber), ("Mahasiswa", "Foto: pilih", foto_pilih), ("Mahasiswa", "Foto: atur", foto_atur),
    ("Mahasiswa", "Akun, dengan foto", lambda: akun(True)), ("Luring", "Luring", luring), ("Luring", "Antrean perubahan", antrean), ("Luring", "Menyinkronkan", menyinkron), ("Luring", "Data berbeda", bentrok_b), ("Luring", "Dua versi", dua_versi),
    ("Luring", "Tersinkron", tersinkron), ("Luring", "Privasi", privasi),
]
GANTI_HP = {"Beranda": beranda, "Rekomendasi, habis": rek_habis, "Rekomendasi, kartu": rekomendasi, "Jelajah luar negeri": jelajah_ln, "Asisten": chat, "Akun": akun}

# ---------- Web ----------

kop, kol, kartu = web.kop, web.kol, web.kartu


def wcari(t="Cari nama, kampus, atau negara", tuju="Cari"):
    return ke(f"{ik('cari', 18)}<span>{t}</span><kbd>Ctrl K</kbd>", tuju, LARUT).replace("<div ", "<div class='cari wc' ", 1)


def w_beranda():
    return web.beranda().replace(web.cari("Cari beasiswa"), wcari())


def w_palet(teks):
    if teks:
        isi = ke(f"{bendera('jp', 32)}<div class=isi><b>Semua beasiswa di Jepang</b><small>9 beasiswa</small></div>{ik('panah', 18)}", "Jelajah: Jepang").replace("<div ", "<div class=mini ", 1) + "".join(web_baris(b) for b in JP[:3])
    else:
        isi = "<h3>Negara tujuan</h3><div class=ngcs>" + "".join(f"<div class=ngc>{bendera(k, 26)}<span>{n}</span></div>" for k, n, _ in NEGARA[:8]) + "</div><h3>Terakhir dicari</h3>" + "".join(f"<div class=rw>{ik('jam', 18)}<span class=isi>{t}</span></div>" for t in ("beasiswa jepang", "lpdp"))
    dasar = web.kerangka("umum", "Beranda", w_beranda())
    kotak = f"<div class='cari fokus' style='box-shadow:none'>{ik('cari', 20)}<span style='{'color:var(--fg)' if teks else ''}'>{teks or 'Nama, kampus, atau negara'}</span><kbd>Esc</kbd></div>"
    kotak = kotak if teks else ke(kotak, "Cari: hasil", LARUT)
    return dasar + f"<div class=tirai></div><div class='kartu palet'>{kotak}{isi}<div class=pkaki><kbd>Panah</kbd><small>pilih</small><kbd>Enter</kbd><small>buka</small></div></div>"


def w_jelajah_ln(terbang=False):
    petak = "".join((ke(i, "Jelajah: Jepang") if k == "jp" else f"<div>{i}</div>").replace("<div", "<div class=petak", 1) for k, i in [(k, f"{bendera(k, 40)}<div class=isi><b>{n}</b><small>{j} beasiswa</small></div>") for k, n, j in NEGARA])
    kanan = f"<div class=jd style='margin-top:0'><b>Mau ke negara mana?</b></div><div class='petaks dua2'>{petak}</div><div class=petakb>{tbl('Semua 35 negara', None, 'dua', True)}</div>"
    return kop("Jelajah beasiswa", "Putar bola dunia, lalu klik negara tujuanmu", wcari()) + f"<div class=tab><span>Dalam negeri</span><span class=on>Luar negeri</span></div><div class=bweb>{bola_negara(440, terbang)}<div class=isi>{kanan}</div></div>"


def w_jelajah_jp():
    return (kop("Jelajah beasiswa", "9 beasiswa di Jepang", wcari()) + f"<div class=terpilih style='margin-bottom:14px'>{bendera('jp', 60)}<div class=isi><b>Jepang</b><small>9 beasiswa, terdekat 18 hari lagi</small></div>{ke(tbl('Semua negara', 'tutup', 'dua'), 'Jelajah luar negeri', LARUT)}</div>"
            + chips(["Semua jenjang", "S1", "S2", "S3", "Penuh", "Segera tutup"]) + kol(web_baris(JP[0]) + web_baris(JP[2]), web_baris(JP[1]) + web_baris(JP[3])))


def w_tumpuk(depan, b1, b2, putar=0, x=0, cap=""):
    bel = lambda b, k: f"<div class='bel {k}'><span>{b[0]}</span><b>{b[1]}</b><small>{b[3]} hari</small></div>"  # noqa: E731
    isi = (f"<div class=gbr2>{logo_besar(depan, 120)}<span class=stempel>{depan[4]} dari {depan[5]} syarat</span>{cap}</div><div class=isi><small>{depan[2]}</small><h1>{depan[1]}</h1>"
           + "".join(f"<div class='alasan {c}'>{ik(n, 16)}<span>{t}</span></div>" for n, c, t in [("cek", "", "Bidangmu termasuk prioritas"), ("cek", "", "IPK 3,62 di atas batas 3,25"), ("kurang", "kr", "Transkrip belum diunggah")]) + chips([f"{depan[3]} hari lagi", "S1", "Dalam negeri"], 9) + "</div>")
    return f"<div class='tpk wtpk'>{bel(b2, 'b2')}{bel(b1, 'b1')}<div class=muka data-putar='{putar}' data-nama='Kartu {depan[0]}' data-ke='Kartu: digeser|{MORF}' data-geser=1 style='left:{x}px'>{isi}</div></div>"


def w_tombol(tuju="Kartu: digeser"):
    k = lambda t, i, j, kb, tj: ke(f"{tbl(t, i, j)}<kbd>{kb}</kbd>", tj, MORF).replace("<div ", "<div class=wtb ", 1)  # noqa: E731
    return "<div class=wtbs>" + k("Lewati", "balik", "dua", "Panah kiri", "Kartu: berikutnya") + k("Simpan", "simpan", "", "Panah kanan", tuju) + k("Buka detail", "panah", "dua", "Enter", "Detail") + "</div>"


def kop_rek():
    return ("<div class=kop><div class=isi><div style='display:flex;gap:6px;align-items:center'><h1>Untukmu</h1>" + ke(ik("titik", 22), "Rekomendasi: atur", LARUT, "color:var(--pri)") + "</div><small style='font-size:13px'>Dalam negeri, paling sesuai</small></div></div>")


def w_rek_atur():
    return w_rekomendasi() + "<div class='kartu wat'>" + _pilihan("Wilayah", [("gedung", "Dalam negeri"), ("dunia", "Luar negeri")], 0) + _pilihan("Urutkan", [("bintang", "Paling sesuai"), ("jam", "Tenggat terdekat")], 0) + _pilihan("Tampilan", [("kartu2", "Kartu"), ("daftar", "Daftar")], 0) + "</div>"


def w_rek(isi):
    return kop_rek() + chips(["Memenuhi 12", "Hampir 7", "Belum 4"]) + isi


def w_rekomendasi():
    return w_rek(w_tumpuk(DN[0], DN[1], DN[2]) + "<small class=hit>Kartu 1 dari 12. Seret kartu, tekan tombol, atau pakai papan ketik.</small>" + w_tombol())


def w_geser():
    return w_rek(w_tumpuk(DN[0], DN[1], DN[2], 6, 220, "<span class=cap>Simpan</span>") + "<small class=hit>Kartu 1 dari 12. Seret kartu, tekan tombol, atau pakai papan ketik.</small>" + w_tombol("Kartu: berikutnya"))


def w_berikut():
    return w_rek(w_tumpuk(DN[1], DN[2], DN[3]) + "<small class=hit>Kartu 2 dari 12. Seret kartu, tekan tombol, atau pakai papan ketik.</small>" + w_tombol()) + f"<div class='snek wsnek'>{ik('simpan', 18)}<span class=isi>Beasiswa Unggulan disimpan</span>{ke('<b>Urungkan</b>', 'Rekomendasi', MORF)}</div>"


def w_daftar():
    return kop_rek() + chips(["Memenuhi 12", "Hampir 7", "Belum 4"]) + kol("".join(web_baris(b) for b in DN[:2]), "".join(web_baris(b) for b in DN[2:]))


def w_panduan():
    langkah = "".join(f"<div class=pl>{g}<b>{j}</b><small>{k}</small></div>" for g, j, k in [
        (f"<i class=ok>{ik('simpan', 24)}</i>", "Seret ke kanan", "Simpan. Tenggatnya masuk Kalender."), (f"<i>{ik('balik', 24)}</i>", "Seret ke kiri", "Lewati. Bisa dimunculkan lagi."), (f"<i>{ik('daftar', 24)}</i>", "Titik tiga di samping judul", "Ganti wilayah dan urutan.")])
    return web.kerangka("umum", "Rekomendasi", w_rekomendasi()) + f"<div class=tirai></div><div class='kartu wpand'><h2>Cara memilih beasiswa</h2><div class=pls>{langkah}</div>{ke(tbl('Mulai', 'cek'), 'Rekomendasi', LARUT, 'display:inline-block')}</div>"


def w_asisten():
    return web.asisten().replace("<small>Sumber: laman resmi penyelenggara</small>", ke(sumber(True), "Asisten: sumber", LARUT))


def w_mulai():
    sesi = kartu(tbl("Percakapan baru", "tambah", "", True) + "<div style='height:12px'></div>" + "".join(ke(mini(t, k, bulatik("obrol"), None), "Asisten", LARUT) for t, k in [("Beasiswa Jepang", "Hari ini"), ("Syarat IPK LPDP", "Kemarin"), ("Berkas KIP Kuliah", "Minggu lalu")]))
    isi = kartu("<div class='mulai wmulai'>" + ke(tbl("Mulai bertanya", "obrol"), "Asisten", LARUT, "display:inline-block") + ke("<b>Lanjutkan: Beasiswa Jepang</b>", "Asisten", LARUT) + chips(["Tenggat paling dekat", "Berkas yang disiapkan"], 9)
                + f"</div><div class=tulis><span class=isi>Tulis pertanyaan</span><i>{ik('kirim', 20)}</i></div>")
    return kop("Asisten", "Jawaban dari data beasiswa di SMART") + kol(sesi, isi, lebar=[1, 3.3])


def w_sumber():
    return web.kerangka("umum", "Asisten", w_asisten()) + "<div class=tirai></div><div class='kartu wpand'><h2>Sumber jawaban</h2><p style='margin:4px 0 14px;color:var(--sub)'>Data yang dipakai untuk menjawab</p>" + web_baris(B[0]) + web_baris(B[1]) + mini("Profil akademikmu", "IPK, jenjang, bidang", bulatik("orang"), None) + ke(tbl("Tutup", None, "dua"), "Asisten", LARUT, "display:inline-block;margin-top:6px") + "</div>"


def w_foto():
    return web.kerangka("umum", "Profil", web.profil()) + f"<div class=tirai></div><div class='kartu wpand'><h2>Atur foto profil</h2><div style='display:flex;gap:24px;margin:16px 0'><div class=potong style='margin:0;height:260px;width:260px'>{orang_foto(220)}</div><div class=isi><div class=jatuh>{ik('gambar', 28)}<b>Seret foto ke sini</b><small>JPG, PNG, atau WebP sampai 5 MB</small></div><div class=geserz><small>Kecil</small><div class=rel><i></i></div><small>Besar</small></div><div class=mini style='box-shadow:none'>{bulatik('perisai', 'ok')}<div class=isi><b>Disimpan terenkripsi</b><small>Lokasi dan data kamera dibuang</small></div></div></div></div>{tbl('Pakai foto ini', 'cek')}</div>"


def w_pita(p):
    return lambda: kop("Selamat malam, Adam", "12 beasiswa memenuhi syaratmu", wcari()) + p() + web.beranda().split("</div>", 1)[1][web.beranda().split("</div>", 1)[1].index("<div class=grid>"):]


w_luring = w_pita(lambda: pita("luring", "Luring. Menampilkan data per 23 Des, 08.10. Perubahanmu tetap tersimpan di peramban ini.", "2 menunggu"))
w_sinkron = w_pita(lambda: pita("ok", "Tersambung lagi. 2 perubahan terkirim dan 6 beasiswa baru masuk.", "Lihat"))


def w_versi():
    v = lambda j, n, k, on: f"<div class='kartu versi {'pilih' if on else ''}'><small>{j}</small><b>{n}</b><small>{k}</small></div>"  # noqa: E731
    return web.kerangka("umum", "Beranda", w_luring()) + f"<div class=tirai></div><div class='kartu wpand'><h2>Pilih data yang benar</h2><p style='margin:6px 0 16px;color:var(--sub)'>IPK diubah di sini dan di ponsel saat peramban luring. Yang lain sudah digabung sendiri.</p><div style='display:flex;gap:14px;margin-bottom:18px'>{v('Di peramban ini', '3,70', 'Hari ini, 09.12', 1)}{v('Di ponsel', '3,65', 'Hari ini, 08.47', 0)}</div>{ke(tbl('Pakai 3,70', 'cek'), 'Tersinkron', LARUT, 'display:inline-block')}</div>"


def w_privasi():
    d = [("perisai", "Terkunci di server", "Profil, percakapan, memori, dokumen, dan foto dienkripsi AES-256"), ("luring", "Terkunci di peramban", "Data luring dienkripsi dan dihapus saat keluar"), ("bintang", "Dibaca asisten seperlunya", "Nama, email, dan nomor disamarkan sebelum dikirim")]
    return kop("Privasi dan keamanan", "Siapa yang bisa membaca datamu, dan caramu mengaturnya") + kol("".join(mini(j, k, bulatik(n, "ok"), None) for n, j, k in d), f"<div class=mini><div class=isi><b>Pakai memori saat menjawab</b><small>Matikan bila tidak ingin data pribadi dipakai</small></div>{saklar(True)}</div>" + mini("Unduh semua dataku", "Berkas JSON", bulatik("unggah")) + mini("Hapus akun dan data", "Tidak dapat dibatalkan", bulatik("kurang", "er")))


def u(menu, fn):
    return lambda: web.kerangka("umum", menu, fn())


W = [
    ("Mahasiswa", "Cari", lambda: w_palet("")), ("Mahasiswa", "Cari: hasil", lambda: w_palet("jepang")), ("Mahasiswa", "Bola dunia: terbang", u("Jelajah", lambda: w_jelajah_ln(True))), ("Mahasiswa", "Jelajah: Jepang", u("Jelajah", w_jelajah_jp)),
    ("Mahasiswa", "Panduan kartu", w_panduan), ("Mahasiswa", "Rekomendasi: atur", u("Rekomendasi", w_rek_atur)), ("Mahasiswa", "Kartu: digeser", u("Rekomendasi", w_geser)), ("Mahasiswa", "Kartu: berikutnya", u("Rekomendasi", w_berikut)), ("Mahasiswa", "Rekomendasi, daftar", u("Rekomendasi", w_daftar)),
    ("Mahasiswa", "Asisten: mulai", u("Asisten", w_mulai)), ("Mahasiswa", "Asisten: sumber", w_sumber), ("Mahasiswa", "Foto profil", w_foto), ("Luring", "Luring", u("Beranda", w_luring)), ("Luring", "Dua versi", w_versi), ("Luring", "Tersinkron", u("Beranda", w_sinkron)), ("Luring", "Privasi", u("Pengaturan", w_privasi)),
]
GANTI_WEB = {"Beranda": u("Beranda", w_beranda), "Rekomendasi": u("Rekomendasi", w_rekomendasi), "Jelajah luar negeri": u("Jelajah", w_jelajah_ln), "Asisten": u("Asisten", w_asisten)}

CSS = """
.opsi{display:flex;gap:10px}.opsi>div{flex:1;display:flex;gap:8px;align-items:center;background:var(--card);border:2px solid var(--line);border-radius:16px;padding:13px 11px;font-size:13px;white-space:nowrap}.opsi>div b{flex:1;font-size:13px}.opsi .on{border-color:var(--pri);background:var(--a3);color:var(--pri)}.wat{position:absolute;left:28px;top:84px;width:420px;z-index:5;box-shadow:0 18px 50px rgba(28,24,96,.28)}
.bdr{display:flex;align-items:center;justify-content:center;background:var(--line);border-radius:5px;flex:none}
.ngrs{display:flex;gap:8px}.ngr{flex:1;text-align:center;background:var(--card);border-radius:16px;padding:10px 2px 8px;border:2px solid var(--card)}.ngr i{display:flex;height:28px;align-items:center;justify-content:center;color:var(--pri)}.ngr small{font-size:11px;margin-top:5px}.ngr em{font-style:normal;font-size:13px;font-weight:700}.ngr.on{border-color:var(--pri)}
.bngr{display:flex;gap:14px;align-items:center;height:50px;border-bottom:1px solid var(--line)}.bngr b{font-size:15px}
.terpilih{display:flex;gap:14px;align-items:center;background:var(--a3);border-radius:18px;padding:14px;margin-top:14px}.terpilih b{font-size:18px}
.segi{display:flex;background:var(--a3);border-radius:16px;padding:4px;margin-bottom:12px;width:100%}.segi>div{flex:1;display:flex;gap:8px;align-items:center;justify-content:center;height:40px;border-radius:12px;color:var(--sub);padding:0 18px}.segi>div.on{background:var(--card);color:var(--pri)}.kop .segi{width:auto;margin:0}
.tpk{position:relative;height:456px;margin-top:4px}.bel{position:absolute;display:flex;gap:8px;align-items:flex-start;border-radius:26px;height:120px;padding:9px 18px;color:#fff}.bel small{color:inherit;opacity:.8;margin-left:auto}.bel b{font-size:12px}.bel span{font-size:12px;font-weight:800}
.b2{left:28px;right:28px;top:0;background-image:linear-gradient(125deg,#0f1b5c 0%,#4b49c4 100%)}.b1{left:14px;right:14px;top:34px;background-image:linear-gradient(125deg,#4a2f92 0%,#a04a96 100%)}
.muka{position:absolute;top:68px;width:350px;height:384px;background:var(--card);border-radius:26px;padding:14px;box-shadow:0 12px 28px rgba(28,24,96,.16)}.muka h1{font-size:22px}
.gbr2{background-image:linear-gradient(125deg,#1b2576 0%,#5a379f 60%,#b04e92 100%);border-radius:18px;height:140px;display:flex;align-items:center;justify-content:center;position:relative;margin-bottom:12px}.lgb{display:flex;align-items:center;justify-content:center;background:#fff;border-radius:24px;font-size:30px;font-weight:800;border:1px solid var(--line)}
.cap{position:absolute;right:12px;top:12px;background:#178a55;color:#fff;border-radius:12px;padding:6px 14px;font-size:15px;font-weight:800}
.hit{text-align:center;margin-top:8px}
.snek{position:absolute;left:20px;right:20px;bottom:92px;background:var(--fg);color:var(--bg);border-radius:16px;padding:14px 16px;display:flex;gap:10px;align-items:center}
.pand{position:absolute;left:20px;right:20px;bottom:28px;background:var(--card);border-radius:26px;padding:20px}.pand p{color:var(--sub);margin:8px 0 18px}.pandb{display:flex;align-items:center}
.isyarat{position:absolute;left:0;right:0;top:300px;height:130px}.isyarat svg{position:absolute;left:145px;top:0}.isyarat b{position:absolute;left:145px;width:100px;text-align:center;top:92px;color:#fff;border-radius:12px;padding:7px 0}.jari{position:absolute;left:173px;top:32px;width:44px;height:44px;border-radius:22px;background:#fff;border:6px solid #9db8ee}
.sorot{position:absolute;left:12px;right:12px;top:92px;background:var(--card);border-radius:22px;padding:8px}.sorot .segi{margin:0}
.kcari{display:flex;gap:10px;align-items:center}.kcari .cari{flex:1}.fokus{border:2px solid var(--pri)}
.rw{display:flex;gap:12px;align-items:center;height:42px;color:var(--sub)}.rw .isi{color:var(--fg)}
.ngcs{display:flex;flex-wrap:wrap;gap:8px}.ngc{display:flex;gap:8px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px 12px;font-weight:600;font-size:13px}
.ketik{position:absolute;left:0;right:0;bottom:0;height:250px;background:var(--a3);padding:12px 4px}.ketik>div{display:flex;justify-content:center;gap:5px;margin-bottom:9px}.ketik i{width:33px;height:44px;border-radius:8px;background:var(--card);display:flex;align-items:center;justify-content:center;font-style:normal;font-size:17px}.ketik i.cr{width:96px;background:var(--pri);background-image:var(--tombol);color:var(--onpri);font-weight:700;font-size:14px}
.mulai{height:430px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;text-align:center}.mulai b{color:var(--pri)}.wmulai{height:380px}
.smb{display:flex;gap:8px;align-items:center;background:var(--bg);border-radius:12px;padding:9px 12px;margin-top:12px;color:var(--pri)}.asal{display:flex;gap:6px;color:var(--sub);align-items:center;margin-left:4px}
.kam{position:absolute;right:-4px;bottom:-4px;width:30px;height:30px;border-radius:15px;background:var(--pri);background-image:var(--tombol);color:var(--onpri);display:flex;align-items:center;justify-content:center;border:2px solid var(--card)}
.foto{display:block;flex:none}.potong{display:flex;align-items:center;justify-content:center;background:var(--a4);border-radius:28px;height:350px;margin:6px 0 18px}
.geserz{display:flex;gap:12px;align-items:center;margin-bottom:14px}.rel{flex:1;height:6px;border-radius:3px;background:var(--a3);position:relative}.rel i{position:absolute;left:55%;top:-9px;width:24px;height:24px;border-radius:12px;background:var(--pri);background-image:var(--tombol)}
.pita{display:flex;gap:10px;align-items:center;border-radius:16px;padding:12px 14px;margin-bottom:12px;font-size:13px;background:var(--a3);color:var(--fg)}.pita b{color:var(--pri);font-size:13px;flex:none}.pita.ok{background:var(--oks)}.pita.ok svg{color:var(--ok)}.pita.bentrok{background:var(--errs)}.pita.bentrok svg{color:var(--err)}
.versi{flex:1}.versi b{display:block;font-size:30px;margin:6px 0}
kbd{font-family:Inter;font-size:11px;font-weight:600;color:var(--sub);background:var(--bg);border:1px solid var(--line);border-radius:7px;padding:3px 7px;white-space:nowrap}
.wc{width:360px;height:46px}.palet{position:absolute;left:320px;top:70px;width:640px}.palet .mini,.palet .brs{background:var(--bg);box-shadow:none;margin:10px 0 0}.palet .ngc{background:var(--bg)}.pkaki{display:flex;gap:8px;align-items:center;margin-top:14px}
.bwadah{position:relative;display:flex;flex-direction:column;align-items:center;margin-top:12px}.bola{position:relative}.bola svg{display:block}
.pin{position:absolute;min-width:28px;height:28px;border-radius:14px;background:var(--card);color:var(--fg);border:2px solid var(--pri);font-size:12px;line-height:24px;text-align:center}
.bbaris{display:flex;gap:8px;align-items:center;width:100%;margin-top:10px}.bzum{display:flex;gap:8px}.bzum span{width:48px;height:48px;border-radius:14px;background:var(--card);color:var(--pri);display:flex;align-items:center;justify-content:center;border:1px solid var(--line)}
.bket{display:flex;gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:8px 14px;flex:1}.bket b{font-size:14px}
.bweb{display:flex;gap:28px;align-items:flex-start;margin-top:6px}.bweb .bwadah{width:480px;flex:none}.dua2{margin-top:0}.dua2 .petak{width:210px}.petakb{margin-top:10px;width:430px}
.petaks{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}.petak{width:188px;display:flex;gap:12px;align-items:center;background:var(--card);border-radius:16px;padding:12px}.petak b{font-size:13px}
.wtpk{height:460px;width:760px;margin:4px auto 0}.wtpk .muka{width:760px;height:380px;top:76px;display:flex;gap:24px;padding:20px}.wtpk .gbr2{width:270px;height:340px;margin:0;flex:none}.wtpk .muka h1{font-size:27px;margin-top:4px}.wtpk .bel{padding:11px 24px}.wtpk .bel b,.wtpk .bel span{font-size:14px}.wtpk .b1{top:38px}
.wtbs{display:flex;gap:18px;justify-content:center;margin-top:14px}.wtb{text-align:center}.wtb .btn{display:flex;margin-bottom:8px;min-width:150px}
.wsnek{left:480px;right:auto;width:400px;bottom:24px}
.wpand{position:absolute;left:300px;top:150px;width:680px;padding:26px}.pls{display:flex;gap:16px;margin:18px 0 22px}.pl{flex:1;background:var(--bg);border-radius:20px;padding:16px}.pl i{width:48px;height:48px;border-radius:24px;background:var(--a3);color:var(--pri);display:flex;align-items:center;justify-content:center;margin-bottom:12px}.pl i.ok{background:var(--oks);color:var(--ok)}.pl b{display:block;margin-bottom:4px}
"""


def pasang(daftar, ganti, tambahan):
    return [(g, n, ganti.get(n, f)) for g, n, f in daftar] + tambahan


# titik tekan bersama: tab bawah HP dan menu samping web
NAV_HP = {"Beranda": "Beranda", "Rekomendasi": "Panduan 1", "Jelajah": "Jelajah luar negeri", "Asisten": "Asisten: mulai"}
NAV_WEB = {"Beranda": "Beranda", "Rekomendasi": "Panduan kartu", "Jelajah": "Jelajah luar negeri", "Asisten": "Asisten: mulai", "Profil": "Foto profil", "Pengaturan": "Privasi"}
# berpindah sendiri sesudah sekian milidetik
OTOMATIS = {("mobile", "Menyinkronkan"): ("Data berbeda", 1800), ("mobile", "Layar pembuka"): ("Mulai 1", 1400), ("mobile", "Bola dunia: terbang"): ("Jelajah: Jepang", 750), ("web", "Bola dunia: terbang"): ("Jelajah: Jepang", 750), ("web", "Layar pembuka"): ("Daftar", 1400)}

ALUR = [
    ("Cari dari Beranda", "Kotak cari melebar dari tempatnya menjadi halaman Cari, bukan melompat ke halaman lain. Kembali membuatnya mengecil lagi",
     [("Beranda", "Ketuk kotak cari"), ("Cari", "Kotak naik 320 ms, papan ketik terbuka"), ("Cari: hasil", "Hasil muncul saat mengetik"), ("Jelajah: Jepang", "Ketuk negara atau beasiswa")],
     [("Beranda", "Klik kotak cari atau Ctrl K"), ("Cari", "Panel melayang, halaman tetap di belakang"), ("Cari: hasil", "Pilih dengan panah dan Enter"), ("Jelajah: Jepang", "Hasil terbuka")]),
    ("Negara tujuan", "Semua negara di basis data beserta bendera dan jumlah beasiswanya",
     [("Jelajah luar negeri", "Putar bola dunia, ketuk angka negaranya"), ("Bola dunia: terbang", "Bola berputar, busur emas dari Indonesia, 650 ms"), ("Pilih negara", "Atau pilih dari daftar"), ("Jelajah: Jepang", "Saringan aktif, tekan silang untuk kembali")],
     [("Jelajah luar negeri", "Seret bola dunia, klik negara atau petaknya"), ("Bola dunia: terbang", "Bola berputar ke negara itu, 650 ms"), ("Jelajah: Jepang", "Tekan Semua negara untuk kembali")]),
    ("Kartu yang bisa digeser", "Kartu tampak bertumpuk. Panduan muncul sekali saat pertama dibuka dan bisa dibuka lagi dari menu",
     [("Panduan 1", "Jari bergerak ke kanan dua kali"), ("Panduan 2", "Jari bergerak ke kiri"), ("Panduan 3", "Titik tiga disorot"), ("Rekomendasi: atur", "Pilih wilayah dan urutan"), ("Rekomendasi, kartu", "Seret kartu"), ("Kartu: digeser", "Miring mengikuti jari, cap Simpan muncul"), ("Kartu: berikutnya", "Kartu di belakang naik, bisa diurungkan"), ("Rekomendasi, daftar", "Tekan Daftar")],
     [("Panduan kartu", "Muncul sekali"), ("Rekomendasi", "Seret atau pakai papan ketik"), ("Kartu: digeser", "Miring mengikuti tetikus"), ("Kartu: berikutnya", "Kartu di belakang naik"), ("Rekomendasi, daftar", "Tekan Daftar")]),
    ("Mulai bertanya", "Selalu mulai kosong dan polos, walau ada riwayat",
     [("Asisten: mulai", "Ketuk Mulai bertanya, kolom ketik aktif"), ("Asisten", "Pesan pertama mengisi layar"), ("Daftar percakapan", "Atau buka riwayat")],
     [("Asisten: mulai", "Klik Mulai bertanya atau pilih riwayat di kiri"), ("Asisten", "Pesan pertama mengisi layar")]),
    ("Sumber jawaban asisten", "Sumber hanya tampil di satu tempat",
     [("Asisten", "Ketuk 2 sumber"), ("Asisten: sumber", "Lembar naik, ketuk untuk membuka")],
     [("Asisten", "Klik 2 sumber"), ("Asisten: sumber", "Klik untuk membuka")]),
    ("Foto profil", "Foto dipotong, data lokasinya dibuang, lalu disimpan terenkripsi di server SMART",
     [("Akun", "Ketuk foto"), ("Foto: pilih", "Kamera atau galeri"), ("Foto: atur", "Geser dan perbesar"), ("Akun, dengan foto", "Foto terpasang")],
     [("Foto profil", "Seret foto, atur, simpan")]),
    ("Luring dan sinkron", "Aplikasi tetap dipakai tanpa internet. Saat tersambung, perubahan dikirim dan data beasiswa terbaru diambil sendiri",
     [("Luring", "Pita menyebut umur data"), ("Antrean perubahan", "Yang menunggu dikirim"), ("Menyinkronkan", "Tersambung, berjalan sendiri"), ("Data berbeda", "Hanya bila bagian yang sama berubah"), ("Dua versi", "Pilih yang benar"), ("Tersinkron", "Selesai, pita hilang sendiri"), ("Privasi", "Siapa yang bisa membaca data")],
     [("Luring", "Pita menyebut umur data"), ("Dua versi", "Hanya bila bentrok"), ("Tersinkron", "Selesai"), ("Privasi", "Siapa yang bisa membaca data")]),
]
