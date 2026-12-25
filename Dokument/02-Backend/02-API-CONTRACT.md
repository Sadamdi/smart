# Kontrak API SMART v1

| Atribut | Nilai |
| --- | --- |
| **Versi** | 1.0 |
| **Tanggal** | 2026-10-26 |
| **Status** | Draft (rancangan sebelum kode; OpenAPI hasil generate menjadi sumber kebenaran setelah backend ada) |
| **Author** | Tim SMART |
| **Sumber bisnis** | `01-PRD-BACKEND.md`, `03-Frontend/02-PETA-LAYAR-KE-ENDPOINT.md` |

Awalan semua jalur: `/api/v1`. Peran: P = publik, M = mahasiswa, A = admin. Konvensi respons dan galat ada di `01-PRD-BACKEND.md`.

## Auth dan akun

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| POST | /auth/register | P | Daftar (nama, email, kata sandi, kampus, jenjang) |
| POST | /auth/login | P | Masuk, mengembalikan token akses dan penyegar |
| POST | /auth/refresh | P | Tukar token penyegar |
| POST | /auth/logout | M, A | Cabut token penyegar |
| POST | /auth/verifikasi | Semua | Mengirim kode 6 angka dan tautan (`tujuan`: `email_akun`, `ganti_sandi`, `ganti_email`, `hapus_akun`). Ganti email: tanpa `email_baru` kodenya ke email lama; dengan `email_baru` ke alamat baru, disertai `izin_id` dari langkah pertama atau `kata_sandi` bila email lama belum terbukti. Membalas `perlu`, `id`, `dikirim_ke`, `berlaku_detik`, `jeda_detik` |
| GET | /auth/verifikasi/{id} | Semua | Keadaan permintaan: `menunggu`, `disetujui`, `ditolak`, `kedaluwarsa`, `dipakai` |
| POST | /auth/verifikasi/{id}/kode | Semua | `kode` yang benar membuka formulir perubahannya selama 10 menit |
| POST | /auth/verifikasi-email | Semua | Menandai email akun terverifikasi dengan `verifikasi_id` dan `kode` |
| POST | /auth/tautan/periksa | P | Isi permintaan di balik `rahasia` dari tautan email |
| POST | /auth/tautan/putuskan | P | `rahasia` dan `setuju`. Menolak mengakhiri semua sesi akun |
| POST | /auth/ganti-kata-sandi | Semua | `kata_sandi_baru`, `verifikasi_id`, dan `kode` (kosong bila sudah disetujui) |
| POST | /auth/ganti-email | Semua | `email_baru`, `verifikasi_id` dari kode ke alamat baru, dan `kode` |
| POST | /me/hapus | Semua | Menghapus akun dengan `verifikasi_id` dan `kode` |
| POST | /auth/lupa-sandi | P | Meminta kode atur ulang (`email`). Selalu 202, terdaftar atau tidak; `otomatis` menandai email dikirim sendiri oleh SMART |
| POST | /auth/kode/periksa | P | Memeriksa `kode`; membalas `jenis`, `email`, `nama_instansi`, `sudah_punya_akun`, `kedaluwarsa_pada` |
| POST | /auth/lupa-sandi/kode | P | `email` dan `kode` 6 angka; membalas kode panjang untuk mengisi kata sandi baru |
| POST | /auth/atur-ulang-sandi | P | `kode` dan `kata_sandi_baru`, ditambah `email` bila kodenya 6 angka; membalas token dan mengakhiri sesi lain |
| POST | /auth/undangan/daftar | P | `kode`, `nama`, `kata_sandi`; membuat akun admin instansi |
| POST | /auth/undangan/terima | Semua | `kode`; mengubah peran akun yang sedang masuk |
| GET | /me | M, A | Akun dan profil |
| PUT | /me/profil | M | Ubah profil |
| PUT | /me/preferensi-notifikasi | M | Ubah preferensi email dan push |
| GET | /me/ekspor | M | Ekspor data pengguna; dosen juga menerima `profil_dosen` |
| DELETE | /me | M | Hapus akun beserta datanya |
| POST | /me/perangkat | M | Daftarkan token push |

## Dokumen

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| POST | /me/dokumen | M | Unggah (multipart; berkas maksimal 10 MB; jenis `cv`, `transkrip`, `sertifikat`, atau `pengalaman_organisasi`). Bila gagal terbaca, `hasil_baca.alasan_gagal` memuat sebabnya |
| GET | /me/dokumen | M | Daftar dokumen dan status baca |
| GET | /me/dokumen/{id} | M | Detail dan hasil baca |
| PUT | /me/dokumen/{id}/hasil-baca | M | Koreksi hasil baca |
| POST | /me/dokumen/{id}/terapkan-ke-profil | M | Isi kolom profil yang kosong; dosen ke `profil_dosen`. Balasan memuat `kolom_terisi` dan `catatan` |
| POST | /me/dokumen/{id}/baca-ulang | M | Membaca lagi berkas yang tersimpan |
| DELETE | /me/dokumen/{id} | M | Hapus |
| POST | /me/foto | Semua | Ganti foto profil (multipart `berkas`); membalas data pengguna dengan `foto_pada` |
| GET | /me/foto | Semua | Foto profil sendiri (JPEG) |
| DELETE | /me/foto | Semua | Hapus foto profil |

