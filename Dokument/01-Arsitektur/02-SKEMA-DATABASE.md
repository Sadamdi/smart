# Skema Basis Data SMART

| Atribut | Nilai |
| --- | --- |
| **Versi** | 1.0 |
| **Tanggal** | 2026-10-26 |
| **Status** | Final (ERD final 27 Oktober 2026) |
| **Author** | Tim SMART |
| **Sumber bisnis** | DP-SM-001 bagian 2 (13 tabel), Laporan Inisiasi bagian 5.3 |

PostgreSQL dengan ekstensi `vector` (pgvector). Nama tabel dan kolom memakai bahasa Indonesia sesuai dokumen kelas. Kunci utama `id` bertipe UUID, `dibuat_pada` dan `diubah_pada` bertipe `timestamptz` di setiap tabel. Enumerasi disimpan sebagai `text` dengan batasan `CHECK`, bukan tipe enum, supaya migrasi nilai baru mudah.

## Diagram relasi

```mermaid
erDiagram
  sumber ||--o{ beasiswa : menghasilkan
  beasiswa ||--o{ persyaratan : punya
  beasiswa ||--o{ berkas_wajib : punya
  pengguna ||--o{ dokumen_pengguna : mengunggah
  pengguna ||--o{ rekomendasi : menerima
  beasiswa ||--o{ rekomendasi : direkomendasikan
  pengguna ||--o{ interaksi : melakukan
  beasiswa ||--o{ interaksi : dikenai
  pengguna ||--o{ checklist_pengguna : mencentang
  berkas_wajib ||--o{ checklist_pengguna : dicentang
  pengguna ||--o{ notifikasi : diberi
  beasiswa ||--o{ notifikasi : tentang
  pengguna ||--o{ percakapan : bertanya
  pengguna ||--o{ tugas_pribadi : mencatat
  pengguna ||--o{ perangkat_push : memakai
```

Fallback:

```text
sumber 1---* beasiswa 1---* persyaratan
                     1---* berkas_wajib 1---* checklist_pengguna *---1 pengguna
pengguna 1---* dokumen_pengguna
pengguna *---* beasiswa melalui: rekomendasi, interaksi, notifikasi
pengguna 1---* percakapan
pengguna 1---* tugas_pribadi
pengguna 1---* perangkat_push
```

## Tabel

### pengguna

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| email | text | unik, huruf kecil |
| kata_sandi | text | hash, tidak pernah dikembalikan API |
| peran | text | `mahasiswa` atau `admin` |
| nama | text | |
| tanggal_lahir | date | boleh kosong; tidak dikirim ke layanan AI |
| kota_domisili | text | boleh kosong |
| kampus | text | |
| jenis_kampus | text | `negeri`, `swasta`, boleh kosong |
| program_studi | text | |
| jenjang | text | `D3`, `D4`, `S1`, `S2`, `S3` |
| semester | smallint | 1 sampai 14 |
| ipk | numeric(3,2) | 0 sampai 4 |
| ips_terakhir | numeric(3,2) | 0 sampai 4 |
| minat | text[] | |
| penghasilan_orang_tua | integer | opsional (O-05) |
| skor_bahasa | jsonb | opsional, mis. `{"jenis":"TOEFL","skor":470}` |
| kewarganegaraan | text | opsional |
| vektor_profil | vector(384) | embedding profil; dihitung ulang saat profil berubah |
| preferensi_notifikasi | jsonb | `{"email":true,"push":true}` |

### dokumen_pengguna

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| pengguna_id | uuid | FK pengguna, hapus berantai |
| jenis | text | `cv`, `sertifikat`, `pengalaman_organisasi` |
| nama_berkas | text | |
| lokasi_penyimpanan | text | jalur terenkripsi |
| hasil_baca | jsonb | profil terstruktur hasil pembacaan; dapat dikoreksi pengguna |
| status_baca | text | `menunggu`, `selesai`, `gagal` |
| tanggal_unggah | timestamptz | |

Batas unggah: PDF, DOCX, JPG, PNG, maksimal 5 MB.

### sumber

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| nama | text | |
| url | text | unik |
| jenis | text | `pantau_otomatis`, `tautan_keluar`, `input_manual`, `rujukan` |
| negara | text | |
| jadwal | text | ekspresi cron, kosong bila tidak dipantau |
| status_terakhir | text | `berhasil`, `gagal`, `belum_pernah` |
| gagal_beruntun | integer | Jumlah perayapan gagal berturut-turut, kembali ke 0 setelah satu kali berhasil (migrasi 0016) |
| aktif | boolean | |

