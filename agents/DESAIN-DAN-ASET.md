# DESAIN-DAN-ASET.md : alat, sumber, dan alur membuat tampilan serta aset

Prinsip: semua aset dibuat dari kode (Python dan SVG), jadi bisa dibangun ulang dan diedit AI mana pun. Tidak ada aset yang hanya hidup di dalam gambar PNG. Ubah sumbernya, jangan hasilnya.

## 1. Peta aset

| Aset | Sumber yang diubah | Perintah | Hasil |
| --- | --- | --- | --- |
| Semua layar desain | `design/revamp/*.py` | `cd design/revamp`, `python bangun.py` | `design/smart-ui.figcraft`, `design/render/*.png`, `design/prototipe-hp.html`, `design/prototipe-web.html` |
| Pratinjau satu layar (sekitar 15 detik) | sama | `python pratinjau.py Beranda hp keluar.png [gelap]` | satu PNG, tanpa membangun semuanya |
| Lembar kontak dari hasil render | `design/render/` | `python lembar.py "Alur 1" LEBAR TINGGI keluar.png` | satu PNG untuk pemeriksaan |
| Gradien dan warna desain | `design/revamp/warna.py` | ikut `bangun.py` | |
| Warna di aplikasi | `design/token/smart-token.json` | `node design/token/bangun-token.mjs` | `apps/web/src/app/token.css`, `apps/mobile/lib/core/theme/token_warna.g.dart` |
| Maskot Nyala dan tulisan "smart" | `design/logo/buat_logo.py` | `cd design/logo`, `python buat_logo.py` | SVG di folder itu, `pratinjau.png` |
| Ikon APK dan favicon | `buat_logo.py` | `python buat_ikon_apk.py` | `mipmap-*` Android, `favicon.ico`, `ikon-512.png` |
| Ilustrasi beasiswa (buku, globe, pesawat, dan lainnya) | `ART` di `design/tema/buat_tema2.py` | `cd design/logo`, `python ekspor_gambar.py` | `apps/web/public/gambar/`, `apps/mobile/assets/gambar/` |
| Ikon antarmuka di desain | `IKON` di `design/tema/buat_tema2.py`, tambahan di `revamp/dasar.py` | ikut `bangun.py` | di web memakai `lucide-react` |
| Bola dunia dan peta | `apps/web/src/lib/globe.ts` dan `apps/mobile/lib/core/bola_dunia.dart` | keduanya memakai rumus dan `dunia.json` yang sama | ubah berpasangan |
| Bendera dan logo lembaga | `apps/web/src/lib/logo.ts`, `Bendera.tsx`, `bendera.dart`, `logo.dart` | | bila gagal dimuat, tampil inisial |
| Template email | `apps/web/src/lib/surat.ts`, isi di `apps/backend/app/services/surel.py` | | logo ditanam di dalam surat |
| Gambar layar HP dari kode | `apps/mobile/test/tangkap*_test.dart`, `portal_test.dart` | `TANGKAP=1 flutter test <berkas> --update-goldens` | `design/render/mobile/` |
| SMART Doktoral | sumber desainnya di luar repo, memakai mesin `design/revamp/bangun.py` yang sama | | |

Atribut SVG wajib bertanda kutip. Berkas SVG yang berdiri sendiri dibaca sebagai XML ketat, dan tanpa kutip gambarnya kosong tanpa galat; sepuluh ilustrasi pernah hilang karena ini.

SVG hasil `buat_logo.py` yang dipakai aplikasi harus disalin ke `apps/web/public/` dan `apps/mobile/assets/` (nama sama), lalu diperiksa dengan `periksa_aset.py`.

## 2. Alat

| Alat | Untuk | Catatan |
| --- | --- | --- |
| FigCraft (lokal) | berkas desain yang bisa diedit | CLI: `figcraft-cli`, jalurnya di `design/revamp/bangun.py`. `info`, `run`, `export`, `render`, `diff`, `commands` (daftar semua perintah), `mcp` (server MCP lewat stdio) |
| Microsoft Edge tanpa jendela | mengubah HTML menjadi gambar dan mengukur tata letak | dipakai semua skrip di `design/` |
| Python 3 dan Pillow | menyusun SVG, ikon, gabungan gambar | `agents/tools/jajar.py` untuk menjajarkan gambar |
| Flutter | animasi HP dengan `CustomPainter` dan `AnimationController` | `core/widgets/laut.dart`, `pemandangan.dart`, `layar_pembuka.dart` |
| CSS dan SVG | animasi web | `globals.css`, `Nyala.tsx`, `PemandanganLaut.tsx`, `LayarPembuka.tsx` |
| ffmpeg | MP4 dan WebP bergerak | dipakai `poster.py`, `nyala.py`, dan `rekam-web.mjs` |

Alat siap pakai di `tools/aset/`:

| Alat | Guna |
| --- | --- |
| `nyala.py` | maskot dengan 11 ekspresi, 13 benda, 15 gerak; lihat `MASKOT-DAN-ANIMASI.md` |
| `poster.py` | gambar promosi dan video pendek bertema Laut Senja |
| `render.py png`, `ikon`, `lembar` | SVG ke PNG, uji keterbacaan ikon 16 sampai 192 piksel, lembar semua SVG di terang dan gelap |
| `rekam-web.mjs` | merekam animasi web atau SVG |
| `periksa_aset.py` | menemukan SVG rusak, salinan yang tertinggal, dan token yang belum dibangun |
| `kontras.py` | kontras semua pasangan warna, atau dua warna yang diberikan |