## Beasiswa

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /beasiswa | M, A | Daftar terbit. Filter: `q`, `jenjang`, `negara`, `provinsi`, `pembiayaan`, `status`, `urut` (tenggat, nama); paginasi kursor |
| GET | /beasiswa/negara | M, A | Semua negara yang punya beasiswa terbit: `negara`, `jumlah`, `luar_negeri` |
| GET | /beasiswa/provinsi | M, A | Provinsi kantor penyelenggara beasiswa dalam negeri: `provinsi`, `jumlah` |
| GET | /beasiswa/sinkron | M, A | Paket beasiswa terbit untuk mode luring. Memakai `ETag`; `If-None-Match` yang sama dibalas 304 |
| GET | /beasiswa/{id} | M, A | Detail beserta persyaratan, berkas wajib, tautan resmi, dan `rincian` dari laman resmi: `manfaat`, `syarat` (`judul`, `teks`), `berkas`, `cara_daftar`, `jadwal` (`waktu`, `teks`), `lainnya` (`judul`, `butir`), `kontak`, `bahasa`, `sumber`, `dibaca_pada`. Paket `/beasiswa/sinkron` tidak memuat `rincian` |

Untuk pengunjung tanpa akun (portal studi lanjut). Hanya data terbit, tanpa penilaian terhadap profil, dan boleh disimpan sementara oleh peramban:

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /publik/beasiswa | Umum | Daftar terbit. Filter: `q`, `jenjang`, `negara`, `wilayah` (dalam, luar); paginasi kursor, `batas` paling banyak 50 |
| GET | /publik/beasiswa/{id} | Umum | Detail dari laman resmi beserta persyaratan dan berkas wajib |
| GET | /publik/ringkasan | Umum | `jumlah`, `segera_tutup` (30 hari), dan `negara`. Filter: `jenjang` |
| GET | /publik/konten | Umum | Agenda, panduan, tanya jawab, dan kemitraan dari `app/konten/portal.json` |
| GET | /publik/laporan | Umum | Jumlah studi doktoral dosen dari semua laporan yang masuk: `jumlah_data`, `jumlah_laporan`, `diperbarui`, `grafik` |

### Pengelola portal

Portal tidak punya akun. Jalur ini dibuka dengan kepala `X-Kode-Pengelola` yang dicocokkan dengan `KODE_PENGELOLA`; kode yang salah dijawab 401, dan 403 bila kodenya belum dipasang.

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /pengelola/laporan | Kode | Daftar laporan yang masuk, terbaru dahulu |
| POST | /pengelola/laporan/periksa | Kode | Membaca kolom XLSX atau CSV (`berkas`, paling besar 2 MB) tanpa menyimpan |
| POST | /pengelola/laporan | Kode | Menyimpan jumlah per kolom pilihan (`berkas`, `nama`, `kolom` berulang). Laporan bernama sama diganti |
| DELETE | /pengelola/laporan/{id} | Kode | Menghapus satu laporan |

Catatan nama jalur: jalur memakai bahasa Indonesia (`/beasiswa`) mengikuti nama tabel. Bila tim memilih bahasa Inggris, ubah seluruh tabel ini sekaligus dan catat di ADR.

## Rekomendasi

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /rekomendasi | M | Daftar per kategori. Query: `kategori` (memenuhi, hampir_memenuhi, belum_memenuhi), `filter`, paginasi |
| POST | /rekomendasi/hitung-ulang | M | Paksa hitung ulang (dibatasi lajunya) |

Item rekomendasi: `beasiswa` ringkas, `kategori`, `alasan[]`, `catatan_kekurangan[]`, `tenggat`. Skor numerik tidak ditampilkan sebagai persen.

## Interaksi, checklist, kalender

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| POST | /beasiswa/{id}/interaksi | M | Catat `klik`, `simpan`, atau `rencana_daftar` (dengan `status_rencana`) |
| DELETE | /beasiswa/{id}/interaksi/simpan | M | Batalkan simpan |
| DELETE | /beasiswa/{id}/interaksi/lewati | M | Munculkan lagi satu kartu yang dilewati |
| DELETE | /me/lewati | M | Munculkan lagi semua kartu yang dilewati |
| GET | /me/tersimpan | M | Beasiswa tersimpan beserta status rencana |
| GET | /me/checklist | M | Checklist berkas semua beasiswa tersimpan |
| PUT | /me/checklist/{berkas_wajib_id} | M | Centang atau batalkan |
| GET | /me/kalender | M | Tenggat beasiswa tersimpan dan tugas pribadi pada rentang tanggal |
| POST | /me/tugas | M | Tambah tugas pribadi (menunggu O-03) |
| PUT | /me/tugas/{id} | M | Ubah atau selesaikan |
| DELETE | /me/tugas/{id} | M | Hapus |

