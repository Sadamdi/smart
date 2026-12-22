# Revamp UI SMART 2.0

Status: disetujui Adam, 23 Desember 2026. Sumber desain: `design/smart-ui.figcraft`, dibangun oleh `design/revamp/bangun.py`.
Draf sebelumnya (daftar baris tanpa warna) ditolak dan digantikan dokumen ini.

## Gaya

Samudra untuk semua layar: warna, ikon dua nada, dan ilustrasi. Maskot Nyala, kunang-kunang bertoga, menjadi logo dan
pemberi suasana (senang, girang, bingung). Huruf antarmuka Plus Jakarta Sans; berkas FigCraft memakai Inter. Tulisan
"smart" digambar sendiri dan hanya dipakai sebagai logo.

| Token | Terang | Gelap |
| --- | --- | --- |
| surface | #f5f8ff | #0b1428 |
| card | #ffffff | #14203b |
| navy (judul) | #0b1f44 | #e9efff |
| muted | #5b6b8c | #96a6c8 |
| primary | #1f5fd1 | #5b8ff0 |
| hero | #0b2a66 | #081a45 |
| emas | #ffb627 | #ffb627 |

## Susunan per layar

| Layar | Susunan |
| --- | --- |
| Beranda | pencarian, spanduk "satu berkas lagi", kategori, tenggat terdekat |
| Rekomendasi | satu kartu per layar dengan alasan; geser kiri lewati, kanan simpan, ketuk detail |
| Jelajah | tab Semua dan Luar negeri; Luar negeri dipilih menurut negara |
| Kalender | seminggu dengan agenda; tarik ke bawah menjadi sebulan penuh, dorong ke atas menutup |
| Persiapan pendaftaran | empat tahap: disimpan, akan daftar, siapkan berkas, daftar di laman resmi |
| Masuk dan Daftar | kepala biru dengan Nyala; daftar dua langkah: peran, lalu akun |

Navigasi bawah tetap: Beranda, Rekomendasi, Jelajah, Kalender, Asisten. Dosen memakai susunan yang sama.

## Gambar beasiswa

Data beasiswa tidak menyimpan foto. Thumbnail dibuat dari ilustrasi menurut jenis beasiswa dan inisial penyelenggara.
Foto atau logo dari laman sumber tidak diambil otomatis karena hak ciptanya milik penyelenggara. Gambar unggahan admin
menggantikan thumbnail bila kelak tersedia.

## Gerak

| Gerak | Durasi | Keterangan |
| --- | --- | --- |
| Tulisan logo tergambar | 1,1 detik, sekali | layar pembuka |
| Nyala melayang, mengepak, berkedip | berulang pelan | hanya layar pembuka, masuk, daftar, dan keadaan kosong |
| Perpindahan halaman | 240 ms, pudar dan naik 8 px | |
| Kartu rekomendasi | mengikuti jari, lepas 280 ms | miring paling besar 8 derajat |
| Kalender membuka | 260 ms mengikuti tarikan | |
| Daftar muncul | berurutan 40 ms, sekali | paling banyak enam butir |

Semua gerak dimatikan bila sistem meminta pengurangan gerak.

## Kebutuhan server

Hanya satu: aksi interaksi "lewati" agar kartu yang dilewati tidak muncul lagi. Persiapan pendaftaran memakai status
rencana daftar dan checklist berkas yang sudah ada.