Figma cloud tidak dipakai lagi untuk SMART. Desain ada di **satu berkas** `design/smart-ui.figcraft`; jangan membuat berkas FigCraft kedua untuk SMART.

## 3. Skill desain

Skill adalah berkas panduan biasa, jadi AI tanpa fitur skill tetap bisa membacanya langsung. Lokasinya folder skill di laptop pengembang, di luar repo, dengan katalog di `README.md` folder itu. Nama di bawah bisa dicari di sana.

| Saat | Baca |
| --- | --- |
| Merancang layar baru | `anti-ai-slop`, `ui-ux-pro-max`, `impeccable` |
| Memeriksa hasil agar tidak generik | `antislop`, `antislop-ui`, `antislop-layoutmobile`, `antislop-human` |
| Halaman promosi yang benar-benar baru | `taste-skill` atau `hallmark` |
| Animasi | `animate`, `motion-design`, `animation-performance`, `review-animations` |
| Teks tombol dan pesan | `antislop-copywriting`, `humanizer` |

Bila skill bertentangan dengan gaya SMART di bagian 4, gaya SMART yang menang. Baca satu atau dua yang cocok, bukan semuanya. Skill baru dicek dulu di katalog; mengunduh butuh izin pemilik proyek.

## 4. Gaya Laut Senja (yang berlaku sekarang)

- **Navy** warna utama, **ungu dan pink** pendukung, memakai gradien yang punya sumber: langit senja, pantulan air, atau cahaya Nyala.
- **Kuning** adalah cahaya ekor Nyala. Hanya untuk tombol utama, tab aktif, dan tenggat. Jangan untuk hiasan.
- Permukaan baca (kartu putih, formulir, daftar) tetap datar.
- Huruf Plus Jakarta Sans di aplikasi, Inter di FigCraft.
- Maskot **Nyala**, kunang-kunang bertoga: senang, girang, bingung. Berkacamata untuk dosen.
- Tidak boleh ada bidang kosong yang terasa belum jadi, terutama di masuk, daftar, dan keadaan kosong.
- Gerak harus punya arti, dan mati bila sistem meminta pengurangan gerak. Angka durasi di `design/PRD-REVAMP-UI-2.md`.
- Tombol profil selalu di pojok kanan atas halaman utama. Kartu adalah bawaan, Daftar pilihan.
- Hindari: ungu ke biru tanpa alasan, kartu di dalam kartu, emoji sebagai ikon, sudut dan bayangan seragam di semua elemen, teks promosi kosong, angka karangan.
- Tema web dipilih lewat atribut `data-theme`, bukan setelan perangkat. Logo memakai kelas `.tulisan-terang` dan `.tulisan-gelap`; `dark:` dari Tailwind mengikuti perangkat dan pernah membuat logo hilang.

## 5. Alur membuat tampilan baru

1. Tulis satu kalimat: siapa yang memakai layar ini dan apa yang ia putuskan di sana.
2. Lihat layar yang sudah ada di `design/render/` supaya sekeluarga.
3. Tulis layarnya di `design/revamp/`: `mobil.py` dan `web.py` (daftar semua layar), `dasbor.py` (Beranda, Jelajah, Asisten, Detail), `sambut.py` (masuk, daftar), `verifikasi.py`, `akses.py`; komponen bersama di `dasar.py`. Data contoh saja, bukan data orang.
4. `pratinjau.py` untuk hp dan web, terang dan gelap. **Buka gambarnya**, perbaiki, ulangi.
5. `alur.py` menyusun layar per alur pengguna. Jalankan `bangun.py`; `gagal` harus 0. Perintah ini menghapus lalu menulis ulang PNG langsung di `design/render/`.
6. Tunjukkan gambarnya ke pemilik proyek bila arah tampilannya baru, dan catat masukan tim desain.
7. Kerjakan di web dan HP dengan komponen yang ada: web `ui.tsx`, `KepalaSenja.tsx`, `Lembar.tsx`; HP `pemandangan.dart`, `state_widgets.dart`, `tombol_bulat.dart`.
8. Ambil gambar dari kode (`periksa-web.mjs`, `TANGKAP=1`), bandingkan dengan desain, uji teks panjang dan keadaan kosong, memuat, serta gagal.

## 6. Alur membuat logo, ikon, atau ilustrasi baru

1. Tentukan makna dan tempat pakainya. Untuk logo, buat beberapa arah yang benar-benar berbeda dalam satu lembar perbandingan (contoh: `design/opsi-logo/`), lalu pemilik proyek memilih.
2. Gambar sebagai SVG lewat fungsi Python, warna dari `warna.py`. Jangan meniru merek lain.
3. Uji pada 16, 48, dan 512 piksel, di latar terang dan gelap.
4. Animasi hanya sesudah bentuk diamnya disetujui.
5. Ekspor dengan skrip di bagian 1, lalu periksa di aplikasi sungguhan.
6. Foto dan logo pihak lain: hanya logo penyelenggara beasiswa sebagai penanda, dengan cadangan ilustrasi sendiri. Gambar lain harus berlisensi jelas.
