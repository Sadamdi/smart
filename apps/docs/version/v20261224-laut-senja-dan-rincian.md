# Warna Laut Senja dan susunan layar baru

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.27.0 |
| **Tanggal** | 2026-12-24 |
| **Status** | Released |
| **Author** | Tim SMART |
| **Sumber bisnis** | Masukan tim dan arahan pengguna 24 Desember 2026; FR-SM-01 sampai 03 |
| **Tipe** | Feature |
| **Module** | backend, mobile, web, docs |
| **Branch** | `feat/laut-senja` |
| **PR / Commit** | PR 195, 196; rilis app-v1.27.0-b40 |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Tampilan yang punya ciri sendiri di web dan aplikasi. Rincian beasiswa dan perbaikan Asisten sudah dirilis lebih dulu pada v1.26.0.

## 2. Ringkasan

- Satu keluarga gradien: navy sebagai warna utama, ungu dan pink sebagai pendukung. Kuning cahaya ekor Nyala hanya untuk tombol utama, pilihan aktif di atas latar gelap, dan tenggat.
- Beranda semua peran (mahasiswa, dosen, admin instansi, admin sistem) dibuka dengan pemandangan laut senja, judul, dan angka penting yang bisa ditekan. Pilihan utama memakai kartu bergradien dengan cincin syarat.
- Untukmu: wilayah, urutan, dan hitung ulang ada di balik titik tiga di samping judul dan baru berlaku setelah Terapkan. Bentuk kartu atau daftar dipilih di Pengaturan.
- Jelajah dibuka dengan bola dunia dan tiga lingkup: Semua, Dalam negeri, Luar negeri. Dalam negeri menampilkan titik per provinsi menurut kantor penyelenggara.
- Asisten: layar awal dengan saran yang langsung terkirim saat ditekan, kepala ringkas berisi riwayat, sumber jawaban, dan percakapan baru.
- Detail: kepala bergradien, "Yang kamu dapat", dan jadwal sebagai garis waktu.
- Logo, ilustrasi, ikon aplikasi, dan ikon laman memakai palet yang sama.
- Pemantau: penelusuran portal berjalan sendiri tiap hari pukul 01.10 sampai 06.10. Tiap temuan masuk antrean dan diperiksa satu per satu di laman resminya sebelum terbit.
- Migrasi: tidak ada. Perubahan yang merusak: tidak.

## 3. Rencana

- [x] Desain di FigCraft beserta gradien
- [x] Backend provinsi penyelenggara
- [x] Persetujuan desain oleh manajer proyek (25 Desember 2026)
- [x] Token warna dan tampilan baru di web
- [x] Token warna dan tampilan baru di HP
- [x] Penelusuran portal harian
- [x] Rilis web dan APK (1.27.0+40, pembaruan opsional)

## 4. Dokumen terkait

- `apps/docs/features/03-beasiswa-pemantauan/3. rincian-dan-provinsi.md`
- `design/smart-ui.figcraft`
