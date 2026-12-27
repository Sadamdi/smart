# MASKOT-DAN-ANIMASI.md : Nyala, gerak, poster, dan video pendek

Semua dibuat dari kode, jadi bisa diulang dan diubah. Alatnya di `tools/aset/`.

## 1. Siapa Nyala

Kunang-kunang bertoga: toga berarti pendidikan, cahaya ekornya berarti petunjuk jalan. Ia ramah, ingin tahu, dan membantu; tidak pernah mengejek atau menakut-nakuti pengguna.

| Boleh | Jangan |
| --- | --- |
| Muncul saat menyambut, menunggu, berhasil, kosong, atau ada yang perlu diperbaiki | Muncul di setiap kartu atau menutupi data |
| Satu Nyala per layar, menjadi sumber cahaya adegannya | Mengubah bentuk badan, warna, atau toganya |
| Berkacamata bila yang disapa dosen | Memberi aksesori merek atau lembaga lain |
| Toga navy di latar terang, ungu muda di latar gelap (`--gelap`) | Toga navy di atas langit malam |

Bentuk resminya `design/logo/buat_logo.py`. Rangka di `tools/aset/nyala.py` dicocokkan dengannya oleh `nyala.py periksa`.

## 2. Membuat gambar dan gerak

```bash
python agents/tools/aset/nyala.py daftar
python agents/tools/aset/nyala.py lembar semua.png
python agents/tools/aset/nyala.py lembar gerak.png --gerak
python agents/tools/aset/nyala.py gambar nyala-buku.svg --rasa senang --pakai buku,kacamata
python agents/tools/aset/nyala.py gerak sapa sapa.webp --gelap --ukuran 256
```

| Bagian | Pilihan |
| --- | --- |
| Ekspresi | senang, lirik, tutup, girang, bingung, kaget, sedih, kedip, fokus, tidur, bangga |
| Dibawa | buku, laptop, surat, kaca, medali, lonceng, bendera, ransel |
| Tambahan | kacamata, tanya, seru, centang, zzz |
| Gerak berulang | melayang, terbang, sapa, lompat, geleng, angguk, sorak, tidur, kaget, cari, baca, kerja, pikir |
| Gerak sekali | antar, datang |

Ekspresi senang, lirik, tutup, girang, dan bingung sudah dipakai di aplikasi. Sisanya, tangan, dan benda adalah bahan baru: tunjukkan ke pemilik proyek sebelum masuk aplikasi.

| Momen | Usul |
| --- | --- |
| Pertama dibuka | `datang`, lalu `melayang` |
| Mencari atau memuat lama | `cari` |
| Membaca dokumen | `baca` atau `kerja` |
| Email atau kode terkirim | `antar` |
| Tersimpan, syarat lengkap | `sorak` sekali, jangan berulang |
| Daftar kosong | `pikir`, atau diam dengan `tidur` |
| Isian salah | `geleng` |

## 3. Menambah ekspresi, benda, atau gerak

- **Ekspresi**: tambah cabang di `_wajah()` dan namanya di `RASA`.
- **Benda**: gambar di sekitar titik (0, 0) pada `BENDA`, dengan tangan pemegangnya. Warna dari palet, tanpa garis tepi hitam.
- **Gerak**: fungsi `t` dari 0 sampai 1 yang mengembalikan pose, daftarkan di `GERAK`. Gerak berulang harus sama di `t=0` dan `t=1`; `periksa` menolak yang melompat.
- Sesudahnya jalankan `periksa` dan `lembar`, lalu **lihat gambarnya**: mata, mulut, dan tangan tidak saling menutupi, dan tidak ada yang terpotong tepi.

Prinsip gerak: bersiap sebelum bergerak (gepeng sebelum lompat), jumbai dan antena menyusul terlambat, mata berkedip di waktu yang tidak bersamaan, dan amplitudo kecil. Bila ragu, kurangi.

## 4. Memakainya di aplikasi

| Kebutuhan | Cara | Alasan |
| --- | --- | --- |
| Ikon atau gambar diam | SVG | tajam di semua ukuran, beberapa KB |
| Mimik yang bereaksi pada isian | web: komponen `Nyala.tsx` dan kelas `ny-*`; HP: `core/widgets/laut.dart` | mengikuti masukan pengguna |
| Adegan pendek | WebP 256 piksel, `<img>` atau `Image.asset` | transparan, sekitar 100 sampai 250 KB |
| Presentasi dan media sosial | MP4 | didukung semua aplikasi |

Wajib di aplikasi:

- Hormati pengurangan gerak: web `prefers-reduced-motion`, HP `MediaQuery.disableAnimations`. Tampilkan gambar diam, bukan ruang kosong. WebP dan GIF tidak berhenti sendiri, jadi pilih berkasnya menurut setelan itu.
- Hanya ubah `transform` dan `opacity`. Yang berulang berhenti saat tidak terlihat.
- `aria-hidden` bila hanya hiasan; pesannya tetap ditulis sebagai teks.
- Sesudah menambah SVG ke `public` atau `assets`, jalankan `periksa_aset.py`.

## 5. Poster dan video

```bash
python agents/tools/aset/poster.py kabar.png --judul "Temukan beasiswamu" --sub "Dalam dan luar negeri" --ukuran cerita
python agents/tools/aset/poster.py kabar.mp4 --judul "Temukan beasiswamu" --gerak sapa --detik 5 --ukuran persegi
```

Ukuran: `og`, `persegi`, `potret`, `cerita`, `spanduk`, atau `LEBARxTINGGI`. Judul paling banyak sekitar enam kata. Angka hanya yang ada datanya.

Merekam animasi yang sudah ada di web atau SVG:

```bash
node agents/tools/aset/rekam-web.mjs design/logo/logo-animasi.svg logo.webp --detik 2.4 --lebar 600 --tinggi 160
node agents/tools/aset/rekam-web.mjs https://smart-web-three.vercel.app/masuk masuk.mp4 --detik 5 --gelap
```

Waktunya diatur per bingkai, jadi mulus walau laptop lambat. Yang digambar lewat canvas atau `requestAnimationFrame` tidak ikut; untuk itu dan untuk layar HP pakai `bash agents/tools/hp.sh rekam`.

## 6. Yang sudah ada di aplikasi

| Gerak | Web | HP |
| --- | --- | --- |
| Pembuka: tulisan "smart" tergambar | `LayarPembuka.tsx` | `layar_pembuka.dart` |
| Nyala bereaksi pada isian | `Nyala.tsx` | `laut.dart` |
| Laut dan ombak | `PemandanganLaut.tsx` | `laut.dart`, `pemandangan.dart` |
| Peragaan manfaat | `PeragaManfaat.tsx` | `mulai_page.dart` |
| Jam pasir, gulungan, lembar terakhir | `Ilustrasi.tsx`, kelas `il-*` | `ilustrasi_gerak.dart` |
| Bola dunia | `BolaDunia.tsx`, `globe.ts` | `bola_dunia.dart` |
| Kartu yang digeser | `TumpukanKartu.tsx` | `tumpukan_kartu.dart` |
