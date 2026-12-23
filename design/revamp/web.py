"""Layar web 1280 x 800. Setiap butir: (kelompok, nama, menu aktif, isi)."""

import mobil
from dasar import B, LOGO, thumb, maskot, tulisan, art, baris, bulatik, chips, ik, jd, kolom, kosong, lg, mini, saklar, syarat, tbl

MENU = {
    "umum": [("rumah", "Beranda"), ("bintang", "Rekomendasi"), ("cari", "Jelajah"), ("simpan", "Tersimpan"), ("kalender", "Kalender"), ("obrol", "Asisten"), ("berkas", "Dokumen"), ("orang", "Profil"), ("atur", "Pengaturan")],
    "instansi": [("grafik", "Ringkasan"), ("orang", "Data dosen"), ("unggah", "Unggah massal"), ("atur", "Pengaturan")],
    "admin": [("grafik", "Dashboard"), ("cek", "Antrean validasi"), ("dunia", "Sumber"), ("orang", "Pengajuan peran"), ("berkas", "Laporan"), ("atur", "Pengaturan")],
}


def kerangka(menu, aktif, isi, siapa=("AD", "Adam", "Mahasiswa")):
    s = "".join(f"<div class='{'on' if t == aktif else ''}'>{ik(n, 20)}<span>{t}</span></div>" for n, t in MENU[menu])
    return (f"<div class=sisi><div class=merek>{LOGO}{tulisan(94)}</div>{s}<div class=siapa><span class=ava>{siapa[0]}</span><div class=isi><b>{siapa[1]}</b><small>{siapa[2]}</small></div></div></div>"
            f"<div class=utama>{isi}</div>")


def kop(judul, ket="", aksi=""):
    return f"<div class=kop><div class=isi><h1>{judul}</h1><small>{ket}</small></div>{aksi}<span class=bulat>{ik('lonceng')}</span></div>"


def kol(*bagian, lebar=None):
    lebar = lebar or [1] * len(bagian)
    return "<div class=grid>" + "".join(f"<div style='flex:{w}'>{b}</div>" for w, b in zip(lebar, bagian)) + "</div>"


def kartu(isi, judul=""):
    return f"<div class=kartu>{'<h3 style=margin-top:0>' + judul + '</h3>' if judul else ''}{isi}</div>"


def angka(d):
    return "<div class=angka>" + "".join(f"<div>{ik(n)}<b>{v}</b><small>{t}</small></div>" for n, v, t in d) + "</div>"


def tabel(kepala, rows, lebar):
    def sel(nilai, w):
        return f"<div style='flex:{w}'>{nilai}</div>"

    return ("<div class=kartu><div class='tr th'>" + "".join(sel(k, w) for k, w in zip(kepala, lebar)) + "</div>"
            + "".join("<div class=tr>" + "".join(sel(v, w) for v, w in zip(r, lebar)) + "</div>" for r in rows) + "</div>")


def lencana(t, c=""):
    return f"<span class='lnc {c}'>{t}</span>"


def cari(t):
    return f"<div class=cari>{ik('cari', 20)}<span>{t}</span><i>{ik('saring', 18)}</i></div>"


def hero(judul, isi, aksi, gambar):
    return f"<div class=hero><div><b>{judul}</b><p>{isi}</p>{tbl(aksi, 'unggah')}</div>{art(gambar, 190)}</div>"


def masuk(daftar=False):
    kiri = (f"<div class=panel>{tulisan(150, '#ffffff')}<h1>{'Kenalan dulu, biar rekomendasinya pas.' if daftar else 'Halo lagi! Ada tenggat yang menunggumu.'}</h1><p>Dipantau dari laman resmi, dengan alasan di setiap rekomendasi.</p>"
            f"<div class=mk>{maskot(280, 'girang' if daftar else 'senang', '#a9c3ff')}</div><small>Rekomendasi membantu memilih, bukan jaminan diterima.</small></div>")
    if daftar:
        form = ("<h1>Buat akun</h1><small>Pilih peranmu lebih dulu.</small>" + chips(["Mahasiswa atau umum", "Dosen"]) + kolom("Nama lengkap", "Sesuai KTP atau KTM", "orang", True) + kolom("Email", "nama@kampus.ac.id", "kirim", True) + kolom("Kata sandi", "Minimal 8 karakter", "perisai", True) + tbl("Buat akun", "cek", "", True) + "<p class=tautan>Sudah punya akun? Masuk</p>")
    else:
        form = ("<h1>Masuk</h1><small>Gunakan email yang kamu daftarkan.</small><div style='height:22px'></div>" + kolom("Email", "nama@kampus.ac.id", "orang", True) + kolom("Kata sandi", "Kata sandimu", "perisai", True) + "<p class=tautan style='text-align:right;margin:0 0 14px'>Lupa kata sandi?</p>" + tbl("Masuk", "panah", "", True) + "<p class=tautan>Belum punya akun? Daftar</p>")
    return kiri + f"<div class=form>{form}</div>"