## Chatbot

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| POST | /chat | M | Kirim pesan (maksimal 2000 karakter), mengembalikan jawaban dan rujukan beasiswa |
| GET | /chat/riwayat | M | Riwayat percakapan |
| DELETE | /chat/riwayat | M | Hapus riwayat |

## Notifikasi

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /notifikasi | M | Daftar notifikasi, paginasi kursor |
| PUT | /notifikasi/{id}/baca | M | Tandai dibaca |
| PUT | /notifikasi/baca-semua | M | Tandai semua dibaca |

## Admin

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /admin/antrean-validasi | A | Beasiswa `menunggu_validasi` beserta alasan ditandai |
| PUT | /admin/beasiswa/{id} | A | Perbaiki data |
| POST | /admin/beasiswa/{id}/terbitkan | A | Terbitkan |
| POST | /admin/beasiswa/{id}/tolak | A | Tolak dengan alasan |
| POST | /admin/beasiswa | A | Input manual (sumber `input_manual`), masuk antrean; 409 bila nama yang sama sudah terbit atau di antrean |
| GET | /admin/sumber | A | Daftar sumber dan status terakhir |
| POST | /admin/sumber | A | Tambah sumber |
| PUT | /admin/sumber/{id} | A | Ubah, aktif atau nonaktif, jadwal |
| POST | /admin/sumber/{id}/jalankan | A | Pemicu pemantauan sekarang |
| GET | /admin/laporan | A | Ringkasan sistem: jumlah beasiswa per status, hasil putaran pemantau, pengguna aktif, `pengajuan_menunggu`, `lupa_sandi_menunggu` |
| GET | /admin/instansi | A | Instansi beserta admin, undangan, dan jumlah dosennya |
| POST | /admin/instansi/undangan | A | Mengundang admin (`email`, `nama_instansi`, `jenis`, `domain_surel`); `kode` hanya ada di balasan ini, `terkirim` menandai emailnya sudah dikirim |
| POST | /admin/instansi/admin/{id}/cabut | A | Mencabut peran (`alasan`, `peran_baru`) |
| GET | /admin/lupa-sandi | A | Permintaan atur ulang kata sandi |
| POST | /admin/lupa-sandi/{id}/terbitkan | A | Membuat kode dan mengirimnya; kode lama batal. Balasan sama dengan undangan |
| DELETE | /admin/kode-akses/{id} | A | Membatalkan undangan atau menutup permintaan |

## Data dosen instansi

Peran: admin instansi. Data dibatasi pada instansi akun yang masuk.

| Metode | Jalur | Fungsi |
| --- | --- | --- |
| GET | /instansi/ringkasan | Jumlah dan sebaran data dosen |
| GET | /instansi/dosen | Daftar berhalaman dan pencarian |
| POST | /instansi/dosen | Menambah satu dosen |
| PUT | /instansi/dosen/{id} | Mengubah satu dosen |
| DELETE | /instansi/dosen/{id} | Menghapus satu dosen |
| GET | /instansi/dosen/templat | Templat kosong, `bentuk` `xlsx` atau `csv` |
| GET | /instansi/dosen/ekspor | Semua data dalam bentuk templat (XLSX) |
| POST | /instansi/dosen/unggah | Memeriksa berkas; `simpan=true` untuk menyimpan. Pratinjau memuat `sudah_ada` |

## Infrastruktur

| Metode | Jalur | Peran | Fungsi |
| --- | --- | --- | --- |
| GET | /health | P | Hidup |
| GET | /health/siap | P | Siap (basis data terhubung) |

## Contoh bentuk

Masuk:

```json
POST /api/v1/auth/login
{ "email": "mahasiswa@example.com", "kata_sandi": "<kata sandi>" }

200
{ "success": true, "data": { "token_akses": "<jwt>", "token_penyegar": "<token>", "kedaluwarsa_detik": 900 } }
```

Galat validasi:

```json
422
{ "success": false, "error": { "code": "VALIDATION", "message": "ipk harus antara 0 dan 4" } }
```

Contoh memakai domain `example.com`; jangan menulis akun atau kata sandi sungguhan di dokumen.

## Swagger dan OpenAPI

Backend sudah menyajikan Swagger UI di `/docs` dan OpenAPI di `/api/v1/openapi.json` (baru berisi endpoint `/health`). Web membuat tipe dari OpenAPI dengan `npm run gen:api` (backend harus jalan di port 8000). Setiap endpoint baru wajib punya `summary`, contoh masukan, dan skema respons agar tampil lengkap di Swagger.

## Perubahan kontrak

Perubahan jalur, masukan, atau keluaran: ubah berkas ini di komit yang sama dengan kode, regenerate OpenAPI, lalu cari semua dokumen hidup yang menyebut perilaku lama (`grep` di `Dokument/` dan `apps/docs/`). Pemetaan layar ke endpoint ada di `03-Frontend/02-PETA-LAYAR-KE-ENDPOINT.md`.
