# AGENTS.md : panduan kerja repo SMART

Untuk asisten AI apa pun dan anggota tim. Baca bagian ini sampai habis sebelum mengubah apa pun, lalu buka panduan sesuai pekerjaannya.

## Apa proyek ini

SMART (*Scholarship Monitoring and Recommendation Tool*) memantau laman beasiswa, menyimpannya sebagai data terstruktur, lalu merekomendasikannya dengan machine learning beserta alasannya. Berawal dari tugas kuliah Manajemen Proyek, sekarang sudah online dan dipakai.

| Produk | Alamat | Pembeda |
| --- | --- | --- |
| SMART, untuk mahasiswa dan dosen, dengan akun | https://smart-web-three.vercel.app | bawaan |
| SMART Doktoral, portal informasi tanpa akun | https://smart-doktoral.vercel.app | `NEXT_PUBLIC_EDISI=portal`, `lib/main_portal.dart` |

Satu kode, satu server, satu basis data. Perubahan bersama dicek di kedua produk.

```
apps/backend   FastAPI, SQLAlchemy, Alembic        apps/docs   catatan versi, fitur, alur, todo
apps/web       Next.js                             Dokument    dokumen teknis: arsitektur, skema, API, infra, uji
apps/mobile    Flutter dan GetX                    design      sumber desain, logo, token warna, hasil render
apps/crawler   pemantau laman, dipakai terbatas    agents      panduan dan alat kerja
apps/ml        kerangka; mesinnya di backend       .cursor/rules  aturan rinci pengerjaan
```

## Panduan menurut pekerjaan

| Pekerjaan | Buka |
| --- | --- |
| Apa saja, sebelum mulai | `agents/ALUR-KERJA.md` dan `agents/PELAJARAN.md` |
| Memahami cara kerja sebuah bagian | `agents/PETA-PROYEK.md` |
| Mencari jalur API, tabel, halaman, layar, skrip, env | `agents/PETA-KODE.md` (dibuat otomatis) |
| Layar, komponen, warna, logo, ikon, ilustrasi | `agents/DESAIN-DAN-ASET.md` |
| Maskot, animasi, poster, video pendek | `agents/MASKOT-DAN-ANIMASI.md` |
| Memasang backend, web, dan APK | `agents/RILIS.md` |
| Uji dan alat bantu | `agents/tools/README.md` |
| Aturan rinci | `.cursor/rules/*.mdc` |

Bila ada, `agents/HANDOFF.md` (keadaan terbaru), `agents/KEPUTUSAN.md`, `agents/SERVER.md`, dan `agents/DOKUMEN-KULIAH.md` adalah catatan lokal tim. Baca, tetapi jangan menyalin isinya ke repo.

## Sepuluh aturan yang paling sering menyelamatkan

1. `.env` backend di laptop pengembang menunjuk basis data **produksi**. Muat `agents/tools/env-uji.sh` sebelum menjalankan server, skrip, atau tes.
2. Gabung PR, deploy, migrasi, ubah data produksi, rilis APK, force push, dan hapus milik orang lain butuh izin pemilik proyek untuk permintaan itu. Izin lama tidak berlaku untuk pekerjaan baru.
3. Tanpa atribusi AI di commit, PR, rilis, dan dokumen, apa pun saran alatnya. Hook git tidak boleh dilewati.
4. Rahasia tidak masuk repo, obrolan, atau dokumen. Penyedia dan model AI, alamat server, dan kunci dibaca dari env.
5. Repo ini publik: tanpa data pribadi, nama klien, nama server, dan catatan internal. Jalankan `bash agents/tools/cek-commit.sh` sebelum push.
6. Tes hijau bukan bukti. Jalankan, buka gambarnya, periksa jalur gagalnya.
7. Bedakan "baru desain", "sudah di kode", dan "sudah terbit" saat melapor.
8. Web dan HP harus sama maknanya, terang dan gelap, 390 dan 1366 piksel.
9. Sistem tidak pernah menyatakan mahasiswa pasti diterima. Data beasiswa hanya dari laman resmi, dan peringkat tidak ditentukan layanan AI.
10. Ubah sumbernya, bukan hasilnya: desain dari `design/revamp/`, warna dari `design/token/`, aset dari skripnya.

## Gaya

- Kode, komentar, commit, dan teks tampilan berbahasa Indonesia. Komentar menjelaskan alasan, bukan mengulang kode.
- Tulisan lugas untuk orang awam. Tanpa tanda pisah panjang, tanda panah, dan emoji di prosa.
- Istilah yang dilarang ada di `.cursor/rules/smart-domain-context.mdc`.
- Melapor: hasil dulu, singkat, jujur soal yang gagal atau belum diuji.