def beranda():
    kanan = kartu("".join(f"<div class=ag><div class=tgl><b>{t}</b><small>{bl}</small></div><div class=isi><b>{j}</b><small>{k}</small></div></div>" for t, bl, j, k in [("24", "Des", "Surat rekomendasi", "Tugas pribadi"), ("26", "Des", B[0][1], "Batas pendaftaran"), ("01", "Jan", B[1][1], "Ditutup")]), "Agenda")
    kiri = hero("Satu berkas lagi", "Unggah transkrip untuk Beasiswa Unggulan. Tutup 3 hari lagi.", "Unggah transkrip", "buku") + jd("Tenggat terdekat") + "".join(baris(b) for b in B[:3])
    return kop("Selamat malam, Adam", "12 beasiswa memenuhi syaratmu", cari("Cari beasiswa")) + kol(kiri, angka([("cek", "12", "Memenuhi"), ("simpan", "4", "Disimpan"), ("jam", "2", "Segera tutup")]) + "<div style='height:14px'></div>" + kanan, lebar=[2, 1])


def rekomendasi():
    kartu_besar = (f"<div class=besar><div class=gbr>{art('pesawat', 260)}<span class=stempel>Cocok di 4 hal</span></div><div class=isi><small>{B[1][2]}</small><h1>{B[1][1]}</h1>"
                   + "".join(f"<div class='alasan {c}'>{ik(n, 16)}<span>{t}</span></div>" for n, c, t in [("cek", "", "Bidangmu termasuk prioritas"), ("cek", "", "IPK 3,62 di atas batas 3,00"), ("kurang", "kr", "Skor IELTS belum ada")])
                   + chips(["9 hari lagi", "S2", "Luar negeri"], 9) + f"<div class=tmbl>{tbl('Lewati', 'tutup', 'dua')}{tbl('Simpan', 'simpan')}{tbl('Detail', 'panah', 'dua')}</div><small>Tombol panah kiri, atas, dan kanan juga bisa dipakai</small></div></div>")
    antre = kartu("".join(mini(b[1], f"{b[4]} dari {b[5]} syarat", lg(b, 40), None) for b in B), "Berikutnya")
    return kop("Rekomendasi untukmu", "Satu per satu, dengan alasannya", chips(["Kartu", "Daftar"])) + chips(["Memenuhi 12", "Hampir 7", "Belum 4"]) + kol(kartu_besar, antre, lebar=[2.3, 1])


def jelajah():
    return kop("Jelajah beasiswa", "409 beasiswa terbit", cari("Cari nama atau penyelenggara")) + "<div class=tab><span class=on>Semua</span><span>Luar negeri</span></div>" + chips(["Semua jenjang", "S1", "S2", "S3", "Penuh", "Segera tutup"]) + kol("".join(baris(b) for b in B), "".join(baris(b) for b in [B[2], B[3], B[1], B[0]]))


def jelajah_ln():
    negara = "".join(mini(n, f"{j} beasiswa", f"<span class=lg style='width:40px;height:40px;background:{w}'>{k}</span>", "panah", "pilih" if k == "AU" else "") for k, n, j, w in [("AU", "Australia", 38, "#1d3f8f"), ("JP", "Jepang", 27, "#b8325a"), ("GB", "Inggris", 31, "#40326b"), ("DE", "Jerman", 19, "#333333"), ("KR", "Korea", 14, "#0b6fa4")])
    tengah = f"<div class=peta>{art('globe', 330)}</div>"
    return kop("Mau kuliah di mana?", "Pilih negara tujuan") + "<div class=tab><span>Semua</span><span class=on>Luar negeri</span></div><div style='height:14px'></div>" + kol(negara, tengah + jd("Australia", "38 beasiswa") + baris(B[1]) + baris(("RT", "Research Training", "Pemerintah Australia", 60, 3, 5, "#0e7490")), lebar=[1, 2.2])


