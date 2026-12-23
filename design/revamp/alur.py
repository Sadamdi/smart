"""Layar pelengkap dan urutan per alur. Data di layar adalah contoh."""

import interaksi
import mobil
import web
from dasar import B, art, bulatik, chips, ik, kolom, kosong, lg, maskot, mini, saklar, tbl, tulisan
from mobil import atas, langit

# ---------- HP ----------


def layar_pembuka():
    return f"<div class=tgh style='padding-top:220px'>{maskot(210, 'girang')}<div class=merk>{tulisan(200)}</div><p class=ket>Beasiswa yang tepat untukmu</p></div>"


def masuk_galat():
    return mobil.masuk().replace("<div style='height:18px'></div>", "<div class=galat>" + ik("kurang", 18) + "<span>Email atau kata sandi salah.</span></div><div style='height:14px'></div>")


def daftar_galat():
    return mobil.daftar2().replace("<div class=langkahd>", "<div class=galat>" + ik("kurang", 18) + "<span>Email ini sudah terdaftar. Silakan masuk.</span></div><div class=langkahd>")


def percakapan():
    d = "".join(mini(j, k, bulatik("obrol"), "titik") for j, k in [("Beasiswa Jepang", "Hari ini"), ("Syarat IPK LPDP", "Kemarin"), ("Berkas KIP Kuliah", "Minggu lalu")])
    return atas("Daftar percakapan", "tambah") + d


def lihat_dokumen():
    isi = "".join(f"<div class=sy><div class=isi><small>{k}</small><b>{v}</b></div></div>" for k, v in [("Jenis", "Transkrip"), ("IPK", "3,62"), ("Semester", "4"), ("Status", "Terbaca")])
    return mobil.dokumen() + f"<div class=tirai></div><div class=lbr><i class=gag></i><h2>Transkrip Semester 4.pdf</h2>{isi}<div style='height:12px'></div>{tbl('Buka berkas asli', 'berkas', '', True)}</div>"


def koreksi():
    return (atas("Periksa hasil baca") + "<p class=ket style='margin:0 0 12px'>Cocokkan dengan dokumenmu sebelum disimpan ke profil.</p>" + kolom("IPK", "3,62") + kolom("Semester", "4") + kolom("Program studi", "Teknik Informatika")
            + kolom("Kampus", "UIN Maulana Malik Ibrahim") + tbl("Simpan ke profil", "cek", "", True))


def memori_dokumen():
    teks = "# Memori Pintar<br><br>## Keahlian<br>- Python dan analisis data (dari dokumen)<br><br>## Organisasi<br>- Pengurus himpunan mahasiswa<br><br>## Prestasi<br>- Finalis lomba tingkat nasional"
    return mobil.memori() + f"<div class=tirai></div><div class=lbr><i class=gag></i><div class=mentah>{teks}</div>{tbl('Salin markdown', 'berkas', '', True)}</div>"


def memori_tambah():
    return mobil.memori() + f"<div class=tirai></div><div class=lbr><i class=gag></i><h2>Memori baru</h2><div style='height:10px'></div>{kolom('Jenis', 'Keahlian')}{kolom('Isi', 'Contoh: bisa berbahasa Jepang dasar', None, True)}{tbl('Simpan', 'cek', '', True)}</div>"


def dua_langkah():
    return atas("Verifikasi dua langkah") + "<p class=ket style='margin:0 0 16px'>Masukkan kode dari aplikasi autentikator untuk membuka panel admin.</p>" + kolom("Kode verifikasi", "6 angka", "perisai", True) + tbl("Verifikasi", None, "", True)


def tab_admin(i):
    return "<div class=cip>" + "".join(f"<span class='{'on' if n == i else ''}'>{t}</span>" for n, t in enumerate(["Ringkasan", "Antrean", "Sumber", "Pengajuan"])) + "</div>"


def adm_antrean():
    d = "".join(mini(j, k, bulatik("kurang", "er")) for j, k in [("Beasiswa Contoh Daerah", "Tenggat tidak tertulis"), ("Program Contoh Luar Negeri", "Isi terlalu sedikit"), ("Beasiswa Contoh Peduli", "Perlu dicek ulang")])
    return atas("Panel admin") + tab_admin(1) + d


def adm_sumber():
    d = "".join(f"<div class=mini>{bulatik('dunia', c)}<div class=isi><b>{j}</b><small>{k}</small></div>{saklar(o)}</div>" for j, k, c, o in [("Laman Contoh A", "Berhasil, hari ini", "ok", True), ("Portal Contoh B", "Berhasil, hari ini", "ok", True), ("Laman Contoh C", "Gagal, kemarin", "er", True)])
    return atas("Panel admin") + tab_admin(2) + d + tbl("Pantau sekarang", "dunia", "", True)


