# Kurasi dunia lanjutan dan pembersihan entri

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.25.1 |
| **Tanggal** | 2026-12-24 |
| **Status** | Released |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 Desember 2026; FR-SM-01 sampai 03 |
| **Tipe** | Data |
| **Module** | backend, docs |
| **Branch** | `adam/kurasi-dunia-2` |
| **PR / Commit** | #183, #184 |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Menambah beasiswa luar negeri yang terbuka untuk warga negara Indonesia, dan menarik entri yang bukan beasiswa, ganda, atau tertutup untuk WNI.

## 2. Ringkasan

- Kurasi bertambah 63 beasiswa, sehingga berisi 136. Kutipan syarat dan tenggat 61 di antaranya ditemukan lagi oleh pemeriksa otomatis; 2 lainnya dibaca lewat peramban atau komputer tim karena lamannya tidak dapat diambil dari server.
- Tenggat hanya diisi bila tertulis di laman resmi. Selebihnya kosong, bukan perkiraan.
- 96 entri terbit ditarik: berita, profil penerima, laman daftar, program khusus warga negara lain, dan entri ganda.
- Pemeriksaan 18 laman yang dipakai lebih dari satu entri: 15 entri ditarik karena ganda atau bukan beasiswa, 6 entri dikembalikan ke antrean karena tautannya hanya formulir akun, dan 6 entri diperbaiki nama, manfaat, jenjang, atau syaratnya.
- 5 tautan diperbaiki: tiga entri EURAXESS dari Portugal, Canada Graduate Research Scholarship, dan NL Scholarship.
- Bila entri ganda sudah disimpan pengguna, entri itulah yang dipertahankan.
- Perubahan yang merusak: tidak. Tidak ada migrasi basis data dan tidak perlu APK baru.

## 3. Rencana

- [x] Baca laman resmi dan catat kutipannya
- [x] Simulasi terhadap data produksi
- [x] Terapkan ke data produksi

## 4. Dokumen terkait

- `apps/docs/features/03-beasiswa-pemantauan/2. bola-dunia-kurasi-dan-tautan.md`
