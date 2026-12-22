# Desain SMART

| Berkas | Isi |
| --- | --- |
| `smart-ui.figcraft` | Satu-satunya berkas desain: semua layar mobile (390 x 844) dan web (1280 x 800) untuk mahasiswa, dosen, dan admin, mode terang dan gelap. Buka dengan `figcraft.exe` |
| `PRD-REVAMP-UI-2.md` | Gaya, susunan layar, gerak, dan kebutuhan server |
| `revamp/` | Sumber layar (HTML di Python) dan `bangun.py` yang mengubahnya menjadi lapisan FigCraft |
| `logo/` | Maskot Nyala, tulisan "smart", ikon aplikasi, dan versi animasi |
| `token/smart-token.json` | Sumber tunggal token warna web dan mobile |
| `render/` | PNG setiap layar |

```powershell
python revamp/bangun.py
```

Data di layar adalah contoh. Folder `tema/` berisi eksplorasi tema sebelum gaya dipilih.