def detail():
    fakta = angka([("jam", "3 hari", "Tenggat 26 Desember"), ("uang", "Penuh", "Pendanaan"), ("toga", "S1", "Jenjang")])
    kiri = f"<div class=spanduk>{lg(B[0], 60)}<div class=isi><h1>{B[0][1]}</h1><small>{B[0][2]}</small></div>{art('kalender', 160)}</div>{fakta}<div style='height:14px'></div>" + kartu(syarat(), "Syarat, 3 dari 4 terpenuhi")
    kanan = kartu(tbl("Saya akan daftar", "cek", "", True) + "<div style='height:8px'></div>" + tbl("Simpan", "simpan", "dua", True) + "<p class=tautan>Buka laman resmi penyelenggara</p>") + "<div style='height:14px'></div>" + kartu(mini("Transkrip nilai", "Belum diunggah", bulatik("berkas", "er"), "unggah") + mini("KTM", "Siap", bulatik("berkas", "ok"), "cek"), "Berkas wajib")
    return kop("Detail beasiswa") + kol(kiri, kanan, lebar=[2, 1])


def persiapan():
    def lajur(j, d):
        return f"<div class=lajur><h3>{j}</h3>" + "".join(f"<div class=kartu><div class=baris2>{lg(b, 36)}<div class=isi><b>{b[1]}</b><small>{k}</small></div></div><div class=prog><i style='width:{p}%'></i></div></div>" for b, k, p in d) + "</div>"

    return (kop("Tersimpan dan persiapan", "Geser kartu untuk memindahkan tahap") + "<div class=grid>" + lajur("1. Disimpan", [(B[2], "21 hari lagi", 25), (B[3], "34 hari lagi", 25)]) + lajur("2. Akan daftar", [(B[1], "9 hari lagi", 50)])
            + lajur("3. Siapkan berkas", [(B[0], "3 hari, kurang transkrip", 70)]) + lajur("4. Sudah daftar", [(("KS", "KIP Kuliah", "", 0, 0, 0, "#a16207"), "Terkirim 2 Desember", 100)]) + "</div>")


