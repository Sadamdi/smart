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

Kolom `sumber.gagal_beruntun` (migrasi 0016) menghitung perayapan gagal berturut-turut. Satu kali berhasil mengembalikannya ke 0. Semua titik yang menulis `status_terakhir` memakai `catat_hasil_sumber`, sehingga keduanya selalu sejalan. Saat migrasi, sumber yang status terakhirnya `gagal` diberi nilai 1. Kolom ini tampil di daftar sumber admin. Sejak 22 Desember 2026 sumber yang gagal lima kali berturut-turut dinonaktifkan otomatis (lihat bagian Pemantauan berskala).

### Ekstraksi ulang untuk jenjang atau tenggat kosong

Rancangan dua tahap, dijalankan lewat `scripts/lengkapi_kosong.py`. Tanpa `--terapkan`, semua perubahan dibatalkan dan hanya rencananya yang dicetak.

1. Tahap aturan, tanpa AI: jenjang kosong diisi dari nama program bila nama menyebut jenjang dengan jelas, misalnya Magister dan Doktor menjadi S2 dan S3. Tenggat tidak pernah ditebak dari nama.
2. Tahap AI (`--ai --batas N`): laman resmi dibaca ulang dengan alat pemantau yang sama. Jenjang kosong diisi dari hasil baca. Tenggat hanya diisi bila didukung kutipan dari laman, dan beasiswa langsung ditandai `kedaluwarsa` bila tenggat itu sudah lewat. Persyaratan hanya ditambahkan bila beasiswa belum punya persyaratan sama sekali.

Data yang sudah terisi tidak pernah ditimpa. Laman yang gagal dibuka dicatat dan dilewati.

### Sumber program dosen PTKI

Beasiswa Unggulan Keagamaan Magister dan Doktor (BIB Kemenag) untuk dosen tetap PTKI didaftarkan melalui Beasiswa LPDP Terintegrasi, sesuai buklet resmi program di laman tersebut. Sumber Beasiswa LPDP Terintegrasi dan Beasiswa Kemenag sudah ada di `scripts/seed_sumber.py`. Portal beasiswa luar negeri Kemenag ditambahkan dalam keadaan nonaktif sebagai tautan keluar, karena alamat dan `robots.txt`-nya belum dapat diperiksa dari lingkungan pengembang.

## Pemantauan berskala (22 Desember 2026)

Target bertahap SMART adalah sekitar 300 sumber dan 1.500 beasiswa terbit, lalu 1.000 sumber. Server produksi memiliki memori 2 GB dan menjalankan satu proses, sehingga pemantauan diatur sebagai berikut.

### Jadwal per sumber

- Kolom `sumber.jadwal` (ekspresi cron lima kolom, zona Asia/Jakarta, hari 0 atau 7 berarti Minggu) kini benar-benar dipakai. Sebelumnya semua sumber dipantau sekaligus setiap hari pukul 05.30.
- Kolom baru `sumber.dipantau_pada` (migrasi 0017) mencatat pemantauan terakhir, baik berhasil maupun gagal.
- Penjadwal menjalankan satu putaran setiap 20 menit pukul 00.00 sampai 06.59 WIB. Setiap putaran memantau paling banyak `PANTAU_BATAS_PER_PUTARAN` sumber yang jatuh tempo (bawaan 12), yang paling lama tidak dipantau lebih dulu. Kapasitasnya sekitar 250 sumber per malam.
- Sumber dari daftar riset memakai jadwal mingguan yang tersebar pada hari dan jam berbeda, sehingga 200 sumber baru menambah sekitar 30 sumber per malam.

### Gangguan layanan AI tidak menahan antrean

- Bila layanan AI gagal saat sebuah sumber dibaca, sumber itu dipindahkan ke belakang antrean (`dipantau_pada` diisi) dan dicoba lagi 20 jam kemudian lewat kolom `sumber.coba_lagi_pada` (migrasi 0018), tanpa menunggu jadwal mingguannya. Gangguan layanan AI tidak menambah hitungan gagal beruntun sumber.
- Putaran berhenti setelah layanan AI gagal tiga kali berturut-turut (`BATAS_GAGAL_AI`), karena itu menandakan layanannya yang terganggu, bukan sumbernya. Sebelumnya putaran berhenti pada kegagalan pertama tanpa mencatat waktu, sehingga sumber yang sama selalu diproses pertama dan menahan sumber lain.
- Galat tak terduga pada satu sumber dicatat sebagai gagal untuk sumber itu saja, lalu putaran berlanjut.

