# SMART Doktoral: portal studi lanjut tanpa akun

| Atribut | Nilai |
| --- | --- |
| **Versi** | portal 1.0.0 |
| **Tanggal** | 2026-12-25 |
| **Status** | Dalam pengerjaan |
| **Author** | Tim SMART |
| **Sumber bisnis** | Permintaan dosen dan arahan pengguna 25 Desember 2026 |
| **Tipe** | Feature |
| **Module** | backend, web, mobile, docs |
| **Branch** | `feat/portal-studi-lanjut` |
| **PR / Commit** | Lihat riwayat git |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Pengunjung yang membuka alamat web langsung melihat informasi studi doktoral, bukan halaman masuk. Portal ini terpisah dari SMART, tetapi memakai tema yang sama.

## 2. Ringkasan

- Enam bidang sesuai rancangan dosen: pemetaan dosen, information hub, talk dan mentoring, kemitraan, beasiswa S3, dan dashboard.
- Beasiswa S3 yang terbit di SMART bisa dicari, disaring menurut negara lewat bola dunia, dan dibuka rinciannya tanpa akun.
- Aplikasi HP tersendiri dengan isi yang sama.
- Server: `/publik/beasiswa`, `/publik/beasiswa/{id}`, `/publik/ringkasan`, `/publik/konten`. Tanpa migrasi. Tidak ada perubahan yang merusak.

## 3. Belum

- Jadwal kegiatan masih contoh.
- Data dosen, universitas mitra, dan arsip menunggu pengelola.
