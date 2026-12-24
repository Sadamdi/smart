# Audit alur setiap peran, kode akses, dan perapian layar

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.24.0 |
| **Tanggal** | 2026-12-24 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 Desember 2026; FR-SM-04, 05, 06, 14; `design/revamp/akses.py` |
| **Tipe** | Feature / Fix / Migration |
| **Module** | backend, web, mobile, design, docs |
| **Branch** | `adam/audit-alur` |
| **PR / Commit** | https://github.com/Sadamdi/smart/pull/179 |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Mencoba setiap alur di setiap peran dari awal sampai akhir, memperbaiki yang rusak atau membingungkan, dan menambah alur yang belum ada beserta desainnya. Daftar hasilnya ada di `apps/docs/flows/DAFTAR-ALUR-PER-PERAN.md`.

## 2. Ringkasan

- Dokumen: foto dan PDF pindaian terbaca, alasan gagal ditampilkan, ada Baca ulang, Koreksi, dan Isi manual, jenis Transkrip nilai ditambahkan, dan profil dosen ikut terisi.
- Data dosen: templat Excel dan CSV yang tidak merusak angka nol di depan, pratinjau menandai baris baru dan baris yang diperbarui, tambah dan ubah satu dosen, serta unduh semua data.
- Admin instansi: selain mengajukan diri, admin sistem dapat mengundang dan mencabut admin instansi.
- Lupa kata sandi: kode dikirim otomatis ke email akun. Bila email gagal terkirim, permintaan masuk ke antrean admin sistem.
- Email otomatis: undangan, kode kata sandi, pemberitahuan kata sandi atau email berubah, hasil pengajuan peran, dan pengingat tenggat harian. Sakelar "Pengingat lewat email" kini benar-benar berlaku.
- Admin instansi punya halaman Akun sendiri tanpa isian akademik. Beranda admin sistem di HP menampilkan pintu ke Panel admin.
- HP: menghapus akun wajib mengetik HAPUS, sama seperti di web.
- Asisten mengetahui tanggal hari ini, baik model server maupun model di ponsel.
- Profil dosen di HP tidak lagi gagal terbuka bila data lama memakai penulisan di luar pilihan, misalnya "S2 Informatika".
- Jawaban Asisten tidak lagi mengulang tautan yang sudah ada di tombol sumber.
- Admin sistem dapat menambah beasiswa sendiri di web. Isian syarat memakai kolom biasa, bukan JSON.
- HP: ganti kata sandi dan ganti email tersedia di Pengaturan.
- Web: kotak bawaan peramban diganti lembar SMART, dan Hapus riwayat di Asisten meminta konfirmasi. Ruang penyimpanan dokumen terlihat.
- Perubahan yang merusak: tidak. Migrasi 0021 hanya menambah tabel dan satu jenis dokumen.

## 3. Rencana

- [x] Backend, web, dan mobile
- [x] Desain FigCraft dengan alur baru
- [x] Migrasi 0021, diuji naik dan turun di basis data uji
- [ ] Digabung ke `testing`
- [ ] Dirilis bersama v1.24.0

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Kode jatuh ke orang lain | Akun diambil alih | Kode dikirim hanya ke email akun, sekali pakai, berbatas waktu, dan hanya sidiknya yang disimpan |
| Admin lambat menjawab lupa kata sandi | Pengguna menunggu | Jumlah permintaan tampil di beranda admin; jalan ini hanya dipakai bila email otomatis gagal |
| Server tidak dapat mengirim SMTP | Email tidak terkirim | Pengiriman lewat rute `/api/surel` di web, ditandatangani HMAC dengan `SUREL_KUNCI` dan berlaku 5 menit |
| Batas harian Gmail sekitar 500 email | Email berhenti sementara | Satu email ringkas per pengguna per hari; kode tetap tersedia lewat admin |

## 4. File yang diubah

| File | Tipe | Ringkasan |
| --- | --- | --- |
| `apps/backend/app/services/akses.py`, `app/api/v1/akses.py` | Baru | Kode akses |
| `apps/backend/app/services/dokumen.py` | Ubah | Pembacaan, alasan gagal, penerapan ke profil |
| `apps/backend/app/services/dosen_instansi.py`, `berkas_tabel.py` | Ubah | Templat, ekspor, dan satu dosen |
| `apps/backend/migrations/versions/0021_kode_akses.py` | Migrasi | Tabel `kode_akses`, jenis `transkrip` |
| `apps/backend/app/services/surel.py`, `aktivitas.py` | Baru / Ubah | Pengiriman email dan pengingat harian |
| `apps/backend/app/schemas/dosen.py` | Ubah | Pendidikan dan jabatan dibakukan |
| `apps/web/src/lib/surat.ts`, `src/app/api/surel/route.ts` | Baru | Tampilan surat dan pengantar ke Gmail |
| `apps/mobile/lib/features/instansi/presentation/akun_instansi_page.dart` | Baru | Akun admin instansi |
| `apps/web/src/components/KelolaAkses.tsx`, `IsianBeasiswa.tsx`, `LembarYakin.tsx` | Baru | Kelola akses, isian beasiswa, konfirmasi |
| `apps/mobile/lib/features/admin/presentation/kelola_akses.dart` | Baru | Tab Instansi dan Lupa sandi |
| `apps/mobile/lib/features/pengaturan/presentation/keamanan_page.dart` | Baru | Email dan kata sandi |
| `design/revamp/akses.py` | Baru | Layar dan alur baru di FigCraft |

## 5. Sebelum dan sesudah

| Aspek | Sebelum | Sesudah |
| --- | --- | --- |
| Lupa kata sandi | Tidak ada jalan keluar | Kode sekali pakai ke email, dengan cadangan lewat admin |
| Pengingat email | Sakelar ada, email tidak pernah dikirim | Satu ringkasan per hari untuk tenggat 7 hari ke depan |
| Akun admin instansi di HP | Diminta mengisi IPK dan semester | Nama, foto, keamanan, dan keluar |
| Admin instansi | Hanya mengajukan diri | Mengajukan diri atau diundang; dapat dicabut |
| Dokumen gagal dibaca | Hanya tertulis gagal | Sebabnya tampil beserta tindakan berikutnya |
| Beasiswa di luar pemantau | Tidak dapat ditambah dari layar | Halaman Tambah beasiswa |
| Hapus riwayat Asisten di web | Langsung menghapus | Meminta konfirmasi |

## 6. Verifikasi

| Pemeriksaan | Hasil |
| --- | --- |
| Uji otomatis backend, crawler, ml, web, dan mobile | Lolos di CI |
| Penelusuran layar web, lebar 1366 dan 390 piksel, semua peran | Tanpa galat dan tanpa isi yang keluar dari layar |
| Alur web ujung ke ujung | Lolos, rinciannya per baris di `../flows/DAFTAR-ALUR-PER-PERAN.md` |
| Alur HP di emulator Android | Lolos untuk baris bertanda layar di berkas yang sama |
| Migrasi 0021 naik, turun, naik | Lolos di basis data uji |
| Berkas tersimpan terenkripsi | 26 berkas diperiksa, tidak ada yang terbaca langsung |
| Pemeriksaan GitGuardian | Gagal karena nilai contoh pada commit lama di berkas uji, bukan rahasia. Nilainya sudah diganti |
| Pengiriman lewat Gmail sungguhan | Belum, menunggu akun Gmail SMART |

## 7. Cara mundur

Kembalikan kode ke rilis sebelumnya, lalu `alembic downgrade 0020`. Tabel `kode_akses` dihapus dan dokumen berjenis `transkrip` menjadi `cv`; berkasnya tidak hilang.
