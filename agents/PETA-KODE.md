# PETA-KODE.md : daftar isi kode

Dibuat oleh `python agents/tools/peta.py`. Jangan disunting langsung; jalankan ulang sesudah menambah jalur, tabel, halaman, atau skrip. Penjelasan cara kerjanya ada di `PETA-PROYEK.md`.

## Jalur API (133), awalan `/api/v1`

| Metode | Jalur | Berkas | Guna |
| --- | --- | --- | --- |
| GET | `/admin/antrean-validasi` | admin.py | antrean |
| GET | `/admin/beasiswa/{beasiswa_id}` | admin.py | detail |
| PUT | `/admin/beasiswa/{beasiswa_id}` | admin.py | perbaiki |
| POST | `/admin/beasiswa/{beasiswa_id}/terbitkan` | admin.py | terbitkan |
| POST | `/admin/beasiswa/{beasiswa_id}/validasi-ai` | admin.py | validasi ai satu |
| POST | `/admin/beasiswa/{beasiswa_id}/tolak` | admin.py | tolak |
| POST | `/admin/beasiswa` | admin.py | manual |
| GET | `/admin/sumber` | admin.py | daftar sumber |
| POST | `/admin/sumber` | admin.py | tambah sumber |
| PUT | `/admin/sumber/{sumber_id}` | admin.py | ubah sumber |
| GET | `/admin/laporan` | admin.py | laporan |
| GET | `/admin/pengaturan` | admin.py | pengaturan |
| PUT | `/admin/pengaturan` | admin.py | ubah pengaturan |
| POST | `/admin/validasi-ai/jalankan` | admin.py | validasi ai sekarang |
| POST | `/admin/sumber/{sumber_id}/pantau` | admin.py | pantau |
| POST | `/auth/kode/periksa` | akses.py | periksa |
| POST | `/auth/undangan/daftar` | akses.py | terima baru |
| POST | `/auth/undangan/terima` | akses.py | terima masuk |
| POST | `/auth/lupa-sandi` | akses.py | lupa sandi |
| POST | `/auth/lupa-sandi/kode` | akses.py | tukar kode |
| POST | `/auth/atur-ulang-sandi` | akses.py | atur ulang |
| GET | `/admin/instansi` | akses.py | kelola instansi |
| POST | `/admin/instansi/undangan` | akses.py | undang |
| POST | `/admin/instansi/admin/{pengguna_id}/cabut` | akses.py | cabut admin |
| GET | `/admin/lupa-sandi` | akses.py | daftar lupa sandi |
| POST | `/admin/lupa-sandi/{kode_id}/terbitkan` | akses.py | terbitkan |
| DELETE | `/admin/kode-akses/{kode_id}` | akses.py | cabut |
| POST | `/beasiswa/{beasiswa_id}/interaksi` | aktivitas.py | interaksi |
| DELETE | `/beasiswa/{beasiswa_id}/interaksi/simpan` | aktivitas.py | batal simpan |
| DELETE | `/beasiswa/{beasiswa_id}/interaksi/lewati` | aktivitas.py | urungkan lewati |
| DELETE | `/me/lewati` | aktivitas.py | batal lewati |
| GET | `/me/tersimpan` | aktivitas.py | tersimpan |
| GET | `/me/checklist` | aktivitas.py | checklist |
| PUT | `/me/checklist/{berkas_wajib_id}` | aktivitas.py | centang |
| GET | `/me/kalender` | aktivitas.py | kalender |
| POST | `/me/tugas` | aktivitas.py | tambah tugas |
| PUT | `/me/tugas/{tugas_id}` | aktivitas.py | ubah tugas |
| DELETE | `/me/tugas/{tugas_id}` | aktivitas.py | hapus tugas |
| GET | `/notifikasi` | aktivitas.py | notifikasi |
| PUT | `/notifikasi/baca-semua` | aktivitas.py | baca semua |
| PUT | `/notifikasi/{notifikasi_id}/baca` | aktivitas.py | baca |
| POST | `/auth/register` | auth.py | daftar |
| POST | `/auth/login` | auth.py | masuk |
| POST | `/auth/refresh` | auth.py | segarkan |
| POST | `/auth/logout` | auth.py | keluar |
| POST | `/auth/ganti-kata-sandi` | auth.py | ganti kata sandi |
| POST | `/auth/ganti-email` | auth.py | ganti email |
| POST | `/auth/verifikasi` | auth.py | minta verifikasi |
| GET | `/auth/verifikasi/{verifikasi_id}` | auth.py | keadaan verifikasi |
| POST | `/auth/verifikasi/{verifikasi_id}/kode` | auth.py | konfirmasi kode |
| POST | `/auth/verifikasi-email` | auth.py | verifikasi email |
| POST | `/auth/tautan/periksa` | auth.py | periksa tautan |
| POST | `/auth/tautan/putuskan` | auth.py | putuskan tautan |
| GET | `/beasiswa` | beasiswa.py | daftar |
| GET | `/beasiswa/sinkron` | beasiswa.py | Dengan ETag: perangkat yang datanya masih sama menerima 304 tanpa mengunduh ulang seluruh paket. |
| GET | `/beasiswa/negara` | beasiswa.py | negara tersedia |
| GET | `/beasiswa/provinsi` | beasiswa.py | provinsi tersedia |
| GET | `/beasiswa/{beasiswa_id}` | beasiswa.py | detail |
| GET | `/chat/status` | chat.py | status |
| POST | `/chat` | chat.py | kirim |
| POST | `/chat/stream` | chat.py | Peristiwa: `token` ({t}), `selesai` (ChatOut), atau `galat` ({pesan}). Klien yang memutus koneksi membatalkan ... |
| GET | `/chat/riwayat` | chat.py | riwayat |
| GET | `/chat/sesi` | chat.py | daftar sesi |
| POST | `/chat/sesi` | chat.py | buat sesi |
| PATCH | `/chat/sesi/{sesi_id}` | chat.py | ubah sesi |
| DELETE | `/chat/sesi/{sesi_id}` | chat.py | hapus sesi |
| GET | `/chat/saran` | chat.py | saran |
| GET | `/chat/statistik` | chat.py | statistik |
| GET | `/chat/ekspor` | chat.py | ekspor |
| POST | `/chat/catat-lokal` | chat.py | Percakapan yang dijawab model di ponsel disalin ke riwayat server (aman diulang: butir yang sama dilewati) ... |
| POST | `/chat/impor` | chat.py | impor |
| DELETE | `/chat/riwayat/{percakapan_id}` | chat.py | hapus satu |
| DELETE | `/chat/riwayat` | chat.py | hapus |
| POST | `/me/dokumen` | dokumen.py | unggah |
| GET | `/me/dokumen/penyimpanan` | dokumen.py | penyimpanan |
| POST | `/me/dokumen/penyimpanan/bersihkan` | dokumen.py | bersihkan |
| GET | `/me/dokumen` | dokumen.py | daftar |
| GET | `/me/dokumen/{dokumen_id}` | dokumen.py | detail |
| GET | `/me/dokumen/{dokumen_id}/berkas` | dokumen.py | berkas asli |
| PUT | `/me/dokumen/{dokumen_id}/hasil-baca` | dokumen.py | koreksi |
| POST | `/me/dokumen/{dokumen_id}/baca-ulang` | dokumen.py | baca ulang |
| POST | `/me/dokumen/{dokumen_id}/terapkan-ke-profil` | dokumen.py | terapkan |
| DELETE | `/me/dokumen/{dokumen_id}` | dokumen.py | hapus |
| GET | `/me/dosen` | dosen.py | ambil |
| PUT | `/me/dosen` | dosen.py | simpan |
| POST | `/me/dosen/publikasi` | dosen.py | segarkan publikasi |
| GET | `/auth/dua-langkah/status` | dua_langkah.py | status |
| POST | `/auth/dua-langkah/mulai` | dua_langkah.py | mulai |
| POST | `/auth/dua-langkah/aktifkan` | dua_langkah.py | aktifkan |
| POST | `/auth/dua-langkah/verifikasi` | dua_langkah.py | verifikasi |
| GET | `/health` | health.py | hidup |
| GET | `/health/siap` | health.py | siap |
| POST | `/instansi/pengajuan` | instansi.py | ajukan |
| GET | `/instansi/pengajuan/saya` | instansi.py | milik saya |
| GET | `/admin/pengajuan-peran` | instansi.py | daftar |
| POST | `/admin/pengajuan-peran/{pengajuan_id}/putuskan` | instansi.py | putuskan |
| GET | `/instansi/ringkasan` | instansi.py | ringkasan |
| GET | `/instansi/dosen` | instansi.py | daftar dosen |
| GET | `/instansi/dosen/templat` | instansi.py | templat |
| GET | `/instansi/dosen/ekspor` | instansi.py | ekspor |
| POST | `/instansi/dosen` | instansi.py | tambah dosen |
| PUT | `/instansi/dosen/{dosen_id}` | instansi.py | ubah dosen |
| POST | `/instansi/dosen/unggah` | instansi.py | unggah dosen |
| DELETE | `/instansi/dosen/{dosen_id}` | instansi.py | hapus dosen |
| GET | `/me` | me.py | akun |
| PUT | `/me/profil` | me.py | ubah profil |
| PUT | `/me/preferensi-notifikasi` | me.py | ubah preferensi |
| POST | `/me/foto` | me.py | pasang foto |
| GET | `/me/foto` | me.py | ambil foto |
| DELETE | `/me/foto` | me.py | hapus foto |
| GET | `/me/ekspor` | me.py | ekspor |
| DELETE | `/me` | me.py | hapus |
| POST | `/me/hapus` | me.py | hapus terverifikasi |
| GET | `/me/memori/statistik` | memori.py | statistik |
| PUT | `/me/memori/pengaturan` | memori.py | atur |
| GET | `/me/memori` | memori.py | daftar |
| POST | `/me/memori` | memori.py | tambah |
| PATCH | `/me/memori/{memori_id}` | memori.py | ubah |
| DELETE | `/me/memori/{memori_id}` | memori.py | hapus |
| DELETE | `/me/memori` | memori.py | hapus semua |
| GET | `/pengelola/laporan` | pengelola.py | daftar |
| POST | `/pengelola/laporan/periksa` | pengelola.py | periksa |
| POST | `/pengelola/laporan` | pengelola.py | simpan |
| DELETE | `/pengelola/laporan/{laporan_id}` | pengelola.py | hapus |
| GET | `/publik/beasiswa` | publik.py | daftar |
| GET | `/publik/ringkasan` | publik.py | ringkasan |
| GET | `/publik/beasiswa/{beasiswa_id}` | publik.py | detail |
| GET | `/publik/konten` | publik.py | konten |
| GET | `/publik/laporan` | publik.py | laporan |
| GET | `/referensi/wilayah` | referensi.py | Tanpa autentikasi (data tetap). Kota diisi bebas oleh pengguna; provinsi hanya berlaku bila negara Indonesia. |
| GET | `/rekomendasi` | rekomendasi.py | daftar |
| GET | `/rekomendasi/ringkasan` | rekomendasi.py | ringkasan |
| POST | `/rekomendasi/hitung-ulang` | rekomendasi.py | hitung ulang |

