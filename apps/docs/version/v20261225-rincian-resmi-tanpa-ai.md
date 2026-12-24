# Rincian dari laman resmi, sebagian besar tanpa AI

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.26.0 |
| **Tanggal** | 2026-12-25 |
| **Status** | Released |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 dan 25 Desember 2026; FR-SM-01 sampai 03 |
| **Tipe** | Feature |
| **Module** | backend, web, mobile, docs |
| **Branch** | `feat/beranda-jelajah-asisten` |
| **PR / Commit** | Lihat riwayat git |
| **Last Updated** | 2026-12-25 |

## 1. Tujuan

Halaman detail memuat keterangan beasiswa selengkap laman penyelenggaranya, datanya mengikuti perubahan di laman itu, dan pekerjaan rutin tidak bergantung pada AI.

## 2. Ringkasan

- Pengurai aturan membaca syarat, manfaat, berkas, cara mendaftar, jadwal, kontak, dan bagian lain dari susunan laman resmi. Teksnya disalin apa adanya beserta kalimat pengantarnya.
- AI hanya membaca laman yang tidak bersusun, dengan jatah harian sendiri.
- Laman diperiksa ulang tiap pekan tanpa AI. AI dipanggil lagi hanya bila isi yang dulu dikutip sudah berubah.
- Tenggat yang digeser penyelenggara diikuti, beasiswa yang sudah tutup ditarik, dan periode baru dimunculkan lagi.
- Beasiswa baru yang lamannya jelas divalidasi tanpa AI. Yang meragukan tetap dibaca AI.
- Portal informasi dipakai untuk menemukan beasiswa. Datanya diambil dari laman resmi.
- Halaman detail di web dan aplikasi menampilkan rincian per bagian beserta tautan sumbernya. Rincian yang pernah dibuka dapat dibaca luring.
- Asisten di HP mengosongkan kotak ketik begitu pesan dikirim. Pesan yang gagal atau dihentikan kembali ke kotak ketik beserta lampirannya.
- Migrasi: 0022, menambah satu kolom kosong. Perubahan yang merusak: tidak.

## 3. Hasil uji

- Parser diukur pada laman resmi beasiswa yang terbit. Semua tenggat yang ditemukan sama dengan data yang sudah divalidasi, dan semua batas IPK serta usia diperiksa terhadap kalimat aslinya.
- Laman contoh dari kedutaan terbaca utuh: 12 syarat, 17 keterangan berkas, 3 tahap jadwal, kuota, pengingat, dan kontak.

## 4. Dokumen terkait

- `apps/docs/features/03-beasiswa-pemantauan/3. rincian-dan-provinsi.md`
- `Dokument/01-Arsitektur/04-PEMANTAUAN-SUMBER.md`