def adm_pengajuan():
    d = "".join(f"<div class=kartu style='margin-bottom:12px'><b>{n}</b><small>{i}</small><div style='display:flex;gap:10px;margin-top:12px'>{tbl('Tolak', None, 'bahaya')}{tbl('Setujui', 'cek', '', True)}</div></div>" for n, i in [("Pemohon A", "Universitas Contoh"), ("Pemohon B", "Institut Contoh")])
    return atas("Panel admin") + tab_admin(3) + d


def unggah_pilih():
    return (atas("Unggah data dosen") + "<p class=ket style='margin:0 0 14px'>Pilih berkas. Kami memeriksa setiap baris dulu tanpa menyimpan apa pun.</p>"
            f"<div class=jatuh>{ik('unggah', 30)}<b>CSV atau XLSX</b><small>Paling besar 2 MB</small></div><div style='height:14px'></div>" + tbl("Pilih berkas", "unggah", "", True))


def unggah_periksa():
    d = "".join(mini(n, k, bulatik(i, c), None) for n, k, i, c in [("Baris 2, Dosen A", "Baru", "cek", "ok"), ("Baris 3, Dosen B", "Diperbarui", "cek", ""), ("Baris 4, Dosen C", "NIDN salah", "kurang", "er")])
    return atas("Unggah data dosen") + "<h3>Pratinjau</h3>" + d + tbl("Simpan 2 baris", "cek", "", True) + "<div style='height:10px'></div>" + tbl("Pilih berkas lain", None, "dua", True)


def ajukan_hp():
    return atas("Ajukan admin instansi") + kolom("Nama instansi", "Universitas Contoh") + kolom("Jabatan Anda", "Staf kepegawaian") + kolom("Email resmi", "nama@kampus.ac.id") + kolom("Catatan", "Alasan pengajuan") + tbl("Kirim pengajuan", "kirim", "", True)


def ajukan_status():
    return atas("Ajukan admin instansi") + kosong("tas", "Menunggu persetujuan", "Pengajuan terkirim. Admin sistem akan memeriksanya.", "Kembali")


HP = [
    ("Masuk", "Layar pembuka", layar_pembuka), ("Masuk", "Masuk: galat", masuk_galat), ("Masuk", "Daftar: galat", daftar_galat),
    ("Mahasiswa", "Daftar percakapan", percakapan), ("Mahasiswa", "Lihat isi dokumen", lihat_dokumen), ("Mahasiswa", "Periksa hasil baca", koreksi),
    ("Mahasiswa", "Memori: sebagai dokumen", memori_dokumen), ("Mahasiswa", "Memori: tambah", memori_tambah),
    ("Admin", "Verifikasi dua langkah", dua_langkah), ("Admin", "Antrean admin", adm_antrean), ("Admin", "Sumber admin", adm_sumber), ("Admin", "Pengajuan admin", adm_pengajuan),
    ("Admin", "Unggah: pilih berkas", unggah_pilih), ("Admin", "Unggah: pratinjau", unggah_periksa), ("Admin", "Ajukan instansi", ajukan_hp), ("Admin", "Pengajuan terkirim", ajukan_status),
]

# ---------- Web ----------


def w_pembuka():
    return f"<div class=tgh style='position:absolute;left:0;right:0;top:220px'><div style='display:flex;justify-content:center'>{maskot(220, 'girang')}</div><div style='display:flex;justify-content:center'>{tulisan(260)}</div><p>Beasiswa yang tepat untukmu</p></div>"


def w_masuk_galat():
    return web.masuk().replace(tbl("Masuk", "panah", "", True), "<div class=galat>" + ik("kurang", 18) + "<span>Email atau kata sandi salah.</span></div>" + tbl("Masuk", "panah", "", True))


def modal(dasar, isi):
    return dasar + f"<div class=tirai style='position:absolute;inset:0;background:rgba(5,16,40,.5)'></div><div class=kartu style='position:absolute;left:380px;top:110px;width:520px'>{isi}</div>"


def umum(menu_aktif, fn, siapa=("AD", "Adam", "Mahasiswa")):
    return lambda: web.kerangka("umum", menu_aktif, fn(), siapa)


def w_koreksi():
    return web.kop("Periksa hasil baca", "Cocokkan dengan dokumenmu sebelum disimpan") + web.kol(web.kartu(kolom("IPK", "3,62") + kolom("Semester", "4") + kolom("Program studi", "Teknik Informatika") + tbl("Simpan ke profil", "cek", "", True)), web.kartu("<small>Pratinjau berkas</small><div class=jatuh style='height:300px'></div>"))