## Tabel basis data (23)

| Tabel | Model | Kolom |
| --- | --- | --- |
| `pengguna` | Pengguna | email, email_sidik, kata_sandi, peran, instansi_id, nama, tanggal_lahir, kota_domisili, negara_domisili, provinsi_domisili, kampus, jenis_kampus, program_studi, jenjang, semester, ipk, ips_terakhir, minat, penghasilan_orang_tua, skor_bahasa, kewarganegaraan, kondisi_khusus, catatan_tambahan, profil_lanjutan, versi_token, totp_rahasia, totp_aktif, totp_langkah_terakhir, memori_aktif, preferensi_notifikasi, foto_pada, email_terverifikasi_pada |
| `dokumen_pengguna` | DokumenPengguna | pengguna_id, jenis, nama_berkas, lokasi_penyimpanan, hasil_baca, status_baca, tanggal_unggah, asal, terakhir_dipakai |
| `sumber` | Sumber | nama, url, jenis, negara, jadwal, status_terakhir, aktif, gagal_beruntun, dipantau_pada, coba_lagi_pada |
| `beasiswa` | Beasiswa | sumber_id, nama, penyelenggara, negara, jenjang, manfaat, rincian, tenggat, tautan_resmi, situs_penyelenggara, tanggal_diperiksa, status, alasan_ditandai, sidik_isi, divalidasi_ai_pada |
| `persyaratan` | Persyaratan | beasiswa_id, jenis, nilai_batas, dapat_dikejar |
| `berkas_wajib` | BerkasWajib | beasiswa_id, nama_berkas |
| `checklist_pengguna` | ChecklistPengguna | pengguna_id, berkas_wajib_id, selesai |
| `rekomendasi` | Rekomendasi | pengguna_id, beasiswa_id, skor, skor_kelayakan, skor_kemiripan, kategori, alasan, catatan_kekurangan, versi_model |
| `interaksi` | Interaksi | pengguna_id, beasiswa_id, aksi, status_rencana, waktu |
| `notifikasi` | Notifikasi | pengguna_id, beasiswa_id, jenis, kanal, tanggal_acuan, waktu_kirim, dibaca |
| `sesi_chat` | SesiChat | pengguna_id, judul, judul_otomatis, klien_id |
| `percakapan` | Percakapan | pengguna_id, sesi_id, pesan, jawaban, rujukan_beasiswa_id, waktu |
| `memori_pengguna` | MemoriPengguna | pengguna_id, jenis, isi, sumber, aktif, terakhir_dipakai |
| `tugas_pribadi` | TugasPribadi | pengguna_id, judul, tanggal, selesai |
| `perangkat_push` | PerangkatPush | pengguna_id, token, platform, aktif |
| `pengaturan` | Pengaturan | kunci, nilai, diubah_pada |
| `instansi` | Instansi | nama, jenis, domain_surel, status |
| `profil_dosen` | ProfilDosen | pengguna_id, jenis_identitas, nomor_identitas, nomor_sidik, jabatan_fungsional, pendidikan_terakhir, bidang_ilmu, minat_riset, jenjang_target, orcid, asal, tanggal_lahir, status_kepegawaian, jenis_kampus, ipk_terakhir, skor_bahasa, tujuan_studi, negara_tujuan, tahun_mulai_mengabdi, tautan_scopus, tautan_scholar, tautan_sinta, openalex_id, publikasi, publikasi_diperbarui |
| `dosen_instansi` | DosenInstansi | instansi_id, nama, email, jenis_identitas, nomor_identitas, nomor_sidik, program_studi, jabatan_fungsional, pendidikan_terakhir, bidang_ilmu, minat_riset, jenjang_target, diunggah_oleh |
| `pengajuan_peran` | PengajuanPeran | pengguna_id, instansi_id, peran_diminta, status, alasan, diputuskan_oleh, diputuskan_pada, catatan_keputusan |
| `verifikasi` | Verifikasi | pengguna_id, tujuan, email, kode_sidik, tautan_sidik, percobaan, kedaluwarsa_pada, disetujui_pada, ditolak_pada, dipakai_pada |
| `kode_akses` | KodeAkses | jenis, email, email_sidik, kode_sidik, pendek_sidik, pendek_sampai, percobaan, instansi_id, pengguna_id, dibuat_oleh, kedaluwarsa_pada, dipakai_pada, dicabut_pada |
| `log_audit` | LogAudit | pelaku_id, aksi, sasaran, sasaran_id, instansi_id, rincian, dibuat_pada |

## Tugas terjadwal

| Fungsi | Jenis | Waktu |
| --- | --- | --- |
| `_tugas_validasi` | interval | minutes=10 |
| `_tugas_rincian` | interval | minutes=10 |
| `_tugas_pantau` | cron | hour="0-6", minute="*/20" |
| `_tugas_telusur` | cron | hour="1-6", minute=10 |
| `_tugas_kedaluwarsa` | cron | hour=0, minute=10 |
| `_tugas_pengingat` | cron | hour=7, minute=5 |

## Layanan backend, `apps/backend/app/services`

