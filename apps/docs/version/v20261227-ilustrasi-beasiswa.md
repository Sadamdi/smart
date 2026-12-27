# Ilustrasi beasiswa tampil lagi di web dan HP

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.29.1, portal 1.1.1 |
| **Tanggal** | 2026-12-27 |
| **Status** | Released |
| **Author** | Tim SMART |
| **Sumber bisnis** | Temuan pemeriksaan aset 27 Desember 2026 |
| **Tipe** | Fix |
| **Module** | web / mobile |
| **Branch** | `fix/ilustrasi-beasiswa` |
| **PR / Commit** | PR 219, 220 |
| **Last Updated** | 2026-12-27 |

## 1. Tujuan

Beasiswa tanpa logo penyelenggara seharusnya memakai ilustrasi SMART, tetapi kotaknya kosong.

## 2. Ringkasan

- Sepuluh berkas SVG di `public/gambar` dan `assets/gambar` memuat atribut tanpa tanda kutip. Browser dan pelukis SVG di HP membacanya sebagai XML ketat, jadi gambarnya tidak tampil.
- `design/logo/ekspor_gambar.py` kini memberi tanda kutip, dan kesepuluh berkas dibangun ulang. Bentuk gambarnya tidak berubah.
- Perubahan yang merusak: tidak.

## 3. Rencana

- [x] Perbaiki pengekspor dan bangun ulang aset
- [x] Uji di web dan HP yang membaca semua SVG
- [x] Pasang web dan rilis APK (SMART 1.29.1 build 43, SMART Doktoral 1.1.1 build 3)

## 4. Bukti

| Pemeriksaan | Sebelum | Sesudah |
| --- | --- | --- |
| Memuat `/gambar/buku.svg` dan `/gambar/globe.svg` di situs | gagal | menunggu pemasangan |
| `aset-svg.test.ts` | 10 dari 32 gagal | 32 lulus |
| `aset_svg_test.dart` | berkas lama ditolak pembaca SVG | 26 lulus |
