"""Alur akses dan data: lupa kata sandi, kode sekali pakai, undangan admin instansi, data dosen, dan hasil baca dokumen.

Mengikuti layar yang sudah dibangun di web dan HP. Data di layar adalah contoh."""

import interaksi
import mobil
import web
from dasar import art, bulatik, chips, ik, kolom, kosong, mini, tbl
from interaksi import LARUT, NAIK, TURUN, ke
from mobil import atas
from sambut import ajakan, galat, layar_auth, nyala, panel, sandi

KODE = "ABCDE-FGHJK-LMNPQ-RSTUV"
JARAK = "<div style='height:12px'></div>"
AMAN = "Berkas disimpan terkunci dan hanya bisa dibuka akunmu. Nomor identitas, email, dan telepon pada PDF, Word, dan teks disamarkan sebelum dibaca AI. Foto dibaca apa adanya."


def tautan(teks, tujuan):
    return ke(f"<u class=tautan>{teks}</u>", tujuan, LARUT)


BANTU = f"<div class=bantu>{tautan('Lupa kata sandi', 'Lupa sandi')}{tautan('Punya kode', 'Kode')}</div>"


def dengan_bantuan(fn):
    """Baris bantuan di antara kata sandi dan tombol Masuk."""
    def f():
        s = fn()
        i = s.rindex(ke(tbl("Masuk", None, "", True), "Beranda", LARUT))
        return s[:i] + BANTU + s[i:]
    return f


# ---------- Masuk: lupa sandi dan kode ----------

LUPA = "Tulis email akunmu. Kode untuk membuat kata sandi baru dikirim ke email itu."
CATAT = "Bila adam@kampus.ac.id terdaftar, tautan untuk membuat kata sandi baru segera sampai di email itu. Tautannya berlaku 24 jam."
CATAT_MANUAL = "Bila adam@kampus.ac.id terdaftar, admin SMART mengirim kodenya ke email itu. Ini dikerjakan orang, jadi bisa sampai satu hari kerja."


def pemegang(ikon, judul):
    return f"<div class='mini datar'>{ik(ikon, 24)}<div class=isi><b>{judul}</b><small>rina@kampus.ac.id</small></div></div>"


ISI = {
    "Lupa sandi": ("Tenang, bisa diatur ulang", "Data dan beasiswa tersimpanmu tetap ada.", "senang", "Masuk",
                   lambda: f"<p class=ket>{LUPA}</p>{JARAK}" + kolom("Email", "nama@kampus.ac.id", "surat", True) + ke(tbl("Minta kode", None, "", True), "Lupa sandi: terkirim", LARUT) + ajakan("Sudah punya kode?", "Masukkan kode", "Kode")),
    "Lupa sandi: terkirim": ("Periksa emailmu", "Data dan beasiswa tersimpanmu tetap ada.", "girang", "Masuk",
                             lambda: f"<p class=ket>{CATAT}</p>{JARAK}<p class=ket>Belum ada setelah beberapa menit? Periksa folder spam, lalu minta lagi. SMART tidak pernah meminta kata sandimu.</p>{JARAK}" + ke(tbl("Saya sudah punya kode", None, "", True), "Kode", LARUT) + ajakan("", "Kembali ke halaman masuk", "Masuk")),
    "Lupa sandi: lewat admin": ("Permintaan tercatat", "Data dan beasiswa tersimpanmu tetap ada.", "senang", "Masuk",
                                lambda: f"<p class=ket>{CATAT_MANUAL}</p>{JARAK}<p class=ket>Periksa juga folder spam. SMART tidak pernah meminta kata sandimu.</p>{JARAK}" + ke(tbl("Saya sudah punya kode", None, "", True), "Kode", LARUT) + ajakan("", "Kembali ke halaman masuk", "Masuk")),
    "Kode": ("Satu langkah lagi", "Untuk undangan admin instansi atau kata sandi baru.", "lirik", "Masuk",
             lambda: kolom("Kode", "ABCDE-FGHJK-LMNPQ-RSTUV", "kunci", True) + f"<p class=ket>Ada di email dari SMART.</p>{JARAK}" + ke(tbl("Lanjut", None, "", True), "Kode: undangan", LARUT) + ajakan("Belum punya kode?", "Minta kode", "Lupa sandi")),
    "Kode: ditolak": ("Satu langkah lagi", "Untuk undangan admin instansi atau kata sandi baru.", "bingung", "Masuk",
                      lambda: kolom("Kode", KODE, "kunci") + galat("Kode ini sudah dipakai. Minta kode baru.") + ke(tbl("Lanjut", None, "", True), "Kode: undangan", LARUT) + ajakan("Belum punya kode?", "Minta kode", "Lupa sandi")),
    "Kode: undangan": ("Satu langkah lagi", "Terima undangan untuk mulai mengelola data dosen.", "senang", "Kode",
                       lambda: pemegang("gedung", "Admin Universitas Contoh") + kolom("Nama lengkap", "Rina Contoh", "orang") + sandi("Minimal 8 karakter") + ke(tbl("Terima undangan", None, "", True), "Admin instansi", LARUT)),
    "Kode: sandi baru": ("Satu langkah lagi", "Buat kata sandi baru yang mudah kamu ingat.", "tutup", "Kode",
                         lambda: pemegang("kunci", "Akun kamu") + sandi("••••••••", False, True) + ke(tbl("Simpan kata sandi", None, "", True), "Beranda", LARUT)),
}


