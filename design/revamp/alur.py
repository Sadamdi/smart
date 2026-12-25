"""Layar pelengkap dan urutan per alur. Data di layar adalah contoh."""

import akses
import dasbor
import interaksi
import mobil
import sambut
import verifikasi
import web
from akses import tab_admin
from dasar import B, art, bulatik, chips, ik, kolom, kosong, lg, maskot, mini, saklar, tbl, tulisan
from mobil import atas

# ---------- HP ----------


def layar_pembuka():
    """Satu dunia dengan layar masuk: langit senja, Nyala menyala, lalu nama muncul."""
    return (dasbor.laut_hero(390, 844, 195, 330, 170, ((60, 120, 2), (320, 150, 1.6), (40, 300, 1.5), (352, 360, 1.8), (96, 520, 1.4)), 230) + sambut.status()
            + sambut.tempat(sambut.nyala(230, "girang"), 80, 215, 230, "Nyala") + sambut.tempat(tulisan(220, "#ffffff"), 85, 478, 220) + sambut.tempat("Beasiswa yang tepat untukmu", 20, 562, 350, "", 0, "kcl tgh"))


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
    ("Masuk", "Layar pembuka", layar_pembuka),
    ("Mahasiswa", "Daftar percakapan", percakapan), ("Mahasiswa", "Lihat isi dokumen", lihat_dokumen), ("Mahasiswa", "Periksa hasil baca", koreksi),
    ("Mahasiswa", "Memori: sebagai dokumen", memori_dokumen), ("Mahasiswa", "Memori: tambah", memori_tambah),
    ("Admin", "Verifikasi dua langkah", dua_langkah), ("Admin", "Antrean admin", adm_antrean), ("Admin", "Sumber admin", adm_sumber), ("Admin", "Pengajuan admin", adm_pengajuan),
    ("Admin", "Unggah: pilih berkas", unggah_pilih), ("Admin", "Unggah: pratinjau", unggah_periksa), ("Admin", "Ajukan instansi", ajukan_hp), ("Admin", "Pengajuan terkirim", ajukan_status),
]

# ---------- Web ----------


def w_pembuka():
    return (dasbor.laut_hero(1280, 800, 640, 290, 170, ((160, 120, 2), (420, 210, 1.6), (900, 130, 1.8), (1120, 260, 2), (250, 420, 1.5)), 210)
            + sambut.tempat(sambut.nyala(240, "girang"), 520, 165, 240, "Nyala") + sambut.tempat(tulisan(260, "#ffffff"), 510, 440, 260) + sambut.tempat("Beasiswa yang tepat untukmu", 440, 540, 400, "", 0, "kcl tgh"))


def modal(dasar, isi):
    return dasar + f"<div class=tirai style='position:absolute;inset:0;background:rgba(10,8,40,.5)'></div><div class=kartu style='position:absolute;left:380px;top:110px;width:520px'>{isi}</div>"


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
    ("Masuk", "Layar pembuka", w_pembuka),
    ("Mahasiswa", "Periksa hasil baca", umum("Dokumen", w_koreksi)), ("Mahasiswa", "Memori: rincian", w_memori_rinci), ("Mahasiswa", "Memori: sebagai dokumen", w_memori_dokumen),
    ("Admin", "Verifikasi dua langkah", w_dua_langkah),
]

CSS = ".ajak{text-align:center;font-size:13px;margin-top:16px}.galat{display:flex;gap:8px;align-items:center;background:var(--errs);color:var(--err);border-radius:14px;padding:12px;margin-top:12px;margin-bottom:8px}"

