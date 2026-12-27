# RILIS.md : memasang backend, web, dan APK

Semua langkah yang menyentuh produksi butuh izin pemilik proyek untuk permintaan itu. Alat bawaannya hanya menampilkan rencana sampai diberi `--ya`, dan membaca nilai server serta hosting dari `agents/lokal.env` (contoh: `tools/lokal.env.example`).

## 1. Dua produk dari satu kode

| | SMART | SMART Doktoral |
| --- | --- | --- |
| Untuk | mahasiswa dan dosen, dengan akun | portal informasi studi doktoral, tanpa akun |
| Web | https://smart-web-three.vercel.app | https://smart-doktoral.vercel.app |
| Pembeda web | bawaan | `NEXT_PUBLIC_EDISI=portal` di proyek hosting-nya |
| Pembeda HP | `lib/main.dart`, `id.smart.smart_mobile` | `lib/main_portal.dart`, `id.smart.doktoral` |
| Pembaruan APK | otomatis lewat `latest.json` | manual, pasang APK baru di atas yang lama |
| Server | sama | sama, lewat proxy web SMART |

Keduanya di cabang `main` yang sama. Perubahan bersama harus dicek di kedua situs.

## 2. Urutan rilis

1. CI hijau di PR ke `testing`, lalu PR `testing` ke `main`. Catat dulu `git rev-parse origin/main` (dipakai langkah 4).
2. Bila ada migrasi: cadangkan basis data (`apps/docs/CADANGAN.md`), lalu jalankan migrasinya dengan izin khusus.
3. Bila ada variabel env baru: isi di server dan hosting web. Sebut namanya saja, bukan nilainya.
4. **Backend**: `bash agents/tools/pasang-backend.sh <main_lama> origin/main`, baca rencananya, ulangi dengan `--ya`. Harus berakhir `health 200`.
5. **Web**: `bash agents/tools/pasang-web.sh smart origin/main`, ulangi dengan `--ya`; `doktoral` untuk portal. Penggabungan ke `main` tidak memasang web sendiri.
6. **APK**: bagian 4. Selalu sesudah backend yang dipakainya terpasang.
7. Uji di alamat asli, baca log server satu jam terakhir, baru lapor selesai.
8. Hapus cabang yang sudah masuk `main`. Hanya `main` dan `testing` yang dipertahankan.

Versi backend harus tetap melayani APK lama yang belum diperbarui.

## 3. Server

Alamat, nama layanan, dan kebiasaan servernya ada di catatan lokal `SERVER.md` dan `lokal.env`. Yang berlaku umum:

- Servernya kecil dan dipakai bersama. Jangan memasang paket berat, membangun, atau menjalankan tes di sana.
- Bila alamat backend berganti, ubah `BACKEND_ORIGIN` di proyek web SMART lalu pasang ulang webnya. Portal ikut benar karena lewat proxy yang sama.
- Sambungan basis data terbatas. Skrip massal paling banyak 4 pekerja.
- Beri batas waktu pada setiap perintah jarak jauh.
- `KUNCI_ENKRIPSI` yang hilang atau berganti membuat data pengguna tidak bisa dibuka lagi.

## 4. APK

**SMART** (PowerShell, dari `apps/mobile`; rincian di `apps/mobile/RELEASING.md`):

```powershell
.\scripts\release.ps1 -Type minor
```

Jalan pertama membuat templat catatan rilis lalu berhenti. Isi, tanpa tanda kutip ganda, lalu jalankan lagi. `-Mandatory` bila wajib diperbarui; tanyakan ke pemilik proyek.

**SMART Doktoral**: naikkan `$VersiPortal` di `scripts/build_android_release.ps1`, lalu

```powershell
.\scripts\build_android_release.ps1 -Portal -Abis arm64 -ApiBaseUrl "https://smart-doktoral.vercel.app/backend/api/v1"
```

```powershell
gh release create doktoral-vX.Y.Z-bN releases\<berkas>.apk --latest=false --title "SMART Doktoral X.Y.Z" --notes-file <catatan>
```

`--latest=false` wajib. Tanpa itu pembaruan otomatis SMART rusak karena `latest.json` dibaca dari rilis terbaru. Sesudahnya ganti `NEXT_PUBLIC_TAUTAN_APLIKASI` di proyek `smart-doktoral`, pasang ulang web, dan pastikan rilis terbaru masih SMART:

```powershell
gh release view --json tagName
```

**Uji di emulator**: emulator laptop ini x86_64. APK arm64 bisa langsung menutup di sana walau sehat; bangun `-Abis x64` khusus untuk uji. APK uji yang dibangun manual wajib `--dart-define=API_BASE_URL=...`, kalau tidak ia mencari server di alamat emulator.

Alat bantu emulator dan HP: `bash agents/tools/hp.sh`. Kunci rilis disimpan di luar repo; jangan dipindah, disalin, atau ditampilkan.
