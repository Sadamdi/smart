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
