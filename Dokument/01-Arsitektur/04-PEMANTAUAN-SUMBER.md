# Pemantauan Sumber Beasiswa

| Atribut | Nilai |
| --- | --- |
| **Versi** | 1.0 |
| **Tanggal** | 2026-10-26 |
| **Status** | Draft |
| **Author** | Tim SMART |
| **Sumber bisnis** | Hasil Riset Data Beasiswa Final (Devan), berkas Link Beasiswa (Riska), DP-SM-001 bagian 3 |

## Metode per sumber

| No | Sumber | Jenis di tabel `sumber` | Metode | Catatan |
| --- | --- | --- | --- | --- |
| 1 | SatuBeasiswa Kemdiktisaintek | pantau_otomatis | Pengambilan terjadwal setelah izin atau API resmi | Data paling lengkap, 17 field per beasiswa; jeda antarpermintaan; antisipasi perubahan struktur |
| 2 | Luarkampus.id | tautan_keluar | Tautan keluar | Detail terkunci login, layanan komersial |
| 3 | Beasiswa Unggulan Kemendikdasmen | tautan_keluar atau input_manual | Dikaji saat F3 | Belum ada hasil riset teknis tersendiri |
| 4 | Kemahasiswaan UIN Malang | pantau_otomatis | Penguraian tabel HTML atau impor sekali jalan | 36 program, kecil dan stabil; validasi tautan |
| 5 | Djarum Beasiswa Plus | input_manual | Input manual dengan tautan resmi | Satu program berupa teks |
| 6 | LPDP Terintegrasi | tautan_keluar | Tautan keluar | Login dengan captcha, tidak dilewati |
| 7 | BSI Scholarship | tautan_keluar | Tautan keluar, kaji ulang | Endpoint data belum terverifikasi, ada batas laju |
| 8 | Komdigi | rujukan | Data historis atau rujukan | Seluruh data selesai dan bertanggal 2024 |
| 9 | Scholarpedia | rujukan | Rujukan skema field | Akses dibatasi; otomatisasi setelah izin |

Butir 3 belum punya hasil riset teknis. Tugas pertama F3 adalah memeriksanya dan memperbarui tabel ini.

## Aturan pengambilan

1. Hanya laman publik resmi yang terdaftar di tabel `sumber`.
2. Periksa `robots.txt` sebelum mengambil; patuhi arahannya.
3. Jeda antarpermintaan ke satu sumber dapat diatur per sumber (nilai awal 5 detik).
4. Tidak melewati login, captcha, atau batas laju. Bila terkena batas laju, berhenti dan jadwalkan ulang.
5. Setiap beasiswa menyimpan `tautan_resmi` dan `tanggal_diperiksa`.
6. Data yang ambigu tidak ditebak. Beasiswa disimpan berstatus `menunggu_validasi` dengan `alasan_ditandai`.

## Pemeriksaan sumber tambahan (18 Desember 2026)

Sebanyak 46 usulan sumber dari lampiran rencana rework, ditambah 3 sumber resmi baru, diperiksa sebelum dimasukkan ke `scripts/seed_sumber.py`. Pemeriksaan mencakup `robots.txt` untuk agen pengguna umum dan, untuk agregator, ketentuan layanan situsnya.

| Hasil | Jumlah | Sumber |
| --- | --- | --- |
| Dipantau otomatis, `robots.txt` mengizinkan | 30 | Scholarship Portal, Scholars4Dev, Opportunity Desk, Opportunities Corners, ScholarshipDb, FindAPhD, FindAMasters, EURAXESS, Erasmus Mundus Catalogue, Scholarships Ads, Beasiswa Kemdiktisaintek, Karya Salemba Empat, Dompet Dhuafa, Rumah Kepemimpinan, GREAT Scholarships, Rhodes, VLIR-UOS, OeAD, NAWA, SBFI, HEA, A*STAR, IsDB, ADB, World Bank, Knight-Hennessy, Schwarzman, MSCA, Fulbright Foreign Student Program, Malaysia International Scholarship |
| Dipantau otomatis, `robots.txt` belum terbaca dari lingkungan pemeriksa | 11 | DAAD Scholarship Database, Kualifikasi Dikti, Kemdiktisaintek, BAZNAS, Van Deventer-Maas, JASSO, Global Korea Scholarship, Chinese Government Scholarship, Study in Italy, Study in Saudi, Yenching Academy |
| Tautan keluar saja | 3 | Academic Positions dan Schoters (ketentuan layanan tidak dapat dibaca), EU Funding and Tenders Portal (laman dirender dengan JavaScript) |
| Rujukan data penyandang dana, tidak dipantau | 3 | Crossref Funder Registry API, OpenAlex Funders API, Simpler Grants.gov |
| Tidak dimasukkan | 2 | WeMakeScholars (ketentuan melarang penambangan dan ekstraksi data), ProFellow (ketentuan melarang penyalinan dan tampilan publik materi) |

Untuk sumber yang `robots.txt`-nya belum terbaca, pemantau tetap memeriksa `robots.txt` setiap kali berjalan (aturan pengambilan butir 2) dan berhenti bila dilarang. Untuk agregator, data yang disarankan untuk diambil cukup judul, tautan, dan tenggat, lalu pengguna diarahkan ke situs penyelenggara. Konten situs Komisi Eropa berlisensi CC BY 4.0, sehingga sumber aslinya wajib disebut.

## Perawatan data terbit (22 Desember 2026)

### Beasiswa lewat tenggat