def hp_auth(n):
    judul, ket, rasa, balik, isi = ISI[n]
    pendek = n == "Kode: undangan"
    return lambda: layar_auth(judul, ket, 420 if pendek else 480, nyala(140 if pendek else 180, rasa), JARAK + isi(), 140 if pendek else 180, 224 if pendek else 105, balik)


def web_auth(n):
    judul, ket, rasa, _, isi = ISI[n]
    return lambda: panel(judul, ket, nyala(300, rasa)) + f"<div class=frm style='top:220px'><h1>{'Lupa kata sandi' if n.startswith('Lupa') else 'Masukkan kode'}</h1>{JARAK}{isi().replace('Admin instansi', 'Ringkasan instansi')}</div>"


# ---------- Email yang dikirim SMART ----------

KAKI = "Email ini dikirim otomatis oleh SMART, Sistem Pemantauan dan Rekomendasi Beasiswa. SMART tidak pernah meminta kata sandi Anda."
SURAT = {
    "Email: kata sandi baru": ("Buat kata sandi SMART yang baru", ["Kami menerima permintaan mengatur ulang kata sandi akun SMART Anda.", "Tekan tombol di bawah untuk membuat kata sandi baru. Kode berlaku 24 jam dan hanya bisa dipakai sekali.", "Bila Anda tidak memintanya, abaikan email ini. Kata sandi lama tetap berlaku."], "Buat kata sandi baru", "Kode: sandi baru", True),
    "Email: undangan": ("Undangan admin Universitas Contoh di SMART", ["Anda diundang menjadi admin Universitas Contoh di SMART untuk mengelola data dosen instansi.", "Tekan tombol di bawah untuk menerimanya. Undangan berlaku 7 hari dan hanya bisa dipakai sekali.", "Abaikan email ini bila Anda tidak merasa terkait."], "Terima undangan", "Kode: undangan", True),
    "Email: tenggat dekat": ("3 beasiswa segera ditutup", ["Beasiswa yang Anda simpan segera ditutup:", "Beasiswa Unggulan: 27-12-2026 (3 hari lagi)", "Beasiswa Contoh Daerah: 29-12-2026 (5 hari lagi)", "Beasiswa Riset Contoh: 31-12-2026 (7 hari lagi)", "Pengingat ini bisa dimatikan di Pengaturan."], "Buka Kalender", "Kalender", False),
}


def surat(n):
    judul, isi, label, tuju, kode = SURAT[n]
    k = f"<p class=ket>Atau masukkan kode ini di halaman Punya kode:</p><div class=kode>{KODE}</div>" if kode else ""
    return lambda: f"<div class=surat><div class=merek>SMART</div><div class=badan><h2>{judul}</h2><p>Halo,</p>{''.join(f'<p>{p}</p>' for p in isi)}{ke(tbl(label), tuju, LARUT)}{JARAK}{k}<hr><small>{KAKI}</small></div></div>"


# ---------- Dokumen ----------

DOK = [("Transkrip Semester 4.pdf", "Transkrip nilai", "Universitas Contoh, IPK 3,62, semester 4", "ok", "Terbaca"), ("CV.pdf", "CV", "Sedang dibaca, bisa sampai satu menit", "", "Membaca"),
       ("Sertifikat terkunci.pdf", "Sertifikat", "Berkas dikunci kata sandi. Buka kuncinya lalu unggah lagi, atau isi sendiri.", "er", "Belum terbaca")]


def aksi_dok(c):
    a = [("Terapkan ke profil", "Akun"), ("Koreksi", "Periksa hasil baca")] if c == "ok" else [("Isi manual", "Periksa hasil baca"), ("Baca ulang", "Dokumen")] if c else []
    return "<div class=aks>" + "".join(tautan(t, j) for t, j in a) + "</div>" if a else ""


def dokumen():
    d = "".join(f"<div class='mini atas'>{bulatik('berkas', c)}<div class=isi><b>{n}</b><small>{j}</small><p>{k}</p><span class='lnc {c}'>{s}</span>{aksi_dok(c)}</div></div>" for n, j, k, c, s in DOK)
    return atas("Dokumen saya") + f"<div class=jatuh>{ik('unggah', 30)}<b>Unggah dokumen</b><small>PDF, Word, Excel, foto, dan teks. Paling besar 10 MB.</small></div><div class=aman>{ik('gembok', 18)}<small>{AMAN}</small></div>" + d


def koreksi():
    return (atas("Periksa hasil baca") + "<p class=ket style='margin:0 0 14px'>Bandingkan dengan Transkrip Semester 4.pdf. Kolom yang kosong dilewati saat diterapkan ke profil.</p>" + kolom("Kampus", "Universitas Contoh") + kolom("Program studi", "Teknik Informatika")
            + kolom("Jenjang", "S1") + kolom("Semester", "4") + kolom("IPK", "3,62") + kolom("Skor TOEFL ITP", "Belum diisi", None, True) + ke(tbl("Simpan", "cek", "", True), "Dokumen", TURUN))


