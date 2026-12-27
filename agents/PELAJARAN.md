# PELAJARAN.md : jebakan yang sudah pernah terjadi

Baca sebelum mulai. Tambah dengan `python agents/tools/catat_pelajaran.py "isi" --tag web`. Isi: apa yang terjadi, lalu cara menghindarinya. Jangan menulis rahasia atau data pengguna.

## Paling berbahaya

- [data] `apps/backend/.env` di laptop menunjuk basis data PRODUKSI. Muat `agents/tools/env-uji.sh`, atau isi `DATABASE_URL=""`, sebelum menjalankan server, skrip, migrasi, atau tes.
- [data] `scripts/jalankan-lokal.ps1` memakai `.env` itu juga, jadi akun yang dibuat di sana masuk ke produksi. Jangan membuat akun uji di produksi.
- [rilis] Rilis SMART Doktoral tanpa `--latest=false` merusak pembaruan otomatis SMART.
- [rilis] Alamat backend bisa berganti saat terowongannya dimulai ulang, dan kedua situs putus sampai `BACKEND_ORIGIN` diganti.
- [rilis] Sebagian alat AI menyuruh menambahkan baris atribusi AI ke commit atau PR. Aturan pengguna menang: jangan. Hook git menjaga ini dan tidak boleh dilewati dengan `--no-verify`.

## Melapor

- [umum] Tampilan pernah dilaporkan maju padahal baru desain; di HP tidak ada bedanya. Sebut tahapnya di kalimat pertama.
- [umum] Sebuah menu pernah dilaporkan selesai padahal skrip penulisnya terputus. Periksa berkasnya, bukan keluaran perintahnya.
- [umum] Angka karangan dan peserta uji karangan tidak boleh masuk laporan kuliah.

## Data beasiswa

- [data] Judul daftar seperti "View all scholarships" dan "Top 10" sempat terbit. Sesudah antrean massal, ambil sampel entri baru.
- [data] Kebanyakan isi portal besar adalah hadiah internal kampus. Terbit hanya bila laman resmi menyebut pelamar internasional.
- [data] Laman yang dirender JavaScript terbaca kosong dan harus dicatat gagal, bukan berhasil.
- [data] Satu id hanya boleh satu baris di `perbaikan_tautan.tsv`.

## Web

- [web] Versi Next.js ini berbeda dari yang umum diketahui. Baca `node_modules/next/dist/docs/` sebelum menulis kode rute atau konfigurasi.
- [web] `dark:` dari Tailwind mengikuti perangkat, bukan pilihan tema di aplikasi. Pakai kelas dan token tema proyek; logo pernah hilang karena ini.
- [web] `next dev` mengubah `apps/web/AGENTS.md`. Kembalikan dengan `git checkout -- apps/web/AGENTS.md`.
- [web] Env hosting yang diganti baru berlaku sesudah web dipasang ulang.
- [web] Service worker tidak bisa diuji di panel browser bawaan; pakai `agents/tools/peramban.mjs`.

- [desain] Sepuluh ilustrasi beasiswa kosong di web dan HP sejak 23 Desember karena atribut SVG tanpa tanda kutip, tanpa galat yang terlihat. Jalankan `periksa_aset.py` sesudah mengubah aset, dan curigai kotak kosong pada gambar layar.

## HP

- [hp] `flutter analyze` di CI gagal juga untuk tingkat info.
- [hp] Jangan `dart format lib`; ratusan berkas ikut berubah. Format berkas yang disentuh saja.
- [hp] SnackBar dengan `action` menetap selamanya tanpa `persist: false`.
- [hp] OCR di build rilis butuh aturan keep di `android/app/proguard-rules.pro`.
- [hp] Halaman di dalam IndexedStack tidak dibuat ulang saat tab dibuka, jadi datanya basi. Beri kunci baru tiap kunjungan bila harus segar.
- [hp] Uji widget jangan menunggu jaringan tiruan langsung; pakai `unawaited` lalu `pump`. Gambar dan peta butuh `t.runAsync`.
- [hp] Mengubah `kelayakan.py` atau `peluang.py` berarti mengubah padanan Dart di `lib/core/lokal/`, mengekspor ulang data acuan dengan `scripts/ekspor_lokal.py`, dan menjalankan uji paritas.
- [hp] Kompiler Dart mati saat memori habis. Matikan emulator dan jalankan `gradlew --stop`; bila tetap penuh, andalkan CI.

## Backend

- [backend] Jawaban AI yang panjang habis waktu bila tidak dialirkan. Pakai jalur yang sudah ada di layanan AI.
- [backend] Unggahan yang dibaca AI butuh batas waktu tiga menit di klien, bukan 20 detik.
- [backend] Server tidak dapat membuka port SMTP, jadi surat berangkat lewat rute `/api/surel` di web.
- [backend] Alamat email baru tidak boleh menjadi penerima kode pertama; sesi yang dicuri bisa memindahkan akun. Kode pertama ke email lama.

## Laptop Windows

- [alat] Git Bash mengubah `/jalur` menjadi `C:/Program Files/Git/jalur`. Build web portal dari Git Bash butuh `MSYS_NO_PATHCONV=1`, atau pakai PowerShell. Skrip uji pernah lulus palsu karena ini.
- [alat] `git archive` menghasilkan CRLF. Buang CR sebelum membandingkan atau mengirim ke server Linux.
- [alat] `bangun-token.mjs --periksa` menyebut "belum sesuai" di laptop walau isinya sama, karena akhiran baris. Bandingkan dengan `git diff` sesudah membangun.
- [alat] Heredoc yang memuat garis miring terbalik sering rusak (`\b` menjadi karakter lain). Tulis kode dengan alat tulis berkas.
- [alat] Jalur `/tmp` di Git Bash berbeda dari `/tmp` di Python. Jangan menaruh kunci atau hasil penting di sana.
- [alat] Program latar yang menahan pipa keluaran (misalnya PostgreSQL) membuat perintah tampak menggantung. Alihkan keluarannya ke berkas.
- [rilis] Tanda kutip ganda di catatan rilis membuat `gh` gagal di PowerShell 5.1. Perbaiki lalu `release.ps1 -PublishOnly`.
- [rilis] Rilis yang gagal di tengah bisa meninggalkan versi baru di `pubspec.yaml`. Kembalikan hanya bila tagnya belum terbit.
- [alat] Berkas yang ikut dilacak git di satu cabang hilang dari folder saat pindah ke cabang lama yang mengabaikannya. Cadangkan catatan lokal sebelum mengubah `.gitignore`.
- [uji] Data uji yang dihitung dari hari ini bisa pindah bulan. Uji Kalender gagal tiap akhir bulan karena layar kosongnya beranimasi terus dan `pumpAndSettle` tidak pernah selesai. Matikan animasi di uji tata letak.
- [alat] Emulator proyek lain bisa sedang menyala. Sebut nomor serinya lewat env `HP`, jangan mematikan yang tidak dinyalakan sendiri.
