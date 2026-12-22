# Aturan Kelayakan dan Model Rekomendasi

| Atribut | Nilai |
| --- | --- |
| **Versi** | 1.0 |
| **Tanggal** | 2026-10-26 |
| **Status** | Draft (batas toleransi ditinjau setelah pengujian) |
| **Author** | Tim SMART |
| **Sumber bisnis** | Laporan Inisiasi bagian 5.4 dan 5.5, DP-SM-001 bagian 4 |

## Tiga lapis

1. **Kelayakan dengan toleransi.** Memeriksa tiap syarat beasiswa terhadap profil.
2. **Kemiripan.** Cosine similarity antara `vektor_profil` dan `beasiswa.vektor` (all-indo-e5-small-v4, 384 dimensi).
3. **Pemeringkatan.** Skor gabungan, lalu LightGBM LambdaMART setelah data interaksi cukup, dengan SHAP untuk penjelasan.

## Kategori

| Kategori | Ketentuan | Tampilan |
| --- | --- | --- |
| memenuhi | Seluruh syarat terpenuhi | Paling atas |
| hampir_memenuhi | Hanya syarat yang dapat dikejar yang belum terpenuhi, dan selisihnya dalam batas toleransi | Dengan catatan kekurangan |
| belum_memenuhi | Ada syarat yang tidak dapat dikejar, atau selisih di luar toleransi | Tidak di rekomendasi utama |

Syarat yang tidak dapat dikejar: domisili, jenis kampus, jenjang, batas usia.

## Batas toleransi awal (konfigurasi)

| Syarat yang dapat dikejar | Batas | Contoh catatan |
| --- | --- | --- |
| IPK minimum | Kurang paling banyak 0,25 | IPK kurang 0,10 dari syarat 3,50 |
| Semester | Kurang paling banyak satu semester | Dapat mendaftar mulai semester 5 |
| Sertifikat bahasa | Belum ada, atau skor kurang paling banyak 10 persen | Perlu skor TOEFL 500, skor saat ini 470 |
| Berkas pendukung | Berkas belum diunggah | Siapkan surat rekomendasi dosen |

Nilai ini disimpan sebagai konfigurasi (`ml/eligibility/config.py` atau berkas YAML), bukan ditulis di tengah logika, supaya mudah ditinjau ulang.

## Rumus

```text
skor = 0,6 x skor_kelayakan + 0,4 x skor_kemiripan
```

`skor_kelayakan` adalah proporsi syarat yang terpenuhi. Syarat yang belum terpenuhi tetapi dalam batas toleransi mendapat nilai sebagian yang berkurang sebanding dengan selisihnya. Syarat yang tidak dapat dikejar dan tidak terpenuhi membuat kategori `belum_memenuhi`.

Skor hanya dipakai untuk mengurutkan di dalam kategori. Skor tidak ditampilkan sebagai persen peluang diterima.

## Urutan penyusunan

```mermaid
flowchart TD
  A[Beasiswa terbit, tenggat belum lewat] --> B[Periksa tiap syarat terhadap profil]
  B --> C{Ada syarat tidak dapat dikejar yang gagal?}
  C -- Ya --> X[belum_memenuhi]
  C -- Tidak --> D{Semua syarat terpenuhi?}
  D -- Ya --> M[memenuhi]
  D -- Tidak --> E{Selisih dalam toleransi?}
  E -- Ya --> H[hampir_memenuhi]
  E -- Tidak --> X
  M --> S[Hitung kemiripan dan skor gabungan]
  H --> S
  S --> R[Urutkan per kategori, simpan alasan dan catatan]
```

Fallback:

```text
1. Ambil beasiswa terbit yang tenggatnya belum lewat
2. Periksa tiap syarat terhadap profil
3. Syarat tidak dapat dikejar gagal         : belum_memenuhi
4. Semua syarat terpenuhi                   : memenuhi
5. Sisanya dalam toleransi                  : hampir_memenuhi
6. Selisih di luar toleransi                : belum_memenuhi
7. Untuk kategori 4 dan 5 hitung kemiripan dan skor gabungan, urutkan, simpan alasan
```

## Kepercayaan, program ganda, dan kelompok khusus

Skor kelayakan dikalikan faktor kepercayaan menurut jumlah syarat terukur selain jenjang dan berkas: tanpa syarat 0,5, satu syarat 0,67, dua syarat 0,83, tiga syarat atau lebih 1. Faktor ini hanya mengubah urutan di dalam kategori, sehingga beasiswa yang baru satu syaratnya terbaca tidak lagi mengungguli beasiswa yang syaratnya lengkap.

