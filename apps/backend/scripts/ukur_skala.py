"""Mengukur waktu mesin rekomendasi dan pencegah program ganda pada data tiruan berukuran besar (5.000 dan 20.000 beasiswa).

Tanpa basis data dan tanpa jaringan, jadi aman dijalankan di mana saja, termasuk server produksi:
    uv run python -m scripts.ukur_skala            # 5.000 dan 20.000
    uv run python -m scripts.ukur_skala 50000      # ukuran lain

Yang diukur per ukuran: susun() untuk profil mahasiswa dan profil dosen (kelayakan, kemiripan teks, urutan, buang ganda),
pembuatan indeks ganda, dan pencarian satu nama baru di indeks. Kolom dingin adalah hitungan pertama setelah proses
mulai (cache teks beasiswa masih kosong); kolom lain adalah waktu terbaik dari tiga kali hitung dengan cache terisi. Waktu kueri basis data dan sisipan hasil ke tabel
rekomendasi tidak termasuk; ukur di server dengan scripts/ukur_latensi.py.
"""

import random
import sys
import time
import tracemalloc
import uuid
from datetime import date, timedelta

from app.rekomendasi.embedding import kemas_jarang
from app.rekomendasi.ganda import IndeksGanda, ciri
from app.rekomendasi.kelayakan import ProfilKelayakan
from app.rekomendasi.mesin import MasukanBeasiswa, susun

HARI = date(2026, 12, 22)
NEGARA = ["Indonesia", "Jepang", "Inggris", "Jerman", "Amerika Serikat", "Australia", "Korea Selatan", "Internasional"]
PENYELENGGARA = ["Kementerian", "Yayasan", "Universitas", "Pemerintah", "Lembaga", "Perusahaan", "Badan", "Akademi"]
BIDANG = ["teknik", "kedokteran", "ekonomi", "hukum", "pendidikan", "informatika", "pertanian", "seni", "fisika", "agama"]
JENIS = ["Scholarship", "Fellowship", "Beasiswa", "Award", "Grant", "Bursary"]
JENJANG = [["S1"], ["S2"], ["S3"], ["S2", "S3"], ["pascadoktoral"], ["S1", "S2"]]


def tiruan(n: int, acak: random.Random) -> list[MasukanBeasiswa]:
    hasil = []
    for i in range(n):
        jenjang = acak.choice(JENJANG)
        syarat: list[tuple[str, dict | None]] = [("jenjang", {"nilai": jenjang})]
        if acak.random() < 0.6:
            syarat.append(("ipk_minimum", {"nilai": round(acak.uniform(2.75, 3.6), 2)}))
        if acak.random() < 0.4:
            syarat.append(("usia_maksimum", {"nilai": acak.choice([25, 30, 35, 40, 45])}))
        if acak.random() < 0.3:
            syarat.append(("sertifikat_bahasa", {"jenis": "ielts", "nilai": acak.choice([6.0, 6.5, 7.0])}))
        if acak.random() < 0.2:
            syarat.append(("semester_minimum", {"nilai": acak.choice([2, 3, 4])}))
        bidang = acak.sample(BIDANG, 2)
        nama = f"{PENYELENGGARA[i % 8]} {i} {acak.choice(JENIS)} {bidang[0].title()} {jenjang[0]}"
        hasil.append(
            MasukanBeasiswa(
                id=uuid.uuid4(),
                nama=nama,
                penyelenggara=f"{acak.choice(PENYELENGGARA)} {i % 997}",
                manfaat=f"Biaya kuliah dan tunjangan untuk bidang {bidang[0]} dan {bidang[1]}.",
                tenggat=None if acak.random() < 0.3 else HARI + timedelta(days=acak.randint(-30, 300)),
                syarat=syarat,
                negara=acak.choice(NEGARA),
                tautan=f"https://contoh{i % 400}.org/program/{i}",
            )
        )
    return hasil


def waktu(fungsi, ulang: int = 3) -> float:
    terbaik = float("inf")
    for _ in range(ulang):
        t = time.perf_counter()
        fungsi()
        terbaik = min(terbaik, time.perf_counter() - t)
    return terbaik


def ukur(n: int) -> dict:
    acak = random.Random(n)  # noqa: S311 (data tiruan, bukan kriptografi)
    data = tiruan(n, acak)
    mahasiswa = ProfilKelayakan(jenjang="S1", semester=5, ipk=3.4, jenis_kampus="negeri", negara_domisili="Indonesia",
                                tanggal_lahir=date(2004, 5, 1), skor_bahasa={"ielts": 6.5}, jenjang_tuju=["S2"])  # fmt: skip
    dosen = ProfilKelayakan(jenjang="S2", ipk=3.6, peran="dosen", jenjang_tuju=["S3"], tanggal_lahir=date(1990, 1, 1),
                            status_kepegawaian="tetap_pns", tahun_mulai_mengabdi=2018, tujuan_studi="luar_negeri")  # fmt: skip
    hasil = {"n": n}
    kemas_jarang.cache_clear()
    ciri.cache_clear()
    t = time.perf_counter()
    susun(mahasiswa, ["informatika"], "Teknik Informatika", data, HARI)
    hasil["dingin_detik"] = time.perf_counter() - t  # pertama kali setelah proses mulai, cache masih kosong
    hasil["mahasiswa_detik"] = waktu(lambda: susun(mahasiswa, ["informatika"], "Teknik Informatika", data, HARI))
    hasil["dosen_detik"] = waktu(lambda: susun(dosen, ["pendidikan", "agama"], "Pendidikan Agama Islam", data, HARI))
    tracemalloc.start()
    susun(mahasiswa, ["informatika"], "Teknik Informatika", data, HARI)
    hasil["memori_puncak_mb"] = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
    indeks = IndeksGanda()

    def bangun() -> None:
        nonlocal indeks
        indeks = IndeksGanda()
        for b in data:
            indeks.tambah(b.id, b.nama, b.penyelenggara, b.tautan)

    hasil["indeks_ganda_detik"] = waktu(bangun, 1)
    t = time.perf_counter()
    for i in range(200):
        indeks.cari(f"Program Uji {i} Scholarship Informatika", None, None)
    hasil["cari_ganda_ms"] = (time.perf_counter() - t) / 200 * 1000
    return hasil


def main(ukuran: list[int]) -> None:
    print("n        dingin    mahasiswa  dosen    memori   indeks   cari")
    for n in ukuran:
        h = ukur(n)
        print(
            f"{h['n']:<8} {h['dingin_detik']:6.2f} s {h['mahasiswa_detik']:7.2f} s {h['dosen_detik']:6.2f} s {h['memori_puncak_mb']:6.1f} MB "
            f"{h['indeks_ganda_detik']:6.2f} s {h['cari_ganda_ms']:5.2f} ms",
            flush=True,
        )


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [5000, 20000])
