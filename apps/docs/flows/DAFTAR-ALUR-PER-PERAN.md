# Daftar Alur per Peran

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.24.0, cabang `adam/audit-alur` |
| **Tanggal** | 2026-12-24 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 Desember 2026 |
| **Desain** | `design/smart-ui.figcraft`, 21 alur |
| **Last Updated** | 2026-12-24 |

Semua percobaan memakai basis data lokal dan akun contoh, bukan data pengguna.

## Cara membaca

| Tanda | Arti |
| --- | --- |
| `[x] layar` | Dijalankan langsung di peramban atau emulator Android dan hasilnya sesuai |
| `[x] uji` | Lolos uji otomatis, belum dijalankan dengan tangan pada putaran ini |
| `[ ] belum` | Ada di aplikasi, tetapi belum terbukti |
| `tidak ada` | Sengaja tidak disediakan di perangkat itu |

Angka pada kolom FigCraft adalah nomor alur di berkas desain.

## 1. Tamu

| Alur | Web | HP | FigCraft |
| --- | --- | --- | --- |
| Perkenalan tiga adegan saat aplikasi pertama dibuka | tidak ada | `[x] layar` | 1 |
| Daftar sebagai mahasiswa, isian salah ditolak, lalu diantar ke Profil | `[x] layar` | `[x] layar` | 1 |
| Daftar sebagai dosen, lalu diantar ke profil akademik | `[x] layar` | `[x] uji` | 1, 6 |
| Masuk, sandi salah, dan keluar | `[x] layar` | `[x] layar` | 1 |
| Lupa kata sandi sampai masuk dengan sandi baru, lewat kode 6 angka atau tombol di email | `[x] layar` | `[x] layar` | 2 |
| Menerima undangan admin instansi, akun baru maupun akun lama | `[x] layar` | `[x] uji` | 7 |
| Halaman dalam tertutup bagi tamu | `[x] layar` | `[x] uji` | 21 |

## 2. Mahasiswa

| Alur | Web | HP | FigCraft |
| --- | --- | --- | --- |
| Beranda, pencarian dari Beranda | `[x] layar` | `[x] layar` | 14 |
| Isi profil, IPK di luar batas ditolak, data bertahan | `[x] layar` | `[x] uji` | 5 |
| Foto profil: pilih, potong, simpan | `[x] layar` | `[x] layar` | 19 |
| Jelajah: pencarian, jenjang, dalam dan luar negeri, negara dengan bendera | `[x] layar` | `[x] layar` | 3, 15 |
| Bola dunia: putar, perbesar, ketuk negara, terbang ke daftarnya | `[x] layar` | `[x] layar` | 3, 15 |
| Rekomendasi: kartu yang digeser, lewati, simpan, dan tampilan daftar | `[x] layar` | `[x] layar` | 16 |
| Detail, simpan, Tersimpan, sampai Persiapan pendaftaran | `[x] layar` | `[x] layar` | 3 |
| Kalender: tenggat, tambah tugas, tandai selesai | `[x] layar` | `[x] layar` | 3 |
| Notifikasi | `[x] layar` | `[x] uji` | 8 |
| Pengingat tenggat lewat email, sakelar tersimpan | `[x] layar` | `[x] uji` | 8 |
| Asisten: mulai kosong, jawaban, tombol sumber, riwayat | `[x] layar` | `[x] layar` | 4, 17, 18 |
| Memori Pintar: tambah, ubah, nonaktifkan, hapus, data mentah | `[x] uji` | `[x] uji` | 4 |
| Dokumen: unggah, baca PDF dan foto, alasan gagal, baca ulang, koreksi, isi manual, terapkan ke profil | `[x] layar` | `[x] layar` | 5 |
| Ganti kata sandi, sandi lama tidak berlaku lagi | `[x] layar` | `[x] uji` | 10 |
| Ganti email | `[x] uji` | `[x] uji` | 10 |
| Tema sistem, terang, dan gelap | `[x] layar` | `[x] layar` | 21 |
| Unduh semua data | `[x] layar` | `[x] layar` | 10 |
| Hapus akun, wajib mengetik HAPUS | `[x] layar` | `[x] layar` | 10 |
| Mengajukan diri menjadi admin instansi sampai disetujui | `[x] layar` | `[x] uji` | 7 |
| Dipakai tanpa jaringan, lalu sinkron saat tersambung | `[x] uji` | `[x] layar` | 20 |
| Model AI di ponsel | tidak ada | `[x] uji` | 4 |
| Pembaruan aplikasi | tidak ada | `[x] uji` | 21 |

## 3. Dosen

Semua alur mahasiswa di atas juga tersedia bagi dosen, ditambah alur berikut.