Setelah diurutkan, daftar hanya menyimpan satu baris per program dengan aturan di `app/rekomendasi/ganda.py`, yang juga dipakai skrip `rapikan_terbit`. Nama dibandingkan setelah padanan lintas bahasa (Bursları dan Scholarships, Doktora dan Doctoral, Lisans dan Undergraduate) dan tanpa kata umum. Angka selain tahun, nomor angkatan romawi, kata jalur atau bidang, dan tahun yang berbeda berarti program berbeda. Nama generik pendek, misalnya Beasiswa Prestasi, hanya dianggap sama bila penyelenggara atau domain tautan resminya sama. Baris yang disimpan adalah yang urutannya paling atas.

Konferensi, summit, seminar, webinar, simposium, dan Program Indonesia Pintar tidak dimasukkan ke rekomendasi karena bukan beasiswa studi lanjut.

Program bagi dosen perguruan tinggi vokasi terpenuhi bila nama kampus pada profil jelas vokasi (politeknik, akademi, sekolah vokasi). Selain itu syaratnya belum dapat dipastikan, sehingga program tersebut paling tinggi hampir memenuhi. Bagi dosen yang mengisi jenjang target, alasan jenjang mengikuti target ("Jenjang tujuan S3 sesuai"). Program yang hanya sejenjang dengan pendidikan terakhir tetap boleh berstatus memenuhi, tetapi skornya dikalikan 0,85 dan diberi catatan bahwa jenjangnya berbeda dari target.

Program yang nama atau ringkasan manfaatnya menyebut jurnalis, ilmuwan dalam pengasingan, atau pengungsi diberi syarat turunan kelompok khusus. Syarat ini dinilai dalam toleransi dengan nilai 0,3, sehingga program tersebut paling tinggi berkategori hampir memenuhi dengan catatan agar pengguna memastikan dirinya termasuk.

Program yang namanya menyebut postdoc atau pascadoktoral berjenjang pascadoktoral, apa pun jenjang yang tercatat. Jenjang ini terpenuhi oleh pemegang gelar doktor (S3) atau dosen yang jenjang targetnya pascadoktoral. Alasan dan catatan yang sama tidak ditampilkan dua kali.

## Alasan dan catatan kekurangan

Setiap hasil menyimpan:

- `alasan`: daftar kalimat singkat, misalnya "Jenjang S1 sesuai", "Minat teknologi mirip dengan fokus beasiswa". Dibuat dari aturan dan fitur teratas SHAP, bukan dari layanan AI.
- `catatan_kekurangan`: untuk `hampir_memenuhi`, daftar syarat yang kurang beserta selisihnya dan saran langkah.

Teks tidak boleh menyatakan pasti diterima atau ditolak.

## Profil dosen

Pengguna berperan dosen tidak memakai profil mahasiswa. Mesin membaca profil akademik dosen (tabel `profil_dosen`) dengan pemetaan berikut.

| Kolom profil dosen | Dipakai untuk |
| --- | --- |
| `pendidikan_terakhir` | Jenjang saat ini |
| `jenjang_target` | Jenjang tujuan. Pascadoktoral dibaca sebagai program bagi pemegang S3 |
| `tanggal_lahir` | Syarat usia maksimum |
| `ipk_terakhir` | Syarat IPK minimum |
| `jenis_kampus` | Syarat jenis kampus asal |
| `skor_bahasa` | Syarat sertifikat bahasa, dengan format sama seperti profil mahasiswa |
| `status_kepegawaian` | Syarat deskriptif yang menyebut dosen tetap. Status `tetap_pns`, `tetap_non_pns`, dan `pppk` dihitung sebagai dosen tetap |
| `tahun_mulai_mengabdi` | Syarat deskriptif masa kerja minimum, dihitung dari selisih tahun berjalan |
| `tujuan_studi` | Beasiswa di luar wilayah tujuan (dalam atau luar negeri) tetap tampil dengan catatan, dan skornya dikalikan 0,85 sehingga turun dalam urutan tanpa berubah kategori |
| `bidang_ilmu`, `minat_riset`, `jabatan_fungsional`, `negara_tujuan` | Teks profil untuk lapis kemiripan |
| `publikasi` | Ringkasan dari OpenAlex. Topik, kata kunci, judul karya terbaru, dan negara mitra ditambahkan ke teks profil untuk lapis kemiripan. Jumlah karya dipakai untuk syarat deskriptif yang menyebut publikasi |