Penyebab 19 beasiswa lewat tenggat yang masih berstatus terbit: status `kedaluwarsa` hanya diberikan saat validasi, dan tidak ada tugas terjadwal yang memeriksa ulang beasiswa yang sudah terbit. Perbaikannya:

- `app/services/perawatan.py` berisi `tandai_kedaluwarsa`, yang mengubah status terbit dengan tenggat sebelum hari ini menjadi `kedaluwarsa`.
- Penjadwal di `app/main.py` menjalankannya setiap hari pukul 00.10 dan di awal setiap putaran pemantau.
- Penjadwal hanya aktif bila variabel lingkungan `PENJADWAL_AKTIF=true`. Nilai bawaannya `false`, jadi server produksi wajib memeriksa variabel ini.
- Untuk membereskan data sekarang tanpa menunggu penjadwal: `uv run python -m scripts.tandai_kedaluwarsa` (uji kering), lalu `--terapkan`.

### Gagal beruntun per sumber

Kolom `sumber.gagal_beruntun` (migrasi 0016) menghitung perayapan gagal berturut-turut. Satu kali berhasil mengembalikannya ke 0. Semua titik yang menulis `status_terakhir` memakai `catat_hasil_sumber`, sehingga keduanya selalu sejalan. Saat migrasi, sumber yang status terakhirnya `gagal` diberi nilai 1. Kolom ini tampil di daftar sumber admin dan menjadi dasar keputusan menonaktifkan sumber secara manual. Sumber tidak dinonaktifkan otomatis.

### Ekstraksi ulang untuk jenjang atau tenggat kosong

Rancangan dua tahap, dijalankan lewat `scripts/lengkapi_kosong.py`. Tanpa `--terapkan`, semua perubahan dibatalkan dan hanya rencananya yang dicetak.

1. Tahap aturan, tanpa AI: jenjang kosong diisi dari nama program bila nama menyebut jenjang dengan jelas, misalnya Magister dan Doktor menjadi S2 dan S3. Tenggat tidak pernah ditebak dari nama.
2. Tahap AI (`--ai --batas N`): laman resmi dibaca ulang dengan alat pemantau yang sama. Jenjang kosong diisi dari hasil baca. Tenggat hanya diisi bila didukung kutipan dari laman, dan beasiswa langsung ditandai `kedaluwarsa` bila tenggat itu sudah lewat. Persyaratan hanya ditambahkan bila beasiswa belum punya persyaratan sama sekali.

Data yang sudah terisi tidak pernah ditimpa. Laman yang gagal dibuka dicatat dan dilewati.

### Sumber program dosen PTKI

Beasiswa Unggulan Keagamaan Magister dan Doktor (BIB Kemenag) untuk dosen tetap PTKI didaftarkan melalui Beasiswa LPDP Terintegrasi, sesuai buklet resmi program di laman tersebut. Sumber Beasiswa LPDP Terintegrasi dan Beasiswa Kemenag sudah ada di `scripts/seed_sumber.py`. Portal beasiswa luar negeri Kemenag ditambahkan dalam keadaan nonaktif sebagai tautan keluar, karena alamat dan `robots.txt`-nya belum dapat diperiksa dari lingkungan pengembang.

## Alur pemantau

```mermaid
flowchart TD
  J[Penjadwal memicu sumber] --> R[Periksa robots.txt]
  R --> F[Ambil laman dengan jeda]
  F --> X[Ekstrak dengan pola CSS atau XPath sumber]
  X --> K{Ekstraksi lengkap?}
  K -- Tidak --> L[Cadangan: layanan AI membaca teks pengumuman]
  K -- Ya --> N[Normalisasi ke skema baku]
  L --> N
  N --> V[Validasi: tenggat, tautan, jenjang, duplikat]
  V --> T{Lolos dan tenggat paling cepat 3 hari?}
  T -- Ya --> P[Simpan status terbit atau menunggu sesuai aturan]
  T -- Tidak --> Q[Simpan menunggu_validasi atau kedaluwarsa dengan alasan]
```

Fallback:

```text
1. Penjadwal memicu satu sumber
2. Cek robots.txt, lalu ambil laman dengan jeda
3. Ekstrak dengan pola sumber. Bila tidak lengkap, layanan AI membaca teks sebagai cadangan
4. Normalisasi ke skema beasiswa dan persyaratan
5. Validasi tenggat, tautan, jenjang, duplikat (sidik_isi)
6. Lolos dan tenggat paling cepat tiga hari : terbit
7. Meragukan atau kurang lengkap            : menunggu_validasi dengan alasan
8. Tenggat lewat                            : kedaluwarsa
```

## Struktur kode crawler

```text
apps/crawler/
  sources/      satu berkas per sumber: URL, pola, frekuensi, jeda
  extract/      pengekstrak, normalisasi, cadangan layanan AI
  validate/     aturan validasi dan deduplikasi
  scheduler.py  penjadwal
  tests/        uji dengan contoh HTML tersimpan di tests/fixtures/
```

## Ketentuan uji

- Setiap sumber punya contoh HTML tersimpan dan hasil ekstraksi yang diharapkan.
- Uji gagal bila hasil ekstraksi nol, supaya perubahan struktur laman terdeteksi.
- Uji tidak boleh mengakses laman sumber sungguhan.

## Laporan sistem

Setiap putaran mencatat sumber, jumlah ditemukan, jumlah terbit, jumlah ditandai, dan galat. Admin melihat ringkasannya (FR-SM-14).
