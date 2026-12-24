# Bola dunia, beasiswa dunia, dan tautan resmi

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.25.0 |
| **Tanggal** | 2026-12-24 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 Desember 2026; FR-SM-01 sampai 03 |
| **Tipe** | Feature / Fix |
| **Module** | backend, web, mobile, design, docs |
| **Branch** | `adam/tautan-globe` |
| **PR / Commit** | #181, #182 |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Membuat pilihan negara tujuan mudah dilihat, menambah beasiswa dari negara yang belum terwakili, dan memastikan tombol laman resmi membuka laman beasiswanya.

## 2. Ringkasan

- Jelajah luar negeri punya bola dunia yang bisa diputar, diperbesar, dan diketuk, di web dan mobile. Hanya negara yang punya beasiswa yang dapat dipilih.
- Kurasi berisi 73 beasiswa, 23 di antaranya diambil dari antrean pemantauan yang belum pernah diperiksa. Yang terbit hanya yang kutipan syarat dan tenggatnya masih ada di laman resmi.
- Data tautan lama diperiksa: 91 tautan diperbaiki, 63 beasiswa ditarik karena tidak punya laman yang dapat dipercaya, 5 ditutup, dan 1 nama dibetulkan.
- Detail beasiswa menulis dengan jujur bila tombolnya hanya menuju situs penyelenggara.
- Cadangan harian menyertakan berkas unggahan dan diuji buka setiap kali dibuat.
- Negara baru yang dikenali: Azerbaijan, Georgia, Luksemburg, Makau, Malta, dan Siprus.
- Perubahan yang merusak: tidak. Tidak ada migrasi basis data.

## 3. Rencana

- [x] Backend, web, dan mobile
- [x] Desain FigCraft
- [x] Terapkan perbaikan tautan dan kurasi ke data produksi
- [ ] Rilis web dan APK

## 4. Dokumen terkait

- `apps/docs/features/03-beasiswa-pemantauan/2. bola-dunia-kurasi-dan-tautan.md`
- `apps/docs/CADANGAN.md`