def w_dokumen():
    rows = [[f"<b>{n}</b><small>{j}</small>", k, web.lencana(s, c), aksi_dok(c).replace("Akun", "Profil")] for n, j, k, c, s in DOK]
    return web.kop("Dokumen saya", "Isi dokumen dipakai untuk melengkapi profil") + f"<div class=jatuh>{ik('unggah', 30)}<b>Letakkan berkas di sini</b><small>PDF, Word, Excel, foto, dan teks. Paling besar 10 MB.</small></div><div class=aman>{ik('gembok', 18)}<small>{AMAN}</small></div>" + web.tabel(["Nama", "Isi yang terbaca", "Status", ""], rows, [2, 2.6, 1, 2])


# ---------- Admin instansi ----------

DOSEN = [("A", "Dosen A", "Informatika, Lektor"), ("B", "Dosen B", "Matematika, Asisten Ahli"), ("C", "Dosen C", "Biologi, Lektor"), ("D", "Dosen D", "Fisika, Lektor Kepala")]


def data_dosen():
    d = "".join(f"<div class=mini><span class=ava>{i}</span><div class=isi><b>{n}</b><small>{k}</small></div>{ke(ik('pensil', 20), 'Ubah dosen')}{ik('tutup', 20)}</div>" for i, n, k in DOSEN)
    return atas("Data dosen", "unggah") + mobil.cari("Cari nama atau NIDN") + chips(["Semua", "Target S3", "Belum lengkap"]) + f"<div class=jd><small>89 data</small>{tautan('Unduh Excel', 'Data dosen')}</div>" + d + f"<div class=dasar><span class=isi></span>{ke(tbl('Tambah dosen', 'tambah'), 'Tambah dosen', NAIK)}</div>"


def form_dosen(ubah=False):
    v = ("Dosen A", "0012345678", "dosen.a@kampus.ac.id", "Informatika", "Lektor", "S2") if ubah else ("Nama dan gelar", "10 atau 16 digit", "Boleh kosong", "Boleh kosong", "Belum diisi", "Belum diisi")
    label = ["Nama lengkap dan gelar", "NIDN atau NUPTK", "Email", "Program studi", "Jabatan fungsional", "Pendidikan terakhir"]
    k = [kolom(a, b, None, not ubah) for a, b in zip(label, v)]
    return k[:2], k[2:]


def isi_dosen(ubah=False):
    def f():
        w, b = form_dosen(ubah)
        return atas("Ubah data dosen" if ubah else "Tambah dosen") + "".join(w) + "<h3>Boleh dilengkapi nanti</h3>" + "".join(b) + ke(tbl("Simpan", "cek", "", True), "Data dosen", TURUN)
    return f


def langkah(n, judul, isi):
    return f"<div class=kartu style='margin-bottom:12px'><div class=lkh><i>{n}</i><b>{judul}</b></div>{isi}</div>"


TEMPLAT = "<p class=ket>Satu baris untuk satu dosen. Hanya nama dan NIDN atau NUPTK yang wajib.</p><div class=dua2>" + tbl("Templat Excel", "berkas", "dua") + "<u class=tautan>Templat CSV</u></div>"


def unggah_pilih():
    return atas("Unggah data dosen") + langkah(1, "Isi templat", TEMPLAT) + langkah(2, "Unggah dan periksa", "<p class=ket>Setiap baris diperiksa dulu. Belum ada yang disimpan sampai Anda menekan Simpan.</p><div style='height:12px'></div>" + ke(tbl("Pilih berkas", "unggah", "", True), "Unggah: pratinjau", LARUT) + "<div style='height:8px'></div><small>Excel atau CSV, paling besar 2 MB dan 5.000 baris.</small>")


def unggah_periksa():
    d = "".join(f"<div class=mini><div class=isi><b>{n}</b><small>{k}</small></div><span class='lnc {c}'>{s}</span></div>" for n, k, s, c in [("Dosen A", "NIDN 0012345678", "Baru", "ok"), ("Dosen B", "NIDN 0098765432", "Diperbarui", "")])
    return (atas("Unggah data dosen") + "<div class=kartu><b>1 baris perlu diperbaiki</b><p class=ket>Baris 4: NIDN harus 10 digit. Perbaiki di berkasnya, lalu pilih lagi.</p></div><h3>Pratinjau</h3>" + d + tbl("Pilih berkas lain", "unggah", "", True))


def w_data_dosen():
    rows = [[f"<b>{n}</b>", *k.split(", "), web.lencana("S3"), f"<div class=aks>{tautan('Ubah', 'Tambah dosen')}<u class='tautan er'>Hapus</u></div>"] for _, n, k in DOSEN]
    return web.kop("Data dosen", "89 dosen", tbl("Unduh Excel", "berkas", "dua") + ke(tbl("Tambah dosen", "tambah"), "Tambah dosen", LARUT)) + web.cari("Cari nama, NIDN, NUPTK, atau program studi") + JARAK + web.tabel(["Nama", "Program studi", "Jabatan", "Target", ""], rows, [2, 2, 1.5, 1, 1.2])