| Berkas | Isi |
| --- | --- |
| admin.py | Layanan panel admin: antrean validasi, terbit atau tolak, input manual, sumber, laporan (FR-SM-05 sampai 07). |
| akses.py | Kode akses sekali pakai: undangan admin instansi dan atur ulang kata sandi. |
| aktivitas.py | Interaksi, beasiswa tersimpan, checklist berkas, kalender, tugas pribadi, dan notifikasi tenggat (FR-SM-08 sampai 11). |
| auth.py |  |
| beasiswa.py |  |
| berkas_tabel.py | Pembaca dan penulis tabel sederhana: CSV dan XLSX lembar pertama, hanya dengan pustaka bawaan Python. |
| cari_chat.py | Memilih beasiswa yang relevan dengan pertanyaan Asisten. Murni dan tanpa basis data. |
| chat.py | Chatbot beasiswa. Jawaban hanya boleh bersumber dari data di basis data (profil dan beasiswa terbit). |
| dokumen.py | Dokumen pengguna: simpan berkas, ekstrak teks, baca isi (aturan dahulu, AI bila tersedia), koreksi (FR-SM-05, 06). |
| dosen.py | Profil dosen milik pengguna berperan dosen. Isian dosen sendiri; ringkasan publikasi dari OpenAlex atas permintaannya. |
| dosen_instansi.py | Data dosen milik admin instansi: unggah massal CSV atau XLSX, daftar, hapus, dan ringkasan. |
| dua_langkah.py | Verifikasi dua langkah (TOTP) untuk admin sistem. |
| foto.py | Foto profil: diperiksa, dipotong persegi, dikodekan ulang, lalu disimpan terenkripsi di server SMART. |
| instansi.py | Pengajuan peran admin instansi dan keputusannya oleh admin sistem. |
| internet.py | Mengambil teks laman resmi beasiswa (alat internet untuk chatbot server). |
| kartu.py | Ringkasan kelayakan untuk kartu beasiswa: skor kelayakan (persen) dan jumlah syarat terpenuhi. |
| laman.py | Pengambilan laman publik secara aman untuk pemantau dan validasi AI. |
| laporan_portal.py | Laporan studi doktoral yang diunggah pengelola portal sebagai Excel atau CSV. |
| llm.py | Klien layanan AI (endpoint OpenAI-compatible). Dipakai hanya untuk membaca dokumen dan menjawab chatbot. |
| memori.py | Memori pengguna: fakta yang dipelajari dari dokumen (CV, sertifikat, penghargaan) dan percakapan. |
| normalisasi.py | Merapikan nama beasiswa dan penyelenggara agar tampilan seragam (aturan sama dipakai saat ingest dan skrip perapian). |
| pemantau_ai.py | Pemantauan sumber dan validasi beasiswa oleh AI. |
| pembersihan.py | Pembersihan otomatis berkas dan memori yang tidak terpakai, per pengguna. |
| perawatan.py | Perawatan data beasiswa dan sumber yang dijalankan penjadwal atau skrip: menandai beasiswa lewat tenggat sebagai kedaluwarsa, mencatat kegagalan ... |
| privasi.py | Penyamaran data pribadi sebelum teks dokumen dikirim ke layanan AI eksternal. |
| profil.py |  |
| publikasi.py | Ringkasan publikasi dosen dari OpenAlex, katalog karya ilmiah terbuka (https://openalex.org). |
| rekomendasi.py | Layanan rekomendasi: menyusun masukan dari basis data, memanggil mesin, menyimpan hasil per pengguna. |
| rincian.py | Rincian lengkap beasiswa dari laman resminya: manfaat, syarat, berkas, cara mendaftar, jadwal, kuota, dan kontak. |
| surel.py | Email dari SMART: undangan, kode kata sandi, hasil pengajuan, kabar perubahan akun, dan pengingat tenggat. |
| telusur_portal.py | Penelusuran portal informasi beasiswa: harian oleh penjadwal atau lewat scripts/temukan_dari_portal.py. |
| temuan_portal.py | Menemukan beasiswa baru lewat portal informasi, tetapi membaca datanya dari laman resmi penyelenggara. |
| urai.py | Pengurai laman beasiswa berbasis aturan, tanpa AI. |
| validasi_aturan.py | Memvalidasi laman beasiswa tanpa AI, untuk kasus yang tidak meragukan. |
| verifikasi.py | Verifikasi lewat email untuk perubahan akun yang peka: ganti kata sandi, ganti email, hapus akun, dan email akun baru. |

## Mesin rekomendasi, `apps/backend/app/rekomendasi`

| Berkas | Isi |
| --- | --- |
| embedding.py | Lapis kedua: kemiripan teks profil dan beasiswa. |
| ganda.py | Aturan mengenali program beasiswa yang tercatat lebih dari sekali. Murni, tanpa basis data. |
| kelayakan.py | Lapis pertama mesin rekomendasi: memeriksa tiap syarat beasiswa terhadap profil. |
| konfigurasi.py | Batas toleransi dan bobot skor. Dibaca dari satu tempat agar mudah ditinjau ulang (aturan kelayakan 26 Oktober 2026). |
| lokasi.py | Provinsi kantor penyelenggara beasiswa dalam negeri, untuk titik pada bola dunia di Jelajah. |
| mesin.py | Menggabungkan kelayakan dan kemiripan menjadi daftar rekomendasi terurut. Murni, tanpa basis data. |
| peluang.py | Estimasi peluang diterima (persen), dihitung dari tiga hal yang bisa dijelaskan: |
| penyelenggara.py | Mengenali negara tujuan dan situs penyelenggara sebuah beasiswa. Murni dan tanpa basis data. |
| peringkat.py | Lapisan ketiga: pemeringkatan belajar-mesin (LightGBM LambdaRank) dengan penjelasan SHAP. |
| sasaran.py | Aturan sasaran program saat beasiswa masuk: program yang jelas khusus warga negara atau kelompok lain (bukan WNI) dan nama program yang terlalu umum. ... |
| statistik.py | Data seleksi beasiswa yang dipublikasikan (kuota, pendaftar, penerima) beserta sumbernya. |
| tautan.py | Menilai apakah sebuah alamat mengarah langsung ke satu beasiswa, bukan ke beranda, laman daftar, atau portal. |
| wilayah.py | Data referensi wilayah (negara dan provinsi Indonesia) dan pemeriksaan syarat domisili. |

## Inti backend, `apps/backend/app/core`

| Berkas | Isi |
| --- | --- |
| config.py |  |
| enkripsi.py | Enkripsi data pengguna saat disimpan di server dengan AES-256-GCM. |
| errors.py | Galat domain dan pemetaannya ke respons HTTP baku: {success: false, error: {code, message}}. |
| kolom.py | Kolom rahasia: nilai dienkripsi sebelum masuk basis data dan dibuka saat dibaca aplikasi. |
| ratelimit.py | Pembatas percobaan login per kunci (email). Disimpan di memori proses (satu pekerja). |
| safety.py | Pengaman operasi yang menghapus data. |
| security.py | Hash kata sandi (Argon2) dan token JWT (akses dan penyegar). |
| terowongan.py | Terowongan terenkripsi tingkat aplikasi, di atas TLS. |
| totp.py | Kata sandi sekali pakai berbasis waktu (TOTP, RFC 6238) untuk verifikasi dua langkah admin. |

## Skrip backend, `apps/backend/scripts`

| Berkas | Isi |
| --- | --- |
| cadangan.py | Cadangan harian seluruh tabel basis data dan berkas unggahan, dengan uji buka dan pemangkasan otomatis. |
| cakupan_statistik.py | Seberapa banyak beasiswa terbit yang punya data seleksi terdokumentasi, dan tingkat persaingan sisanya (hanya baca). |
| cleanup.py | Mengosongkan semua tabel SMART. HANYA untuk basis data dev atau uji. |
| daftar_sumber.py | Daftar sumber pemantauan beserta status (hanya baca). Jalankan di server: python -m scripts.daftar_sumber |
| ekspor_lokal.py | Ekspor data dan kasus uji untuk mesin luring di perangkat (mobile): tabel wilayah dan berkas emas hasil perhitungan server. |
| enkripsi_data.py | Mengenkripsi nilai lama yang masih polos pada semua kolom Rahasia, dan mengisi sidik email serta nomor identitas. |
| evaluasi_peringkat.py | Mengevaluasi pemeringkat LightGBM terhadap urutan skor gabungan pada pengguna yang TIDAK dipakai melatih. |
| gold_set.py | Gold set: 20 profil mahasiswa rekaan yang beragam, dan lima saran teratas mesin untuk tiap profil (hanya baca). |
| impor_kurasi.py | Menambahkan beasiswa hasil kurasi tim dari scripts/data/kurasi.tsv. |
| inventaris_beasiswa.py | Daftar beasiswa di basis data menurut status, negara, dan penyelenggara (hanya baca). Dipakai untuk riset data seleksi. |
| isi_rincian.py | Mengisi atau memeriksa ulang rincian beasiswa terbit dari laman resminya. Pakai: python -m scripts.isi_rincian [--batas N] [--ai] [--id UUID] ... |
| isi_syarat_jenjang.py | Mengisi syarat jenjang dari kolom jenjang pada beasiswa yang belum punya syarat jenjang. Aman diulang. |
| klasifikasi_negara.py | Memperbaiki kolom negara dan mengisi situs penyelenggara (untuk logo) pada beasiswa yang sudah tersimpan. |
| latih_peringkat.py | Melatih model pemeringkat LightGBM dan menyimpannya ke model_peringkat_path (default data/model/peringkat.lgb). |
| lengkapi_kosong.py | Melengkapi jenjang dan tenggat yang kosong pada beasiswa terbit. Hanya mengisi kolom yang kosong, tidak menimpa isian. |
| normalisasi_nama.py | Menyeragamkan nama beasiswa dan penyelenggara yang sudah tersimpan (aturan sama dengan ingest). |
| pantau_sekarang.py | Memantau sumber otomatis sekarang. Tanpa argumen: hanya sumber yang belum pernah dipantau. Dengan --semua: semuanya. |
| perbaiki_tautan.py | Menerapkan hasil pemeriksaan tautan beasiswa terbit supaya setiap beasiswa membuka lamannya sendiri. |
| periksa_robots.py | Memeriksa dari server sumber daftar riset yang masuk nonaktif karena robots.txt belum terbaca dari lingkungan pengembang, lalu (dengan --terapkan) ... |
| rapikan_penyelenggara.py | Menyeragamkan penulisan penyelenggara yang sama. Pemakaian: uv run python -m scripts.rapikan_penyelenggara [--terapkan] Tanpa --terapkan hanya ... |
| rapikan_terbit.py | Merapikan beasiswa terbit hasil validasi AI dengan aturan yang dapat diulang (tanpa memanggil AI). |
| saring_sasaran.py | Menandai beasiswa yang sudah tersimpan tetapi khusus warga negara atau kelompok lain (bukan WNI), atau bernama terlalu umum, dengan aturan yang sama ... |
| seed_demo.py | Data DEMONSTRASI untuk presentasi dan uji manual. Bukan data beasiswa nyata. |
| seed_sumber.py | Mengisi tabel sumber dengan laman awal beasiswa. Aman diulang (upsert berdasarkan url, tidak menghapus apa pun). |
| simulasi_pengguna.py | Membuat pengguna SIMULASI beserta interaksinya untuk melatih pemeringkat LightGBM, atau menghapusnya. |
| simulasi_profil.py | Menguji algoritma dengan beberapa profil sintetis terhadap beasiswa terbit sebenarnya (hanya baca, tidak menulis). |
| tandai_kedaluwarsa.py | Menandai beasiswa terbit yang tenggatnya sudah lewat sebagai kedaluwarsa (tugas yang sama dijalankan penjadwal setiap pukul 00.10 WIB bila ... |
| temukan_dari_portal.py | Menemukan beasiswa baru lewat peta situs portal informasi, lalu membaca laman resminya tanpa AI (lihat temuan_portal). |
| uji_80_skenario.py | Uji 80 skenario pada lapisan layanan backend untuk semua fitur, tanpa menyimpan data apa pun. |
| uji_e2e.py | Uji end-to-end terhadap API yang sedang berjalan (lokal atau online lewat proksi web). Menulis laporan JSON. |
| ukur_latensi.py | Mengukur waktu bagian-bagian jalur Beranda untuk satu pengguna (hanya baca, kecuali hitung ulang yang memang terjadi saat hasil usang). Jalankan di ... |
| ukur_skala.py | Mengukur waktu mesin rekomendasi dan pencegah program ganda pada data tiruan berukuran besar (5.000 dan 20.000 beasiswa). |
| validasi_semua.py | Menjalankan validasi AI untuk seluruh beasiswa yang menunggu (membuka ulang yang pernah gagal sementara). |

## Halaman web (45)

| Alamat | Kelompok | Berkas |
| --- | --- | --- |
| `/admin/akun` | app | src/app/(app)/admin/akun/page.tsx |
| `/admin/antrean/[id]` | app | src/app/(app)/admin/antrean/[id]/page.tsx |
| `/admin/antrean/baru` | app | src/app/(app)/admin/antrean/baru/page.tsx |
| `/admin/antrean` | app | src/app/(app)/admin/antrean/page.tsx |
| `/admin/instansi` | app | src/app/(app)/admin/instansi/page.tsx |
| `/admin/laporan` | app | src/app/(app)/admin/laporan/page.tsx |
| `/admin` | app | src/app/(app)/admin/page.tsx |
| `/admin/pengajuan` | app | src/app/(app)/admin/pengajuan/page.tsx |
| `/admin/sumber/[id]` | app | src/app/(app)/admin/sumber/[id]/page.tsx |
| `/admin/sumber/baru` | app | src/app/(app)/admin/sumber/baru/page.tsx |
| `/admin/sumber` | app | src/app/(app)/admin/sumber/page.tsx |
| `/beasiswa/[id]` | app | src/app/(app)/beasiswa/[id]/page.tsx |
| `/chat` | app | src/app/(app)/chat/page.tsx |
| `/dokumen` | app | src/app/(app)/dokumen/page.tsx |
| `/dosen` | app | src/app/(app)/dosen/page.tsx |
| `/dosen/profil` | app | src/app/(app)/dosen/profil/page.tsx |
| `/instansi/ajukan` | app | src/app/(app)/instansi/ajukan/page.tsx |
| `/instansi/dosen` | app | src/app/(app)/instansi/dosen/page.tsx |
| `/instansi` | app | src/app/(app)/instansi/page.tsx |
| `/instansi/unggah` | app | src/app/(app)/instansi/unggah/page.tsx |
| `/jelajah` | app | src/app/(app)/jelajah/page.tsx |
| `/kalender` | app | src/app/(app)/kalender/page.tsx |
| `/memori` | app | src/app/(app)/memori/page.tsx |
| `/notifikasi` | app | src/app/(app)/notifikasi/page.tsx |
| `/` | app | src/app/(app)/page.tsx |
| `/pengaturan` | app | src/app/(app)/pengaturan/page.tsx |
| `/privasi` | app | src/app/(app)/privasi/page.tsx |
| `/profil` | app | src/app/(app)/profil/page.tsx |
| `/rekomendasi` | app | src/app/(app)/rekomendasi/page.tsx |
| `/tersimpan` | app | src/app/(app)/tersimpan/page.tsx |
| `/daftar` | auth | src/app/(auth)/daftar/page.tsx |
| `/kode` | auth | src/app/(auth)/kode/page.tsx |
| `/lupa-sandi` | auth | src/app/(auth)/lupa-sandi/page.tsx |
| `/masuk` | auth | src/app/(auth)/masuk/page.tsx |
| `/verifikasi` | auth | src/app/(auth)/verifikasi/page.tsx |
| `/beasiswa-doktoral/[id]` | publik | src/app/(publik)/beasiswa-doktoral/[id]/page.tsx |
| `/beasiswa-doktoral` | publik | src/app/(publik)/beasiswa-doktoral/page.tsx |
| `/info` | publik | src/app/(publik)/info/page.tsx |
| `/kegiatan` | publik | src/app/(publik)/kegiatan/page.tsx |
| `/kemitraan` | publik | src/app/(publik)/kemitraan/page.tsx |
| `/panduan` | publik | src/app/(publik)/panduan/page.tsx |
| `/pemetaan` | publik | src/app/(publik)/pemetaan/page.tsx |
| `/statistik` | publik | src/app/(publik)/statistik/page.tsx |
| `/unggah-laporan` | publik | src/app/(publik)/unggah-laporan/page.tsx |
| `/api/surel` | umum | src/app/api/surel/route.ts |

## Komponen web

| Berkas | Isi |
| --- | --- |
| AjakanEmail.tsx | Membuktikan email akun, lalu menyegarkan data akun. Dipakai ajakan di Beranda dan sakelar pengingat email. |
| AppShell.tsx | Pintasan ganti tema di kepala halaman (berlaku juga untuk admin); pilihan lengkap ada di Pengaturan. |
| BannerPerbarui.tsx | Spanduk di atas isi semua halaman: tampil saat rekomendasi dihitung ulang setelah profil berubah, lalu centang singkat. |
| BantuanAdmin.tsx | Kotak "Cara memakai" yang dapat dilipat, dipakai di tiap halaman admin supaya jelas urutan kerjanya. |
| BarisBeasiswa.tsx | Baris ringkas beasiswa: gambar berinisial, nama, penyelenggara, sisa hari, dan jumlah syarat terpenuhi. |
| Bendera.tsx | Bendera negara; bila tidak ada atau gagal dimuat (misalnya luring), dua huruf nama negara. |
| BerandaBeasiswa.tsx | Isi beranda yang sama untuk mahasiswa dan dosen: pemandangan dengan jumlah beasiswa per kategori, pintasan, kelengkapan profil, pilihan utama, ... |
| BolaDunia.tsx | Bola berputar pelan sampai disentuh, paling lama sekian milidetik. |
| DaftarChecklist.tsx |  |
| DuaLangkah.tsx | Kolom kode enam digit beserta tombol kirim. |
| FormAkses.tsx | Kode 6 angka dulu. Bila benar, barulah kolom kata sandi baru muncul. Tautan di email melewati langkah kode ini. |
| FormDaftar.tsx | Verifikasi hanya disarankan. Bila kodenya gagal dikirim, pendaftar langsung masuk dan diingatkan di Beranda. const v2 = await mintaVerifikasi({ ... |
| FormDosen.tsx | Tambah atau perbaiki satu dosen tanpa menyiapkan berkas. |
| FormMasuk.tsx |  |
| FormProfilDosen.tsx | Profil dapat berubah saat formulir terbuka, misalnya IPK terisi dari dokumen: isian yang belum disentuh mengikuti data terbaru agar tidak tertimpa ... |
| FormSumber.tsx |  |
| FormTautan.tsx | Persetujuan dari tautan email. Membuka halaman ini belum menyetujui apa pun; keputusannya selalu satu tekan tombol. |
| FotoProfil.tsx | Foto milik akun yang masuk. Salinannya di peramban tersegel, jadi tetap tampil saat luring. |
| Gambar.tsx | Logo penyelenggara; [cadangan] tampil selama memuat, dan seterusnya bila logo tidak ada atau hanya gambar bawaan kecil. |
| GelembungChat.tsx | eslint-disable-next-line @next/next/no-img-element <img src="/nyala.svg" alt="" className="mt-5 h-8 w-8 shrink-0" /> )} <div className={cx("flex ... |
| Gerbang.tsx |  |
| Ilustrasi.tsx | Ilustrasi bergerak SMART, sebangun dengan logo Toga Lipat dan sama dengan versi mobile: JamPasir (memuat satu halaman penuh), Gulungan (notifikasi ... |
| Instansi.tsx |  |
| IsianBeasiswa.tsx | Isian data beasiswa untuk admin, dipakai saat memeriksa hasil pemantauan dan saat menambah sendiri. |
| IsianDomisili.tsx | Negara, provinsi (hanya Indonesia), dan kota. Dipakai profil mahasiswa dan data diri dosen. |
| KalenderBulan.tsx |  |
| KartuBeasiswa.tsx | Berapa butir alasan dan "yang masih kurang" yang tampil di varian ringkas; sisanya ada di halaman detail. |
| KartuDataDiri.tsx | Data diri dosen. Kolomnya sama dengan profil mahasiswa dan dipakai untuk syarat kewarganegaraan, domisili, dan kampus. |
| KartuPublikasi.tsx | Ringkasan publikasi dari OpenAlex beserta tombol untuk mengambilnya. Tautan Scopus, Scholar, dan SINTA hanya ditampilkan. |
| KeamananAkun.tsx | Kartu dengan satu tombol. Formulirnya baru terbuka di lembar sesudah pemilik akun terbukti. |
| KelolaAkses.tsx | Kode hanya tampil sekali. Bila emailnya tidak terkirim otomatis, jalan mengirimnya harus langsung terlihat. |
| KepalaSenja.tsx | Kepala layar utama: laut senja, Nyala, judul, dan angka penting. Sama dengan KepalaPemandangan di aplikasi HP. |
| KolomUnggah.tsx | Validasi di sisi klien; server tetap memeriksa ulang. Mengembalikan pesan galat atau null. |
| KoreksiHasilBaca.tsx |  |
| KotakKode.tsx | Isian kode 6 angka. Yang terlihat enam kotak, tetapi masukannya tetap satu, jadi tempel, isi otomatis dari pesan, dan pembaca layar bekerja seperti ... |
| LayarPembuka.tsx | Animasi pembuka web: Nyala naik, huruf "smart" muncul satu per satu, lalu jejak cahaya. Murni CSS, tidak menahan klik, tampil sekali per sesi ... |
| Lembar.tsx | Dialog bersama: lembar dari bawah di HP, kartu di tengah di layar lebar. Memakai <dialog> bawaan peramban, jadi fokus terkunci di dalamnya, Esc ... |
| LembarVerifikasi.tsx | Yang terjadi sesudah pemilik akun terbukti: langsung dikerjakan, atau formulir perubahannya dibuka di lembar yang sama. `formulir` menerima null bila ... |
| LembarYakin.tsx | Bila diisi, lembar meminta satu isian (misalnya nama baru) dan meneruskannya ke `jalankan`. |
| Nyala.tsx | Nyala sebagai SVG hidup: mata, mulut, dan kacamata berganti lewat transisi CSS (globals.css, awalan `ny-`). Saat mimiknya berganti ia melompat kecil, ... |
| PaletCari.tsx | Pencarian tanpa meninggalkan halaman: hasil muncul sambil mengetik, bisa dipilih dengan papan ketik. |
| PanduanKartu.tsx | Panduan sekali tampil untuk tumpukan kartu; bisa dibuka lagi lewat Cara memilih. |
| PanelAuth.tsx | Mengganti judul layar saat langkahnya berubah, misalnya sesudah akun jadi. |
| PemandanganLaut.tsx | Gelombang yang berulang mulus: lebarnya dua kali wadah, jadi pergeserannya tidak pernah memperlihatkan tepi. |
| PeragaManfaat.tsx | Tiga peragaan manfaat. Berganti sendiri sampai adegan terakhir lalu berhenti; pengguna bisa memilih lewat titik. |
| PitaSinkron.tsx | Satu baris di atas isi halaman: hanya muncul saat sambungan atau data perlu diketahui pengguna. |
| PitaTenggat.tsx | Nada pita tenggat: dekat bila sisa tujuh hari atau kurang, lewat bila tanggal sudah lewat. |
| Portal.tsx | Tumpukan buku bertoga, unsur utama rancangan pengelola. |
| PratinjauLampiran.tsx | Lampiran yang tertanam di gelembung pesan pengguna. Diklik membuka pratinjau: teks yang dibaca asisten dan tombol membuka berkas asli dari server. ... |
| ProfilLanjutan.tsx |  |
| Providers.tsx | Saat luring klien API sendiri yang memutuskan memakai salinan, jadi kueri tidak boleh ditahan. networkMode: "always", retry: (n, e) => !(e instanceof ... |
| RincianResmi.tsx | Syarat dikelompokkan menurut pengantar aslinya, misalnya "Pelamar tidak dapat mendaftar bila". |
| Skor.tsx | Penilaian beasiswa terhadap profil untuk kartu. Skor kelayakan = seberapa banyak syarat terukur terpenuhi, bukan peluang diterima. |
| state.tsx | Skeleton berbentuk kartu: status dibacakan sekali, bentuknya menahan tata letak agar tidak melompat. |
| SumberJawaban.tsx | Satu-satunya tempat sumber jawaban: asal jawaban dan tombol berisi daftar beasiswa yang dipakai. |
| TeksMarkdown.tsx | Jawaban AI ditampilkan sebagai teks beraturan (judul, tebal, miring, daftar, tabel, kutipan, kode, tautan), bukan teks mentah. HTML mentah tidak ... |
| Tema.tsx | Tema yang sedang terpasang dibaca dari atribut data-theme pada elemen html. function langgananTerpakai(cb: () => void) { const mo = new ... |
| TumpukanKartu.tsx | Geseran sejauh ini dianggap keputusan. |
| ui.tsx | true: wajib untuk rekomendasi; false: opsional; tanpa nilai: tanpa penanda. |
| UnggahLaporan.tsx |  |

## Pustaka web

| Berkas | Isi |
| --- | --- |
| admin.ts | Pekerjaan admin yang menunggu, tiap baris langsung menuju halaman tempat mengerjakannya. |
| akses.ts | `terkirim` false: email mati atau gagal, admin mengirim kodenya sendiri. |
| api.ts | Klien API tunggal. Bentuk respons mengikuti Dokument/02-Backend/01-PRD-BACKEND.md: { success: true, data, meta? } atau { success: false, error: { ... |
| auth.ts | Peran yang boleh dipilih sendiri saat daftar. Peran admin diberikan oleh admin sistem. |
| berkas.ts | Menyimpan isi ke perangkat lewat unduhan peramban. |
| brankas.ts | Penyimpanan tersegel di peramban (IndexedDB) untuk data yang dipakai saat luring. Kuncinya AES-GCM 256 bit yang dibuat peramban dan tidak dapat ... |
| dosen.ts | Panjang nomor identitas dosen. NIDN 10 digit, NUPTK 16 digit. |
| duaLangkah.ts | Rahasia base32 dikelompokkan per empat karakter agar mudah diketik manual di aplikasi autentikator. |
| edisi.ts | Edisi situs. Portal studi lanjut memakai tema, komponen, dan server yang sama dengan SMART, tetapi tanpa akun. |
| format.ts | Tanggal "2026-12-01" menjadi "1 Desember 2026". Nilai kosong atau tak valid menjadi tanda hubung. |
| gabung.ts | Penggabungan tiga arah untuk perubahan yang dibuat saat luring; aturannya sama dengan aplikasi HP (core/lokal/gabung.dart). Kolom yang hanya berubah ... |
| gambar.ts | Data beasiswa tidak menyimpan foto, jadi thumbnail dipilih dari ilustrasi SMART: menurut nama bila dikenali, selain itu tetap untuk beasiswa yang ... |
| globe.ts | Hitungan bola dunia: proyeksi ortografik (bumi dilihat dari jauh), tanpa pustaka 3D. Aplikasi mobile memakai hitungan yang sama di ... |
| hasilBaca.ts | Hasil baca sebagai pasangan label dan teks, urut menurut kepentingannya untuk profil. |
| hooks.ts | Kuncinya di bawah "dokumen", jadi ikut segar setiap ada unggahan atau penghapusan. |
| instansi.ts | Pada pratinjau unggahan: baris ini memperbarui data yang sudah ada. |
| kalender.ts | Tenggat beasiswa tersimpan yang jatuh hari ini sampai tujuh hari lagi. |
| kerangka.ts | Memasang service worker (hanya di produksi) dan menyiapkan halaman utama agar bisa dibuka saat luring. |
| logo.ts | Logo penyelenggara dari ikon laman resminya, dan bendera negara. Bila tidak ada, pemanggil memakai gambar SMART. |
| luring.ts | Mode luring web: salinan data terakhir, antrean perubahan, dan pengiriman ulang saat server terjangkau lagi. Urutannya selalu kirim dulu lalu unduh, ... |
| navigasi.ts | Menu mahasiswa dikelompokkan menurut tujuan, agar pengguna baru cepat menemukan langkah berikutnya. |
| perbarui.ts | Status bersama untuk spanduk "Memperbarui rekomendasi": satu proses hitung ulang pada satu waktu. |
| portal.ts | Enam bidang portal. Urutan dan isinya mengikuti rancangan pengelola; warnanya bergerak dari malam ke fajar. |
| preferensi.ts | Pilihan kecil di peramban: tampilan Rekomendasi dan panduan yang sudah dilihat. Bukan data pribadi, jadi tidak disegel. |
| profil.ts | Hanya syarat yang paling sering diminta beasiswa terbit (jenjang, kewarganegaraan, domisili, IPK, jenis kampus, semester, usia). Kolom lain (kampus, ... |
| rumus.ts | Menyiapkan rumus LaTeX dalam jawaban AI untuk remark-math. Aturannya sama dengan aplikasi ponsel: satu tanda dolar hanya dianggap rumus bila isinya ... |
| siap.ts | Benar setelah JavaScript halaman berjalan. Tombol kirim formulir kata sandi menunggu ini: bila ditekan lebih awal, peramban mengirim formulirnya ... |
| sumber.ts | Sumber sudah tampil sebagai tombol di bawah jawaban, jadi daftar sumber yang ditulis model di akhir teks dibuang. |
| surat-logo.ts | Isi public/email/logo.png dalam base64. Ditanam di setiap surat supaya tampil tanpa mengambil gambar dari situs. |
| surat.ts | Isi surat yang disusun backend. Tampilannya ditentukan di sini. |
| tema.ts | Pilihan tema: sistem, terang, gelap. Disimpan di localStorage (aman bila diblokir). export type PilihanTema = "sistem" / "terang" / "gelap"; export ... |
| token.ts | Penyimpanan token di peramban. Akses dan penyegar disimpan di localStorage; pembungkus try/catch karena penyimpanan dapat kosong atau ditolak ... |
| types.ts | Tipe data mengikuti Dokument/02-Backend/openapi.json. export type Jenjang = "D3" / "D4" / "S1" / "S2" / "S3"; export type Kategori = "memenuhi" / ... |
| validasi.ts | Nilai dari server. Dikirim kembali apa adanya selama admin tidak mengubah isiannya. |
| verifikasi.ts | Ganti email: tanpa `email_baru` kodenya ke alamat lama. Dengan `email_baru` kodenya ke alamat baru, disertai izin dari langkah pertama. |

## Layar dan data HP

| Berkas | Isi |
| --- | --- |
| features/admin/data/admin_repository.dart | Urutan tab panel admin; indeksnya dipakai langsung oleh TabController. enum TabAdmin { ringkasan, antrean, sumber, pengajuan, instansi, lupaSandi } |
| features/admin/data/dua_langkah_repository.dart | Verifikasi dua langkah (TOTP) untuk admin sistem. Token baru dari server langsung disimpan. class DuaLangkahRepository { ... |
| features/admin/presentation/admin_page.dart | Panel admin ringan: Ringkasan (pekerjaan yang menunggu), Antrean validasi (terbitkan atau tolak), dan Sumber (saklar aktif dan Pantau sekarang). Ubah ... |
| features/admin/presentation/gerbang_dua_langkah.dart | Menahan panel admin sampai sesi lolos verifikasi dua langkah. class GerbangDuaLangkah extends StatefulWidget { const GerbangDuaLangkah({super.key, ... |
| features/admin/presentation/kelola_akses.dart | Kode hanya tampil sekali. Bila emailnya tidak terkirim otomatis, jalan mengirimnya harus langsung terlihat. Future<void> tampilkanKode(BuildContext ... |
| features/auth/data/auth_repository.dart | True bila kodenya dikirim otomatis, false bila admin yang mengirim. Future<bool> mintaAturUlang(String email) async { final r = await ... |
| features/auth/domain/kode_akses.dart | Kode sekali pakai lewat email: undangan admin instansi atau atur ulang kata sandi. library; |
| features/auth/domain/pengguna.dart | Waktu foto profil terakhir diganti; null bila belum ada foto. final String? fotoPada; Pemiliknya sudah membuktikan alamat email akun lewat kode atau ... |
| features/auth/domain/verifikasi.dart | Perubahan akun yang perlu dibuktikan lewat email. enum TujuanVerifikasi { emailAkun('email_akun', 'Verifikasi email'), gantiSandi('ganti_sandi', ... |
| features/auth/presentation/akses_pages.dart | Meminta kode atur ulang kata sandi. Kodenya dikirim otomatis ke email akun, atau oleh admin bila email mati. class LupaSandiPage extends ... |
| features/auth/presentation/auth_controller.dart | Status masuk dan data pengguna. Router mengikuti [state]; layar membaca [pengguna] di dalam Obx. class AuthController extends GetxController { final ... |
| features/auth/presentation/auth_pages.dart | Laut malam dengan Nyala di atas, lembar isian menempel di bawah setinggi isinya. Ruang yang tersisa menjadi pemandangan, jadi tidak ada bidang kosong ... |
| features/auth/presentation/lembar_verifikasi.dart | Isi lembar sesudah pemilik akun terbukti. Bukti null berarti buktinya harus kata sandi, jadi formulirnya memuat kolom kata sandi sendiri. ... |
| features/auth/presentation/mulai_page.dart | Kanvas peraga. Mengecil utuh di layar pendek, jadi susunannya tidak pernah saling menutup. const _kanvas = Size(390, 292); Tempat Nyala pada kanvas ... |
| features/beasiswa/data/beasiswa_repository.dart | Provinsi kantor penyelenggara beasiswa dalam negeri beserta jumlahnya. Future<List<NegaraTujuan>> provinsi() async { final r = await ... |
| features/beasiswa/domain/beasiswa.dart | API mengirim jenjang sebagai daftar (mis. [S1, S2]); ditampilkan sebagai "S1, S2". String? teksJenjang(Object? v) { if (v is List) { final t = ... |
| features/beasiswa/domain/rincian.dart | Isi laman resmi beasiswa: manfaat, syarat, berkas, cara mendaftar, jadwal, dan bagian lain dengan judul aslinya. Bagian yang tidak tertulis di laman ... |
| features/beasiswa/presentation/bola_dunia.dart | Bola berputar pelan sampai disentuh, paling lama sekian. const _putarSendiri = Duration(seconds: 30); const _derajatPerDetik = 4.0; Yang ditunjukkan ... |
| features/beasiswa/presentation/cari_page.dart | Kotak cari yang sama di Beranda dan halaman Cari: saat ditekan ia bergerak ke atas, bukan berpindah tiba-tiba. class HeroKotakCari extends ... |
| features/beasiswa/presentation/detail_controller.dart | Detail satu beasiswa. Satu instance per id (tag), dibuang saat halaman ditutup. class DetailController extends GetxController { ... |
| features/beasiswa/presentation/detail_page.dart | Satu controller per beasiswa (tag = id); dibuang saat halaman ditutup. _c = Get.put(DetailController(id), tag: id); _simpan.idTersimpan.pastikan(); ... |
| features/beasiswa/presentation/jelajah_controller.dart | 'semua', 'dalam', atau 'luar' negeri. final String wilayah; Negara tujuan terpilih. final String? negara; Provinsi kantor penyelenggara terpilih, ... |
| features/beasiswa/presentation/jelajah_page.dart | Jumlah pada lingkup yang dibuka, dan dari mana saja. (String, String) _judul(JelajahState s) { final n = s.negaraLuar.length; return switch ... |
| features/beasiswa/presentation/persiapan_page.dart | Perjalanan persiapan satu beasiswa: disimpan, akan daftar, siapkan berkas, daftar di laman resmi. class PersiapanPage extends StatefulWidget { const ... |
| features/beasiswa/presentation/pilih_negara.dart | Negara atau provinsi tujuan di Jelajah: baris pil berisi yang terbanyak, atau kepala tujuan bila satu sudah dipilih. class StripTujuan extends ... |
| features/beasiswa/presentation/rincian_resmi.dart | Isi laman resmi beasiswa, per bagian yang dapat dibuka dan ditutup. Bagian yang kosong tidak ditampilkan. class RincianResmi extends StatelessWidget ... |
| features/beasiswa/presentation/simpan_aksi.dart | Simpan atau hapus simpanan lewat [TersimpanController], lalu tampilkan hasilnya. Future<void> ubahSimpan( BuildContext context, String id, { required ... |
| features/beasiswa/presentation/tersimpan_controller.dart | Beasiswa yang disimpan pengguna: kumpulan id (untuk tanda bookmark) dan daftar lengkap (halaman Tersimpan). class TersimpanController extends ... |
| features/beasiswa/presentation/tersimpan_page.dart | Tenggat terdekat lebih dulu; tanpa tenggat di belakangnya; yang sudah lewat paling akhir. List<BeasiswaRingkas> urutkanTenggat( List<BeasiswaRingkas> ... |
| features/beasiswa/presentation/tombol_jelaskan_ai.dart | Meminta model AI di ponsel menjelaskan satu beasiswa terhadap profil: alasan rekomendasi dan hal yang perlu disiapkan. Tampil hanya bila model AI ... |
| features/beranda/presentation/beranda_controller.dart | Menggabungkan data Beranda: ringkasan dan rekomendasi utama (dari RekomendasiController) serta acara kalender. class BerandaController extends ... |
| features/beranda/presentation/beranda_page.dart | Beranda mahasiswa atau umum. Admin sistem melihat isi yang sama dengan pintu ke panelnya di paling atas. class BerandaPage extends StatelessWidget { ... |
| features/beranda/presentation/isi_beranda.dart | Isi beranda yang sama untuk mahasiswa dan dosen: pemandangan dengan jumlah beasiswa per kategori, pintasan, kelengkapan profil, pilihan utama, ... |
| features/chat/data/chat_repository.dart | Penanda lampiran di akhir teks pesan: `[Lampiran: a.pdf; b.docx]`. Server dan ponsel sama-sama menulisnya. final _penandaLampiran = ... |
| features/chat/presentation/chat_controller.dart | Dokumen yang dilampirkan pada pertanyaan berikutnya (sudah diunggah dan dibaca server). class LampiranChat { const LampiranChat({ required this.id, ... |
| features/chat/presentation/chat_page.dart | Model AI luring dimuat di latar belakang hanya bila mode luring aktif atau jaringan putus, bukan saat aplikasi dibuka. if ... |
| features/chat/presentation/lampiran_ui.dart | Batas lampiran per pertanyaan: jumlah berkas dan ukuran tiap berkas (sama dengan batas server). const lampiranMaksBerkas = 3; const lampiranMaksByte ... |
| features/chat/presentation/saran_chat.dart | Saran pertanyaan lanjutan yang disusun di ponsel (tanpa jaringan, tanpa model) dari konteks percakapan: beasiswa yang baru dirujuk, topik pertanyaan ... |
| features/chat/presentation/sesi_page.dart | Daftar percakapan (sesi) seperti di ChatGPT: pilih untuk membuka, mulai yang baru, ganti nama, atau hapus. class SesiPage extends StatefulWidget { ... |
| features/chat/presentation/statistik_chat.dart | Lembar statistik asisten: angka pemakaian, grafik 7 hari, asal jawaban, topik, dan beasiswa yang sering dirujuk. Data sama untuk server dan ponsel ... |
| features/dokumen/data/dokumen_repository.dart | Jenis berkas yang dibaca server. Yang lain dibaca di ponsel lalu diunggah sebagai teks. static const jenisServer = ['pdf', 'docx', 'txt', 'png', ... |
| features/dokumen/domain/dokumen.dart | 'profil' (halaman Dokumen) atau 'chat' (lampiran chat; dibersihkan otomatis bila lama tak dipakai). final String asal; Semua yang terbaca sebagai ... |
| features/dokumen/domain/hasil_baca.dart | Label hasil baca, urut menurut kepentingannya untuk profil. Sama dengan web (lib/hasilBaca.ts). const _label = { 'kampus': 'Kampus', 'jenis_kampus': ... |
| features/dokumen/presentation/dokumen_controller.dart | Membersihkan sekarang; mengembalikan keterangan untuk pengguna. Future<String> bersihkanRuang() async { final h = await _repo.bersihkan(); await ... |
| features/dokumen/presentation/dokumen_page.dart | Saringan daftar berkas tersimpan; null berarti semua jenis. String? _saring; |
| features/dokumen/presentation/koreksi_page.dart | Membetulkan hasil baca, atau mengisinya sendiri bila berkas tidak terbaca. Mengembalikan true bila tersimpan. class KoreksiPage extends ... |
| features/dosen/data/dosen_repository.dart | Profil akademik dosen, atau null bila belum diisi. Future<ProfilDosen?> ambil() async { final r = await _api.get('/me/dosen'); final d = r.data; ... |
| features/dosen/domain/profil_dosen.dart | Panjang nomor identitas dosen: NIDN 10 digit, NUPTK 16 digit (sama dengan backend). const panjangIdentitas = {'nidn': 10, 'nuptk': 16}; |
| features/dosen/presentation/beranda_dosen_page.dart | Beranda dosen: isi yang sama dengan beranda mahasiswa, ditambah profil akademik dan publikasi. class BerandaDosenPage extends StatefulWidget { const ... |
| features/dosen/presentation/data_diri.dart | Data diri dosen: nama, kampus, kewarganegaraan, dan domisili. Kolomnya sama dengan profil mahasiswa dan ikut dipakai mesin rekomendasi untuk syarat ... |
| features/dosen/presentation/dosen_controller.dart | Profil akademik menentukan rekomendasi dosen: muat ulang ringkasan dan daftar. if (Get.isRegistered<RekomendasiController>()) { ... |
| features/dosen/presentation/kartu_publikasi.dart | Ringkasan publikasi dari OpenAlex dengan tombol untuk mengambilnya. Tautan Scopus, Scholar, dan SINTA hanya dibuka. class KartuPublikasi extends ... |
| features/dosen/presentation/profil_dosen_page.dart | Profil akademik dosen: identitas, rencana studi dan riset, serta syarat beasiswa yang dipakai mesin rekomendasi. class ProfilDosenPage extends ... |
| features/instansi/data/instansi_repository.dart | Menambah dosen, atau memperbarui bila [id] diisi. Future<void> simpanDosen(Map<String, dynamic> isi, {String? id}) => id == null ? ... |
| features/instansi/domain/instansi.dart | Model dan aturan untuk peran admin instansi: pengajuan, ringkasan, data dosen, dan unggah massal. library; |
| features/instansi/presentation/ajukan_instansi_page.dart | Pengajuan diri sebagai admin instansi. Admin sistem memeriksa lalu menyetujui atau menolak. class AjukanInstansiPage extends StatefulWidget { const ... |
| features/instansi/presentation/akun_instansi_page.dart | Akun admin instansi: tanpa data akademik, karena rekomendasi tidak disusun untuk peran ini. class AkunInstansiPage extends StatelessWidget { const ... |
| features/instansi/presentation/beranda_instansi_page.dart | Beranda admin instansi: ringkasan data dosen milik instansinya dan pintasan ke unggah massal. class BerandaInstansiPage extends StatefulWidget { ... |
| features/instansi/presentation/dosen_instansi_page.dart | Daftar data dosen milik instansi admin dengan pencarian, halaman berikutnya, dan hapus. class DosenInstansiPage extends StatefulWidget { const ... |
| features/instansi/presentation/form_dosen_page.dart | Tambah atau perbaiki satu dosen tanpa menyiapkan berkas. Mengembalikan true bila tersimpan. class FormDosenPage extends StatefulWidget { const ... |
| features/instansi/presentation/instansi_controller.dart | Data yang dipakai bersama oleh beranda instansi dan layar pengajuan. class InstansiController extends GetxController { InstansiRepository get _repo ... |
| features/instansi/presentation/komponen_instansi.dart | Sebaran satu kolom data dosen sebagai batang mendatar, lima nilai teratas. class DaftarJumlah extends StatelessWidget { const DaftarJumlah({ ... |
| features/instansi/presentation/unggah_dosen_page.dart | Membuka pemilih berkas sistem untuk CSV atau XLSX. Bisa diganti saat pengujian. Future<BerkasTabel?> pilihBerkasTabel() async { final hasil = await ... |
| features/kalender/data/kalender_repository.dart |  |
| features/kalender/domain/kalender.dart | Ringkasan angka untuk bagian atas Kalender. class RingkasanKalender { const RingkasanKalender({ required this.tenggatDekat, required this.berkasSiap, ... |
| features/kalender/presentation/kalender_controller.dart | Acara kalender dan checklist berkas. Dipakai Beranda, Kalender, dan Detail. class KalenderController extends GetxController { KalenderRepository get ... |
| features/kalender/presentation/kalender_page.dart | Pop up ringkas saat acara ditekan, dengan jalan ke halaman detail. void _popup(Acara a) { showModalBottomSheet<void>( context: context, ... |
| features/memori/memori_page.dart | Data asli dari server, ditampilkan di rincian. final Map<String, dynamic> mentah; Asal butir: dibuat otomatis oleh AI dari percakapan atau dokumen, ... |
| features/notifikasi/data/notifikasi_repository.dart |  |
| features/notifikasi/domain/notifikasi.dart |  |
| features/notifikasi/presentation/notifikasi_controller.dart | Jumlah yang belum dibaca, untuk lencana di kepala halaman. int get belumDibaca => daftar.value?.where((n) => !n.dibaca).length ?? 0; |
| features/notifikasi/presentation/notifikasi_page.dart |  |
| features/pengaturan/presentation/keamanan_page.dart | Ganti email dan kata sandi. Pemilik akun membuktikan diri lewat email dulu, baru formulirnya terbuka. Kata sandi lama hanya dipakai bila email ... |
| features/pengaturan/presentation/mode_luring.dart | Pengaturan mode luring: semua perhitungan rekomendasi dan simpan beasiswa berjalan di perangkat, dan perubahan dikirim ke server saat jaringan ... |
| features/pengaturan/presentation/model_ai_page.dart | Pilih dan unduh model AI untuk chatbot luring: perangkat terdeteksi, daftar dari ringan ke berat, rekomendasi. class ModelAiPage extends ... |
| features/pengaturan/presentation/pengaturan_controller.dart | Pengaturan akun: preferensi pengingat. Pilihan tema ada di TemaController. class PengaturanController extends GetxController { final menyimpan = ... |
| features/pengaturan/presentation/pengaturan_page.dart |  |
| features/pengaturan/presentation/sumber_jawaban.dart | Pilihan sumber jawaban Asisten (Otomatis, Di ponsel, Server). Dipakai di lembar pada halaman Asisten dan di halaman pengaturan Asisten. class ... |
| features/profil/domain/profil_lanjutan.dart | Pengubah isian "nama / kolom kedua / tahun" (satu butir per baris) dari dan ke daftar peta untuk profil lanjutan (organisasi, prestasi, sertifikat, ... |
| features/profil/presentation/foto_controller.dart | Foto profil pengguna yang masuk. Salinannya di ponsel tersegel, jadi tetap tampil saat luring. class FotoController extends GetxService { ... |
| features/profil/presentation/foto_profil.dart | Kartu nama di atas halaman Akun: foto dengan lencana kamera, nama, dan surel. class KepalaAkun extends StatelessWidget { const ... |
| features/profil/presentation/isian_profil.dart | Komponen isian profil yang dipakai bersama oleh profil mahasiswa dan data diri dosen. Negara bawaan domisili; provinsi hanya berlaku bila negara ini. ... |
| features/profil/presentation/menu_akun.dart | Menu akun di bawah halaman profil (mahasiswa dan dosen): pintasan halaman, Pengaturan, dan tombol Keluar. class MenuAkun extends StatelessWidget { ... |
| features/profil/presentation/privasi_page.dart | Penjelasan singkat bagaimana data disimpan, beserta unduh data dan hapus akun. class PrivasiPage extends StatefulWidget { const ... |
| features/profil/presentation/profil_controller.dart | Keadaan penyuntingan profil: apakah formulir terbuka, sedang menyimpan, dan galat penyimpanan. Nilai kolom formulir tetap di TextEditingController ... |
| features/profil/presentation/profil_lanjutan_page.dart | Satu bagian daftar (organisasi, prestasi, sertifikat, pengalaman): judul, kolom isian, dan petunjuk contoh. class _Bagian { const _Bagian(this.kunci, ... |
| features/profil/presentation/profil_page.dart | Bagian profil, sama urutan dan judulnya dengan web; `butir` adalah data utama di bagian itu. const _bagianProfil = [ ( id: 'identitas', judul: ... |
| features/rekomendasi/data/rekomendasi_repository.dart |  |
| features/rekomendasi/domain/rekomendasi.dart |  |
| features/rekomendasi/presentation/atur_rekomendasi.dart | Lembar di balik titik tiga Untukmu: wilayah, urutan, tampilan, dan hitung ulang. Pilihan baru berlaku saat Terapkan ditekan. Future<void> ... |
| features/rekomendasi/presentation/panduan_kartu.dart | Panduan sekali tampil untuk tumpukan kartu. Dapat dibuka lagi dari "Cara pakai". Future<void> tampilkanPanduanKartu(BuildContext context) => ... |
| features/rekomendasi/presentation/rekomendasi_controller.dart | Daftar rekomendasi per kategori, ringkasan jumlah, dan filter kategori yang sedang dipilih. class RekomendasiController extends GetxController { ... |
| features/rekomendasi/presentation/rekomendasi_page.dart | Panduan muncul sekali, saat tumpukan kartu pertama kali benar-benar terlihat. void _tawarkanPanduan(bool perlu) { if (!perlu // _panduanTerbuka) ... |
| features/rekomendasi/presentation/tumpukan_kartu.dart | Geseran sejauh ini dianggap keputusan. const _batasGeser = 100.0; Tinggi bagian kartu belakang yang terlihat di atas kartu depan. const _intip = ... |

## Inti HP

| Berkas | Isi |
| --- | --- |
| core/api_client.dart | Galat dari server dengan bentuk baku { success: false, error: { code, message } }. class ApiException implements Exception { ApiException(this.code, ... |
| core/async_state.dart | Tiga keadaan data jaringan: memuat, galat, dan data. enum StatusMuat { memuat, galat, data } Keadaan satu sumber data. Berisi data terakhir bila ada, ... |
| core/bola_dunia.dart | Hitungan bola dunia: proyeksi ortografik (bumi dilihat dari jauh), tanpa pustaka 3D. Web memakai hitungan yang sama di src/lib/globe.ts; ubah ... |
| core/cache_lokal.dart | Cache respons GET di penyimpanan perangkat, supaya data terakhir tetap bisa dibaca saat tanpa jaringan. Berisi data milik pengguna sendiri: tersegel ... |
| core/dependensi.dart | Pemegang kunci navigator utama; dipakai pemeriksa pembaruan untuk menampilkan dialog di atas halaman mana pun. class NavigasiController extends ... |
| core/format.dart | 2026-11-18 menjadi "18 November 2026". String formatTanggal(DateTime t) => '${t.day} ${namaBulan(t.month)} ${t.year}'; Format yang dikirim ke API ... |
| core/lokal/chat_lokal.dart | Penyimpanan chat di ponsel: sesi (utas) percakapan, pesan, dan salinan Memori Pintar. /// Dipakai mesin luring untuk melayani chat tanpa server dan ... |
| core/lokal/ekstrak_dokumen.dart | Keterangan untuk pengguna: dipotong, hasil OCR, atau hanya sebagian halaman. final String? catatan; } Membaca teks berkas di ponsel (tanpa jaringan): ... |
| core/lokal/ekstrak_teks.dart | Pembaca teks berkas di ponsel tanpa jaringan: bagian Dart murni (zip dan XML), tanpa plugin. PDF dan gambar ada di `ekstrak_dokumen.dart` karena ... |
| core/lokal/gabung.dart | Penggabungan tiga arah untuk perubahan yang dibuat saat luring. /// [dasar] adalah nilai saat pengguna mulai mengubah, [milikku] nilai yang diketik ... |
| core/lokal/kelayakan.dart | Lapis kelayakan mesin rekomendasi di perangkat: sama dengan app/rekomendasi/kelayakan.py di server, supaya mode luring menghasilkan penilaian yang ... |
| core/lokal/kotak_sandi.dart | Tempat menyimpan kunci perangkat. Bawaannya Keystore Android lewat penyimpanan aman; tes memakai versi memori. abstract class SimpananKunci { ... |
| core/lokal/mesin_lokal.dart | Mesin luring: menyimpan paket data beasiswa dan profil di perangkat, menghitung kelayakan dan estimasi peluang sendiri (kode yang sama dengan server, ... |
| core/lokal/model_ai.dart | Chatbot AI luring: model bahasa kecil yang berjalan di ponsel (LiteRT-LM lewat flutter_edge_ai), diunduh atas pilihan pengguna. Memuat deteksi ... |
| core/lokal/peluang.dart | Estimasi peluang diterima di perangkat: sama dengan app/rekomendasi/peluang.py dan app/services/kartu.py di server. Perkiraan, bukan jaminan; nilai ... |
| core/lokal/urutan.dart | Urutan rekomendasi luring yang sama dengan backend (app/rekomendasi/mesin.py dan app/rekomendasi/ganda.py): faktor kepercayaan menurut jumlah syarat ... |
| core/lokal/wilayah.dart | Pemeriksaan wilayah untuk syarat domisili, dipindah dari server (app/rekomendasi/wilayah.py) agar perhitungan kelayakan dapat berjalan di perangkat ... |
| core/preferensi.dart | Pilihan kecil di perangkat: tampilan Rekomendasi, panduan yang sudah dilihat, dan pencarian terakhir. Pencarian terakhir tersegel seperti data ... |
| core/router.dart | Penyegar router: dipicu setiap status auth berubah agar redirect dievaluasi ulang. class SegarkanRouter extends ChangeNotifier { void ping() => ... |
| core/simpan_berkas.dart | Mengunduh berkas dari server lalu membuka dialog simpan ponsel. Mengembalikan false bila dibatalkan. Salinan sementara langsung dihapus karena bisa ... |
| core/sinkron_controller.dart | Mengawasi sambungan ke server. Saat terputus, aplikasi memakai data di ponsel dan mencoba menyambung lagi berkala; begitu tersambung, perubahan yang ... |
| core/tema_controller.dart | Pilihan tampilan: ikut sistem, terang, atau gelap. Disimpan di berkas kecil di perangkat. class TemaController extends GetxController { final mode = ... |
| core/terowongan.dart | Kunci publik X25519 server (bukan rahasia) dan id-nya. Diberikan lewat --dart-define bila kunci diganti. const terowonganKunciPublik = ... |
| core/theme/app_theme.dart | Satu set warna lengkap untuk satu mode tampilan. class Palet { const Palet({ required this.primary, required this.primarySoft, required this.navy, ... |
| core/theme/token_warna.g.dart | Dibangkitkan dari design/token/smart-token.json oleh design/token/bangun-token.mjs. Jangan disunting langsung. |
| core/token_storage.dart | Pasangan token yang disimpan di perangkat. class PasanganToken { const PasanganToken({required this.akses, required this.penyegar}); |
| core/update/apk_downloader.dart | Penyebab unduhan pembaruan gagal; masing-masing dipetakan ke pesan yang jelas. enum UpdateFailure { Alamat unduhan bukan HTTPS dari GitHub. ... |
| core/update/app_update_checker.dart | Memeriksa `latest.json` di GitHub Releases. Bila ada build yang lebih baru, APK untuk arsitektur ponsel (64-bit atau 32-bit) diunduh di dalam ... |
| core/update/device_abi.dart |  |
| core/update/device_abi_ffi.dart | `arm32` untuk ponsel Android 32-bit lama, `x64` untuk emulator, dan `arm64` untuk sisanya. Cocok dengan APK per arsitektur yang diterbitkan pada ... |
| core/update/device_abi_stub.dart | Web tidak punya APK; nilai apa pun cukup. String deviceApkAbi() => 'arm64'; |
| core/update/pembaruan_controller.dart | Pemegang proses unduh dan pasang pembaruan. Hidup sendiri di luar dialog: menutup atau kehilangan dialog tidak membatalkan unduhan. Kemajuan ... |
| core/update/pemeriksa_pembaruan.dart | Memeriksa pembaruan sekali saat aplikasi dibuka dan setiap kembali ke latar depan (paling sering sekali per enam jam). Tidak melakukan apa pun di ... |
| core/update/update_config.dart | Alamat berkas `latest.json` yang diterbitkan bersama setiap rilis (GitHub Releases). Alamat ini tetap, selalu menunjuk rilis terbaru, dan gratis. ... |
| core/update/update_manifest.dart | Isi `latest.json`: versi terbaru, APK per arsitektur beserta SHA-256, aturan wajib atau opsional, dan riwayat. class UpdateManifest { const ... |
| core/update/versi_aplikasi.dart | Baris "Versi aplikasi" di Pengaturan: nama versi dan nomor build terpasang. class TileVersiAplikasi extends StatelessWidget { const ... |
| core/widgets/banner_perbarui.dart | Spanduk di atas isi semua tab: muncul saat mesin rekomendasi sedang menghitung ulang (mis. setelah profil disimpan) dan berganti centang singkat bila ... |
| core/widgets/bendera.dart | Bendera negara tujuan. Null berarti semua negara. Program lintas negara memakai ikon bola dunia. class Bendera extends StatelessWidget { const ... |
| core/widgets/chips.dart | Chip filter yang dapat dipilih (Semua, S1, tab kategori). class ChipFilter extends StatelessWidget { const ChipFilter({ super.key, required ... |
| core/widgets/cincin_skor.dart | Warna cincin menurut kategori kelayakan: hijau memenuhi, emas hampir, merah belum. Color warnaKategoriSkor(String? kode) { switch (kode) { case ... |
| core/widgets/dialog_isian.dart | Dialog satu kolom teks. Pengendali teksnya dimiliki dialog ini dan dilepas di [State.dispose], setelah animasi tutup selesai, sehingga pemanggil ... |
| core/widgets/gambar_beasiswa.dart | Cadangan ketika logo penyelenggara tidak ada: ilustrasi SMART menurut nama bila dikenali, selain itu tetap untuk beasiswa yang sama. Aturannya sama ... |
| core/widgets/ilustrasi_gerak.dart | Keluarga ilustrasi bergerak SMART, sebangun dengan logo Toga Lipat dan palet biru-emas: [JamPasir] untuk memuat satu halaman penuh atau menunggu ... |
| core/widgets/item_menu_bawah.dart | Satu tujuan pada menu bawah: ikon dalam kapsul penanda, label di bawahnya. Label selalu satu baris; bila ruang sempit (layar 320 dp) huruf diperkecil ... |
| core/widgets/kartu_beasiswa.dart | Varian kartu: ringkas untuk daftar, lengkap untuk pilihan utama di Beranda. enum VarianKartu { ringkas, lengkap } Batas butir alasan dan kekurangan ... |
| core/widgets/kotak_kode.dart | Isian kode 6 angka. Yang terlihat enam kotak, tetapi kolomnya tetap satu, jadi tempel, isi otomatis, dan pembaca layar bekerja seperti kolom biasa. ... |
| core/widgets/laut.dart | Laut malam dan Nyala untuk layar perkenalan, masuk, dan daftar (design/revamp/sambut.py). Digambar langsung supaya mata, sayap, dan ombak bisa ... |
| core/widgets/layar_pembuka.dart | Animasi pembuka: Nyala, kunang-kunang bertoga, naik dari bawah, lalu huruf tulisan smart naik satu per satu, disusul jejak cahaya di bawahnya. Hanya ... |
| core/widgets/logo.dart | Logo penyelenggara dari ikon laman resminya, dan bendera negara. Aturannya sama dengan web (lib/logo.ts). const _bukanPenyelenggara = [ ... |
| core/widgets/logo_smart.dart | Logo SMART: huruf S dengan bintang pemandu (SVG di assets/logo.svg). class LogoSmart extends StatelessWidget { const LogoSmart({super.key, ... |
| core/widgets/metrik_dan_progres.dart | Kartu angka: ikon, angka besar, label, keterangan. class Metrik extends StatelessWidget { const Metrik({ super.key, required this.angka, required ... |
| core/widgets/pemandangan.dart | Laut senja dan Nyala sebagai latar kepala layar utama. Nyala muncul dari balik air sekali, lalu diam. class LatarSenja extends StatefulWidget { const ... |
| core/widgets/pintasan.dart | Kartu pintasan ke halaman lain: ikon, judul, keterangan singkat, dan panah. class Pintasan extends StatelessWidget { const Pintasan({ super.key, ... |
| core/widgets/pita_sinkron.dart | Pita tipis di atas menu bawah: keadaan sambungan, perubahan yang menunggu, dan data yang perlu dipilih. class PitaSinkron extends StatelessWidget { ... |
| core/widgets/pita_tenggat.dart | Nada pita tenggat, sama dengan versi web. enum NadaTenggat { kosong, lewat, dekat, normal } Dekat bila sisa tujuh hari atau kurang, lewat bila ... |
| core/widgets/rumus.dart | Rumus LaTeX dalam jawaban AI: `$$...$$`, `\[...\]`, `\(...\)`, dan `$...$`. Satu tanda dolar hanya dianggap rumus bila isinya memuat perintah LaTeX ... |
| core/widgets/samudra.dart | Komponen bersama gaya Samudra (design/revamp/dasar.py). |
| core/widgets/smart_app_bar.dart | Kepala halaman tab: judul atau logo, lonceng notifikasi, lalu foto profil di paling kanan. class SmartAppBar extends StatefulWidget implements ... |
| core/widgets/state_widgets.dart | Ilustrasi bergerak pengganti ikon (Gulungan, LembarTerakhir). final Widget? ilustrasi; final VoidCallback? aksi; final String? labelAksi; |
| core/widgets/tab_segmen.dart | Satu pilihan pada [TabSegmen]. class PilihanSegmen<T> { const PilihanSegmen(this.nilai, this.label, {this.jumlah, this.ikon}); |
| core/widgets/teks_markdown.dart | Menampilkan jawaban AI sebagai teks beraturan (judul, huruf tebal dan miring, daftar, tabel, kutipan, kode, tautan), bukan teks mentah. Tautan hanya ... |
| core/widgets/tombol_bulat.dart | Tombol bulat 40 dp berlatar lembut (kembali, simpan, lonceng) pada kepala halaman. class TombolBulat extends StatelessWidget { const TombolBulat({ ... |
| core/widgets/tombol_profil.dart | Foto profil pengguna, selalu paling kanan atas di semua tab, untuk membuka halaman Akun. class TombolProfil extends StatelessWidget { const ... |

## Portal di HP

| Berkas | Isi |
| --- | --- |
| portal/portal_app.dart | Lima halaman utama di menu bawah. Pemetaan dan Kemitraan dibuka dari Beranda. class KerangkaPortal extends StatefulWidget { const ... |
| portal/portal_beasiswa.dart | Beasiswa S3 dari bola dunia, daftar, atau pencarian. Semuanya terbuka tanpa akun. class BeasiswaPortal extends StatefulWidget { const ... |
| portal/portal_data.dart | Isi portal selain beasiswa. Sumbernya sama dengan portal web. class KontenPortal { KontenPortal(Map<String, dynamic> j) : agenda = [ for (final a in ... |
| portal/portal_halaman.dart | Enam bidang portal, warnanya bergerak dari malam ke fajar. Urutannya sama dengan portal web. final bidangPortal = [ ( Icons.map_outlined, 'Pemetaan ... |

## Variabel env (30)

Nilainya tidak pernah ditulis di repo.

| Nama | Bagian | Keterangan |
| --- | --- | --- |
| `APP_ENV` | backend | Salin menjadi .env (tidak masuk repo). Jangan mengisi nilai nyata di berkas ini. |
| `DATABASE_URL` | backend | Connection string proyek Supabase sesuai lingkungan (smart-dev untuk dev, smart-test untuk test) |
| `DESTRUCTIVE_DB_HOSTS` | backend | Host yang boleh dihapus isinya oleh uji dan skrip cleanup. Isi hanya host smart-dev / smart-test. Kosong di prod. |
| `CORS_ORIGINS` | backend |  |
| `JWT_SECRET` | backend |  |
| `JWT_ACCESS_MENIT` | backend |  |
| `JWT_REFRESH_HARI` | backend |  |
| `ENCRYPTION_KEY` | backend |  |
| `AI_BASE_URL` | backend |  |
| `AI_API_KEY` | backend |  |
| `AI_MODEL` | backend |  |
| `AI_BATAS_HARIAN` | backend |  |
| `AI_BATAS_HARIAN_PEMANTAU` | backend | Batas panggilan AI per hari untuk pemantau sumber, validasi, dan pelengkapan data (0 = tanpa batas). |
| `AI_BATAS_HARIAN_RINCIAN` | backend |  |
| `PENJADWAL_AKTIF` | backend | Penjadwal di dalam aplikasi; PANTAU_BATAS_PER_PUTARAN = sumber per putaran 20 menit pukul 00.00 sampai 06.59 WIB. |
| `PANTAU_BATAS_PER_PUTARAN` | backend |  |
| `SUREL_KUNCI` | backend | Email: kunci acak yang sama dengan SUREL_KUNCI di situs web. Kosong = email mati, admin mengirim kode sendiri. |
| `WEB_URL` | backend | Alamat situs web untuk tautan di email. |
| `FCM_CREDENTIALS_PATH` | backend |  |
| `AI_MODEL_GAMBAR` | backend |  |
| `OPENALEX_API_KEY` | backend | Opsional. Kunci gratis dari openalex.org untuk kuota harian lebih besar saat mengambil publikasi dosen. |
| `KODE_PENGELOLA` | backend | Kode pengelola portal studi lanjut untuk mengunggah laporan Excel. Acak, minimal 16 karakter. Kosong = tertutup. |
| `NEXT_PUBLIC_API_URL` | web | Lokal: panggil backend langsung |
| `BACKEND_ORIGIN` | web | Vercel: kosongkan NEXT_PUBLIC_API_URL dan isi BACKEND_ORIGIN (alamat backend tanpa garis miring akhir) |
| `NEXT_PUBLIC_EDISI` | web | Edisi portal studi lanjut (proyek hosting kedua): halaman terbuka tanpa akun. Kosong berarti SMART. |
| `NEXT_PUBLIC_PENGELOLA` | web |  |
| `NEXT_PUBLIC_TAUTAN_APLIKASI` | web |  |
| `SUREL_KUNCI` | web | Email otomatis (Vercel saja). SUREL_KUNCI harus sama dengan milik backend; SMTP_PASSWORD adalah sandi aplikasi Gmail. |
| `SMTP_USER` | web |  |
| `SMTP_PASSWORD` | web |  |

## Uji otomatis

| Bagian | Berkas | Daftar |
| --- | --- | --- |
| Backend | 57 | test_akses.py, test_auth.py, test_beasiswa.py, test_cadangan.py, test_cari_chat.py, test_dokumen.py, test_domisili_wilayah.py, test_dosen.py, test_dosen_instansi.py, test_dua_langkah.py, test_foto.py, test_health.py, test_instansi.py, test_integrasi_db.py, test_integrasi_modul.py, test_kartu.py, test_kesetaraan_peran.py, test_kolom_rahasia.py, test_kualitas_rekomendasi.py, test_kurasi.py, test_lampiran_memori.py, test_laporan_portal.py, test_lewati.py, test_llm.py, test_me.py, test_negara.py, test_peluang.py, test_pemantau_ai.py, test_pemantau_skala.py, test_pembersihan.py, test_peran.py, test_perawatan.py, test_perbaikan_algoritma.py, test_perbaikan_rekomendasi.py, test_peringkat.py, test_profil_baku.py, test_profil_lanjutan.py, test_publik.py, test_publikasi_dosen.py, test_rapikan_terbit.py, test_rekomendasi_dosen.py, test_rekomendasi_mesin.py, test_rincian.py, test_safety.py, test_sasaran.py, test_seed_sumber.py, test_skema.py, test_sumber_chat.py, test_syarat_minimum.py, test_tautan.py, test_telusur_portal.py, test_temuan_portal.py, test_terowongan.py, test_urutan_model.py, test_urutan_tenggat.py, test_validasi_aturan.py, test_verifikasi.py |
| Web | 42 | chat.test.tsx, dokumen.test.tsx, jelajah.test.tsx, kalender.test.tsx, memori.test.tsx, rekomendasi.test.tsx, route.test.ts, token.test.ts, alur-baru.test.tsx, beranda-beasiswa.test.tsx, data-diri.test.tsx, dua-langkah.test.tsx, form-masuk.test.tsx, instansi.test.tsx, kartu-publikasi.test.tsx, kelola-akses.test.tsx, komponen-inti.test.tsx, komponen.test.tsx, lembar-yakin.test.tsx, panel-auth.test.tsx, portal-logo.test.tsx, profil-dosen.test.tsx, rincian-resmi.test.tsx, skor.test.tsx, TeksMarkdown.test.tsx, unggah-laporan.test.tsx, verifikasi.test.tsx, akses.test.ts, api-auth.test.ts, api.test.ts, dosen.test.ts, duaLangkah.test.ts, edisi.test.ts, gabung.test.ts, globe.test.ts, instansi.test.ts, luring.test.ts, navigasi.test.ts, profil.test.ts, sumber.test.ts, tema.test.ts, util.test.ts |
| HP | 39 | admin_dua_langkah_test.dart, admin_test.dart, akses_test.dart, api_client_test.dart, api_klien_test.dart, asisten_kirim_test.dart, beasiswa_json_test.dart, bola_dunia_test.dart, cache_lokal_test.dart, chat_lokal_test.dart, detail_test.dart, dosen_test.dart, ekstrak_teks_test.dart, instansi_test.dart, jenjang_beasiswa_test.dart, kalender_ringkasan_test.dart, komponen_inti_test.dart, layar_test.dart, lokal_paritas_test.dart, luring_test.dart, memuat_state_test.dart, mesin_lokal_test.dart, model_ai_test.dart, modul_baru_test.dart, navigasi_test.dart, overflow_test.dart, paritas_nyata_test.dart, pembaruan_test.dart, portal_test.dart, rumus_test.dart, sambutan_test.dart, saran_chat_test.dart, tangkap2_test.dart, tangkap3_test.dart, tangkap_test.dart, terowongan_test.dart, tersimpan_test.dart, token_warna_test.dart, urutan_lokal_test.dart |
| Pemantau | 3 | test_robots.py, test_uinmalang.py, test_validasi.py |
| ML | 1 | test_skor.py |