Syarat semester dan penghasilan orang tua tidak dinilai bagi dosen karena hanya berlaku bagi mahasiswa yang sedang kuliah atau masih ditanggung orang tua. Program yang ditujukan bagi calon mahasiswa baru diberi nilai toleransi rendah. Menyimpan profil dosen memperbarui waktu ubah akun sehingga rekomendasi dihitung ulang saat dibuka berikutnya.

Kampus, kewarganegaraan, dan domisili tersimpan di akun, bukan di `profil_dosen`. Dosen mengisinya di bagian Data diri pada halaman Profil Akademik (web dan ponsel) lewat `PUT /me/profil`, dengan kolom domisili yang sama dengan profil mahasiswa.

IPK dan skor bahasa hasil baca dokumen dosen diterapkan ke `ipk_terakhir` dan `skor_bahasa` di `profil_dosen` bila kolomnya masih kosong. Dosen yang belum mengisi NIDN atau NUPTK diberi tahu untuk mengisinya lebih dulu. Asisten di server dan di ponsel juga membaca profil akademik dosen, tanpa nama, tanggal lahir, dan nomor identitas.

## Publikasi dosen

Data publikasi diambil dari OpenAlex, katalog karya ilmiah terbuka yang datanya boleh dipakai ulang. Dosen mengisi ORCID atau ID penulis OpenAlex di profil akademik, lalu menekan tombol ambil data publikasi. Sistem mencari penulis dengan ID OpenAlex lebih dulu, lalu ORCID, kemudian membaca paling banyak 50 karya terbaru. Pengambilan ulang dibatasi sekali per 10 menit per dosen. Mengganti ORCID atau ID OpenAlex menghapus ringkasan lama.

Ringkasan yang disimpan di kolom `publikasi` memuat jumlah karya, jumlah sitasi, indeks h, indeks i10, topik riset beserta bidangnya, kata kunci, afiliasi terakhir, negara mitra kolaborasi, jumlah karya kolaborasi internasional, dan lima karya terbaru.

Syarat deskriptif yang menyebut publikasi, jurnal internasional, jurnal bereputasi, artikel ilmiah, Scopus, atau terindeks dinilai sebagai berikut.

| Keadaan | Status | Nilai |
| --- | --- | --- |
| Memiliki satu karya atau lebih di OpenAlex | Terpenuhi | 1,0 |
| Sudah terhubung tetapi belum ada karya tercatat | Dalam toleransi | 0,4 |
| Belum menghubungkan ORCID atau OpenAlex | Tidak diketahui | 0,6 |

Bila teks yang sama juga memuat syarat dosen tetap atau masa kerja, hasil yang paling lemah yang dipakai.

Tautan Scopus, Google Scholar, dan SINTA hanya disimpan sebagai tautan dan ditampilkan di profil. Isinya tidak diambil karena Scopus API mensyaratkan kunci API dan langganan institusi, sedangkan Google Scholar dan SINTA tidak menyediakan API publik. Bila kampus kelak memberikan kunci Scopus institusi, jalur tersebut dapat ditambahkan sebagai sumber kedua.

Kunci OpenAlex bersifat opsional dan gratis. Tanpa kunci, kuota harian cukup untuk penggunaan uji. Kunci disimpan di variabel lingkungan `OPENALEX_API_KEY` pada server, tidak pernah di repositori.

## Evaluasi

| Ukuran | Target | Cara |
| --- | --- | --- |
| Precision@5 | minimal 0,8 | Gold set (O-07) dibagi pengguna latih dan uji yang terpisah |
| NDCG@5 | dilaporkan | Gold set yang sama |
| Ablasi | dilaporkan | Bandingkan hanya kelayakan, hanya kemiripan, dan gabungan |
| Waktu | 3 detik untuk 1000 beasiswa | Uji kinerja |

Hasil dicatat untuk Laporan Evaluasi (WBS 5.3).

## Pemicu hitung ulang

| Kejadian | Tindakan |
| --- | --- |
| Profil berubah | Hitung ulang `vektor_profil` dan rekomendasi pengguna itu |
| Beasiswa baru terbit atau berubah | Hitung `vektor` beasiswa; rekomendasi pengguna dihitung ulang terjadwal atau saat dibuka |
| Konfigurasi toleransi berubah | Hitung ulang semua dengan `versi_model` baru |
