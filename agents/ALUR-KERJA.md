# ALUR-KERJA.md : cara mengerjakan permintaan dari awal sampai terbit

Berlaku untuk asisten AI apa pun dan anggota tim. Aturan rinci tetap di `.cursor/rules/*.mdc`; berkas ini urutan pakainya.

## 1. Kenali jenis permintaannya

| Permintaan | Mulai dari | Lalu |
| --- | --- | --- |
| Fitur atau perbaikan aplikasi | bagian 2 di bawah | `RILIS.md` bila diminta terbit |
| Layar, logo, ikon, ilustrasi | `DESAIN-DAN-ASET.md` | bagian 2 |
| Maskot, animasi, poster, video | `MASKOT-DAN-ANIMASI.md` | bagian 2 bila masuk aplikasi |
| Data beasiswa (tambah, perbaiki, tarik) | bagian 5 | `RILIS.md` bagian data produksi |
| Dokumen kuliah dan papan tugas | `DOKUMEN-KULIAH.md` (lokal) | |
| Pertanyaan "sudah selesai belum" atau "aman tidak" | periksa keadaan nyata dulu | jawab dengan bukti, jangan dari catatan |

## 2. Urutan mengerjakan aplikasi

1. **Baca keadaan.** `PELAJARAN.md`, bagian yang terkait di `PETA-PROYEK.md`, bagian teratas `HANDOFF.md` bila ada, lalu dokumen fitur di `apps/docs/features/`. Pastikan sendiri dengan `git status`, `git log`, dan membuka situsnya; catatan bisa tertinggal.
2. **Pakai yang sudah ada.** Cari komponen, layanan, tabel, atau skrip yang serupa sebelum membuat baru. Tabel atau kolom baru butuh alasan tertulis.
3. **Cabang.** `git fetch`, lalu cabang baru dari `origin/testing` dengan nama `feat/<slug>` atau `fix/<slug>`. Jangan bekerja langsung di `main` atau `testing`. Berkas yang diubah orang lain dan belum di-commit jangan disentuh.
4. **Rencana.** Untuk pekerjaan lebih dari satu langkah, buat `apps/docs/version/vYYYYMMDD-<slug>.md` berstatus Plan dan baris di `VERSION_INDEX.md`.
5. **Kontrak dulu.** Perubahan API dimulai dari skema Pydantic dan `Dokument/02-Backend/02-API-CONTRACT.md`, baru web dan HP.
6. **Desain dulu bila tampilannya berubah.** Lihat `DESAIN-DAN-ASET.md`. Web dan HP harus sama maknanya, terang dan gelap.
7. **Kerjakan di semua permukaan.** Satu fitur biasanya menyentuh backend, web, dan HP. Bila salah satu sengaja tidak dikerjakan, katakan.
8. **Uji** (bagian 3).
9. **Dokumen**: entri version menjadi Released berisi bukti, feature doc, kontrak API, dan `VERSION_INDEX.md`.
10. **Commit dan PR.** Conventional Commits berbahasa Indonesia, satu perhatian per commit. `bash agents/tools/cek-commit.sh` sebelum push. PR ke `testing`, lalu `testing` ke `main`.
11. **Berhenti dan minta izin** di titik pada bagian 4.
12. **Catat**: jebakan baru di `PELAJARAN.md`, `python agents/tools/peta.py` bila ada jalur, tabel, halaman, atau skrip baru, dan di catatan lokal: `HANDOFF.md` (keadaan) serta `KEPUTUSAN.md` (keputusan pemilik proyek).

## 3. Pengujian: berjenjang, dan harus dilihat sendiri

| Lapis | Perintah | Membuktikan |
| --- | --- | --- |
| Backend | `cd apps/backend`, `uv run ruff check .`, `uv run ruff format --check .`, lalu `DATABASE_URL="" KUNCI_ENKRIPSI="" uv run pytest -q` | logika; tes yang butuh basis data dilewati |
| Basis data | `bash agents/tools/basis-data-uji.sh mulai`, lalu `. agents/tools/env-uji.sh` | alur simpan dan baca, aman dari produksi |
| Web | `cd apps/web`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build` | kompilasi dan komponen |
| HP | `cd apps/mobile`, `flutter analyze` (info juga dianggap gagal), `flutter test` | logika dan tata letak |
| Layar web | `node agents/tools/periksa-web.mjs <alamat> /jalur` | terbuka, tanpa geser samping, tanpa galat, ada gambarnya |
| Aset | `python agents/tools/aset/periksa_aset.py` | SVG sah, salinan logo dan token sama dengan sumbernya |
| Layar HP | `TANGKAP=1 flutter test test/tangkap_test.dart --update-goldens` | gambar layar dari kode di `design/render/mobile/` |
| Sesudah terbit | `periksa-web.mjs` ke alamat asli, ditambah alur yang berubah | benar sampai ke pengguna |

- Tes hijau bukan bukti fitur jalan. **Buka gambarnya dan lihat**, baru menyatakan tampilan beres.
- Uji juga jalur gagal: masukan salah, tanpa token, peran lain, luring, kosong.
- Uji di terang dan gelap, 390 dan 1366 piksel.
- Bila laptop penuh, uji hanya berkas yang disentuh di lokal dan biarkan CI menjalankan semuanya. Jangan melewatkan uji diam-diam.
- Bila alat periksa meluluskan segalanya, beri satu kasus yang pasti salah untuk memastikan alatnya memang bekerja.

## 4. Yang butuh izin pemilik proyek lebih dulu

Menggabung PR, menggabung ke `main`, migrasi atau perubahan data produksi, deploy, rilis APK, force push, menghapus yang bukan buatan sendiri, dan mengirim pesan ke orang lain. Tunjukkan perintah dan dampaknya, lalu tunggu.

- Izin berlaku untuk permintaan itu saja. "Gas rilis semua" untuk fitur A tidak berlaku bagi fitur B besoknya.
- Yang tidak perlu ditanyakan: membaca, membuat cabang, menulis kode, menguji di lokal, membuka PR.
- Pesan untuk dosen atau tim hanya ditulis sebagai draf siap salin. Pemilik proyek yang mengirim.
- Kata sandi, kode OTP, dan sandi aplikasi diisi pemiliknya sendiri. Jangan diulang di chat, jangan ditulis ke berkas.

## 5. Data beasiswa

1. Sumber besar atau portal hanya penunjuk. Isi harus dari **laman resmi** penyelenggara; satu entri satu program.
2. Terbit hanya bila laman resmi terbukti menerima mahasiswa Indonesia atau semua negara. Yang meragukan masuk antrean admin, tidak ditebak.
3. Pengurai aturan dulu (`app/services/urai.py`), AI hanya untuk laman yang tidak jelas. Patuhi `robots.txt`.
4. Skrip di `apps/backend/scripts/` punya mode rencana; jalankan itu, tinjau sampelnya, baru terapkan dengan izin.
5. Sesudah menerapkan, ambil sampel entri yang baru terbit dan buka tautannya. Jumlah saja tidak cukup.
6. Sebelum menarik entri ganda, cek tabel `interaksi` dan pertahankan yang sudah disimpan pengguna.

## 6. Cara melapor

- Bahasa Indonesia, singkat, hasil dulu. Tautan yang bisa dibuka, apa yang perlu dilakukan penerimanya, apa yang belum diuji.
- Bedakan tegas: baru desain, sudah di kode, sudah terbit. Desain pernah dikira sudah masuk aplikasi.
- Tampilan dibuktikan dengan gambar layar dari kode, bukan gambar desain.
- Gagal atau dilewati ditulis apa adanya.
