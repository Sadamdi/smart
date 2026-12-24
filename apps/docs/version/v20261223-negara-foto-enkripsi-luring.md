# Klasifikasi negara, foto profil, enkripsi data pengguna, dan mode luring dua arah

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.24.0 |
| **Tanggal** | 2026-12-23 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 23 Desember 2026; NFR-SM-03 dan NFR-SM-04; `design/revamp/interaksi.py` |
| **Tipe** | Feature / Migration |
| **Module** | backend, web, mobile |
| **Branch** | `adam/negara-foto-enkripsi` |
| **PR / Commit** | https://github.com/Sadamdi/smart/pull/178 |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Memperjelas cara memakai aplikasi, mengunci data pribadi pengguna, dan membuat aplikasi tetap bisa dipakai tanpa sambungan tanpa ada perubahan yang hilang atau saling menimpa.

## 2. Ringkasan

- Jelajah menampilkan setiap negara di basis data beserta bendera dan jumlahnya. Negara dikenali dari judul, penyelenggara, dan alamat situs; "Internasional" hanya untuk program yang memang lintas negara.
- Gambar beasiswa memakai logo penyelenggara (`situs_penyelenggara`), ilustrasi bawaan hanya bila logo tidak ada.
- Rekomendasi mode kartu berupa tumpukan yang terlihat, dengan panduan sekali tampil, tombol Urungkan, dan papan ketik di web. Pilihan Kartu atau Daftar diingat.
- Pencarian muncul di atas halaman yang sedang dibuka, bukan berpindah halaman.
- Sumber jawaban Asisten hanya tampil sebagai satu tombol.
- Asisten selalu terbuka pada percakapan kosong dengan ajakan "Mulai bertanya"; percakapan lama dibuka lewat "Lanjutkan" atau "Lihat riwayat".
- Perbaikan keamanan web: formulir masuk dan daftar yang ditekan sebelum halaman siap tidak lagi menaruh email dan kata sandi di alamat halaman.
- Asisten mencari data dengan benar: kata umum seperti "beasiswa" tidak lagi dianggap kata kunci, negara yang disebut menjadi saringan, dan sumber yang tampil hanya program yang ditanyakan. Berlaku di server dan di model HP.
- Program luar negeri yang diumumkan laman Indonesia (KAIST, DAAD, Fulbright, Erasmus Mundus) tercatat di negara tujuannya.
- Web: elemen yang menempel di layar (pemberitahuan "Urungkan", bilah aksi detail, jendela kalender, pratinjau lampiran) kembali menempel ke layar, bukan ke ujung halaman; Jelajah tidak lagi melebar di layar HP; kartu rekomendasi naik ke atas dan tombolnya selalu terlihat.
- Layar perkenalan, masuk, dan daftar digambar ulang: laut malam mengisi ruang di atas formulir dan maskot Nyala bereaksi pada isian (melirik saat email diketik, memejam saat kata sandi diketik, bingung bila gagal, berkacamata untuk dosen). Perkenalan di ponsel dan panel daftar di web memperagakan tiga manfaat. Semua animasi berhenti sendiri dan dimatikan bila perangkat meminta gerak dikurangi. Desain: `design/revamp/sambut.py`.
- Mobile: pemberitahuan "Urungkan" hilang sendiri dan ditutup saat pindah tab. Sebelumnya menetap dan menutupi kolom ketik Asisten.
- Foto profil: dipotong persegi, metadata dibuang, disimpan terenkripsi di server SMART.
- Kolom pribadi mahasiswa, dosen, percakapan, memori, dan dokumen dienkripsi di basis data. Salinan di ponsel dan peramban juga tersegel.
- Mode luring di web dan mobile: baca, simpan, lewati, dan ubah profil tetap berjalan; perubahan dikirim otomatis saat tersambung dan kolom yang berbeda ditanyakan ke pengguna.
- Perubahan yang merusak: ya. Versi backend lama tidak dapat membaca skema 0020, jadi migrasi dan pergantian versi dilakukan bersamaan.

## 3. Rencana

- [x] Desain di `design/smart-ui.figcraft`
- [x] Backend, migrasi 0020, skrip `enkripsi_data` dan `klasifikasi_negara`
- [x] Web dan mobile
- [ ] Cadangan basis data, migrasi produksi, enkripsi baris lama, klasifikasi ulang negara
- [ ] Penempatan backend dan web, rilis APK

## 4. Cara membatalkan

`alembic downgrade 0019` hanya aman sebelum `enkripsi_data --terapkan` dijalankan. Sesudahnya, pulihkan dari cadangan yang diambil sebelum migrasi. Kunci enkripsi tidak boleh hilang atau diganti: tanpa kunci itu data tidak dapat dibuka.
