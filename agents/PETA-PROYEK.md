# PETA-PROYEK.md : cara kerja tiap bagian

Ringkasan untuk memahami proyek dalam sekali baca. Daftar lengkap berkas ada di `PETA-KODE.md`, rincian aturan di `apps/docs/features/` dan `Dokument/`. Bila isinya berbeda dengan kode, kode yang benar, lalu perbaiki berkas ini.

## 1. Gambaran

```
Web (Next.js) ----- proxy /backend ----+
                                       +--> Backend (FastAPI) --> PostgreSQL + pgvector
HP (Flutter) ------ terowongan --------+          |
                                                  +--> laman resmi beasiswa (pemantau terjadwal)
                                                  +--> layanan AI (baca dokumen, baca laman, Asisten)
                                                  +--> email, lewat rute /api/surel di web
```

- Web tidak memanggil server langsung. Permintaan ke `/backend` diteruskan ke `BACKEND_ORIGIN`, jadi alamat server bisa berganti tanpa mengubah kode.
- Backend berjalan sebagai satu proses di server kecil. Jangan menambah pustaka berat atau pekerjaan yang menahan memori.
- Bentuk jawaban API selalu `{success, data, meta?}` atau `{success: false, error: {code, message}}`.

## 2. Peran pengguna

`mahasiswa`, `dosen`, `admin_instansi`, dan `admin`. Dosen memakai menu yang sama dengan mahasiswa, tetapi profil dan syaratnya berbeda. Admin instansi mengelola data dosen kampusnya. Admin sistem mengelola sumber, antrean, dan akun, dan wajib melewati verifikasi dua langkah. Alur lengkap per peran: `apps/docs/flows/DAFTAR-ALUR-PER-PERAN.md`.

## 3. Data beasiswa: dari laman sampai tampil

1. **Menemukan.** Sumber terdaftar dipantau menurut jadwalnya (`pemantau_ai.py`, `perawatan.py`). Portal besar hanya penunjuk ke laman resmi (`telusur_portal.py`, `temuan_portal.py`).
2. **Membaca.** Laman diurai dengan aturan (`urai.py`, `validasi_aturan.py`). Hanya yang meragukan dibaca AI, dan setiap tenggat atau syarat harus punya kutipan yang benar-benar ada di laman.
3. **Menyaring.** `rekomendasi/sasaran.py` menolak program khusus warga negara lain, `ganda.py` mengenali program kembar, `tautan.py` menilai apakah tautannya langsung ke program.
4. **Status.** `menunggu_validasi`, `terbit`, `ditolak`, atau `kedaluwarsa`. Yang tidak pasti berhenti di antrean admin.
5. **Melengkapi.** `rincian.py` mengambil manfaat, syarat, berkas, dan jadwal, lalu memeriksa ulang tiap pekan.
6. **Merawat.** Tugas terjadwal menandai yang lewat tenggat dan mematikan sumber yang terus gagal.

Skrip massal di `apps/backend/scripts/` menampilkan rencana dulu. Menerapkannya ke produksi butuh izin.

## 4. Rekomendasi

Kode di `apps/backend/app/rekomendasi/`, murni tanpa basis data sehingga mudah diuji.

1. **Kelayakan** (`kelayakan.py`): memenuhi, hampir memenuhi, atau belum memenuhi. Batas toleransinya di `konfigurasi.py`.
2. **Kemiripan** (`embedding.py`): teks profil dan beasiswa. Versi ringan tanpa model besar, karena memori server terbatas.
3. **Peringkat** (`peringkat.py`): model LightGBM mengurutkan ulang di dalam kategori yang sama. Kategori tidak pernah diubah model.

`kartu.py` menghitung skor kelayakan di kartu dan `peluang.py` memperkirakan peluang. Keduanya perkiraan yang bisa dijelaskan, bukan janji, dan beasiswa tanpa syarat terukur tidak diberi angka.

**Aturan yang sama ada dua kali**: Python di server dan Dart di `apps/mobile/lib/core/lokal/` untuk mode luring. Mengubah satu berarti mengubah yang lain, mengekspor ulang data acuan dengan `scripts/ekspor_lokal.py`, dan menjalankan uji paritas.

## 5. Asisten dan Memori Pintar

- `chat.py` menjawab hanya dari data beasiswa dan profil. `cari_chat.py` memilih beasiswa yang relevan, `internet.py` membuka laman resmi dengan perlindungan dari alamat internal.
- `llm.py` satu-satunya pintu ke layanan AI. Penyedia, model, kunci, dan persona dari env. Bila mati, fitur lain tetap jalan.
- `privasi.py` menyamarkan data pribadi sebelum teks dikirim ke layanan AI.
- `memori.py` menyimpan fakta dari percakapan dan dokumen. Pengguna bisa melihat, mengubah, menonaktifkan, dan menghapusnya.
- Di HP, pengguna boleh mengunduh model kecil yang berjalan di ponsel (`core/lokal/model_ai.dart`).
- Asisten selalu dibuka dengan layar kosong dan ajakan bertanya, walau ada riwayat.