### Batas biaya AI per hari

- Penelusuran portal harian (`app/services/telusur_portal.py`) berjalan pukul 01.10 sampai 06.10. Tiap jam dibaca paling banyak 60 artikel baru dari tiga portal bergiliran. Portal hanya menjadi penunjuk: yang disimpan adalah tautan laman resmi penyelenggara, masuk sebagai `menunggu_validasi`, lalu dibuktikan satu per satu oleh validasi (aturan dulu, AI untuk yang tidak jelas) sebelum terbit. Kemajuannya tersimpan di Pengaturan kunci `temuan_portal_harian`.
- Beasiswa luar negeri dari jalur mana pun (portal maupun sumber yang dipantau) hanya terbit bila laman resminya terbukti menerima pelamar dari Indonesia atau semua negara, dengan kutipan yang ada di laman. Beasiswa internal kampus hanya diantrekan bila lamannya menyatakan terbuka bagi pelamar internasional, dan program yang khusus bagi mahasiswa yang sudah terdaftar ditahan untuk admin.
- `AI_BATAS_HARIAN_RINCIAN` (bawaan 200) membatasi pembacaan rincian agar sisa kuota pemantau tetap ada untuk validasi. Rincian dan validasi beasiswa baru mencoba aturan lebih dulu; AI hanya untuk laman yang tidak jelas.
- `AI_BATAS_HARIAN_PEMANTAU` (bawaan 400) membatasi jumlah panggilan AI per hari untuk pembacaan laman daftar, validasi beasiswa, dan pelengkapan data. Kuota obrolan pengguna (`AI_BATAS_HARIAN`) terpisah.
- Hitungan disimpan di tabel `pengaturan` dengan kunci `kuota_ai_pemantau` dan dimulai dari nol setiap hari. Bila batas tercapai, putaran berhenti dan sisanya dilanjutkan esok hari. Beasiswa yang belum sempat divalidasi tidak ditandai sudah diproses.

### Ekstraksi aturan lebih dulu

Urutan pembacaan sumber:

1. Peta situs (`sitemap.xml`): alamat laman detail beasiswa diambil tanpa AI. Penyaringnya kini umum: alamat di host yang sama yang memuat segmen berkata kunci beasiswa (beasiswa, scholarship, fellowship, bursary, stipendium, bourse, beca, bolsa, burs) diikuti satu slug.
2. Umpan RSS atau Atom (alamat berakhiran `.xml`, `.rss`, `.atom`, atau `/rss`, `/feed`): judul dan tautan butir diambil tanpa AI.
3. Laman daftar HTML: tautan di situs penyelenggara yang teks jangkarnya menyebut program beasiswa diambil tanpa AI. Menu umum, berkas PDF, media sosial, dan situs lain dibuang.
4. Hanya bila langkah 3 menemukan kurang dari tiga program, AI membaca laman daftar.

Setiap temuan tetap berstatus `menunggu_validasi` dan divalidasi dari laman resminya. Tenggat hanya diisi bila didukung kutipan dari laman resmi; ekstraksi aturan tidak pernah mengisi tenggat.

### Duplikat dicegah saat masuk

- Sebelum temuan disimpan, namanya dibandingkan dengan semua beasiswa `menunggu_validasi` dan `terbit` dari semua sumber memakai aturan program sama di `app/rekomendasi/ganda.py`. Program yang sama tidak disimpan lagi dan dihitung sebagai `ganda` di ringkasan putaran.
- Saat validasi, nama resmi dari laman dibandingkan sekali lagi dengan beasiswa terbit. Bila program yang sama sudah terbit, beasiswa baru ditolak dengan alasan yang menyebut beasiswa yang sudah ada.
- Padanan lintas bahasa diperluas: kata beasiswa dalam bahasa Spanyol, Portugis, Italia, Belanda, Polandia, Skandinavia, Finlandia, dan Arab dibuang; doctorado, doutorado, dottorato, dan doctorat disamakan dengan doctoral; maestria, mestrado, dan magistrale dengan master; postdoc, pascadoktoral, dan posdoktoral dengan postdoctoral; kata sambung seperti de, la, der, dan und diabaikan; bentuk kepemilikan seperti Chancellor's disamakan dengan Chancellors. Mesin luring Flutter memakai aturan yang sama.
- Pencarian memakai indeks per kata penting, sehingga pemeriksaan satu nama di antara 20.000 beasiswa sekitar 1 milidetik.

