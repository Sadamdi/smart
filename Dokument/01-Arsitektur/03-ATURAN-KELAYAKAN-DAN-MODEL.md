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

## Alasan dan catatan kekurangan

Setiap hasil menyimpan:

- `alasan`: daftar kalimat singkat, misalnya "Jenjang S1 sesuai", "Minat teknologi mirip dengan fokus beasiswa". Dibuat dari aturan dan fitur teratas SHAP, bukan dari layanan AI.
- `catatan_kekurangan`: untuk `hampir_memenuhi`, daftar syarat yang kurang beserta selisihnya dan saran langkah.

Teks tidak boleh menyatakan pasti diterima atau ditolak.

## Profil dosen

Pengguna berperan dosen tidak memakai profil mahasiswa. Mesin membaca profil akademik dosen (tabel `profil_dosen`) dengan pemetaan berikut.

| Kolom profil dosen | Dipakai untuk |
| --- | --- |
| `jenjang_target` | Jenjang yang dinilai. Pascadoktoral dibaca sebagai program bagi pemegang S3 |
| `pendidikan_terakhir` | Bila jenjang target kosong, jenjang yang dinilai adalah jenjang berikutnya (S1 menjadi S2, S2 menjadi S3). Jenjang yang sudah ditamatkan tidak dinilai sebagai jenjang saat ini, karena dosen mendaftar ke jenjang berikutnya |
| `tanggal_lahir` | Syarat usia maksimum |
| `ipk_terakhir` | Syarat IPK minimum |
| `jenis_kampus` | Syarat jenis kampus asal |
| `skor_bahasa` | Syarat sertifikat bahasa, dengan format sama seperti profil mahasiswa |
| `status_kepegawaian` | Syarat deskriptif yang menyebut dosen tetap. Status `tetap_pns`, `tetap_non_pns`, dan `pppk` dihitung sebagai dosen tetap |
| `tahun_mulai_mengabdi` | Syarat deskriptif masa kerja minimum, dihitung dari selisih tahun berjalan |
| `tujuan_studi` | Beasiswa di luar wilayah tujuan (dalam atau luar negeri) tetap tampil dengan catatan, dan skornya dikalikan 0,85 sehingga turun dalam urutan tanpa berubah kategori |
| `bidang_ilmu`, `minat_riset`, `jabatan_fungsional`, `negara_tujuan` | Teks profil untuk lapis kemiripan |

Syarat semester dan penghasilan orang tua tidak dinilai bagi dosen karena hanya berlaku bagi mahasiswa yang sedang kuliah atau masih ditanggung orang tua. Program yang ditujukan bagi calon mahasiswa baru diberi nilai toleransi rendah. Menyimpan profil dosen memperbarui waktu ubah akun sehingga rekomendasi dihitung ulang saat dibuka berikutnya.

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
