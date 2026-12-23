"""Layar mobile 390 x 844. Setiap butir: (kelompok, nama, isi)."""

from dasar import B, thumb, art, maskot, tulisan, baris, bulatik, chips, ik, jd, kolom, kosong, lg, mini, saklar, syarat, tbl

NAV = [("rumah", "Beranda"), ("bintang", "Rekomendasi"), ("cari", "Jelajah"), ("kalender", "Kalender"), ("obrol", "Asisten")]


def nav(aktif):
    return "<div class=nav>" + "".join(f"<div class='{'on' if i == aktif else ''}'><i>{ik(n)}</i><small>{t}</small></div>" for i, (n, t) in enumerate(NAV)) + "</div>"


def status():
    return "<div class=stat><b>9:41</b><i></i></div>"


def kepala(nama, inisial, sapa="Selamat malam"):
    return f"<div class=kep><span class=ava>{inisial}</span><div class=isi><small>{sapa}</small><b style='font-size:17px'>{nama}</b></div><span class=bulat>{ik('lonceng')}</span></div>"


def atas(judul, kanan=None, kembali=True):
    kiri = f"<span class=bulat>{ik('balik')}</span>" if kembali else ""
    kn = f"<span class=bulat>{ik(kanan)}</span>" if kanan else ("<span style='width:44px'></span>" if kembali else "")
    return f"<div class=bar>{kiri}<h2 class=isi>{judul}</h2>{kn}</div>"


def cari(t="Cari beasiswa"):
    return f"<div class=cari>{ik('cari', 20)}<span>{t}</span><i>{ik('saring', 18)}</i></div>"


def kategori(d):
    return "<div class=kat>" + "".join(f"<div><i>{ik(n, 24)}</i><small>{t}</small></div>" for n, t in d) + "</div>"


def dasar_aksi(teks, ikon="unggah", kiri="obrol"):
    return f"<div class=dasar><span class=tny>{ik(kiri)}</span>{tbl(teks, ikon, '', True)}</div>"


def pembuka():
    return (f"<div class=tgh style='padding-top:70px'>{maskot(230, 'girang')}<div class=merk>{tulisan(170)}</div><h1>Beasiswa yang cocok, tenggat yang tidak terlewat</h1>"
            "<p class=ket>Nyala memantau laman resmi penyelenggara dan menjelaskan kenapa sebuah beasiswa sesuai untukmu.</p></div>"
            f"<div class=bawah>{tbl('Mulai', None, '', True)}<div style='height:10px'></div>{tbl('Saya sudah punya akun', None, 'dua', True)}<small class=tgh style='margin-top:14px'>Rekomendasi membantu memilih, bukan jaminan diterima.</small></div>")


def langit(judul, ket, rasa="senang"):
    return f"<div class=langitm><div class=isi>{tulisan(96, '#ffffff')}<h1>{judul}</h1><p>{ket}</p></div>{maskot(118, rasa, '#a9c3ff')}</div>"


def ajakan(tanya, aksi):
    return f"<p class=tgh style='margin-top:20px;font-size:13px'>{tanya} <u class=tautan>{aksi}</u></p>"


def masuk():
    return (langit("Halo lagi!", "Masuk untuk melihat tenggat dan rekomendasimu.") + "<div class=lembar2>" + kolom("Email", "nama@kampus.ac.id", "kirim", True) + kolom("Kata sandi", "Kata sandimu", "perisai", True)
            + "<div style='height:18px'></div>" + tbl("Masuk", "panah", "", True) + ajakan("Belum punya akun?", "Daftar Akun Baru") + "</div>")


def peran(n, j, k, on=False):
    return f"<div class='peran {'pilih' if on else ''}'>{ik(n, 30)}<b>{j}</b><small>{k}</small></div>"


def daftar():
    return (langit("Kenalan dulu", "Langkah 1 dari 2: siapa kamu?", "girang") + "<div class=lembar2><div class=duaperan>" + peran("toga", "Mahasiswa atau umum", "Beasiswa S1 sampai S3", True) + peran("gedung", "Dosen", "Studi lanjut dan riset")
            + "</div><div class=langkahd><i class=on></i><i></i></div>" + tbl("Lanjut", "panah", "", True) + "" + ajakan("Sudah punya akun?", "Masuk") + "</div>")


def daftar2():
    return (langit("Hampir selesai", "Langkah 2 dari 2: buat akunmu.") + "<div class=lembar2>" + kolom("Nama lengkap", "Sesuai KTP atau KTM", "orang", True) + kolom("Email", "nama@kampus.ac.id", "kirim", True)
            + kolom("Kata sandi", "Minimal 8 karakter", "perisai", True) + "<div class=langkahd><i class=on></i><i class=on></i></div>" + tbl("Buat akun", "cek", "", True) + ajakan("Sudah punya akun?", "Masuk") + "</div>")