### Sasaran program dan nama generik

Laporan pemeriksa 22 Desember 2026 menemukan beasiswa khusus pelajar Kolombia dan Meksiko, khusus Aboriginal dan Torres Strait Islander, serta entri bernama "research scholarship" di antara temuan pemantau. Aturannya sekarang (`app/rekomendasi/sasaran.py`):

- Saat masuk, temuan yang namanya menyatakan tegas khusus warga negara, kawasan, atau kelompok masyarakat lain yang tidak mencakup WNI (misalnya "for Colombian students", "UK and EU students", "home students", "for young Africans", Aboriginal, Maori, First Nations) tidak disimpan dan dihitung sebagai `bukan_wni`.
- Nama yang tidak memuat satu kata pun yang membedakan (misalnya "Excellence Scholarship", "Research Scholarship", "Beasiswa Prestasi") dilengkapi nama penyelenggara, bukan langsung dibuang:
  - saat masuk, bila penyelenggara temuan benar tertulis di laman daftar, nama menjadi misalnya "Aalto University Excellence Scholarship" atau "Beasiswa Prestasi Universitas Diponegoro" (dihitung `diberi_penyelenggara`); penyelenggara yang sudah tertulis di nama tidak diulang;
  - bila penyelenggara belum terbaca tetapi temuan punya laman sendiri, temuan disimpan dengan nama aslinya (`generik_ditunda`) dan dilengkapi saat validasi dari penyelenggara yang tertulis di laman detail; bila penyelenggara tidak tertulis di laman, beasiswa ditolak;
  - temuan tanpa laman sendiri dan tanpa penyelenggara yang terbaca tidak disimpan (`generik`);
  - sidik temuan dihitung dari nama seperti tertulis di laman, sehingga pemantauan berikutnya tidak membuat entri kedua walau nama penyelenggara kali itu tidak terbaca;
  - nama sementara dari peta situs dikecualikan karena diganti nama resmi saat validasi.
- Nama yang memuat huruf non-Latin (Tionghoa, Jepang, Korea, Arab, Sirilik, Yunani), misalnya 燕京奖学金, tidak diperiksa sebagai nama generik karena daftar kata umum hanya berlaku untuk aksara Latin. Huruf Latin beraksen seperti Türkiye tetap diperiksa. Untuk deteksi beasiswa ganda, nama yang sama sekali tidak memuat kata Latin dibandingkan dengan kata aslinya (sama dengan sumber atau penyelenggara yang sama), sedangkan nama campuran tetap memakai kata Latinnya. Nama dalam dua aksara berbeda (燕京奖学金 dan Yenching Scholarship) belum dikenali sebagai program yang sama.
- Saat validasi, AI wajib mengekstrak syarat kewarganegaraan atau negara asal pelamar beserta kutipannya, dan menyatakan apakah laman terbuka untuk WNI. Beasiswa ditolak bila nama resminya khusus kelompok lain, bila laman menyatakan tidak terbuka untuk WNI dengan kutipan yang benar ada di laman, atau bila syarat kewarganegaraan terukur gagal untuk warga negara Indonesia menurut aturan kelayakan yang sama dengan rekomendasi.
- Yang tetap masuk: program untuk semua negara, negara berkembang, ASEAN, Asia Tenggara, atau Indonesia; program Indonesia untuk kelompok tertentu (3T, Papua, disabilitas, santri); dan nama negara yang hanya disebut sambil lalu (Chinese Government Scholarship, Japanese Studies Fellowship). Syarat kewarganegaraan berupa kalimat deskriptif tetap dianggap perlu diperiksa, bukan gagal.
- Aturan kelayakan kewarganegaraan kini menganggap ASEAN, Asia Tenggara, dan Asia Pasifik mencakup WNI (sebelumnya dinilai gagal). Mesin luring Flutter memakai aturan yang sama. `VERSI_MODEL` aturan-1.9.
- Beasiswa yang sudah tersimpan dibersihkan dengan `scripts/saring_sasaran.py` (uji kering bawaan, `--termasuk-terbit` untuk ikut memeriksa yang terbit, `--terapkan` untuk menerapkan). Program khusus kelompok lain ditolak. Nama generik yang sudah terbit atau sudah divalidasi dikembalikan ke `menunggu_validasi` dan belum diproses AI agar validasi melengkapinya dengan penyelenggara dari laman atau menolaknya; yang ditolak versi skrip sebelumnya karena nama generik ikut divalidasi ulang.