mobil.LAYAR = mobil.LAYAR + HP + sambut.HP
mobil.TANPA_STATUS |= {"Layar pembuka"} | {n for _, n, _ in sambut.HP}
web.LAYAR = interaksi.pasang(web.LAYAR + W + sambut.WEB, interaksi.GANTI_WEB, interaksi.W)
mobil.LAYAR = interaksi.pasang(mobil.LAYAR, interaksi.GANTI_HP, interaksi.HP)
mobil.LAYAR = interaksi.pasang(mobil.LAYAR, akses.GANTI_HP, akses.HP)
web.LAYAR = interaksi.pasang(web.LAYAR, akses.GANTI_WEB, akses.WEB)
mobil.LAYAR = interaksi.pasang(mobil.LAYAR, dasbor.GANTI_HP, dasbor.HP)
web.LAYAR = interaksi.pasang(web.LAYAR, dasbor.GANTI_WEB, dasbor.WEB)
mobil.LAYAR = interaksi.pasang(mobil.LAYAR, verifikasi.GANTI_HP, verifikasi.HP)
web.LAYAR = interaksi.pasang(web.LAYAR, verifikasi.GANTI_WEB, verifikasi.WEB)
mobil.LAYAR = [(g, n, akses.dengan_bantuan(f) if n.startswith("Masuk") else f) for g, n, f in mobil.LAYAR]
web.LAYAR = [(g, n, akses.dengan_bantuan(f) if n.startswith("Masuk") else f) for g, n, f in web.LAYAR]
mobil.TANPA_STATUS |= akses.NAMA_HP | verifikasi.NAMA_HP | (dasbor.NAMA_HP - {"Asisten: menjawab", "Asisten: gagal"})

# ---------- Alur: (judul, keterangan, langkah HP, langkah web); langkah = (nama layar, tindakan) ----------

ALUR = [
    sambut.ALUR,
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
     [("Ajukan instansi", "Isi dan kirim"), ("Pengajuan terkirim", "Menunggu admin sistem"), ("Admin instansi", "Disetujui, buka Unggah massal"), ("Unggah: pilih berkas", "Ambil templat Excel, isi, pilih berkas"), ("Unggah: pratinjau", "Periksa, simpan"), ("Data dosen", "Cari, tambah, ubah, unduh Excel"), ("Tambah dosen", "Isi satu dosen, simpan")],
     [("Ajukan admin instansi", "Isi dan kirim"), ("Ringkasan instansi", "Buka Unggah massal"), ("Unggah massal", "Periksa, simpan"), ("Data dosen", "Cari, tambah, ubah, unduh Excel"), ("Tambah dosen", "Isi satu dosen, simpan")]),
    ("Admin sistem", "Dari sumber dipantau sampai beasiswa terbit",
     [("Pengaturan", "Tekan Panel admin"), ("Verifikasi dua langkah", "Masukkan kode"), ("Admin sistem", "Buka Sumber"), ("Sumber admin", "Pantau sekarang"), ("Antrean admin", "Buka butir"), ("Periksa data", "Perbaiki, tekan Terbitkan"), ("Pengajuan admin", "Setujui atau tolak")],
     [("Verifikasi dua langkah", "Masukkan kode"), ("Dashboard admin", "Buka Sumber"), ("Sumber", "Pantau atau tambah"), ("Tambah sumber", "Simpan"), ("Antrean validasi", "Tekan Periksa"), ("Periksa beasiswa", "Terbitkan"), ("Pengajuan peran", "Setujui atau tolak"), ("Laporan", "Pantau hasil")]),
    ("Keadaan khusus", "Memuat, kosong, galat, luring, dan wajib perbarui",
     [("Keadaan layar", "Memuat, kosong, galat"), ("Wajib perbarui", "Tekan Perbarui sekarang")],
     [("Keadaan layar", "Memuat, kosong, galat")]),
]

ALUR = ALUR[:1] + akses.ALUR[:1] + verifikasi.ALUR + ALUR[1:5] + akses.ALUR[1:] + ALUR[5:-1] + dasbor.ALUR + interaksi.ALUR + ALUR[-1:]
CSS += interaksi.CSS + sambut.CSS + akses.CSS + dasbor.CSS + verifikasi.CSS
