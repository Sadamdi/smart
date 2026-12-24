# Warna Laut Senja, rincian lengkap beasiswa, dan perbaikan Asisten

| Atribut | Nilai |
| --- | --- |
| **Versi** | v1.26.0 |
| **Tanggal** | 2026-12-24 |
| **Status** | In Progress |
| **Author** | Tim SMART |
| **Sumber bisnis** | Masukan tim dan arahan pengguna 24 Desember 2026; FR-SM-01 sampai 03 |
| **Tipe** | Feature |
| **Module** | backend, mobile, web, docs |
| **Branch** | `feat/beranda-jelajah-asisten` |
| **PR / Commit** | Belum ada |
| **Last Updated** | 2026-12-24 |

## 1. Tujuan

Tampilan yang punya ciri sendiri, detail beasiswa selengkap laman resminya, dan Asisten yang tidak kehilangan pesan.

## 2. Ringkasan

- Desain memakai satu keluarga gradien: navy sebagai warna utama, ungu dan pink sebagai pendukung. Kuning cahaya ekor Nyala menandai tombol utama, pilihan aktif, dan tenggat.
- Halaman Untukmu diringkas. Wilayah dan urutan dipilih lewat titik tiga di samping judul, bentuk kartu atau daftar dipilih di Pengaturan.
- Desain baru mencakup Beranda semua peran, Jelajah dengan bola dunia, Asisten, dan halaman detail, untuk HP dan web, terang dan gelap.
- Rincian beasiswa (manfaat, syarat, berkas, jadwal, cara mendaftar, kuota, kontak) dibaca dari laman resmi. Butir tanpa kutipan yang terbukti dibuang.
- Beasiswa dalam negeri dapat disaring menurut provinsi kantor penyelenggaranya.
- Asisten di HP mengosongkan kotak ketik begitu pesan dikirim. Pesan yang gagal atau dihentikan kembali ke kotak ketik beserta lampirannya.
- Saran pertanyaan memakai nama lengkap beasiswa.
- Migrasi: 0022, menambah satu kolom kosong. Perubahan yang merusak: tidak.

## 3. Rencana

- [x] Desain di FigCraft beserta gradien
- [x] Backend rincian dan provinsi, dengan tes dan migrasi di basis data uji
- [x] Perbaikan kirim pesan Asisten di HP
- [ ] Masukan tim atas desain
- [ ] Token warna dan tampilan baru di web
- [ ] Token warna dan tampilan baru di HP
- [ ] Migrasi dan pembacaan ulang rincian di produksi
- [ ] Sumber beasiswa tambahan

## 4. Dokumen terkait

- `apps/docs/features/03-beasiswa-pemantauan/3. rincian-dan-provinsi.md`
- `design/smart-ui.figcraft`
