# Email otomatis aktif dan tampilan surat baru

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.25.2 |
| **Tanggal** | 2026-12-24 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Arahan pengguna 24 Desember 2026; FR-SM-05, FR-SM-14 |
| **Tipe** | Feature |
| **Module** | backend, web, docs |
| **Branch** | `adam/email-template` |
| **PR / Commit** | #185, #186, #187 |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Menyalakan pengiriman email lewat Gmail SMART dan membuat semua surat mudah dibaca, jelas asalnya, dan aman ditindaklanjuti.

## 2. Ringkasan

- Satu tata letak untuk semua surat: maskot dan nama SMART, judul, isi, tombol dengan alamat cadangan, kode, rincian, peringatan, dan alasan surat dikirim.
- Surat kata sandi menyebut akun, waktu permintaan, dan masa berlakunya. Surat perubahan akun menyebut waktu perubahannya.
- Pengingat tenggat menampilkan tiap beasiswa dengan tanggal dan sisa harinya.
- Logo ditanam di dalam surat, jadi tetap tampil tanpa mengambil gambar dari situs.
- Tersedia versi teks biasa, versi gelap, dan teks pratinjau di kotak masuk.
- Bidang baru bersifat opsional, jadi backend dan web dapat dipasang bergantian.
- Perubahan yang merusak: tidak. Tidak ada migrasi basis data dan tidak perlu APK baru.

## 3. Rencana

- [x] Template dan isi surat
- [x] Tes backend dan web
- [x] Pasang di produksi dan uji kirim setiap jenis surat
- [x] Pengingat tenggat lewat email mati secara bawaan, untuk akun lama dan akun baru
- [ ] Pasang bawaan untuk akun baru di produksi

## 4. Dokumen terkait

- `apps/docs/features/01-auth/1. kode-akses.md`