def modal(dasar, isi, lebar=560, atas_=90):
    return dasar + f"<div class=tirai style='position:absolute;inset:0;background:rgba(10,8,40,.5)'></div><div class=kartu style='position:absolute;left:{640 - lebar // 2}px;top:{atas_}px;width:{lebar}px'>{isi}</div>"


def w_form_dosen():
    w, b = form_dosen()
    isi = "<h2>Tambah dosen</h2>" + JARAK + web.kol(*w) + "<h3>Boleh dilengkapi nanti</h3>" + web.kol(b[0], b[1]) + web.kol(b[2], b[3]) + web.kol(tbl("Batal", None, "dua", True), ke(tbl("Simpan", "cek", "", True), "Data dosen", LARUT))
    return modal(web.kerangka("instansi", "Data dosen", w_data_dosen(), web.AI), isi, 680)


def w_unggah():
    b = web.tabel(["Baris", "Nama", "Hasil"], [["2", "Dosen A", web.lencana("Baru", "ok")], ["3", "Dosen B", web.lencana("Diperbarui")]], [.6, 2, 1])
    return web.kop("Unggah massal", "Isi templat, unggah, periksa, lalu simpan") + web.kol(langkah(1, "Isi templat", TEMPLAT) + langkah(2, "Unggah berkas", f"<div class=jatuh>{ik('unggah', 30)}<b>Letakkan Excel atau CSV</b><small>Paling besar 2 MB dan 5.000 baris</small></div>"), langkah(3, "Periksa dan simpan", b + JARAK + tbl("Simpan 2 baris", "cek", "", True)))


def instansi_kosong():
    return mobil.kepala("Admin Kampus", "AK", "Admin instansi") + "<div style='height:18px'></div>" + ke(kosong("buku", "Belum ada data dosen", "Isi satu per satu atau sekaligus lewat Excel. Ringkasannya tampil di sini.", "Mulai isi data"), "Data dosen")


# ---------- Admin sistem ----------


def tab_admin(i):
    nama = ["Ringkasan", "Antrean", "Sumber", "Pengajuan", "Instansi", "Lupa sandi"]
    tuju = ["Admin sistem", "Antrean admin", "Sumber admin", "Pengajuan admin", "Instansi admin", "Lupa sandi admin"]
    return "<div class=cip>" + "".join(ke(t, j, LARUT).replace("<div ", f"<div class='cp {'on' if n == i else ''}' ", 1) for n, (t, j) in enumerate(zip(nama, tuju))) + "</div>"


def orang(n, k, aksi, tujuan="", c=""):
    return f"<div class=sy><div class=isi><b>{n}</b><small>{k}</small></div>{ke(f'<u class={chr(39)}tautan {c}{chr(39)}>{aksi}</u>', tujuan, NAIK) if tujuan else f'<u class={chr(39)}tautan {c}{chr(39)}>{aksi}</u>'}</div>"


def kartu_instansi(tuju="Undang admin"):
    a = f"<div class=kartu style='margin-bottom:12px'><div class=jd style='margin:0'><b>Universitas Contoh</b><span class='lnc ok'>Terverifikasi</span></div><small>Perguruan tinggi, 89 dosen</small>" + orang("Rina Contoh", "rina@kampus.ac.id", "Cabut", "Cabut admin", "er") + orang("budi@kampus.ac.id", "Undangan berlaku sampai 31 Desember 2026", "Batalkan") + JARAK + ke(tbl("Undang admin", None, "dua", True), tuju, NAIK) + "</div>"
    b = "<div class=kartu><div class=jd style='margin:0'><b>Institut Contoh</b><span class=lnc>Belum diperiksa</span></div><small>Perguruan tinggi, 0 dosen</small><p class=ket>Belum ada admin.</p></div>"
    return a, b


def adm_instansi():
    return atas("Panel admin") + tab_admin(4) + ke(tbl("Undang admin instansi", "tambah", "", True), "Undang admin", NAIK) + JARAK + "".join(kartu_instansi())


def lembar(dasar, isi):
    return dasar + f"<div class=tirai></div><div class=lbr><i class=gag></i>{isi}</div>"


F_UNDANG = kolom("Email calon admin", "rina@kampus.ac.id", "surat") + kolom("Nama instansi", "Universitas Contoh", "gedung") + kolom("Jenis instansi", "Perguruan tinggi") + kolom("Domain email resmi, boleh kosong", "kampus.ac.id")
F_CABUT = "<p class=ket>Akunnya tidak dihapus, tetapi sesinya langsung berakhir. Data dosen instansi tetap tersimpan untuk admin berikutnya.</p>" + JARAK + kolom("Alasan", "Pindah tugas") + kolom("Peran sesudahnya", "Dosen")


def terkirim(judul, tuju):
    return (f"<h2>{judul}</h2><p class=ket>SMART sudah mengirimnya ke rina@kampus.ac.id. Penerima membuat kata sandinya sendiri.</p>{JARAK}" + ke(tbl("Selesai", None, "", True), tuju, TURUN)
            + ke("<u class=tautan>Emailnya tidak sampai? Kirim sendiri</u>", "Kode siap dikirim", LARUT, "text-align:center;margin-top:18px;font-size:13px"))


def adm_terkirim():
    return lembar(adm_instansi(), terkirim("Undangan terkirim", "Instansi admin"))


