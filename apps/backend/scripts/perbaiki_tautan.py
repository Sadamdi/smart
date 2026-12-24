"""Menerapkan hasil pemeriksaan tautan beasiswa terbit supaya setiap beasiswa membuka lamannya sendiri.

Keputusannya ada di scripts/data/perbaikan_tautan.tsv, satu baris per beasiswa dan aksi: `tautan` mengganti tautan
resmi, `nama` dan `manfaat` memperbaiki teksnya, `jenjang` mengganti jenjang (dipisah koma), `syarat` menyisakan hanya
jenis persyaratan yang disebut, `tolak` menarik entri yang bukan beasiswa, ganda, atau tidak terbuka untuk WNI, `antre`
mengembalikan entri ke antrean admin, dan `kedaluwarsa` menutup program yang pendaftarannya sudah selesai. Baris hanya diterapkan bila beasiswanya masih terbit dan tautannya
masih sama dengan saat diperiksa, jadi suntingan admin sesudahnya tidak tertimpa dan skrip aman dijalankan ulang.

Pemakaian (dari apps/backend): python -m scripts.perbaiki_tautan [--terapkan]
Tanpa --terapkan hanya menampilkan rencana. Sebelum menerapkan, buat cadangan dengan scripts.cadangan.
"""

import csv
import sys
import uuid
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, Persyaratan
from app.rekomendasi.penyelenggara import situs_penyelenggara
from app.rekomendasi.tautan import alamat_umum_portal

DATA = Path(__file__).parent / "data" / "perbaikan_tautan.tsv"
STATUS = {"tolak": "ditolak", "kedaluwarsa": "kedaluwarsa", "antre": "menunggu_validasi"}
AKSI = ("tautan", "nama", "manfaat", "jenjang", "syarat", *STATUS)
JENJANG = {"D3", "D4", "S1", "S2", "S3", "pascadoktoral"}


def baca_keputusan(berkas: Path = DATA) -> list[dict]:
    hasil = []
    with berkas.open(encoding="utf-8", newline="") as f:
        for baris in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if not baris or baris[0].startswith("#"):
                continue
            pid, aksi, lama, nilai = baris[:4]
            if aksi not in AKSI or not nilai:
                raise ValueError(f"Baris tidak sah: {baris}")
            if aksi == "tautan" and (not nilai.startswith(("http://", "https://")) or alamat_umum_portal(nilai)):
                raise ValueError(f"Tautan baru tidak boleh beranda atau daftar portal: {nilai}")
            if aksi == "jenjang" and not set(nilai.split(",")) <= JENJANG:
                raise ValueError(f"Jenjang tidak dikenal: {nilai}")
            hasil.append({"id": uuid.UUID(pid), "aksi": aksi, "lama": lama, "nilai": nilai})
    return hasil


def terapkan(b: Beasiswa | None, k: dict) -> str:
    """Menerapkan satu keputusan pada objeknya. Mengembalikan aksi, atau alasan dilewati."""
    if b is None:
        return "dilewati: tidak ada"
    if b.status != "terbit":
        return "dilewati: tidak lagi terbit"
    if b.tautan_resmi != k["lama"]:
        return "dilewati: tautan sudah berubah"
    if k["aksi"] == "tautan":
        b.tautan_resmi = k["nilai"]
        b.situs_penyelenggara = situs_penyelenggara(b.nama, b.penyelenggara, b.tautan_resmi)
        b.tanggal_diperiksa = datetime.now(UTC)
    elif k["aksi"] in STATUS:
        b.status = STATUS[k["aksi"]]
        b.alasan_ditandai = k["nilai"]
    elif k["aksi"] != "syarat":
        baru = k["nilai"].split(",") if k["aksi"] == "jenjang" else k["nilai"]
        if getattr(b, k["aksi"]) == baru:
            return f"dilewati: {k['aksi']} sudah benar"
        setattr(b, k["aksi"], baru)
    return k["aksi"]


def terapkan_syarat(sesi: Session, k: dict) -> None:
    """Menyamakan tabel persyaratan dengan keputusan `jenjang` dan `syarat`."""
    if k["aksi"] == "syarat":
        sesi.execute(
            delete(Persyaratan).where(Persyaratan.beasiswa_id == k["id"], Persyaratan.jenis.not_in(k["nilai"].split(",")))
        )
    elif k["aksi"] == "jenjang":
        for p in sesi.scalars(select(Persyaratan).where(Persyaratan.beasiswa_id == k["id"], Persyaratan.jenis == "jenjang")):
            p.nilai_batas = {"nilai": k["nilai"].split(",")}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    simpan = "--terapkan" in sys.argv
    with Session(create_engine(get_settings().database_url)) as sesi:
        hitung: Counter[str] = Counter()
        for k in baca_keputusan():
            b = sesi.get(Beasiswa, k["id"])
            nama = b.nama if b else "-"
            hasil = terapkan(b, k)
            if hasil == k["aksi"]:
                terapkan_syarat(sesi, k)
            hitung[hasil] += 1
            print(f"{hasil:<12} {nama[:60]} | {k['nilai'][:120]}")
        print(dict(hitung))
        if simpan:
            sesi.commit()
            print("Perubahan disimpan.")
        else:
            sesi.rollback()
            print("Hanya rencana. Tambahkan --terapkan untuk menyimpan.")


if __name__ == "__main__":
    main()