def beranda():
    return (kepala("Adam", "AD") + "<div style='height:14px'></div>" + cari()
            + f"<div class=hero><div><b>Satu berkas lagi</b><p>Unggah transkrip untuk Beasiswa Unggulan</p>{tbl('Unggah', 'unggah')}</div>{art('buku', 132)}</div>"
            + kategori([("toga", "S1"), ("dunia", "Luar negeri"), ("uang", "Penuh"), ("jam", "Segera")]) + jd("Tenggat terdekat") + baris(B[0]) + baris(B[1]) + nav(0))


def rekomendasi():
    return (atas("Untukmu", "saring", False) + chips(["Memenuhi 12", "Hampir 7", "Belum 4"])
            + "<div class=tumpuk><i class=l1></i><i class=l2></i><div class=depan>"
            f"<div class=gbr>{art('pesawat', 220)}<span class=stempel>Cocok di 4 hal</span></div><small>{B[1][2]}</small><h1>{B[1][1]}</h1>"
            f"<div class=alasan>{ik('cek', 16)}<span>Bidangmu, Informatika, termasuk prioritas</span></div><div class=alasan>{ik('cek', 16)}<span>IPK 3,62 di atas batas 3,00</span></div>"
            f"<div class='alasan kr'>{ik('kurang', 16)}<span>Skor IELTS belum ada</span></div>{chips(['9 hari lagi', 'S2', 'Luar negeri'], 9)}</div></div>"
            f"<div class=geserb><div><span>{ik('tutup', 26)}</span><small>Lewati</small></div><div><span class=besar>{ik('simpan', 30)}</span><small>Simpan</small></div><div><span>{ik('panah', 26)}</span><small>Detail</small></div></div>" + nav(1))


def rekomendasi_habis():
    return (atas("Untukmu", "saring", False) + chips(["Memenuhi 12", "Hampir 7", "Belum 4"]) + "<div style='height:60px'></div>"
            + kosong("bintang", "Semua kartu sudah kamu lihat", "4 disimpan, 8 dilewati. Kartu baru muncul saat ada beasiswa yang cocok.", "Lihat yang disimpan")
            + "<p class=tautan style='text-align:center;margin-top:18px'>Tampilkan lagi yang dilewati</p>" + nav(1))


def jelajah():
    return (atas("Jelajah", "simpan", False) + cari("Cari nama atau penyelenggara") + "<div class=tab><span class=on>Semua</span><span>Luar negeri</span></div>"
            + chips(["Semua jenjang", "S1", "S2", "S3"]) + baris(B[0]) + baris(B[1]) + baris(B[2]) + baris(B[3]) + nav(2))


def jelajah_ln():
    negara = "".join(f"<div class='{'on' if i == 0 else ''}'><i style='background:{w}'>{k}</i><small>{n}</small></div>" for i, (k, n, w) in enumerate([("AU", "Australia", "#1d3f8f"), ("JP", "Jepang", "#b8325a"), ("GB", "Inggris", "#40326b"), ("DE", "Jerman", "#333333"), ("KR", "Korea", "#0b6fa4")]))
    return (atas("Jelajah", "simpan", False) + cari("Cari negara tujuan") + "<div class=tab><span>Semua</span><span class=on>Luar negeri</span></div>"
            + f"<div class=tgh>{art('globe', 170)}</div><div class=negara>{negara}</div>" + jd("Australia", "38 beasiswa") + baris(B[1]) + baris(("RT", "Research Training", "Pemerintah Australia", 60, 3, 5, "#0e7490")) + nav(2))


def detail():
    fakta = "".join(f"<div>{ik(n)}<b>{v}</b><small>{t}</small></div>" for n, v, t in [("jam", "3 hari", "Tenggat"), ("uang", "Penuh", "Pendanaan"), ("toga", "S1", "Jenjang")])
    return (f"<div class=puncak><div class=bar><span class=bulat>{ik('balik')}</span><span class=isi></span><span class=bulat>{ik('simpan')}</span></div><div class=tgh>{art('kalender', 200)}</div></div>"
            f"<div class=lembar><div class=kep>{lg(B[0], 48)}<div class=isi><h2>{B[0][1]}</h2><small>{B[0][2]}</small></div></div><div class=fakta>{fakta}</div>"
            f"<h3>Syarat, 3 dari 4 terpenuhi</h3>{syarat()}<p class=tautan style='margin-top:12px'>Buka laman resmi penyelenggara</p></div>" + dasar_aksi("Saya akan daftar", "cek"))