def w_terkirim():
    return modal(w_kerangka("Instansi", w_instansi()), terkirim("Undangan terkirim", "Instansi dan admin"))


def beranda_admin():
    """Beranda admin sistem di HP: isi yang sama, dengan pintu ke panel di tempat ajakan melengkapi profil."""
    s = mobil.beranda()
    i, j = s.index("<div class=hero>"), s.index("<div class=kat>")
    return s[:i] + f"<div class=hero><div><b>Panel admin</b><p>Antrean beasiswa, sumber, instansi, dan bantuan akun.</p>{ke(tbl('Buka panel'), 'Admin sistem', LARUT)}</div>{art('tas', 132)}</div>" + s[j:]


def isi_kode(judul):
    return f"<h2>{judul}</h2><p class=ket>Kirim hanya ke rina@kampus.ac.id. Penerima membuat kata sandinya sendiri.</p><div class=kode>{KODE}</div>" + tbl("Tulis email ke penerima", "surat", "", True) + "<div class=dua2>" + tbl("Salin tautan", None, "dua") + tbl("Salin kode", None, "dua") + "</div><small>Kode ini hanya ditampilkan sekali dan berlaku 7 hari. Bila hilang, buat yang baru; yang lama otomatis tidak berlaku.</small>"


def adm_undang():
    return lembar(adm_instansi(), "<h2>Undang admin instansi</h2>" + JARAK + F_UNDANG + ke(tbl("Buat undangan", None, "", True), "Undangan terkirim", LARUT))


def adm_kode():
    return lembar(adm_instansi(), isi_kode("Undangan siap dikirim"))


def adm_cabut():
    return lembar(adm_instansi(), "<h2>Cabut peran Rina Contoh?</h2>" + F_CABUT + ke(tbl("Cabut peran", None, "bahaya", True), "Instansi admin", TURUN))


AMAN_ADMIN = "<div class=kartu style='margin-bottom:12px'><b>Cara menjawab dengan aman</b><p class=ket>Permintaan di sini muncul bila email otomatis gagal terkirim. Kirim kodenya hanya ke email yang tertera, walaupun pemohon meminta ke tempat lain. Kode berlaku 24 jam dan sekali pakai.</p></div>"


def adm_lupa():
    d = "".join(f"<div class=kartu style='margin-bottom:12px'><b>{n}</b><small>{e}</small><div class=meta><span class='lnc {c}'>{s}</span><span>Diminta {t}</span></div><div class=dua2>{ke(tbl(a), 'Kode siap dikirim', NAIK)}<u class=tautan>Tutup</u></div></div>" for n, e, s, c, t, a in [("Pengguna A", "a@kampus.ac.id", "Perlu kode", "", "24 Desember 2026", "Buat kode"), ("Pengguna B", "b@kampus.ac.id", "Kode sudah dibuat", "ok", "23 Desember 2026", "Buat ulang kode")])
    return atas("Panel admin") + tab_admin(5) + AMAN_ADMIN + d


def admin():
    d = "".join(ke(mini(j, k, bulatik(n, c)), t) for n, c, j, k, t in [("cek", "er", "12 beasiswa menunggu validasi", "Antrean", "Antrean admin"), ("dunia", "", "3 sumber gagal diperiksa", "Sumber", "Sumber admin"), ("orang", "", "2 pengajuan admin instansi", "Pengajuan", "Pengajuan admin"), ("kunci", "", "1 permintaan lupa kata sandi", "Lupa sandi", "Lupa sandi admin")])
    return atas("Panel admin") + tab_admin(0) + "<h3>Perlu tindakan</h3>" + d + "<div class=angka><div>" + ik("cek") + "<b>409</b><small>Terbit</small></div><div>" + ik("jam") + "<b>12</b><small>Antre</small></div><div>" + ik("orang") + "<b>64</b><small>Pengguna</small></div></div>"


def w_instansi():
    a, b = kartu_instansi()
    return web.kop("Instansi dan admin", "Undang admin baru atau cabut peran yang sudah tidak dipakai", ke(tbl("Undang admin instansi", "tambah"), "Undang admin", LARUT)) + web.kol(a, b, lebar=[1.3, 1])


def w_kerangka(menu, isi):
    return web.kerangka("admin", menu, isi, web.AS)


def w_undang():
    return modal(w_kerangka("Instansi", w_instansi()), "<h2>Undang admin instansi</h2>" + JARAK + F_UNDANG + ke(tbl("Buat undangan", None, "", True), "Undangan terkirim", LARUT))


def w_kode():
    return modal(w_kerangka("Instansi", w_instansi()), isi_kode("Undangan siap dikirim"))


def w_cabut():
    return modal(w_kerangka("Instansi", w_instansi()), "<h2>Cabut peran Rina Contoh?</h2>" + F_CABUT + ke(tbl("Cabut peran", None, "bahaya", True), "Instansi dan admin", LARUT))