def w_memori_rinci():
    data = "".join(f"<div class=sy><div class=isi><small>{k}</small><b>{v}</b></div></div>" for k, v in [("Jenis", "keahlian"), ("Sumber", "dokumen"), ("Status", "dipakai")])
    return modal(web.kerangka("umum", "Profil", web.memori()), "<h2>Python dan analisis data</h2>" + data + "<div style='height:12px'></div>" + tbl("Sunting", None, "", True) + "<div style='height:8px'></div>" + tbl("Hapus", None, "bahaya", True))


def w_memori_dokumen():
    teks = "# Memori Pintar<br><br>## Keahlian<br>- Python dan analisis data<br><br>## Prestasi<br>- Finalis lomba tingkat nasional"
    return modal(web.kerangka("umum", "Profil", web.memori()), f"<h2>Lihat sebagai dokumen</h2><div class=jatuh style='text-align:left'>{teks}</div><div style='height:12px'></div>" + tbl("Salin", "berkas", "dua", True) + "<div style='height:8px'></div>" + tbl("Unduh .md", "unggah", "", True))


def w_dua_langkah():
    return web.kerangka("admin", "Dashboard", web.kop("Verifikasi dua langkah") + web.kol(web.kartu("<p>Masukkan kode dari aplikasi autentikator untuk membuka panel admin.</p><div style='height:12px'></div>" + kolom("Kode verifikasi", "6 angka", "perisai", True) + tbl("Verifikasi", None, "", True)), "", lebar=[1, 1]), web.AS)


W = [
    ("Masuk", "Layar pembuka", w_pembuka), ("Masuk", "Masuk: galat", w_masuk_galat),
    ("Mahasiswa", "Periksa hasil baca", umum("Dokumen", w_koreksi)), ("Mahasiswa", "Memori: rincian", w_memori_rinci), ("Mahasiswa", "Memori: sebagai dokumen", w_memori_dokumen),
    ("Admin", "Verifikasi dua langkah", w_dua_langkah),
]

CSS = ".ajak{text-align:center;font-size:13px;margin-top:16px}.galat{display:flex;gap:8px;align-items:center;background:var(--errs);color:var(--err);border-radius:14px;padding:12px;margin-top:12px;margin-bottom:8px}"

mobil.LAYAR = [("Masuk", "Mulai" if n == "Pembuka" else n, f) for g, n, f in mobil.LAYAR if g == "Masuk"] + [x for x in mobil.LAYAR if x[0] != "Masuk"] + HP
web.LAYAR = interaksi.pasang(web.LAYAR + W, interaksi.GANTI_WEB, interaksi.W)
mobil.LAYAR = interaksi.pasang(mobil.LAYAR, interaksi.GANTI_HP, interaksi.HP)

# ---------- Alur: (judul, keterangan, langkah HP, langkah web); langkah = (nama layar, tindakan) ----------

