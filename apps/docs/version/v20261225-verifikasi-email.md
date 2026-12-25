# Verifikasi lewat email dan tombol profil yang konsisten

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.28.0 |
| **Tanggal** | 2026-12-25 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 25 Desember 2026; FR-SM-05, FR-SM-14 |
| **Tipe** | Feature |
| **Module** | backend, web, mobile, desain, docs |
| **Branch** | `feat/profil-konsisten` |
| **PR / Commit** | Lihat riwayat git |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Kata sandi, email, dan penghapusan akun tidak bisa diubah hanya dengan ponsel yang tertinggal terbuka atau kata sandi yang bocor. Halaman profil juga selalu mudah ditemukan.

## 2. Ringkasan

- Ganti kata sandi, ganti email, dan hapus akun meminta bukti lewat email: kode 6 angka, atau satu tekan tombol di email yang boleh dibuka di perangkat lain.
- Lupa kata sandi memakai kode 6 angka yang diisi bersama kata sandi baru di satu layar. Tombol di emailnya tetap bisa dipakai.
- Email akun bisa diverifikasi. Pengingat email dan pengajuan admin instansi memerlukannya.
- Pemilik alamat lama diberi tahu saat ada permintaan mengganti email. Pilihan Bukan saya membatalkan permintaan dan mengakhiri semua sesi.
- Tombol profil selalu di pojok kanan atas setiap tab di aplikasi, sama seperti di web.
- Bentuk Kartu atau Daftar dipilih di lembar Atur rekomendasi maupun di Pengaturan. Bawaannya Kartu.
- Migrasi: 0023, menambah tabel `verifikasi` dan empat kolom kosong. Perubahan yang merusak: aplikasi 1.27.0 dan sebelumnya harus diperbarui untuk mengganti kata sandi, mengganti email, atau menghapus akun.

## 3. Hasil uji

- Backend: uji layanan dan rute, ditambah uji pada PostgreSQL untuk kode, tautan, dan lupa kata sandi.
- Web: seluruh alur dijalankan di peramban dengan dua perangkat sekaligus, dari masuk sampai hapus akun, 17 langkah berhasil.
- HP: 271 uji lulus, termasuk letak tombol profil di setiap tab.
- Ditemukan dan diperbaiki saat uji: jeda pengiriman menahan permintaan yang berbeda, halaman tautan bisa kehilangan rahasianya saat efeknya dijalankan dua kali, dan kalender gagal menata letak bila animasi ponsel dimatikan.

## 4. Dokumen terkait

- `apps/docs/features/01-auth/2. verifikasi-email.md`
- `apps/docs/features/01-auth/1. kode-akses.md`
- `Dokument/01-Arsitektur/02-SKEMA-DATABASE.md`