def w_lupa():
    rows = [[f"<b>{n}</b><small>{e}</small>", t, web.lencana(s, c), ke(tbl(a), "Kode siap dikirim", LARUT)] for n, e, s, c, t, a in [("Pengguna A", "a@kampus.ac.id", "Perlu kode", "", "Hari ini", "Buat kode"), ("Pengguna B", "b@kampus.ac.id", "Kode sudah dibuat", "ok", "Kemarin", "Buat ulang kode")]]
    return web.kop("Lupa kata sandi", "Permintaan atur ulang yang menunggu kode") + AMAN_ADMIN + web.tabel(["Akun", "Diminta", "Status", ""], rows, [2, 1, 1.4, 1.3])


# ---------- Akun, konfirmasi, dan tambah beasiswa ----------

def hp_pengaturan():
    """Dua butir akun pada desain awal digabung menjadi satu halaman."""
    s = mobil.pengaturan()
    s = s.replace(mini("Ganti kata sandi", "Terakhir diubah bulan lalu", bulatik("perisai")), "")
    return s.replace(mini("Ganti email", "adam@contoh.ac.id", bulatik("orang")), ke(mini("Email dan kata sandi", "adam@contoh.ac.id", bulatik("kunci")), "Email dan kata sandi"))


def keamanan():
    k = lambda judul, isi: f"<div class=kartu style='margin-bottom:12px'><b>{judul}</b>{JARAK}{isi}</div>"
    return (atas("Email dan kata sandi") + k("Ganti kata sandi", kolom("Kata sandi lama", "••••••••") + kolom("Kata sandi baru", "Minimal 8 karakter", None, True) + kolom("Ulangi kata sandi baru", "Tulis sekali lagi", None, True) + tbl("Ganti kata sandi", None, "", True))
            + k("Ganti email", "<p class=ket>Email saat ini: adam@contoh.ac.id</p>" + JARAK + kolom("Email baru", "nama@kampus.ac.id", None, True) + kolom("Kata sandi saat ini", "Wajib diisi", None, True) + tbl("Ganti email", None, "", True)))


def hapus_akun():
    """Dipakai setelah Privasi. Tombol merah baru aktif sesudah HAPUS diketik."""
    return lembar(interaksi.privasi(), "<h2>Hapus akun dan data?</h2><p class=ket>Profil, dokumen, percakapan, memori, dan foto dihapus dari server dan ponsel ini. Tidak dapat dikembalikan.</p>" + JARAK
                  + kolom("Ketik HAPUS untuk melanjutkan", "HAPUS") + tbl("Hapus akun", None, "bahaya", True) + "<div style='height:10px'></div>" + ke(tbl("Batal", None, "dua", True), "Privasi", TURUN))


def akun_instansi():
    """Admin instansi tidak diminta mengisi profil akademik, jadi halamannya hanya identitas dan menu."""
    kepala = "<div class=kartu><div class=kep><span class=ava>RC</span><div class=isi><b>Rina Contoh</b><small>rina@kampus.ac.id</small></div></div>" + JARAK + "<p class=ket>Admin instansi. Akun ini mengelola data dosen, jadi tidak memerlukan profil akademik.</p></div>" + JARAK
    m = "".join(mini(j, k, bulatik(n)) for n, j, k in [("pensil", "Ubah nama", "Rina Contoh"), ("simpan", "Beasiswa tersimpan", "Untuk diteruskan ke dosen"), ("bintang", "Memori Pintar", "Yang diingat asisten"), ("perisai", "Privasi dan keamanan", "Data dan hapus akun"), ("atur", "Pengaturan", "Tampilan dan email")])
    return atas("Akun") + kepala + m + "<div style='height:10px'></div>" + tbl("Keluar", "keluar", "dua", True)


def w_akun_instansi():
    s = web.pengaturan().replace("adam@contoh.ac.id", "rina@kampus.ac.id")
    return web.kerangka("instansi", "Pengaturan", s + JARAK + web.kol(web.kartu("<div class=kep><span class=ava>RC</span><div class=isi><b>Rina Contoh</b><small>rina@kampus.ac.id</small></div></div>" + JARAK + kolom("Nama lengkap", "Rina Contoh") + tbl("Simpan nama", "cek"), "Nama dan foto")), web.AI)


def yakin():
    return modal(web.kerangka("umum", "Asisten", web.asisten()), "<h2>Hapus semua percakapan</h2><p class=ket>4 percakapan beserta isinya akan dihapus dan tidak dapat dikembalikan. Tekan Cadangkan lebih dulu bila masih ingin menyimpannya.</p>" + JARAK + web.kol(ke(tbl("Batal", None, "dua", True), "Asisten", LARUT), ke(tbl("Hapus semua", None, "bahaya", True), "Asisten", LARUT)), 460, 220)


def w_antrean():
    s = web.antrean()
    i = s.index("<div class=mini>")
    return s[:i] + "<div style='margin-bottom:14px'>" + ke(tbl("Tambah beasiswa", "tambah", "dua"), "Tambah beasiswa", LARUT) + "</div>" + s[i:]