### beasiswa

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| sumber_id | uuid | FK sumber |
| nama | text | |
| penyelenggara | text | |
| negara | text | |
| jenjang | text[] | |
| manfaat | text | |
| tenggat | date | |
| tautan_resmi | text | wajib |
| tanggal_diperiksa | timestamptz | |
| status | text | `menunggu_validasi`, `terbit`, `kedaluwarsa`, `ditolak` |
| alasan_ditandai | text | diisi bila data meragukan |
| sidik_isi | text | hash isi untuk deteksi duplikat dan perubahan |
| vektor | vector(384) | embedding teks beasiswa |
| rincian | jsonb | isi laman resmi: `manfaat`, `syarat`, `berkas`, `cara_daftar`, `jadwal`, `lainnya`, `kuota`, `kontak`, `catatan`, `bahasa`, `sumber`, `dibaca_pada`; atau `gagal` bila laman tidak terbaca. Kunci kerja yang tidak dikirim ke pengguna: `cara` (aturan atau ai), `antre_ai`, `bukti`, `dicek_pada`, `tenggat_laman`, `dicoba_pada` |

Indeks: `(status, tenggat)`, `(sumber_id)`, indeks vektor HNSW atau IVFFlat pada `vektor`, unik `(sumber_id, sidik_isi)`.

### persyaratan

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| beasiswa_id | uuid | FK, hapus berantai |
| jenis | text | `ipk_minimum`, `semester_minimum`, `semester_maksimum`, `jenjang`, `jenis_kampus`, `domisili`, `usia_maksimum`, `sertifikat_bahasa`, `penghasilan_maksimum`, `kewarganegaraan`, `berkas_pendukung`, `lainnya` |
| nilai_batas | jsonb | mis. `{"nilai":3.5}` |
| dapat_dikejar | boolean | penanda syarat yang dapat dipenuhi nanti |

### berkas_wajib

`id`, `beasiswa_id` (FK), `nama_berkas`. Dasar checklist.

### checklist_pengguna

`id`, `pengguna_id`, `berkas_wajib_id`, `selesai` (boolean). Unik `(pengguna_id, berkas_wajib_id)`.

### rekomendasi

| Kolom | Tipe | Aturan |
| --- | --- | --- |
| id | uuid | PK |
| pengguna_id, beasiswa_id | uuid | FK; unik berpasangan |
| skor | numeric(5,4) | 0 sampai 1 |
| skor_kelayakan, skor_kemiripan | numeric(5,4) | komponen skor |
| kategori | text | `memenuhi`, `hampir_memenuhi`, `belum_memenuhi` |
| alasan | jsonb | daftar alasan yang dapat ditampilkan |
| catatan_kekurangan | jsonb | daftar syarat yang kurang beserta selisihnya |
| versi_model | text | untuk penelusuran dan evaluasi |

### interaksi

`id`, `pengguna_id`, `beasiswa_id`, `aksi` (`klik`, `simpan`, `rencana_daftar`), `status_rencana` (`akan_daftar`, `sudah_daftar`, `tidak_jadi`, boleh kosong), `waktu`. Data latih pemeringkatan lanjutan.

### notifikasi

`id`, `pengguna_id`, `beasiswa_id`, `jenis` (`tenggat`, `beasiswa_baru`), `kanal` (`email`, `push`), `waktu_kirim`, `dibaca` (boolean). Unik `(pengguna_id, beasiswa_id, jenis, kanal, tanggal_acuan)` agar pengingat tidak ganda.

### percakapan

`id`, `pengguna_id`, `pesan` (maksimal 2000 karakter), `jawaban`, `rujukan_beasiswa_id` (array uuid), `waktu`.

### tugas_pribadi

`id`, `pengguna_id` (FK), `judul`, `tanggal` (date), `selesai` (boolean). Kegiatan pribadi mahasiswa pada layar Kalender dan Checklist. Indeks `(pengguna_id, tanggal)`.

### perangkat_push

`id`, `pengguna_id` (FK), `token` (unik), `platform` (`android`, `ios`, `web`), `aktif` (boolean). Token FCM per perangkat; satu pengguna dapat memiliki beberapa perangkat.