def kalender():
    tanda = {24: ("Surat rekomendasi", ""), 26: ("Unggulan", "er"), 1: ("Australia Awards", ""), 13: ("Tanoto", "")}
    hari = "".join(f"<div class='hr'>{h}</div>" for h in ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"])
    sel = ""
    for i, t in enumerate([30] + list(range(1, 32)) + [1, 2, 3]):
        x = tanda.get(t) if (0 < i <= 31 or t == 1) else None
        if t == 1 and i < 30:
            x = None
        sel += f"<div class='sl {'kini' if t == 23 and i < 31 else ''}'><b>{t}</b>{lencana(x[0], x[1]) if x else ''}</div>"
    agenda = kartu("".join(mini(j, k, d, None) for d, j, k in [(bulatik("berkas"), "Surat rekomendasi", "24 Des, tugas"), (lg(B[0], 40), B[0][1], "26 Des"), (lg(B[1], 40), B[1][1], "1 Jan")]) + tbl("Tambah tugas", "tambah", "", True), "Agenda tenggatmu")
    return kop("Kalender", "Desember 2026", chips(["Bulan", "Agenda"])) + kol(kartu(f"<div class=bln>{hari}{sel}</div>"), agenda, lebar=[2.4, 1])


def asisten():
    sesi = kartu(tbl("Percakapan baru", "tambah", "", True) + "<div style='height:12px'></div>" + "".join(mini(t, k, bulatik("obrol"), None, "pilih" if i == 0 else "") for i, (t, k) in enumerate([("Beasiswa Jepang", "Hari ini"), ("Syarat IPK LPDP", "Kemarin"), ("Berkas KIP Kuliah", "Minggu lalu")])))
    isi = kartu("<div class='gel aku'>Beasiswa apa yang tenggatnya dekat?</div><div class=gel>Ada 2 beasiswa dengan tenggat kurang dari 10 hari: Beasiswa Unggulan (3 hari) dan Australia Awards (9 hari).<small>Sumber: laman resmi penyelenggara</small></div>"
                "<div class='gel aku'>Rumus IPK?</div><div class=gel>IPK = &#931;(SKS &#215; bobot) / &#931; SKS</div>" + chips(["Syarat Unggulan", "Peluang saya"], 9) + f"<div class=tulis><span class=isi>Tanya soal beasiswa</span><i>{ik('kirim', 20)}</i></div>")
    atur = kartu("".join(mini(j, k, bulatik(n), None, "pilih" if i == 0 else "") for i, (n, j, k) in enumerate([("bintang", "Otomatis", "Disarankan"), ("dunia", "Server", "Paling lengkap")])) + f"<div class=mini><div class=isi><b>Pakai memori</b><small>Lebih personal</small></div>{saklar(True)}</div>", "Pengaturan Asisten")
    return kop("Asisten", "Jawaban dari data beasiswa di SMART") + kol(sesi, isi, atur, lebar=[1, 2.3, 1])


def dokumen():
    rows = [[f"<b>{n}</b>", j, h, lencana(s, c), ik("titik", 18)] for n, j, h, s, c in [("Transkrip Semester 4.pdf", "Transkrip", "IPK 3,62", "Terbaca", "ok"), ("Sertifikat TOEFL.pdf", "Sertifikat", "Skor 520", "Terbaca", "ok"), ("CV.pdf", "CV", "Sedang dibaca", "Menunggu", ""), ("Surat rekomendasi.pdf", "Surat", "Tidak terbaca", "Gagal", "er")]]
    return kop("Dokumen saya", "Isi dokumen dipakai untuk melengkapi profil") + f"<div class=jatuh>{ik('unggah', 30)}<b>Letakkan berkas di sini</b><small>PDF atau gambar</small></div><div style='height:14px'></div>" + tabel(["Nama", "Jenis", "Terbaca", "Status", ""], rows, [3, 1.5, 1.5, 1, .3])


def profil():
    a = kartu(kolom("Nama lengkap", "Adam") + kolom("Kampus", "UIN Maulana Malik Ibrahim") + kolom("Program studi", "Teknik Informatika") + kolom("Domisili", "Malang"), "Identitas")
    b = kartu(kolom("Jenjang", "S1") + kolom("Semester", "5") + kolom("IPK", "3,62") + kolom("IPS terakhir", "3,70"), "Akademik")
    c = kartu("<b style='font-size:30px'>80%</b><small>Kelengkapan untuk rekomendasi</small><div class=prog><i style='width:80%'></i></div>" + mini("Skor bahasa", "Belum diisi", bulatik("tambah", "er")) + mini("Penghasilan orang tua", "Belum diisi", bulatik("tambah", "er")), "Lengkapi")
    return kop("Profil saya", "", tbl("Simpan", "cek")) + chips(["Akademik", "Bahasa", "Ekonomi dan kondisi khusus", "Prestasi", "Minat"]) + kol(a, b, c)


def notifikasi():
    d = "".join(mini(j, k, bulatik(n, c), None) for n, c, j, k in [("jam", "er", "Unggulan ditutup 3 hari lagi", "Transkrip belum diunggah"), ("bintang", "", "3 beasiswa baru cocok", "Lihat di Rekomendasi"), ("cek", "ok", "Transkrip selesai dibaca", "IPK 3,62 ditambahkan ke profil"), ("kalender", "", "Tugas besok", "Minta surat rekomendasi")])
    return kop("Notifikasi", "2 belum dibaca", tbl("Tandai semua dibaca", "cek", "dua")) + kol(d, kosong("amplop", "Pengingat lewat surel", "Atur kapan kamu ingin diingatkan.", "Atur pengingat"), lebar=[2, 1])


def memori():
    d = "".join(f"<div class='mini {'' if o else 'mati'}'>{bulatik(n)}<div class=isi><small>{k}</small><b>{j}</b><small>{asal}</small></div>{ik('panah', 18)}{saklar(o)}</div>" for n, k, j, asal, o in mobil.BUTIR)
    rail = f"<div class=hero><div><b>Pakai memori</b><p>Jawaban lebih personal, sedikit lebih lambat.</p>{saklar(True)}</div>{art('tunas', 110)}</div>" + "<div style='height:12px'></div>" + kartu("<b>3 dari 4 dipakai</b><div class=prog><i style='width:75%'></i></div><small>Sekitar 42 token per pertanyaan. Terenkripsi, hanya kamu yang bisa melihat.</small>", "")
    return kop("Memori Pintar", "Yang diingat asisten tentang kamu", tbl("Tambah", "tambah")) + chips(["Semua 4", "Keahlian 1", "Prestasi 1", "Organisasi 1"]) + kol(d, rail, lebar=[2, 1])


def pengaturan():
    a = kartu("<small>Tema</small>" + chips(["Ikuti sistem", "Terang", "Gelap"]) + f"<div class=mini><div class=isi><b>Pengingat surel</b></div>{saklar(True)}</div><div class=mini><div class=isi><b>Pengingat di peramban</b></div>{saklar(False)}</div>", "Tampilan dan pengingat")
    b = kartu(kolom("Email", "adam@contoh.ac.id") + kolom("Kata sandi lama", "••••••••") + kolom("Kata sandi baru", "Minimal 8 karakter") + tbl("Simpan", "cek", "", True), "Akun")
    c = kartu(tbl("Ekspor data", "unggah", "dua", True) + "<div style='height:10px'></div>" + tbl("Keluar", "keluar", "dua", True) + "<div style='height:10px'></div>" + tbl("Hapus akun", None, "bahaya", True), "Data milikmu")
    return kop("Pengaturan") + kol(a, b, c)


def beranda_dosen():
    kiri = hero("Isi skor bahasa", "Dua beasiswa S3 memintanya.", "Isi skor", "medali") + jd("Tenggat terdekat") + baris(("LP", "LPDP Doktoral", "Kementerian Keuangan", 14, 4, 5, "#7c3aed")) + baris(("BD", "BPI Dosen", "Kemendiktisaintek", 40, 5, 6, "#0e7490")) + baris(("DA", "DAAD Research Grants", "DAAD", 62, 2, 4, "#b45309"))
    kanan = angka([("berkas", "12", "Publikasi"), ("grafik", "48", "Sitasi")]) + "<div style='height:14px'></div>" + kartu(mini("Minat riset", "Pembelajaran mesin", bulatik("bintang")) + mini("Jenjang target", "S3", bulatik("toga")), "Profil akademik")
    return kop("Selamat malam, Bu Sari", "Studi lanjut dan riset", cari("Cari beasiswa")) + kol(kiri, kanan, lebar=[2, 1])


def profil_dosen():
    a = kartu(kolom("NIDN", "0000000000") + kolom("Jabatan fungsional", "Lektor") + kolom("Pendidikan terakhir", "S2 Informatika") + kolom("Jenjang target", "S3") + kolom("Minat riset", "Pembelajaran mesin"), "Data akademik")
    b = kartu("".join(mini(t, k, bulatik("berkas"), None) for t, k in [("Judul publikasi contoh satu", "2025, 3 sitasi"), ("Judul publikasi contoh dua", "2024, 8 sitasi"), ("Judul publikasi contoh tiga", "2023, 11 sitasi")]) + tbl("Ambil publikasi saya", "unggah", "dua", True), "Publikasi")
    return kop("Profil dosen", "Publikasi hanya diambil saat kamu menekan tombolnya", tbl("Simpan", "cek")) + kol(a, b)


AI = ("AK", "Admin Kampus", "Admin instansi")
AS = ("AS", "Admin", "Admin sistem")


def bar(d):
    return "".join(f"<div style='margin-bottom:10px'><small>{t}, {n}</small><div class=prog><i style='width:{p}%'></i></div></div>" for t, n, p in d)


def instansi():
    return (kop("Ringkasan dosen", "Data instansi Anda", tbl("Unggah data dosen", "unggah")) + angka([("orang", "89", "Total dosen"), ("cek", "51", "Profil lengkap"), ("toga", "37", "Menargetkan S3")]) + "<div style='height:14px'></div>"
            + kol(kartu(bar([("Lektor", 42, 70), ("Asisten Ahli", 31, 52), ("Lektor Kepala", 12, 20), ("Guru Besar", 4, 8)]), "Jabatan fungsional"), kartu(bar([("S2", 63, 71), ("S3", 26, 29)]), "Pendidikan terakhir"), kartu(bar([("Pembelajaran mesin", 14, 60), ("Jaringan", 9, 38), ("Matematika terapan", 7, 30)]), "Minat riset teratas")))


def data_dosen():
    rows = [[f"<b>Dosen {i}</b>", p, j, t, lencana(s, c)] for i, p, j, t, s, c in [("A", "Informatika", "Lektor", "S3", "Lengkap", "ok"), ("B", "Matematika", "Asisten Ahli", "S3", "Belum lengkap", "er"), ("C", "Biologi", "Lektor", "S3", "Lengkap", "ok"), ("D", "Fisika", "Lektor Kepala", "Riset", "Lengkap", "ok"), ("E", "Informatika", "Asisten Ahli", "S3", "Belum lengkap", "er")]]
    return kop("Data dosen", "89 dosen", cari("Cari nama, NIDN, NUPTK, atau program studi")) + tabel(["Nama", "Program studi", "Jabatan", "Target", "Profil"], rows, [2, 2, 1.5, 1, 1.2])


def unggah():
    a = kartu(f"<div class=jatuh>{ik('unggah', 30)}<b>Letakkan CSV atau XLSX</b><small>Paling besar 2 MB</small></div><p class=tautan>Unduh templat CSV</p>", "Langkah 1: pilih berkas")
    b = tabel(["Baris", "Nama", "Hasil"], [["2", "Dosen A", lencana("Baru", "ok")], ["3", "Dosen B", lencana("Diperbarui")], ["4", "Dosen C", lencana("NIDN salah", "er")]], [.6, 2, 1])
    return kop("Unggah massal") + kol(a, "<h3 style='margin-top:0'>Langkah 2: pratinjau</h3>" + b + "<div style='height:12px'></div>" + tbl("Simpan 2 baris", "cek", "", True))


def ajukan():
    a = kartu(kolom("Nama instansi", "Universitas Contoh") + kolom("Jabatan Anda", "Staf kepegawaian") + kolom("Email resmi", "nama@kampus.ac.id") + kolom("Catatan", "Alasan pengajuan") + tbl("Kirim pengajuan", "kirim", "", True), "Data pengajuan")
    return kop("Ajukan admin instansi", "Disetujui oleh admin sistem") + kol(a, kosong("tas", "Belum ada pengajuan", "Status pengajuanmu akan tampil di sini.", "Pelajari syaratnya"), lebar=[1.5, 1])


def admin():
    perlu = kartu("".join(mini(j, k, bulatik(n, c)) for n, c, j, k in [("cek", "er", "12 beasiswa perlu diperiksa", "Antrean validasi"), ("dunia", "er", "3 sumber gagal dipantau", "Kelola sumber"), ("orang", "", "2 pengajuan peran menunggu", "Pengajuan")]), "Perlu tindakan")
    return kop("Dashboard admin", "", tbl("Buka antrean validasi", "cek")) + angka([("cek", "409", "Beasiswa terbit"), ("jam", "12", "Menunggu validasi"), ("dunia", "86", "Sumber terpantau"), ("orang", "64", "Mahasiswa terdaftar")]) + "<div style='height:14px'></div>" + kol(perlu, kartu(bar([("Terbit", 409, 80), ("Antre", 12, 12), ("Ditolak", 94, 24)]), "Beasiswa per status"), lebar=[1.6, 1])


def antrean():
    rows = [[ik("kurang", 16), f"<b>{a}</b>", s, lencana(c, "er"), tbl("Periksa", None, "dua")] for a, s, c in [("Beasiswa Contoh Daerah", "Portal informasi", "Tenggat tidak tertulis"), ("Program Contoh Luar Negeri", "Laman resmi", "Isi terlalu sedikit"), ("Beasiswa Contoh Peduli", "Portal informasi", "Perlu dicek ulang"), ("Magang Contoh", "Kemahasiswaan", "Bukan beasiswa")]]
    return kop("Antrean validasi", "Belum terbit, perlu diperiksa", chips(["Menunggu", "Perlu diperiksa", "Ditolak"])) + f"<div class=mini><div class=isi><b>Validasi otomatis oleh AI</b><small>Butir yang ragu tetap masuk antrean</small></div>{saklar(True)}</div>" + tabel(["", "Beasiswa", "Sumber", "Alasan", ""], rows, [.3, 2.5, 1.5, 1.7, .9])


def antrean_detail():
    a = kartu(kolom("Nama", "Beasiswa Contoh Daerah") + kolom("Penyelenggara", "Pemerintah daerah") + kolom("Tenggat", "Belum diisi", "kalender") + kolom("Jenjang", "S1") + kolom("Tautan resmi", "contoh.go.id/beasiswa"), "Data yang akan terbit")
    b = kartu("<p>Teks yang dibaca dari laman sumber ditampilkan di sini agar admin dapat membandingkan tanpa membuka tab lain.</p><p class=tautan>Buka laman sumber</p>", "Isi laman sumber")
    return kop("Periksa beasiswa", "Ditandai: tenggat tidak tertulis", tbl("Tolak", "tutup", "bahaya") + tbl("Simpan", None, "dua") + tbl("Terbitkan", "cek")) + kol(a, b)


def sumber():
    rows = [[f"<b>{n}</b>", j, w, lencana(s, c), saklar(o), tbl("Pantau sekarang", None, "dua")] for n, j, w, s, c, o in [("Laman Contoh A", "Resmi", "Hari ini 02.00", "Berhasil", "ok", True), ("Portal Contoh B", "Portal", "Hari ini 02.04", "Berhasil", "ok", True), ("Laman Contoh C", "Resmi", "Kemarin", "Gagal", "er", True), ("Portal Contoh D", "Portal", "Minggu lalu", "Nonaktif", "", False)]]
    return kop("Kelola sumber", "86 sumber", tbl("Tambah sumber", "tambah")) + tabel(["Nama", "Jenis", "Pemeriksaan terakhir", "Status", "Aktif", ""], rows, [2, 1, 1.5, 1, .7, 1.3])


def sumber_form():
    a = kartu(kolom("Nama sumber", "Laman Contoh E") + kolom("Alamat laman", "https://contoh.ac.id/beasiswa") + kolom("Jenis", "Resmi") + kolom("Jadwal pantau", "Setiap hari") + tbl("Simpan sumber", "cek", "", True), "Sumber baru")
    return kop("Tambah sumber") + kol(a, hero("Sebelum menambah", "Pastikan laman mengizinkan pengambilan lewat robots.txt.", "Uji ambil", "globe"), lebar=[1.5, 1])


def pengajuan():
    rows = [[f"<b>{n}</b>", i, t, tbl("Tolak", None, "bahaya") + " " + tbl("Setujui", None)] for n, i, t in [("Pemohon A", "Universitas Contoh", "Hari ini"), ("Pemohon B", "Institut Contoh", "Kemarin")]]
    return kop("Pengajuan peran", "", chips(["Menunggu", "Disetujui", "Ditolak"])) + tabel(["Pemohon", "Instansi", "Diajukan", ""], rows, [1.5, 2, 1, 1.6])


def laporan():
    return kop("Laporan sistem", "", tbl("Muat ulang", "grafik", "dua")) + angka([("dunia", "86", "Jumlah sumber"), ("cek", "409", "Beasiswa terbit"), ("orang", "64", "Mahasiswa terdaftar")]) + "<div style='height:14px'></div>" + kol(kartu(bar([("Terbit", 409, 80), ("Antre", 12, 12), ("Ditolak", 94, 24)]), "Beasiswa per status"), kartu("".join(mini(n, k, bulatik("dunia", c), None) for n, k, c in [("Laman Contoh A", "14 butir baru", "ok"), ("Portal Contoh B", "3 butir baru", "ok"), ("Laman Contoh C", "Gagal: waktu habis", "er")]), "Pemeriksaan sumber terakhir"))


def keadaan():
    sk = "".join("<div class=mini><i class=sk style='width:44px;height:44px'></i><div class=isi><i class=sk style='width:70%;height:12px'></i><i class=sk style='width:45%;height:10px;margin-top:8px'></i></div></div>" for _ in range(4))
    return kop("Keadaan layar", "Memuat, kosong, galat") + kol(sk, kosong("tas", "Belum ada yang disimpan", "Simpan dari Rekomendasi atau Jelajah.", "Jelajah beasiswa"), kosong("gunung", "Data belum bisa dimuat", "Datamu aman. Coba lagi beberapa saat lagi.", "Coba lagi"))


def U(nama, menu_aktif, fn):
    return ("Mahasiswa", nama, lambda: kerangka("umum", menu_aktif, fn()))


def D(nama, menu_aktif, fn):
    return ("Dosen", nama, lambda: kerangka("umum", menu_aktif, fn(), ("BS", "Bu Sari", "Dosen")))


def I(nama, menu_aktif, fn):
    return ("Admin", nama, lambda: kerangka("instansi", menu_aktif, fn(), AI))


def A(nama, menu_aktif, fn):
    return ("Admin", nama, lambda: kerangka("admin", menu_aktif, fn(), AS))


LAYAR = [
    ("Masuk", "Masuk", masuk), ("Masuk", "Daftar", lambda: masuk(True)),
    U("Beranda", "Beranda", beranda), U("Rekomendasi", "Rekomendasi", rekomendasi), U("Jelajah", "Jelajah", jelajah), U("Jelajah luar negeri", "Jelajah", jelajah_ln), U("Detail", "Jelajah", detail),
    U("Tersimpan dan persiapan", "Tersimpan", persiapan), U("Kalender", "Kalender", kalender), U("Asisten", "Asisten", asisten), U("Dokumen", "Dokumen", dokumen), U("Profil", "Profil", profil),
    U("Notifikasi", "", notifikasi), U("Memori Pintar", "Profil", memori), U("Pengaturan", "Pengaturan", pengaturan), U("Keadaan layar", "Tersimpan", keadaan),
    D("Beranda dosen", "Beranda", beranda_dosen), D("Profil dosen", "Profil", profil_dosen),
    I("Ringkasan instansi", "Ringkasan", instansi), I("Data dosen", "Data dosen", data_dosen), I("Unggah massal", "Unggah massal", unggah),
    ("Admin", "Ajukan admin instansi", lambda: kerangka("umum", "Pengaturan", ajukan())),
    A("Dashboard admin", "Dashboard", admin), A("Antrean validasi", "Antrean validasi", antrean), A("Periksa beasiswa", "Antrean validasi", antrean_detail), A("Sumber", "Sumber", sumber), A("Tambah sumber", "Sumber", sumber_form), A("Pengajuan peran", "Pengajuan peran", pengajuan), A("Laporan", "Laporan", laporan),
]
GELAP = ["Memori Pintar", "Beranda", "Rekomendasi", "Kalender", "Dashboard admin"]

CSS = """
.mini.mati{opacity:.55}
.web{width:1280px;height:800px}
.sisi{position:absolute;left:0;top:0;bottom:0;width:224px;background:var(--card);padding:20px 14px}.merek{display:flex;gap:10px;align-items:center;margin-bottom:20px;font-size:18px}
.sisi>div:not(.merek):not(.siapa){display:flex;gap:12px;align-items:center;padding:10px 12px;border-radius:14px;color:var(--sub);margin-bottom:3px}.sisi>div.on{background:var(--a3);color:var(--pri);font-weight:700}
.siapa{position:absolute;left:14px;right:14px;bottom:18px;display:flex;gap:10px;align-items:center}
.utama{position:absolute;left:224px;top:0;right:0;bottom:0;padding:22px 28px;overflow:hidden}
.kop{display:flex;gap:12px;align-items:center;margin-bottom:16px}.kop .cari{width:360px;height:46px}.kop .cip{margin:0}
.grid{display:flex;gap:18px;align-items:flex-start}.grid>div{min-width:0}
.panel{position:absolute;left:0;top:0;bottom:0;width:540px;background:var(--a4);color:#fff;padding:48px 64px}.panel p,.panel small{color:#c6d6f8}.mk{display:flex;justify-content:center;margin:26px 0}.panel h1{font-size:34px;margin:26px 0 12px}.panel small{font-size:13px}
.form{position:absolute;left:700px;top:150px;width:420px}.form .tautan{text-align:center;margin-top:18px}.form .btn{margin-top:8px}
.tautan{color:var(--pri);font-weight:700;font-size:13px;margin-top:12px}
.pilih{border:2px solid var(--pri)}
.tab{display:flex;width:320px;background:var(--a3);border-radius:16px;padding:4px}.tab span{flex:1;text-align:center;padding:8px;border-radius:12px;font-size:13px}.tab span.on{background:var(--card);font-weight:700;color:var(--pri)}
.besar{display:flex;gap:22px;background:var(--card);border-radius:28px;padding:18px;box-shadow:0 12px 28px rgba(11,31,68,.12)}.besar .gbr{width:320px;height:440px;background:var(--a3);border-radius:22px;display:flex;align-items:center;justify-content:center;position:relative;flex:none}.stempel{position:absolute;left:14px;top:14px;background:var(--a2);color:#2a1c00;border-radius:12px;padding:6px 12px;font-size:12px;font-weight:700}
.alasan{display:flex;gap:8px;align-items:center;margin-top:12px}.alasan svg{color:var(--ok)}.alasan.kr svg{color:var(--err)}.tmbl{display:flex;gap:10px;margin:40px 0 10px}
.peta{background:var(--a3);border-radius:24px;height:260px;display:flex;align-items:center;justify-content:center}
.spanduk{display:flex;gap:18px;align-items:center;background:var(--a3);border-radius:24px;padding:10px 20px;margin-bottom:14px}
.lajur{flex:1;background:var(--a3);border-radius:22px;padding:4px 12px 12px;min-height:520px}.lajur h3{margin:12px 4px}.lajur .kartu{margin-bottom:10px;padding:12px}.baris2{display:flex;gap:10px;align-items:center}
.bln{display:flex;flex-wrap:wrap}.bln>div{width:14.28%}.hr{font-size:12px;color:var(--sub);padding:4px 8px}.sl{height:100px;border-top:1px solid var(--line);padding:6px 4px}.sl b{font-size:13px;display:inline-block;padding:2px 6px}.sl.kini b{background:var(--a2);color:#2a1c00;border-radius:8px}.sl .lnc{display:block;margin-top:6px;white-space:nowrap;overflow:hidden}
.ag{display:flex;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}.tgl{width:36px;text-align:center}.tgl b{font-size:19px;display:block}
.gel{background:var(--bg);border-radius:18px 18px 18px 4px;padding:12px 14px;margin-bottom:10px;max-width:420px}.gel.aku{background:var(--pri);color:var(--onpri);margin-left:auto;border-radius:18px 18px 4px 18px;max-width:340px}.gel small{margin-top:6px}
.tulis{display:flex;align-items:center;height:54px;border-radius:27px;border:1px solid var(--a1);padding:0 5px 0 20px;color:var(--sub);margin-top:130px}.tulis i{width:44px;height:44px;border-radius:22px;background:var(--pri);color:var(--onpri);display:flex;align-items:center;justify-content:center}
.jatuh{border:2px dashed var(--a1);border-radius:22px;text-align:center;padding:22px}.jatuh svg{margin:0 auto 6px;color:var(--a1)}.jatuh b{display:block}
.tr{display:flex;gap:12px;align-items:center;padding:12px 4px;border-bottom:1px solid var(--line)}.th{font-size:12px;color:var(--sub);padding-top:0}
.lnc{display:inline-block;border-radius:10px;padding:4px 9px;font-size:12px;font-weight:700;background:var(--a3);color:var(--pri)}.lnc.ok{background:var(--oks);color:var(--ok)}.lnc.er{background:var(--errs);color:var(--err)}
.sk{display:block;border-radius:8px;background:var(--a3)}
"""