def w_tambah():
    data = "<b>Data beasiswa</b>" + JARAK + web.kol(kolom("Nama beasiswa", "Beasiswa Contoh 2027"), kolom("Penyelenggara", "Yayasan Contoh")) + web.kol(kolom("Negara tujuan", "Indonesia"), kolom("Tenggat", "30 Januari 2027", "kalender")) + kolom("Tautan resmi", "https://contoh.ac.id/beasiswa") + chips(["S1", "D4", "D3", "S2", "S3"])
    syarat = "<b>Persyaratan</b><p class=ket>Dipakai untuk menilai kelayakan.</p>" + JARAK + "".join(web.kol(kolom("Jenis syarat", a), kolom("Isi", b)) for a, b in [("IPK minimum", "3.25"), ("Sertifikat bahasa", "IELTS 6.5")]) + "<u class=tautan>Tambah syarat</u>"
    berkas = "<b>Berkas wajib</b>" + JARAK + kolom("Satu berkas per baris", "Transkrip nilai")
    k = lambda x: f"<div class=kartu style='margin-bottom:14px'>{x}</div>"
    return web.kop("Tambah beasiswa", "Untuk beasiswa yang tidak terbaca pemantau, misalnya dari surat edaran") + web.kol(k(data), k(syarat) + k(berkas) + ke(tbl("Simpan ke antrean", "cek", "", True), "Periksa beasiswa", LARUT), lebar=[1.2, 1])


GANTI_HP = {"Pengaturan": hp_pengaturan, "Dokumen": dokumen, "Periksa hasil baca": koreksi, "Data dosen": data_dosen, "Unggah: pilih berkas": unggah_pilih, "Unggah: pratinjau": unggah_periksa, "Admin sistem": admin}
GANTI_WEB = {"Antrean validasi": lambda: w_kerangka("Antrean validasi", w_antrean()), "Dokumen": lambda: web.kerangka("umum", "Dokumen", w_dokumen()), "Data dosen": lambda: web.kerangka("instansi", "Data dosen", w_data_dosen(), web.AI), "Unggah massal": lambda: web.kerangka("instansi", "Unggah massal", w_unggah(), web.AI)}
HP = [("Masuk", n, hp_auth(n)) for n in ISI] + [("Email", n, surat(n)) for n in SURAT] + [
    ("Admin", "Admin instansi, kosong", instansi_kosong), ("Admin", "Tambah dosen", isi_dosen()), ("Admin", "Ubah dosen", isi_dosen(True)), ("Admin", "Instansi admin", adm_instansi), ("Admin", "Undang admin", adm_undang),
    ("Admin", "Undangan terkirim", adm_terkirim), ("Admin", "Kode siap dikirim", adm_kode), ("Admin", "Beranda admin sistem", beranda_admin), ("Admin", "Akun admin instansi", akun_instansi), ("Admin", "Cabut admin", adm_cabut), ("Admin", "Lupa sandi admin", adm_lupa), ("Mahasiswa", "Email dan kata sandi", keamanan), ("Mahasiswa", "Hapus akun", hapus_akun)]
WEB = [("Masuk", n, web_auth(n)) for n in ISI] + [("Email", n, surat(n)) for n in SURAT] + [
    ("Admin", "Pengaturan admin instansi", w_akun_instansi),
    ("Admin", "Tambah dosen", w_form_dosen), ("Admin", "Instansi dan admin", lambda: w_kerangka("Instansi", w_instansi())), ("Admin", "Undang admin", w_undang), ("Admin", "Undangan terkirim", w_terkirim), ("Admin", "Kode siap dikirim", w_kode), ("Admin", "Cabut admin", w_cabut),
    ("Admin", "Lupa kata sandi admin", lambda: w_kerangka("Lupa sandi", w_lupa())), ("Admin", "Tambah beasiswa", lambda: w_kerangka("Antrean validasi", w_tambah())), ("Mahasiswa", "Hapus percakapan", yakin)]
NAMA_HP = set(ISI)
NAMA_SURAT = set(SURAT)

ALUR = [
    ("Lupa kata sandi", "Tautan sekali pakai dikirim otomatis ke email akun. Bila email gagal terkirim, admin sistem yang mengirimnya",
     [("Masuk", "Tekan Lupa kata sandi"), ("Lupa sandi", "Tulis email, minta kode"), ("Lupa sandi: terkirim", "Jawaban sama walau email tidak terdaftar"), ("Email: kata sandi baru", "Tekan tombol atau salin kode"), ("Kode", "Tempel kode"), ("Kode: ditolak", "Bila sudah dipakai atau kedaluwarsa"), ("Kode: sandi baru", "Simpan, langsung masuk"), ("Beranda", "Sesi lama di perangkat lain berakhir"), ("Lupa sandi: lewat admin", "Cadangan: email otomatis mati"), ("Lupa sandi admin", "Admin menekan Buat kode"), ("Kode siap dikirim", "Admin mengirim sendiri")],
     [("Masuk", "Klik Lupa kata sandi"), ("Lupa sandi", "Tulis email"), ("Lupa sandi: terkirim", "Periksa email"), ("Email: kata sandi baru", "Klik tombolnya"), ("Kode: sandi baru", "Tautan mengisi kode sendiri"), ("Beranda", "Langsung masuk"), ("Lupa sandi: lewat admin", "Cadangan: email otomatis mati"), ("Lupa kata sandi admin", "Admin menekan Buat kode"), ("Kode siap dikirim", "Salin tautan atau tulis email")]),
    ("Undangan admin kampus", "Admin sistem membuatkan akses; penerima membuat kata sandinya sendiri. Jalan kedua di samping mengajukan diri",
     [("Instansi admin", "Tekan Undang admin instansi"), ("Undang admin", "Isi email dan instansi"), ("Undangan terkirim", "SMART mengirim emailnya"), ("Email: undangan", "Diterima calon admin"), ("Kode", "Penerima memasukkan kode"), ("Kode: undangan", "Isi nama dan kata sandi"), ("Admin instansi, kosong", "Mulai isi data"), ("Cabut admin", "Bila tidak bertugas lagi")],
     [("Instansi dan admin", "Klik Undang admin instansi"), ("Undang admin", "Isi email dan instansi"), ("Undangan terkirim", "SMART mengirim emailnya"), ("Email: undangan", "Diterima calon admin"), ("Kode: undangan", "Penerima membuat akun"), ("Ringkasan instansi", "Mulai isi data"), ("Cabut admin", "Bila tidak bertugas lagi")]),
]