Kedua tabel ditambahkan pada penyelesaian rancangan (keputusan Adam 27 Oktober 2026: Figma dan ERD final). Kode model dan migrasi: `apps/backend/app/models/tables.py` dan `apps/backend/migrations/versions/0001_skema_awal.py`.

## Kolom terenkripsi (migrasi 0020, 23 Desember 2026)

Kolom pribadi berikut bertipe `text` dan berisi sandi AES-256-GCM berawalan `smart1:`. Tipe aslinya dikembalikan oleh `app/core/kolom.py`. Batas nilai (misalnya IPK 0 sampai 4) diperiksa skema API, karena basis data tidak dapat membaca isinya. Daftar lengkap ada di `app/models/tables.py` (kolom bertipe `Rahasia`).

| Tabel | Kolom |
| --- | --- |
| pengguna | email, nama, tanggal lahir, domisili, data akademik, penghasilan orang tua, skor bahasa, kondisi khusus, minat, catatan, profil lanjutan |
| dokumen_pengguna | nama berkas, hasil baca |
| rekomendasi | alasan, catatan kekurangan |
| sesi_chat, percakapan, memori_pengguna, tugas_pribadi | judul, isi pesan, jawaban, isi memori |
| pengajuan_peran | alasan, catatan keputusan |
| profil_dosen, dosen_instansi | identitas dan data akademik dosen |

Berkas dokumen dan foto profil disimpan terenkripsi di luar basis data; `pengguna.foto_pada` hanya mencatat waktu unggah.

`beasiswa.situs_penyelenggara` menyimpan domain resmi penyelenggara untuk logo.

## Kode akses (migrasi 0021, 24 Desember 2026)

Tabel `kode_akses` menyimpan undangan admin instansi dan permintaan atur ulang kata sandi.

| Kolom | Isi |
| --- | --- |
| `jenis` | `undangan_admin_instansi` atau `atur_ulang_sandi` |
| `email`, `email_sidik` | Email terenkripsi dan sidiknya untuk pencarian |
| `kode_sidik` | Sidik HMAC kode, unik. Kosong selama permintaan belum dijawab admin |
| `instansi_id`, `pengguna_id`, `dibuat_oleh` | Acuan ke instansi, pemilik akun, dan admin yang membuatnya |
| `kedaluwarsa_pada`, `dipakai_pada`, `dicabut_pada` | Menentukan status kode |

Migrasi yang sama menambah jenis dokumen `transkrip`. Jumlah tabel sekarang 22.

## Aturan migrasi

1. Semua perubahan skema lewat Alembic; jangan mengubah basis data dengan tangan.
2. Migrasi harus dapat naik dan turun. Uji keduanya pada basis data uji.
3. Nama berkas migrasi: `NNN_deskripsi_singkat.py`. Catat migrasi di entri `apps/docs/version/`.
4. Skrip `seed` hanya `insert` atau `upsert`. Skrip `cleanup` terpisah dan menolak jalan kecuali `APP_ENV` dan daftar putih host terpenuhi (lihat `04-Infra/01-LINGKUNGAN-DAN-RAHASIA.md`).
5. Perubahan tabel yang sudah dipakai kode wajib diikuti penyesuaian dokumen ini dan DP-SM-001 (angka 13 tabel di `docs/` ikut berubah bila tabel bertambah).

## Verifikasi email (migrasi 0023, 25 Desember 2026)

Tabel `verifikasi` menyimpan permintaan verifikasi untuk perubahan akun yang peka. Barisnya dihapus dua hari setelah kedaluwarsa.

| Kolom | Isi |
| --- | --- |
| `pengguna_id` | Pemilik permintaan, ikut terhapus bersama akunnya |
| `tujuan` | `email_akun`, `ganti_sandi`, `ganti_email`, atau `hapus_akun` |
| `email` | Alamat tujuan surat, terenkripsi |
| `kode_sidik`, `tautan_sidik` | Sidik HMAC kode 6 angka dan rahasia tautan |
| `percobaan` | Jumlah kode salah; lima membatalkan permintaan |
| `kedaluwarsa_pada`, `disetujui_pada`, `ditolak_pada`, `dipakai_pada` | Riwayat keadaannya |

Kolom tambahan: `pengguna.email_terverifikasi_pada`, serta `kode_akses.pendek_sidik`, `pendek_sampai`, dan `percobaan` untuk kode 6 angka lupa kata sandi.
