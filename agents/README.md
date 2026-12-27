# agents/ : panduan dan alat kerja

Mulai dari `../AGENTS.md`. Folder ini berisi cara kerjanya, supaya siapa pun yang melanjutkan, orang maupun asisten AI, bekerja dengan pemahaman dan alat yang sama.

| Berkas | Isi |
| --- | --- |
| `ALUR-KERJA.md` | dari permintaan sampai terbit, pengujian, titik izin, cara melapor |
| `PELAJARAN.md` | jebakan yang sudah pernah terjadi |
| `PETA-PROYEK.md` | cara kerja tiap bagian proyek dan letak kodenya |
| `PETA-KODE.md` | daftar jalur API, tabel, halaman, layar, skrip, env, dan uji; dibuat otomatis |
| `DESAIN-DAN-ASET.md` | sumber desain, gaya Laut Senja, logo, ikon, ilustrasi, token warna |
| `MASKOT-DAN-ANIMASI.md` | maskot Nyala, gerak, poster, video, cara memakainya di web dan HP |
| `RILIS.md` | memasang backend, web, dan APK |
| `tools/` | alat; katalognya di `tools/README.md` |

## Yang hanya ada di laptop

Folder ini memakai daftar izin di `.gitignore`: berkas baru **tidak** ikut git kecuali didaftarkan di sana. Catatan keadaan, keputusan, server, papan tugas, Drive, dan dokumen kuliah memang sengaja lokal, begitu juga `lokal.env`, `nama-internal.txt`, dan `work/`.

- Alat yang dipakai lagi: `tools/`. Kerja sekali pakai: `work/<YYYY-MM-DD>-<topik>/`. Versi lama: `work/_arsip/`.
- Sebelum memindahkan catatan lokal ke berkas publik, buang nama orang, server, tautan internal, dan data pengguna.

## Memulai di asisten AI lain

Buka folder repo, lalu kirim:

> Baca AGENTS.md, agents/ALUR-KERJA.md, dan agents/PELAJARAN.md, ditambah agents/HANDOFF.md bila ada. Jelaskan singkat keadaan proyek dan aturan izinnya, baru kerjakan: [tugas].

Tidak ada langkah yang bergantung pada konektor khusus; semuanya bisa lewat git, `gh`, dan alat di `tools/`. Bila sebuah alat tidak tersedia, katakan, jangan mengarang hasilnya.
