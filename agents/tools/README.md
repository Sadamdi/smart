# agents/tools : katalog alat

Jalankan dari akar repo dengan Git Bash. Butuh Python 3.12 dan Pillow, Node 22 ke atas, Edge atau Chrome, dan ffmpeg untuk video.

## Aplikasi

| Alat | Fungsi | Menyentuh produksi |
| --- | --- | --- |
| `peramban.mjs` | peramban tanpa jendela untuk skrip uji: buka, klik, ketik, ganti tema dan ukuran, foto | tergantung alamatnya |
| `periksa-web.mjs` | periksa cepat beberapa halaman di laptop dan HP, terang dan gelap | hanya membaca |
| `basis-data-uji.sh mulai` / `henti` | PostgreSQL uji di port 55432, data di folder `.pg-uji` di sebelah repo | tidak |
| `env-uji.sh` | variabel aman untuk backend lokal, dimuat dengan titik | tidak |
| `buat_tabel_uji.py` | dipanggil `basis-data-uji.sh`; menolak basis data lain | tidak |
| `cek-commit.sh [basis]` | atribusi AI, istilah terlarang, rahasia, nama internal sebelum push | tidak |
| `pasang-backend.sh LAMA BARU [--ya]` | menyalin berkas backend yang berubah dan memulai ulang layanan | ya, hanya dengan `--ya` |
| `pasang-web.sh smart` atau `doktoral` `[commit] [--ya]` | memasang web ke hosting | ya, hanya dengan `--ya` |
| `peta.py [--periksa]` | menyusun `../PETA-KODE.md` dari kode | tidak |
| `hp.sh` | HP dan emulator: nyalakan, pasang, foto, rekam, galat; pilih perangkat lewat env `HP` | tidak |
| `jajar.py keluar.png TINGGI a.png b.png` | menjajarkan gambar layar | tidak |
| `catat_pelajaran.py "isi" --tag web` | menambah `../PELAJARAN.md` | tidak |

## Aset, maskot, dan animasi

Panduannya di `../DESAIN-DAN-ASET.md` dan `../MASKOT-DAN-ANIMASI.md`. Tidak ada yang menyentuh produksi.

| Alat di `aset/` | Fungsi |
| --- | --- |
| `nyala.py` | maskot: ekspresi, benda, dan gerak menjadi SVG, PNG, WebP, GIF, MP4, atau sprite |
| `poster.py` | poster dan video pendek bertema Laut Senja |
| `rekam-web.mjs` | merekam animasi web atau SVG menjadi MP4, WebP, atau GIF |
| `render.py` | SVG ke PNG, uji ikon, lembar SVG; juga pustaka alat lain |
| `periksa_aset.py` | SVG rusak, salinan logo tertinggal, token belum dibangun, aset besar atau tidak terpakai |
| `kontras.py` | kontras warna token menurut WCAG |

Pembangun desain dan logo ada di `design/revamp/`, `design/logo/`, dan `design/token/`.

## Menjalankan aplikasi di laptop dengan basis data uji

```bash
bash agents/tools/basis-data-uji.sh mulai
. agents/tools/env-uji.sh; cd apps/backend && uv run uvicorn app.main:app --port 8000
```

```bash
cd apps/web && NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1 npm run dev
```

Contoh skrip uji alur sendiri, disimpan di `agents/work/<YYYY-MM-DD>-<topik>/`:

```js
import { buka } from "../../tools/peramban.mjs";
const h = await buka({ port: 9401 });
await h.ukuran(390, 844, true); await h.tema("dark"); await h.ke("/masuk");
console.log(await h.sampai("document.body.innerText.includes('Masuk')"), h.galat);
await h.foto("masuk", true); h.tutup(); process.exit(0);
```

## Aturan alat baru

- Dipakai lebih dari sekali: taruh di sini, beri penjelasan di baris atas, dan daftarkan di tabel. Sekali pakai: `agents/work/<YYYY-MM-DD>-<topik>/`.
- Tanpa rahasia di dalamnya. Yang mengubah produksi wajib berhenti di rencana sampai diberi `--ya`.
- Uji juga dengan kasus yang pasti salah, supaya tidak lulus palsu.
- Jangan menaruh alat penting di folder sementara; pernah hampir hilang karena itu.