ALUR += [
    ("Pengingat tenggat lewat email", "Satu email ringkas per hari untuk beasiswa tersimpan yang ditutup dalam 7 hari. Dimatikan dari Pengaturan",
     [("Pengaturan", "Nyalakan Pengingat lewat email"), ("Email: tenggat dekat", "Dikirim pukul tujuh pagi"), ("Kalender", "Tombolnya membuka Kalender")],
     [("Pengaturan", "Nyalakan Email"), ("Email: tenggat dekat", "Dikirim pukul tujuh pagi"), ("Kalender", "Tombolnya membuka Kalender")]),
    ("Menambah beasiswa sendiri", "Untuk beasiswa yang tidak terbaca pemantau. Tetap lewat antrean, jadi diperiksa sekali lagi sebelum terbit",
     [],
     [("Antrean validasi", "Klik Tambah beasiswa"), ("Tambah beasiswa", "Isi data, syarat, dan berkas"), ("Periksa beasiswa", "Periksa lalu terbitkan")]),
    ("Keamanan akun", "Ganti kata sandi atau email selalu meminta kata sandi saat ini dan mengakhiri sesi di perangkat lain",
     [("Pengaturan", "Ketuk Email dan kata sandi"), ("Email dan kata sandi", "Isi lalu simpan"), ("Privasi", "Unduh data atau hapus akun"), ("Hapus akun", "Ketik HAPUS, baru tombolnya aktif")],
     [("Pengaturan", "Isi formulir lalu simpan"), ("Privasi", "Unduh data, atau ketik HAPUS untuk menghapus akun")]),
    ("Akun admin instansi", "Tanpa profil akademik: hanya nama, foto, keamanan, dan keluar",
     [("Admin instansi", "Ketuk ikon akun"), ("Akun admin instansi", "Ubah nama atau foto")],
     [("Ringkasan instansi", "Buka Pengaturan"), ("Pengaturan admin instansi", "Ubah nama atau foto")]),
]

CSS = """
.surat{max-width:520px;margin:24px auto 0;background:#fff;border-radius:20px;overflow:hidden;color:#33415f}.surat .merek{background:#0b1f44;color:#fff;font-weight:800;font-size:20px;padding:16px 24px}.surat .badan{padding:22px 24px}.surat h2{color:#0b1f44;font-size:20px;line-height:26px;margin:0 0 12px}.surat p{font-size:14.5px;line-height:22px;margin:0 0 10px;color:#33415f}.surat .btn{background:#1f5fd1;color:#fff}.surat .kode{background:#e4ecff;color:#0b1f44}.surat hr{border:0;border-top:1px solid #c6d2ea;margin:14px 0}.surat small{color:#54637f;line-height:17px;display:block}
.bantu{display:flex;justify-content:space-between;margin:4px 2px 14px;font-size:13px}.tautan{color:var(--a1);font-weight:700}.tautan.er{color:var(--err)}.ket{color:var(--sub);font-size:13.5px;line-height:20px;margin:0}
.mini.datar{background:var(--a3);box-shadow:none;margin-bottom:14px}.mini.datar>svg{color:var(--pri)}.mini.atas{align-items:flex-start}.mini p{font-size:13px;line-height:18px;margin:4px 0 8px}
.aks .tautan,.dua2 .tautan,.sy .tautan{margin:0}.aks{display:flex;align-items:center;gap:16px;margin-top:10px;font-size:13px}.aman{display:flex;gap:10px;margin:12px 2px 14px;color:var(--ok)}.aman small{line-height:17px}
.lkh{display:flex;gap:10px;align-items:center;margin-bottom:8px}.lkh i{width:28px;height:28px;border-radius:14px;background:var(--a3);color:var(--a1);font-style:normal;font-weight:700;display:flex;align-items:center;justify-content:center}
.dua2{display:flex;gap:12px;align-items:center;margin:12px 0}.dua2 .btn{flex:1}.kode{background:var(--a3);border-radius:18px;padding:20px 10px;text-align:center;font-weight:700;font-size:17px;letter-spacing:.5px;margin:14px 0}
.cip .cp{background:var(--card);border-radius:17px;padding:8px 14px;font-size:12.5px;border:1px solid var(--line)}.cip .cp.on{background:var(--pri);background-image:var(--tombol);color:var(--onpri);border-color:var(--pri)}
"""
