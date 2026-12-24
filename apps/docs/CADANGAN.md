# Cadangan basis data dan berkas

| Atribut | Nilai |
| --- | --- |
| **Versi** | 2.0 |
| **Tanggal** | 2026-12-24 |
| **Status** | Active |
| **Author** | Tim SMART |
| **Sumber bisnis** | NFR-SM-03, 04; arahan pengguna 24 Desember 2026 |
| **Last Updated** | 2026-12-24 |

Basis data produksi (Supabase Postgres) dan folder unggahan dicadangkan setiap hari oleh `apps/backend/scripts/cadangan.py` di server tim.

| Hal | Nilai |
| --- | --- |
| Jadwal | cron harian pukul 02.30 waktu server, dijalankan sebagai pengguna `smart` |
| Tujuan | `/opt/smart/cadangan/` (berkas berizin 600) |
| `cadangan-YYYYMMDD-HHMM.json.gz` | Semua tabel. Kolom vektor dilewati karena dapat dibangun ulang dari teks |
| `berkas-YYYYMMDD-HHMM.tar.gz` | Dokumen dan foto pengguna |
| Penyimpanan | 14 pasang terbaru. Yang lebih lama dihapus hanya bila cadangan baru lolos uji buka |
| Log | `/opt/smart/cadangan.log` |

## Data tetap terenkripsi

Data pribadi dan berkas unggahan tersimpan terenkripsi, dan isinya tetap terenkripsi di dalam cadangan. Pengguna dan Asisten tetap dapat membacanya lewat aplikasi karena server memegang kuncinya.

Kunci `KUNCI_ENKRIPSI` sengaja tidak ikut di dalam cadangan. Tanpa kunci yang sama, cadangan tidak dapat dibuka oleh siapa pun, termasuk oleh tim. Karena itu:

- kunci tersimpan di `.env` server dan satu salinan di komputer manajer proyek, di luar repositori;
- kunci tidak pernah ditulis di repositori, percakapan, atau dokumen;
- mengganti kunci berarti mengenkripsi ulang seluruh data, bukan sekadar mengubah isi `.env`.

## Memeriksa cadangan

Setiap kali dibuat, cadangan dibaca ulang dan setiap nilai rahasia dicoba dibuka. Pemeriksaan yang sama dapat dijalankan sendiri:

```bash
cd /opt/smart/app/apps/backend
sudo -u smart .venv/bin/python -m scripts.cadangan --periksa /opt/smart/cadangan/cadangan-YYYYMMDD-HHMM.json.gz
```

Membuat cadangan di luar jadwal: jalankan perintah yang sama tanpa `--periksa`.

## Memulihkan

1. Pastikan `KUNCI_ENKRIPSI` sama dengan saat cadangan dibuat, lalu jalankan `--periksa`.
2. Siapkan skema dengan `alembic upgrade head`.
3. Sisipkan kembali isi tabel dari JSON menurut urutan kunci asing.
4. Ekstrak berkas unggahan ke folder `UPLOAD_DIR`.

Cadangan berada di server yang sama dengan backend, jadi salin berkala ke tempat lain.
