# SMART Doktoral: Dashboard mengikuti laporan Excel

| Atribut | Nilai |
| --- | --- |
| **Versi** | portal 1.1.0 |
| **Tanggal** | 2026-12-25 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Permintaan dosen 25 Desember 2026 |
| **Tipe** | Feature |
| **Module** | backend, web, mobile, docs |
| **Branch** | `feat/laporan-excel-doktoral` |
| **PR / Commit** | Lihat riwayat git |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Angka studi doktoral di Dashboard mengikuti laporan yang diunggah pengelola sebagai Excel. Format laporannya belum ditetapkan, jadi kolomnya dibuat bebas.

## 2. Cara kerja

1. Pengelola membuka `/unggah-laporan` dan memasukkan kode. Pengunjung lain tidak memerlukan kode untuk melihat Dashboard.
2. Berkas XLSX atau CSV dibaca. Kop di atas tabel serta baris total di bawahnya dilewati.
3. Pengelola memilih kolom yang menjadi grafik, paling banyak 12. Kolom yang umum, seperti kampus dan tahap studi, sudah tercentang.
4. Dashboard di web dan aplikasi menampilkan jumlah per nilai. Web membaca ulang tiap menit, aplikasi tiap kali Dashboard dibuka.

## 3. Aturan

- Satu baris dihitung sebagai satu dosen.
- Laporan bernama sama diganti. Laporan bernama lain dijumlahkan, dan kolom berjudul sama menjadi satu grafik.
- Berkas dan barisnya tidak disimpan, hanya jumlah per nilai. Penyimpanannya memakai tabel `pengaturan` yang sudah ada, tanpa migrasi.
- Kolom nama, nomor identitas, kontak, tanggal, dan kolom yang isinya hampir semua berbeda ditolak server.
- Unggah tertutup selama `KODE_PENGELOLA` kosong atau kurang dari 16 karakter.

## 4. Belum

- Laporan berbentuk rekap (satu baris satu kampus dengan kolom jumlah) belum didukung.
- Grafik persentase progres dan urutan tahap studi menunggu format resmi.