def persiapan():
    langkah = [("cek", "Disimpan", "12 Desember", "ok"), ("cek", "Akan daftar", "Masuk ke rencanamu", "ok"), ("unggah", "Siapkan berkas", "2 dari 3 siap, kurang transkrip", "kini"), ("kirim", "Daftar di laman resmi", "Tandai setelah mengirim", "")]
    t = "".join(f"<div class='titik {c}'><i>{ik(n, 20)}</i><div class=isi><b>{j}</b><small>{k}</small></div></div>" for n, j, k, c in langkah)
    return (atas("Persiapan", "titik") + f"<div class=malam>{art('bintang', 100)}<div class=isi><b>Tahap 3 dari 4</b><small>Beasiswa Unggulan, 3 hari lagi</small></div></div><div class=jalur>{t}</div>"
            + "<h3>Berkas wajib</h3>" + mini("Transkrip nilai", "Belum diunggah", bulatik("berkas", "er"), "unggah") + mini("KTM", "Siap", bulatik("berkas", "ok"), "cek") + mini("Surat rekomendasi", "Siap", bulatik("berkas", "ok"), "cek")
            + dasar_aksi("Unggah transkrip"))


def tersimpan():
    def k(b, tahap, ket, p):
        return f"<div class=kartu style='margin-bottom:12px'><div class=kep>{lg(b)}<div class=isi><b>{b[1]}</b><small>{ket}</small></div>{ik('panah', 18)}</div><div class=prog><i style='width:{p}%'></i></div><small>{tahap}</small></div>"

    return (atas("Tersimpan") + chips(["Disiapkan 2", "Disimpan 4", "Terkirim 1"]) + k(B[0], "Tahap 3 dari 4: siapkan berkas", "3 hari lagi", 70) + k(B[1], "Tahap 2 dari 4: akan daftar", "9 hari lagi", 45))


AGENDA = [("24", "Des", None, "Minta surat rekomendasi", "Tugas pribadi"), ("26", "Des", 0, "Beasiswa Unggulan", "Batas pendaftaran"), ("01", "Jan", 1, "Australia Awards", "Pendaftaran ditutup"), ("13", "Jan", 2, "Tanoto TELADAN", "Semua syarat terpenuhi")]


def agenda(n):
    return "".join(f"<div class=ag><div class=tgl><b>{t}</b><small>{bl}</small></div><div class=mini>{bulatik('berkas') if i is None else thumb(B[i], 42)}<div class=isi><b>{j}</b><small>{k}</small></div></div></div>" for t, bl, i, j, k in AGENDA[:n])


def kalender():
    hari = "".join(f"<div class='{c}'><small>{h}</small><b>{t}</b><i></i></div>" for h, t, c in [("Sen", 21, ""), ("Sel", 22, ""), ("Rab", 23, "kini"), ("Kam", 24, "tanda"), ("Jum", 25, ""), ("Sab", 26, "tanda"), ("Min", 27, "")])
    return (f"<div class=kopk>{status()}<div class=bar><h1 class=isi>Desember 2026</h1><span class=bulat>{ik('tambah')}</span></div><div class=minggu>{hari}</div><div class=tarik><i></i><small>Tarik untuk sebulan</small></div></div>"
            f"<h3>Agenda tenggatmu</h3>{agenda(4)}" + nav(3))