| Alur | Web | HP | FigCraft |
| --- | --- | --- | --- |
| Beranda dosen | `[x] layar` | `[x] layar` | 6 |
| Profil akademik: NIDN atau NUPTK, jabatan, pendidikan, minat riset | `[x] layar` | `[x] layar` | 6 |
| Dokumen mengisi profil akademik, 13 kolom dari CV | `[x] layar` | `[x] layar` | 5, 6 |
| Publikasi diambil oleh dosen sendiri lewat tombol | `[x] uji` | `[x] uji` | 6 |
| Rekomendasi khusus dosen | `[x] uji` | `[x] uji` | 6 |

## 4. Admin instansi

| Alur | Web | HP | FigCraft |
| --- | --- | --- | --- |
| Beranda instansi dan ringkasan | `[x] layar` | `[x] layar` | 11, 12 |
| Unduh templat Excel dan CSV | `[x] layar` | `[x] layar` | 12 |
| Isi templat, unggah, pratinjau, dan galat per baris | `[x] layar` | `[x] layar` | 12 |
| Unduh data dosen lalu unggah kembali tanpa data ganda | `[x] layar` | `[x] layar` | 12 |
| Tambah satu dosen | `[x] layar` | `[x] layar` | 12 |
| Ubah dan hapus satu dosen | `[x] layar` | `[x] uji` | 12 |
| Akun: nama, foto, keamanan, keluar | `[x] layar` | `[x] layar` | 11 |

Unggahan data dosen diuji dengan 11 bentuk berkas CSV dan Excel, antara lain pemisah titik koma, angka nol di depan, kolom tertukar, dan baris kosong.

## 5. Admin sistem

| Alur | Web | HP | FigCraft |
| --- | --- | --- | --- |
| Verifikasi dua langkah sebelum panel terbuka | `[x] layar` | `[x] layar` | 13 |
| Ringkasan pekerjaan yang menunggu | `[x] layar` | `[x] layar` | 13 |
| Antrean beasiswa: periksa, ubah, terbitkan | `[x] layar` | `[x] uji` | 13 |
| Antrean beasiswa: tolak | `[x] uji` | `[x] uji` | 13 |
| Menambah beasiswa sendiri, nama kembar ditolak | `[x] layar` | tidak ada | 9 |
| Sumber pemantauan: tambah, ubah, pantau sekarang | `[x] uji` | `[x] uji` | 13 |
| Pengajuan peran: setujui | `[x] layar` | `[x] uji` | 7 |
| Pengajuan peran: tolak dengan alasan | `[x] uji` | `[x] uji` | 7 |
| Mengundang dan mencabut admin instansi | `[x] layar` | `[x] layar` | 7 |
| Kode lupa kata sandi bila email gagal terkirim | `[x] layar` | `[x] layar` | 2 |

## 6. Keamanan data

| Hal | Hasil |
| --- | --- |
| Dokumen, foto, email, dan data pribadi tersimpan terenkripsi | `[x]` 26 berkas diperiksa, tidak satu pun terbaca langsung |
| Pengguna hanya dapat membuka berkasnya sendiri | `[x] uji` |
| Setiap peran ditolak di halaman peran lain | `[x] layar` |
| Satu kode dipakai lima kali bersamaan hanya berhasil sekali | `[x] uji` |

## 7. Yang diperbaiki selama audit

Rinciannya ada di `../version/v20261224-audit-alur.md`. Temuan terpenting:

- Pengguna yang lupa kata sandi tidak punya jalan keluar.
- Sakelar pengingat email ada, tetapi email tidak pernah dikirim.
- Profil dosen di HP gagal terbuka bila data lama memakai penulisan di luar pilihan.
- Admin instansi di HP diminta mengisi IPK dan semester.
- Galat akun lama terbawa ke akun berikutnya sesudah berganti akun di HP.
- Asisten tidak mengetahui tanggal hari ini.
- Teks pada chip terpilih di HP sulit dibaca.
- Hapus akun di HP cukup sekali ketuk, padahal permanen.

## 8. Belum terbukti dan belum ada

- Email sungguhan belum pernah terkirim, karena akun Gmail SMART belum dibuat. Pembuatan surat, tanda tangan, dan kegagalannya sudah diuji.
- Isian HAPUS sebelum menghapus akun di HP ditambahkan sesudah percobaan di emulator, jadi bagian itu baru dibuktikan dengan uji otomatis.
- Seluruh percobaan memakai emulator dan peramban di komputer. Ponsel fisik dan server produksi belum dicoba dengan versi ini.
- Belum ada: verifikasi email saat mendaftar, notifikasi push, tombol laporkan data beasiswa yang keliru, dan pengelolaan pengguna oleh admin.