### Sumber yang gagal beruntun dan jeda robots.txt

- Sumber yang gagal dibaca lima kali berturut-turut dinonaktifkan otomatis (`perawatan.BATAS_GAGAL_BERUNTUN`). Dengan jadwal mingguan, itu berarti sekitar lima minggu gagal. Admin dapat mengaktifkannya kembali.
- `Crawl-delay` di `robots.txt` dipatuhi per host sampai 60 detik.

### Daftar riset sumber

- Daftar lengkap ada di `apps/backend/scripts/data/sumber_beasiswa.tsv`: nama, penyelenggara, negara, jenjang, sasaran, tautan resmi, cara ambil, status `robots.txt`, status laman, tanggal diperiksa, jenis, aktif, jadwal, keputusan masuk, dan catatan. Negara memakai penulisan baku `app/rekomendasi/wilayah.py`, ditambah Internasional dan Uni Eropa.
- Daftar dimasukkan per kelompok paling banyak 50 sumber lewat `scripts/seed_sumber.py --tambah-saja --kelompok N`.
- Program yang sama tidak boleh tercatat dua kali walau alamatnya berbeda; uji `test_seed_sumber.py` memeriksanya. Alamat yang digabung dicatat di `SUMBER_DIGABUNG`, dan barisnya di basis data dinonaktifkan dengan `scripts/seed_sumber.py --gabungkan-ganda --terapkan`.
- Aturan keputusan masuk:
  - laman terbuka dan `robots.txt` mengizinkan atau tidak ada: `pantau_otomatis`, aktif;
  - laman terbuka tetapi `robots.txt` belum terbaca dari lingkungan pengembang: `pantau_otomatis`, nonaktif, menunggu `scripts/periksa_robots.py` dari server;
  - laman belum dapat dibuka: `tautan_keluar`, nonaktif (belum terverifikasi);
  - laman dirender JavaScript, berupa gambar, atau `robots.txt` melarang bot AI secara khusus: `tautan_keluar`, aktif;
  - kelayakan WNI belum jelas: `tautan_keluar`, nonaktif.
- Situs agregator hanya dipakai untuk menemukan program. Google Scholar dan SINTA tidak disentuh. Tidak ada sumber yang melewati login, CAPTCHA, atau larangan `robots.txt`.
- `scripts/periksa_robots.py` memeriksa dari server sumber yang masuk nonaktif karena `robots.txt` belum terbaca. Uji kering bawaan; dengan `--terapkan`, sumber yang diizinkan dan lamannya terbaca diaktifkan, dan sumber yang dilarang diubah menjadi tautan keluar.

### Waktu rekomendasi

Diukur dengan `scripts/ukur_skala.py` (data tiruan, tanpa basis data, prosesor Xeon 2,1 GHz):

| Jumlah beasiswa | Hitungan pertama | Mahasiswa | Dosen | Memori hitungan |
| --- | --- | --- | --- | --- |
| 5.000 | 0,4 detik | 0,1 detik | 0,1 detik | 4 MB |
| 20.000 | 2,0 detik | 0,6 detik | 0,5 detik | 16 MB |

Sebelum perbaikan, hitungan 20.000 beasiswa memakan sekitar 3 detik setiap kali. Perbaikannya tanpa mengubah hasil: vektor teks beasiswa disimpan di cache dalam bentuk jarang (sekitar 17 MB untuk 20.000 beasiswa), dan ciri nama program disimpan di cache untuk pemeriksaan ganda. Waktu memuat beasiswa dari basis data dan menyisipkan hasil ke tabel `rekomendasi` tidak termasuk; ukur di server dengan `scripts/ukur_latensi.py`.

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