ALUR = [
    ("Masuk dan daftar", "Pengguna baru dan lama sampai masuk ke Beranda",
     [("Layar pembuka", "Aplikasi dibuka"), ("Mulai", "Tekan Mulai"), ("Daftar: peran", "Pilih peran, tekan Lanjut"), ("Daftar: akun", "Isi data, tekan Buat akun"), ("Daftar: galat", "Bila email sudah terpakai, tekan Masuk"), ("Masuk", "Isi email dan kata sandi"), ("Masuk: galat", "Bila salah, ulangi"), ("Beranda", "Berhasil masuk")],
     [("Layar pembuka", "Situs dibuka"), ("Daftar", "Pilih peran, isi data"), ("Masuk", "Isi email dan kata sandi"), ("Masuk: galat", "Bila salah, ulangi"), ("Beranda", "Berhasil masuk")]),
    ("Cari sampai mendaftar", "Mahasiswa dan dosen menemukan beasiswa lalu menyiapkan berkas",
     [("Beranda", "Buka tab Rekomendasi"), ("Rekomendasi, kartu", "Geser atau tekan Simpan"), ("Rekomendasi, habis", "Lanjut ke Jelajah"), ("Jelajah", "Pilih Luar negeri"), ("Jelajah luar negeri", "Pilih negara, buka beasiswa"), ("Detail", "Tekan Saya akan daftar"), ("Persiapan pendaftaran", "Unggah berkas yang kurang"), ("Tersimpan", "Pantau tahap"), ("Kalender", "Tarik ke bawah"), ("Kalender sebulan", "Lihat semua tenggat"), ("Notifikasi", "Pengingat datang")],
     [("Beranda", "Buka Rekomendasi"), ("Rekomendasi", "Tekan Simpan"), ("Jelajah", "Pilih Luar negeri"), ("Jelajah luar negeri", "Pilih negara"), ("Detail", "Tekan Saya akan daftar"), ("Tersimpan dan persiapan", "Pindahkan tahap"), ("Kalender", "Lihat tenggat"), ("Notifikasi", "Pengingat datang")]),
    ("Asisten dan Memori Pintar", "Bertanya, lalu mengatur apa yang diingat asisten",
     [("Asisten", "Tanya, sumber jawaban tampil"), ("Menu titik tiga", "Pilih menu"), ("Daftar percakapan", "Buka percakapan lama"), ("Pengaturan Asisten", "Pilih sumber jawaban"), ("Akun", "Buka Memori Pintar"), ("Memori Pintar", "Aktifkan atau nonaktifkan butir"), ("Memori: tambah", "Tombol tambah"), ("Memori Pintar, rincian", "Ketuk butir, sunting atau hapus"), ("Memori: sebagai dokumen", "Menu, lihat sebagai dokumen")],
     [("Asisten", "Tanya, pilih sumber jawaban"), ("Memori Pintar", "Buka dari Profil"), ("Memori: rincian", "Tekan butir"), ("Memori: sebagai dokumen", "Salin atau unduh")]),
    ("Profil dan dokumen", "Profil yang lengkap membuat rekomendasi lebih tepat",
     [("Akun", "Buka Profil akademik"), ("Profil akademik", "Isi dan simpan"), ("Dokumen", "Unggah dokumen"), ("Lihat isi dokumen", "Ketuk dokumen"), ("Periksa hasil baca", "Cocokkan, simpan ke profil"), ("Rekomendasi, kartu", "Rekomendasi diperbarui"), ("Pengaturan", "Tema, pengingat, akun")],
     [("Profil", "Isi dan simpan"), ("Dokumen", "Unggah dokumen"), ("Periksa hasil baca", "Cocokkan, simpan"), ("Rekomendasi", "Rekomendasi diperbarui"), ("Pengaturan", "Tema, pengingat, akun")]),
    ("Dosen", "Menu sama dengan mahasiswa, isi mengikuti profil dosen",
     [("Masuk", "Masuk sebagai dosen"), ("Beranda dosen", "Buka Profil"), ("Profil dosen", "Isi data, ambil publikasi"), ("Rekomendasi, kartu", "Lihat studi lanjut"), ("Detail", "Tekan Saya akan daftar"), ("Persiapan pendaftaran", "Siapkan berkas")],
     [("Masuk", "Masuk sebagai dosen"), ("Beranda dosen", "Buka Profil"), ("Profil dosen", "Ambil publikasi"), ("Rekomendasi", "Lihat studi lanjut"), ("Detail", "Tekan Saya akan daftar")]),
    ("Admin kampus", "Dari pengajuan sampai data dosen terpantau",
     [("Ajukan instansi", "Isi dan kirim"), ("Pengajuan terkirim", "Menunggu admin sistem"), ("Admin instansi", "Disetujui, buka Unggah massal"), ("Unggah: pilih berkas", "Pilih CSV atau XLSX"), ("Unggah: pratinjau", "Periksa, simpan"), ("Data dosen", "Cari dan periksa")],
     [("Ajukan admin instansi", "Isi dan kirim"), ("Ringkasan instansi", "Buka Unggah massal"), ("Unggah massal", "Periksa, simpan"), ("Data dosen", "Cari dan periksa")]),
    ("Admin sistem", "Dari sumber dipantau sampai beasiswa terbit",
     [("Pengaturan", "Tekan Panel admin"), ("Verifikasi dua langkah", "Masukkan kode"), ("Admin sistem", "Buka Sumber"), ("Sumber admin", "Pantau sekarang"), ("Antrean admin", "Buka butir"), ("Periksa data", "Perbaiki, tekan Terbitkan"), ("Pengajuan admin", "Setujui atau tolak")],
     [("Verifikasi dua langkah", "Masukkan kode"), ("Dashboard admin", "Buka Sumber"), ("Sumber", "Pantau atau tambah"), ("Tambah sumber", "Simpan"), ("Antrean validasi", "Tekan Periksa"), ("Periksa beasiswa", "Terbitkan"), ("Pengajuan peran", "Setujui atau tolak"), ("Laporan", "Pantau hasil")]),
    ("Keadaan khusus", "Memuat, kosong, galat, luring, dan wajib perbarui",
     [("Keadaan layar", "Memuat, kosong, galat"), ("Wajib perbarui", "Tekan Perbarui sekarang")],
     [("Keadaan layar", "Memuat, kosong, galat")]),
]

ALUR = ALUR[:-1] + interaksi.ALUR + ALUR[-1:]
CSS += interaksi.CSS