## 6. Dokumen dan profil

Pengguna mengunggah CV, transkrip, atau sertifikat (`dokumen.py`). Teksnya dibaca di server, hasilnya dikoreksi pengguna, baru diterapkan ke profil. Saat luring, HP membaca PDF, dokumen kantor, dan foto sendiri (`ekstrak_dokumen.dart`). Berkas dan teksnya terenkripsi.

Publikasi dosen diambil lewat tombol oleh dosennya sendiri dari katalog terbuka (`publikasi.py`). Tidak ada pengambilan massal.

## 7. Akun dan keamanan

| Hal | Letak |
| --- | --- |
| Masuk, token, kata sandi | `core/security.py`, `services/auth.py`; token bisa dicabut lewat versinya |
| Bukti lewat email untuk perubahan peka | `services/verifikasi.py`: kode 6 angka atau satu tekan tautan, baru formulirnya terbuka |
| Undangan dan lupa kata sandi | `services/akses.py` |
| Verifikasi dua langkah admin | `core/totp.py`, `services/dua_langkah.py` |
| Enkripsi data dan berkas | `core/enkripsi.py`, `core/kolom.py`. Kunci yang hilang membuat data tidak terbuka lagi |
| Terowongan terenkripsi HP | `core/terowongan.py` dan `apps/mobile/lib/core/terowongan.dart` |
| Batas percobaan | `core/ratelimit.py` |
| Pengaman skrip penghapus | `core/safety.py` |

Kode verifikasi pertama untuk ganti email selalu ke email **lama**. Hanya sidik kode yang disimpan, tidak pernah dicatat di log.

## 8. Email dan pengingat

Surat disusun di `services/surel.py`, lalu diantar rute `/api/surel` di web dengan permintaan bertanda tangan. Tampilannya di `apps/web/src/lib/surat.ts`. Pengingat tenggat lewat email mati secara bawaan dan dinyalakan sendiri oleh pengguna yang emailnya terverifikasi.

## 9. Web

- `src/app/(app)` halaman berakun, `(auth)` masuk dan daftar, `(publik)` portal SMART Doktoral.
- `src/lib/api.ts` satu-satunya klien API. `hooks.ts` data server, `luring.ts` antrean dan salinan luring, `tema.ts` tema.
- Komponen dasar di `ui.tsx`, `Lembar.tsx`, `KepalaSenja.tsx`, `state.tsx`. Pakai itu sebelum membuat baru.
- Tema dipasang lewat atribut `data-theme`. Warna dari `token.css`, hasil bangunan yang tidak disunting langsung.

## 10. HP

- GetX untuk keadaan, `go_router` untuk navigasi, `dio` untuk jaringan. Tiap fitur berisi `data`, `domain`, `presentation`.
- `core/widgets/` komponen bersama, `core/theme/` tema, `core/update/` pembaruan APK otomatis.
- Alamat server dimasukkan saat membangun lewat `--dart-define=API_BASE_URL`.

## 11. Luring

Bacaan memakai salinan di perangkat, perubahan masuk antrean, lalu dikirim saat tersambung. Kolom yang berubah di dua tempat digabung tiga arah, dan yang bentrok ditanyakan ke pengguna. Rincian: `apps/docs/features/09-offline-lokal/1. luring-dan-sinkron.md`.

## 12. SMART Doktoral

Isi portal di `apps/backend/app/konten/portal.json`, jalur bacanya `/publik`. Dashboard mengikuti laporan Excel yang diunggah pengelola di `/unggah-laporan` dengan kode. Hanya jumlah per nilai yang disimpan; nama dan nomor dosen tidak. Pada edisi portal, halaman berakun dialihkan ke beranda, dan sebaliknya; aturannya di `next.config.ts` dan dijaga `edisi.test.ts`.

## 13. Dokumen

| Folder | Isi | Diubah |
| --- | --- | --- |
| `Dokument/` | arsitektur, skema, kontrak API, infra, strategi uji | tangan, selaras dengan kode |
| `apps/docs/version/` | satu catatan per perubahan, dari rencana sampai bukti | setiap pekerjaan |
| `apps/docs/features/` | cara kerja fitur dan aturannya | saat perilaku berubah |
| `apps/docs/flows/` | alur per peran | saat alur berubah |
| `agents/` | cara kerja dan alat | saat cara kerja berubah |