def kalender_bulan():
    tanda = {1: "tanda", 13: "tanda", 23: "kini", 24: "tanda", 26: "tanda"}
    kepala_hari = "".join(f"<small>{h}</small>" for h in ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"])
    sel = "<div class=kosongt></div>" + "".join(f"<div class='{tanda.get(t, '')}'><b>{t}</b><i></i></div>" for t in range(1, 32))
    return (f"<div class=kopk>{status()}<div class=bar><span class=bulat>{ik('balik')}</span><h2 class=isi style='text-align:center'>Desember 2026</h2><span class=bulat>{ik('panah')}</span></div><div class=bulanm>{kepala_hari}{sel}</div><div class=tarik><i></i><small>Dorong untuk menutup</small></div></div>"
            f"<h3>26 Desember</h3>{agenda(2)}" + nav(3))


def chat():
    return (atas("Beasiswa Jepang", "titik") + "<div class='gel aku'>Apa syarat Beasiswa Unggulan?</div><div class=gel><p>Ada 4 syarat utama. Tiga sudah kamu penuhi, transkrip belum diunggah.</p><small style='margin-top:8px'>Sumber: laman resmi penyelenggara</small></div>"
            "<div class='gel aku'>Kalau IPK minimalnya, rumusnya gimana?</div><div class=gel><p>IPK dihitung dari jumlah mutu dibagi jumlah SKS:</p><div class=rumus>IPK = &#931;(SKS &#215; bobot) / &#931; SKS</div></div>"
            + chips(["Kapan tenggatnya?", "Berkas apa saja?"], 9) + f"<div class=tulis><span class=isi>Tanya soal beasiswa</span><i>{ik('kirim', 20)}</i></div>" + nav(4))


def chat_menu():
    item = "".join(mini(j, k, bulatik(n), "panah") for n, j, k in [("tambah", "Percakapan baru", "Mulai dari awal"), ("obrol", "Daftar percakapan", "Buka yang lama"), ("atur", "Pengaturan Asisten", "Sumber jawaban, model di ponsel, mode luring"), ("grafik", "Statistik", "Pemakaian asisten"), ("unggah", "Cadangkan dan pulihkan", "Riwayat percakapan")])
    return chat() + f"<div class=tirai></div><div class=lbr><i class=gag></i>{item}</div>"


def asisten_atur():
    opsi = "".join(f"<div class='mini {'pilih' if o else ''}'>{bulatik(n)}<div class=isi><b>{j}</b><small>{k}</small></div>{ik('cek', 18) if o else ''}</div>" for n, j, k, o in [("bintang", "Otomatis", "Server, pindah ke ponsel saat luring", 1), ("dunia", "Server", "Paling lengkap, butuh internet", 0), ("luring", "Di ponsel", "Tanpa internet, lebih sederhana", 0)])
    return (atas("Pengaturan Asisten") + "<h3>Sumber jawaban</h3>" + opsi + "<h3>Model di ponsel</h3>" + mini("Model kecil, 1,1 GB", "Sudah diunduh", bulatik("unggah", "ok"), "titik")
            + f"<h3>Luring</h3><div class=mini><div class=isi><b>Mode luring</b><small>Data beasiswa disimpan di ponsel</small></div>{saklar(True)}</div><div class=mini><div class=isi><b>Pakai memori saat menjawab</b><small>Lebih personal, sedikit lebih lambat</small></div>{saklar(False)}</div>")


def akun():
    m = "".join(mini(j, k, bulatik(n)) for n, j, k in [("orang", "Profil akademik", "Lengkap 80 persen"), ("berkas", "Dokumen saya", "6 berkas"), ("simpan", "Tersimpan dan persiapan", "4 beasiswa"), ("bintang", "Memori Pintar", "Yang diingat asisten"), ("lonceng", "Notifikasi", "2 belum dibaca"), ("atur", "Pengaturan", "Tampilan, akun, data")])
    return atas("Akun") + f"<div class=kartu><div class=kep><span class=ava>AD</span><div class=isi><b>Adam</b><small>Mahasiswa, Teknik Informatika</small></div></div><div class=prog><i style='width:80%'></i></div><small>Isi skor bahasa agar rekomendasi lebih tepat</small></div><div style='height:14px'></div>" + m


def profil():
    return (atas("Profil akademik") + chips(["Akademik", "Identitas", "Bahasa", "Ekonomi", "Minat"]) + kolom("Jenjang", "S1") + kolom("Kampus", "UIN Maulana Malik Ibrahim") + kolom("Program studi", "Teknik Informatika")
            + kolom("Semester", "5") + kolom("IPK", "3,62") + kolom("IPS terakhir", "3,70") + "<div style='height:6px'></div>" + tbl("Simpan", "cek", "", True))


def dokumen():
    d = "".join(mini(j, k, bulatik("berkas", c), "titik") for j, k, c in [("Transkrip Semester 4.pdf", "Terbaca: IPK 3,62", "ok"), ("Sertifikat TOEFL.pdf", "Terbaca: skor 520", "ok"), ("CV.pdf", "Sedang dibaca", ""), ("Surat rekomendasi.pdf", "Gagal dibaca, isi manual", "er")])
    return atas("Dokumen saya") + f"<div class=jatuh>{ik('unggah', 30)}<b>Unggah dokumen</b><small>PDF atau gambar. Isinya dibaca untuk melengkapi profil.</small></div>" + chips(["Semua", "Transkrip", "Sertifikat", "CV"]) + d


def notifikasi():
    d = "".join(mini(j, k, bulatik(n, c), None) for n, c, j, k in [("jam", "er", "Unggulan ditutup 3 hari lagi", "Transkrip belum diunggah"), ("bintang", "", "3 beasiswa baru cocok", "Lihat di Rekomendasi"), ("cek", "ok", "Transkrip selesai dibaca", "IPK 3,62 ditambahkan ke profil"), ("kalender", "", "Tugas besok", "Minta surat rekomendasi")])
    return atas("Notifikasi", "cek") + "<h3>Hari ini</h3>" + d


BUTIR = [("alat", "Keahlian", "Python dan analisis data", "Dari dokumen", True), ("orang", "Organisasi", "Pengurus himpunan mahasiswa", "Ditulis sendiri", True), ("bintang", "Prestasi", "Finalis lomba tingkat nasional", "Dari percakapan", True), ("obrol", "Kepribadian", "Suka memimpin tim kecil", "Dari percakapan", False)]


def kartu_memori(n, k, j, asal, on):
    return f"<div class='mini memo {'' if on else 'mati'}'>{bulatik(n)}<div class=isi><small>{k}</small><b>{j}</b><small>{asal}</small></div>{saklar(on)}</div>"


def ringkas_memori():
    return f"<div class=hero><div><b>Pakai memori</b><p>Jawaban lebih personal, sedikit lebih lambat.</p>{saklar(True)}</div>{art('tunas', 110)}</div><div class=prog><i style='width:75%'></i></div><small>3 dari 4 dipakai, sekitar 42 token per pertanyaan</small>"


def memori():
    return atas("Memori Pintar", "tambah") + ringkas_memori() + chips(["Semua 4", "Keahlian 1", "Prestasi 1", "Organisasi 1"]) + "".join(kartu_memori(*x) for x in BUTIR) + "<small class=tgh>Terenkripsi, hanya kamu yang bisa melihat.</small>"


def memori_rinci():
    data = "".join(f"<div class=sy><div class=isi><small>{k}</small><b>{v}</b></div></div>" for k, v in [("Jenis", "keahlian"), ("Sumber", "dokumen"), ("Dibuat", "23 Desember 2026"), ("Status", "dipakai")])
    return atas("Memori Pintar", "tambah") + ringkas_memori() + f"<div class=lembar><div class=memo-kepala>{bulatik('alat')}<div class=isi><small>Keahlian</small><b>Python dan analisis data</b></div></div>{data}<div class=mentah>Data asli: jenis, isi, sumber, aktif, dibuat_pada</div>{tbl('Sunting', None, '', True)}<div style='height:8px'></div>{tbl('Hapus', None, 'bahaya', True)}</div>"


def pengaturan():
    d = "".join(mini(j, k, bulatik(n)) for n, j, k in [("atur", "Tampilan", "Ikuti sistem"), ("obrol", "Asisten", "Sumber jawaban dan mode luring"), ("lonceng", "Pengingat", "Surel dan notifikasi"), ("orang", "Ganti email", "adam@contoh.ac.id"), ("perisai", "Ganti kata sandi", "Terakhir diubah bulan lalu"), ("unggah", "Ekspor data", "Unduh semua data milikmu")])
    return atas("Pengaturan") + d + "<div style='height:10px'></div>" + tbl("Keluar", "keluar", "dua", True) + "<div style='height:10px'></div>" + tbl("Hapus akun", None, "bahaya", True) + "<small class=tgh style='margin-top:14px'>Versi 1.20.0</small>"


def perbarui():
    return beranda() + f"<div class=tirai></div><div class=lbr style='text-align:center'>{art('pesawat', 190)}<h2>Perbarui untuk melanjutkan</h2><p class=ket style='margin:6px 0 16px'>Tampilan SMART dibuat ulang. Versi lama tidak dapat dipakai lagi.</p>{tbl('Perbarui sekarang', 'unggah', '', True)}</div>"


def keadaan():
    sk = "".join("<div class=mini><i class=sk style='width:44px;height:44px'></i><div class=isi><i class=sk style='width:70%;height:12px'></i><i class=sk style='width:45%;height:10px;margin-top:8px'></i></div></div>" for _ in range(2))
    return (atas("Keadaan layar") + "<h3>Memuat</h3>" + sk + "<h3>Kosong</h3>" + kosong("tas", "Belum ada yang disimpan", "Simpan dari Rekomendasi atau Jelajah.", "Jelajah beasiswa")
            + "<h3>Galat dan luring</h3>" + mini("Data belum bisa dimuat", "Datamu aman. Ketuk untuk mencoba lagi.", bulatik("kurang", "er")) + mini("Tidak ada koneksi", "Menampilkan data terakhir", bulatik("luring"), None))


def beranda_dosen():
    return (kepala("Bu Sari", "BS") + "<div style='height:14px'></div>" + cari()
            + f"<div class=hero><div><b>Isi skor bahasa</b><p>Dua beasiswa S3 memintanya</p>{tbl('Isi skor', 'tambah')}</div>{art('medali', 132)}</div>"
            + kategori([("toga", "S3"), ("dunia", "Luar negeri"), ("grafik", "Riset"), ("jam", "Segera")]) + jd("Tenggat terdekat")
            + baris(("LP", "LPDP Doktoral", "Kementerian Keuangan", 14, 4, 5, "#7c3aed")) + baris(("BD", "BPI Dosen", "Kemendiktisaintek", 40, 5, 6, "#0e7490")) + nav(0))


def profil_dosen():
    return (atas("Profil dosen") + "<div class=angka><div>" + ik("berkas") + "<b>12</b><small>Publikasi</small></div><div>" + ik("grafik") + "<b>48</b><small>Sitasi</small></div></div><div style='height:14px'></div>"
            + kolom("NIDN", "0000000000") + kolom("Jabatan fungsional", "Lektor") + kolom("Pendidikan terakhir", "S2 Informatika") + kolom("Jenjang target", "S3") + kolom("Minat riset", "Pembelajaran mesin")
            + tbl("Ambil publikasi saya", "unggah", "dua", True) + "<div style='height:10px'></div>" + tbl("Simpan", "cek", "", True))


def instansi():
    bar = "".join(f"<div style='margin-bottom:8px'><small>{t}, {n}</small><div class=prog><i style='width:{p}%'></i></div></div>" for t, n, p in [("Lektor", 42, 70), ("Asisten Ahli", 31, 52), ("Lektor Kepala", 12, 20), ("Guru Besar", 4, 8)])
    return (kepala("Admin Kampus", "AK", "Admin instansi") + "<div style='height:14px'></div><div class=angka><div>" + ik("orang") + "<b>89</b><small>Total dosen</small></div><div>" + ik("cek") + "<b>51</b><small>Profil lengkap</small></div><div>" + ik("toga") + "<b>37</b><small>Target S3</small></div></div>"
            + f"<h3>Jabatan fungsional</h3><div class=kartu>{bar}</div><h3>Kelola</h3>" + mini("Data dosen", "Cari dan lihat", bulatik("orang")) + mini("Unggah massal", "CSV atau XLSX", bulatik("unggah")))


def data_dosen():
    d = "".join(mini(n, k, f"<span class=ava>{i}</span>") for i, n, k in [("A", "Dosen A", "Informatika, Lektor"), ("B", "Dosen B", "Matematika, Asisten Ahli"), ("C", "Dosen C", "Biologi, Lektor"), ("D", "Dosen D", "Fisika, Lektor Kepala"), ("E", "Dosen E", "Informatika, Asisten Ahli")])
    return atas("Data dosen", "tambah") + cari("Cari nama atau NIDN") + chips(["Semua", "Target S3", "Belum lengkap"]) + d


def admin():
    d = "".join(mini(j, k, bulatik(n, c)) for n, c, j, k in [("cek", "er", "Antrean validasi", "12 perlu diperiksa"), ("dunia", "", "Sumber pantauan", "3 gagal dipantau"), ("orang", "", "Pengajuan peran", "2 menunggu"), ("grafik", "", "Laporan sistem", "Ringkasan harian")])
    return (kepala("Admin", "AS", "Admin sistem") + "<div style='height:14px'></div><div class=angka><div>" + ik("cek") + "<b>409</b><small>Terbit</small></div><div>" + ik("jam") + "<b>12</b><small>Antre</small></div><div>" + ik("orang") + "<b>64</b><small>Pengguna</small></div></div><h3>Perlu tindakan</h3>" + d)


def admin_periksa():
    return (atas("Periksa data") + "<div class=kartu><b>Beasiswa Contoh Daerah</b><small>Sumber: portal informasi</small><div style='height:8px'></div>" + mini("Tenggat tidak tertulis", "Alasan ditandai", bulatik("kurang", "er"), None) + "</div><div style='height:14px'></div>"
            + kolom("Nama", "Beasiswa Contoh Daerah") + kolom("Penyelenggara", "Pemerintah daerah") + kolom("Tenggat", "Belum diisi", "kalender") + kolom("Jenjang", "S1") + kolom("Tautan resmi", "contoh.go.id/beasiswa")
            + f"<div class=dasar>{tbl('Tolak', 'tutup', 'bahaya')}{tbl('Terbitkan', 'cek', '', True)}</div>")


M = "Mahasiswa"
LAYAR = [
    ("Masuk", "Pembuka", pembuka), ("Masuk", "Masuk", masuk), ("Masuk", "Daftar: peran", daftar), ("Masuk", "Daftar: akun", daftar2), ("Masuk", "Wajib perbarui", perbarui),
    (M, "Beranda", beranda), (M, "Rekomendasi, kartu", rekomendasi), (M, "Rekomendasi, habis", rekomendasi_habis), (M, "Jelajah", jelajah), (M, "Jelajah luar negeri", jelajah_ln), (M, "Detail", detail),
    (M, "Tersimpan", tersimpan), (M, "Persiapan pendaftaran", persiapan), (M, "Kalender", kalender), (M, "Kalender sebulan", kalender_bulan), (M, "Asisten", chat), (M, "Menu titik tiga", chat_menu), (M, "Pengaturan Asisten", asisten_atur),
    (M, "Akun", akun), (M, "Profil akademik", profil), (M, "Dokumen", dokumen), (M, "Notifikasi", notifikasi), (M, "Memori Pintar", memori), (M, "Memori Pintar, rincian", memori_rinci), (M, "Pengaturan", pengaturan), (M, "Keadaan layar", keadaan),
    ("Dosen", "Beranda dosen", beranda_dosen), ("Dosen", "Profil dosen", profil_dosen),
    ("Admin", "Admin instansi", instansi), ("Admin", "Data dosen", data_dosen), ("Admin", "Admin sistem", admin), ("Admin", "Periksa data", admin_periksa),
]
# layar dengan kepala berwarna menggambar bilah status sendiri
TANPA_STATUS = {"Kalender", "Kalender sebulan"}
GELAP = ["Memori Pintar", "Memori Pintar, rincian", "Beranda", "Rekomendasi, kartu", "Jelajah luar negeri", "Detail", "Persiapan pendaftaran", "Kalender", "Kalender sebulan", "Asisten", "Akun", "Masuk", "Beranda dosen", "Admin sistem"]

CSS = """
.memo.mati{opacity:.55}.memo small+b{margin:1px 0}.memo-kepala{display:flex;gap:12px;align-items:center;margin-bottom:6px}.lembar{position:absolute;left:0;right:0;bottom:0;background:var(--card);border-radius:28px 28px 0 0;padding:22px 20px 26px;box-shadow:0 -10px 40px rgba(3,10,30,.35)}.mentah{font-size:12px;color:var(--sub);background:var(--bg);border-radius:14px;padding:12px;margin:12px 0}
.merk{display:flex;justify-content:center;margin:0 0 18px}
.langitm{display:flex;align-items:center;background:var(--a4);color:#fff;margin:-44px -20px 0;padding:60px 14px 46px 24px;height:264px}.langitm h1{font-size:28px;margin:18px 0 6px}.langitm p{color:#c6d6f8;font-size:13px}
.lembar2{background:var(--bg);margin:-28px -20px 0;border-radius:30px 30px 0 0;padding:26px 24px;position:relative}
.duaperan{display:flex;gap:12px}.peran{flex:1;background:var(--card);border-radius:22px;padding:18px 14px;border:2px solid var(--line)}.peran svg{color:var(--pri);margin-bottom:14px}.peran b{display:block;font-size:14px;margin-bottom:4px}
.langkahd{display:flex;gap:6px;justify-content:center;margin:22px 0 14px}.langkahd i{width:26px;height:6px;border-radius:3px;background:var(--line)}.langkahd i.on{background:var(--pri)}
.tarik{text-align:center;margin-top:8px}.tarik i{display:block;width:40px;height:4px;border-radius:2px;background:#5a74b0;margin:0 auto 4px}.tarik small{color:#b9caf0;font-size:11px}.kopk .tarik i{background:#5a74b0}
.bulanm{display:flex;flex-wrap:wrap;text-align:center}.bulanm>small{width:14.28%;color:#b9caf0;padding-bottom:6px}.bulanm>div{width:14.28%;height:42px;padding-top:6px}.bulanm b{font-size:14px}.bulanm i{display:block;width:6px;height:6px;border-radius:3px;margin:3px auto 0}.bulanm .tanda i{background:var(--a2)}.bulanm .kini{background:var(--a2);border-radius:14px;color:#2a1c00}
.hp{width:390px;height:844px;padding:44px 20px 0;border-radius:28px}
.stat{position:absolute;top:14px;left:24px;right:24px;display:flex;justify-content:space-between;font-size:13px}.stat i{width:26px;height:11px;border-radius:4px;background:var(--fg)}
.kep{display:flex;gap:12px;align-items:center}.bar{display:flex;gap:12px;align-items:center;margin-bottom:12px;min-height:44px}
.nav{position:absolute;left:0;right:0;bottom:0;height:78px;background:var(--card);display:flex;justify-content:space-around;align-items:center;box-shadow:0 -4px 20px rgba(11,31,68,.08)}
.nav>div{width:74px;text-align:center}.nav i{width:52px;height:30px;border-radius:15px;margin:0 auto 3px;display:flex;align-items:center;justify-content:center;color:var(--sub)}.nav small{font-size:11px}.nav .on i{background:var(--a3);color:var(--pri)}.nav .on small{color:var(--pri);font-weight:700}
.tgh{text-align:center}.tgh .art{margin:0 auto}.ket{color:var(--sub);margin-top:10px}.bawah{position:absolute;left:20px;right:20px;bottom:30px}.tautan{color:var(--pri);font-weight:700;font-size:13px}
.pilih{border:2px solid var(--pri)}
.tab{display:flex;margin-top:14px;background:var(--a3);border-radius:16px;padding:4px}.tab span{flex:1;text-align:center;padding:8px;border-radius:12px;font-size:13px}.tab span.on{background:var(--card);font-weight:700;color:var(--pri)}
.negara{display:flex;justify-content:space-between;text-align:center}.negara i{width:52px;height:52px;border-radius:26px;display:flex;align-items:center;justify-content:center;color:#fff;font-style:normal;font-weight:700;margin:0 auto 4px}.negara .on i{border:3px solid var(--a2)}.negara .on small{color:var(--fg);font-weight:700}
.tumpuk{position:relative;height:512px}.tumpuk>i{position:absolute;border-radius:28px;height:200px}.l1{left:26px;right:26px;top:0;background:var(--a3)}.l2{left:13px;right:13px;top:10px;background:var(--a1)}
.depan{position:absolute;left:0;right:0;top:20px;bottom:0;background:var(--card);border-radius:28px;padding:16px;box-shadow:0 12px 28px rgba(11,31,68,.14)}
.gbr{background:var(--a3);border-radius:20px;height:180px;display:flex;align-items:center;justify-content:center;position:relative;margin-bottom:12px}.stempel{position:absolute;left:12px;top:12px;background:var(--a2);color:#2a1c00;border-radius:12px;padding:5px 10px;font-size:12px;font-weight:700}
.alasan{display:flex;gap:8px;align-items:center;font-size:13px;margin-top:8px;color:var(--fg)}.alasan svg{color:var(--ok)}.alasan.kr svg{color:var(--err)}.depan .cip{margin:12px 0 0}.depan .cip span{background:var(--bg)}
.geserb{display:flex;justify-content:center;gap:34px;align-items:flex-start;margin-top:12px;text-align:center}.geserb span{width:56px;height:56px;border-radius:28px;background:var(--card);display:flex;align-items:center;justify-content:center;margin:0 auto 2px;box-shadow:0 4px 14px rgba(11,31,68,.12)}.geserb span.besar{width:68px;height:68px;border-radius:34px;background:var(--pri);color:var(--onpri);margin-top:-6px}
.puncak{background:var(--a3);margin:-44px -20px 0;padding:44px 20px 0;height:270px}
.lembar{background:var(--bg);margin:-24px -20px 0;border-radius:28px 28px 0 0;padding:20px;position:relative}
.fakta{display:flex;gap:10px;margin-top:14px}.fakta>div{flex:1;background:var(--card);border-radius:18px;padding:10px;text-align:center}.fakta svg{color:var(--a1);margin:0 auto 4px}.fakta b{display:block}
.dasar{position:absolute;left:20px;right:20px;bottom:22px;display:flex;gap:12px}.tny{width:52px;height:52px;border-radius:16px;background:var(--card);color:var(--pri);display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 2px 12px rgba(11,31,68,.08)}
.malam{display:flex;gap:12px;align-items:center;background:var(--a4);color:#fff;border-radius:22px;padding:12px}.malam small{color:#c6d6f8}.malam b{font-size:18px}
.jalur{margin-top:14px;position:relative}.jalur:before{content:"";position:absolute;left:21px;top:30px;bottom:30px;width:3px;background:var(--a3)}.titik{display:flex;gap:14px;align-items:center;margin-bottom:12px;position:relative}.titik>i{width:44px;height:44px;border-radius:22px;background:var(--card);color:var(--a1);border:2px solid var(--a1);display:flex;align-items:center;justify-content:center;flex:none}.titik.ok>i{background:var(--pri);color:var(--onpri);border-color:var(--pri)}.titik.kini>i{background:var(--a2);border-color:var(--a2);color:#2a1c00}
.kopk{background:var(--a4);color:#fff;margin:-44px -20px 0;padding:44px 20px 16px;border-radius:0 0 28px 28px;position:relative}.kopk .bulat{background:#1c3f86;color:#fff}.kopk .stat i{background:#fff}
.minggu{display:flex;justify-content:space-between}.minggu>div{width:44px;text-align:center;border-radius:14px;padding:8px 0}.minggu small{color:#b9caf0}.minggu b{display:block;font-size:17px}.minggu i{display:block;width:6px;height:6px;border-radius:3px;margin:4px auto 0}.minggu .kini{background:var(--a2)}.minggu .kini small,.minggu .kini b{color:#2a1c00}.minggu .tanda i{background:var(--a2)}
.ag{display:flex;gap:10px}.tgl{width:40px;text-align:center;padding-top:10px}.tgl b{font-size:21px;display:block}.ag .mini{flex:1}
.gel{background:var(--card);border-radius:20px 20px 20px 4px;padding:12px 14px;margin-bottom:10px;max-width:310px}.gel.aku{background:var(--pri);color:var(--onpri);margin-left:auto;border-radius:20px 20px 4px 20px;max-width:270px}
.rumus{background:var(--bg);border-radius:12px;padding:12px;text-align:center;margin-top:8px;font-size:15px}
.tulis{position:absolute;left:20px;right:20px;bottom:90px;height:56px;border-radius:28px;background:var(--card);border:1px solid var(--a1);display:flex;align-items:center;padding:0 5px 0 20px;color:var(--sub)}.tulis i{width:44px;height:44px;border-radius:22px;background:var(--pri);color:var(--onpri);display:flex;align-items:center;justify-content:center}
.tirai{position:absolute;left:0;right:0;top:0;bottom:0;background:rgba(5,16,40,.5)}
.lbr{position:absolute;left:0;right:0;bottom:0;background:var(--bg);border-radius:30px 30px 0 0;padding:14px 20px 26px}.lbr .art{margin:0 auto}.gag{display:block;width:44px;height:5px;border-radius:3px;background:var(--line);margin:0 auto 14px}
.jatuh{border:2px dashed var(--a1);border-radius:22px;text-align:center;padding:18px}.jatuh svg{margin:0 auto 6px;color:var(--a1)}.jatuh b{display:block}
.sk{display:block;border-radius:8px;background:var(--a3)}
"""
