# Token warna SMART

`smart-token.json` adalah satu-satunya sumber warna untuk web, mobile, dan berkas desain FigCraft. Setiap warna punya nilai mode terang dan gelap.

## Mengubah warna

1. Ubah nilai di `smart-token.json`.
2. Jalankan dari akar repositori:

   ```
   node design/token/bangun-token.mjs
   ```

   Perintah ini menulis ulang dua berkas berikut. Keduanya tidak disunting langsung.

   | Berkas keluaran | Dipakai oleh |
   | --- | --- |
   | `apps/web/src/app/token.css` | `globals.css` (variabel CSS dan kelas Tailwind) |
   | `apps/mobile/lib/core/theme/token_warna.g.dart` | Kelas `Palet` di `app_theme.dart` |

3. Bangun ulang berkas desain bila perlu: `python design/build_figcraft.py`.

Untuk memeriksa tanpa menulis: `node design/token/bangun-token.mjs --periksa`. Uji `apps/web/src/app/token.test.ts` dan `apps/mobile/test/token_warna_test.dart` gagal bila keluaran tidak sesuai dengan token.

## Catatan nilai

- `primary` adalah warna teks dan tautan, `fill` adalah latar tombol. Web memakai keduanya secara terpisah.
- `primary-tunggal` dipakai mobile, yang masih memakai satu warna utama untuk teks dan latar tombol. Pada mode gelap nilainya di antara `primary` dan `fill` agar terbaca di keduanya.
- `hero-datar` adalah latar hero tanpa gradasi di mobile; web memakai gradasi `hero-a` ke `hero-b`.
