"""Mengenkripsi nilai lama yang masih polos pada semua kolom Rahasia, dan mengisi sidik email serta nomor identitas.

Aman diulang: nilai yang sudah terenkripsi dilewati. Tanpa --terapkan hanya menghitung. Isi data tidak pernah dicetak.

    python -m scripts.enkripsi_data                    # hitung saja
    python -m scripts.enkripsi_data --terapkan         # enkripsi dalam satu transaksi, lalu periksa hasilnya
    python -m scripts.enkripsi_data --buka --terapkan  # kebalikannya, hanya sebelum menurunkan migrasi 0020
"""

import argparse

from sqlalchemy import create_engine, text

from app.core.config import get_settings
from app.core.kolom import AWALAN, Rahasia, buka, sandikan, sidik
from app.models import Base

SIDIK = {
    "pengguna": ("email", "email_sidik", "email"),
    "profil_dosen": ("nomor_identitas", "nomor_sidik", "nomor_identitas"),
    "dosen_instansi": ("nomor_identitas", "nomor_sidik", "nomor_identitas"),
}


def kolom_rahasia() -> dict[str, dict[str, str]]:
    """{tabel: {kolom: konteks}} langsung dari model, jadi kolom rahasia baru otomatis ikut."""
    hasil: dict[str, dict[str, str]] = {}
    for nama, t in Base.metadata.tables.items():
        isi = {k.name: k.type.konteks for k in t.columns if isinstance(k.type, Rahasia)}
        if isi:
            hasil[nama] = isi
    return hasil


def olah_tabel(koneksi, tabel: str, kolom: dict[str, str], membuka: bool, terapkan: bool) -> tuple[int, int]:
    """Mengembalikan (jumlah baris, jumlah nilai yang diubah). SQL mentah agar `diubah_pada` tidak ikut berganti."""
    sidik_tabel = SIDIK.get(tabel)
    pilih = ["id", *kolom] + ([sidik_tabel[1]] if sidik_tabel else [])
    baris = koneksi.execute(text(f"select {', '.join(pilih)} from {tabel}")).mappings().all()  # noqa: S608
    n = 0
    ubah: list[dict] = []
    for b in baris:
        baru = {k: b[k] for k in pilih}
        for k, konteks in kolom.items():
            v = b[k]
            if v is None or v.startswith(AWALAN) is not membuka:
                continue
            baru[k] = buka(v, konteks) if membuka else sandikan(v, konteks)
            n += 1
        if sidik_tabel:
            asal, tujuan, konteks = sidik_tabel
            baru[tujuan] = None if membuka else sidik(buka(b[asal], kolom[asal]), konteks)
            n += baru[tujuan] != b[tujuan]
        if baru != dict(b):
            ubah.append(baru)
    if terapkan and ubah:
        atur = ", ".join(f"{k} = :{k}" for k in pilih if k != "id")
        for i in range(0, len(ubah), 500):
            koneksi.execute(text(f"update {tabel} set {atur} where id = :id"), ubah[i : i + 500])  # noqa: S608
    return len(baris), n


def jalankan(koneksi, membuka: bool = False, terapkan: bool = False) -> int:
    total = 0
    for tabel, kolom in kolom_rahasia().items():
        baris, n = olah_tabel(koneksi, tabel, kolom, membuka, terapkan)
        total += n
        print(f"{tabel}: {baris} baris, {n} nilai {'diubah' if terapkan else 'perlu diubah'}")
    if terapkan and not membuka:
        # vektor profil adalah turunan isi profil dan tidak pernah dibaca, jadi tidak perlu disimpan
        koneksi.execute(text("update pengguna set vektor_profil = null where vektor_profil is not null"))
        sisa = sum(olah_tabel(koneksi, t, k, False, False)[1] for t, k in kolom_rahasia().items())
        if sisa:
            raise RuntimeError(f"Masih ada {sisa} nilai polos; transaksi dibatalkan")
    return total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--terapkan", action="store_true")
    ap.add_argument("--buka", action="store_true")
    a = ap.parse_args()
    s = get_settings()
    if not s.database_url:
        raise SystemExit("DATABASE_URL belum diisi")
    with create_engine(s.database_url).begin() as koneksi:
        total = jalankan(koneksi, a.buka, a.terapkan)
    print("Total", total, "diterapkan" if a.terapkan else "(belum diterapkan, tambahkan --terapkan)")


if __name__ == "__main__":
    main()
