# Kode dulu, baru isi

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.29.0 |
| **Tanggal** | 2026-12-25 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 25 Desember 2026; FR-SM-05, FR-SM-14 |
| **Tipe** | Feature |
| **Module** | backend, web, mobile, desain, docs |
| **Branch** | `feat/kode-dulu` |
| **PR / Commit** | Lihat riwayat git |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Akun tidak bisa dipindahkan orang lain, dan pemiliknya tidak perlu mengingat kata sandi lama untuk menggantinya.

## 2. Ringkasan

- Ganti kata sandi, ganti email, dan hapus akun meminta kode atau tautan email lebih dulu. Formulirnya baru terbuka sesudah itu, tanpa kata sandi lama.
- Ganti email mengirim kode ke email lama, lalu kode kedua ke email baru.
- Lupa kata sandi memeriksa kode 6 angka dulu, baru menampilkan kolom kata sandi baru.
- Sesudah mendaftar, verifikasi email disarankan dan boleh dilewati.
- Kode dan tautan mati bersamaan begitu salah satunya dipakai.
- Migrasi: tidak ada. Aplikasi 1.28.0 perlu diperbarui untuk mengganti email.

## 3. Hasil uji

- Backend 640 uji, basis data 7 uji, dan aplikasi HP 273 uji lulus.
- Web: seluruh alur dijalankan di peramban dengan dua perangkat sekaligus, dari mendaftar sampai hapus akun.

## 4. Dokumen terkait

- `apps/docs/features/01-auth/2. verifikasi-email.md`
