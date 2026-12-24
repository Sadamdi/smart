"""Menambahkan beasiswa hasil kurasi tim dari scripts/data/kurasi.tsv.

Setiap baris sudah dibaca tim di laman resminya. Kolom `periksa` menentukan perlakuannya:
- `robot`: laman dibuka lagi saat skrip berjalan. Beasiswa terbit hanya bila kutipan syarat (dan kutipan tenggat bila ada)
  benar-benar masih tertulis di sana; bila tidak, masuk antrean validasi.
- `peramban`: laman menolak pengambilan otomatis dan sudah dibaca lewat peramban, jadi terbit tanpa dibuka ulang.
- `antre`: selalu masuk antrean validasi.

Beasiswa yang sudah terbit tidak diubah. Temuan yang masih mengantre dilengkapi, bukan digandakan. Aman diulang.
Jalankan scripts.perbaiki_tautan lebih dulu supaya beasiswa lama yang tautannya baru diperbaiki ikut dikenali.

Pemakaian (dari apps/backend): python -m scripts.impor_kurasi [--terapkan]
Tanpa --terapkan hanya menampilkan rencana.
"""

import csv
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, Persyaratan, Sumber
from app.rekomendasi.penyelenggara import situs_penyelenggara
from app.rekomendasi.tautan import kata_pembeda
from app.rekomendasi.wilayah import NEGARA_UMUM
from app.services import laman
from app.services.admin import HARI_MINIMAL_TERBIT
from app.services.pemantau_ai import _sidik, ada_kutipan

DATA = Path(__file__).parent / "data" / "kurasi.tsv"
URL_SUMBER = "kurasi://tim-smart"
PERIKSA = ("robot", "peramban", "antre")
JENJANG = ("D3", "D4", "S1", "S2", "S3")
TEKS_MAKS = 200_000


@dataclass(frozen=True)
class Kurasi:
    nama: str
    penyelenggara: str
    negara: str
    jenjang: list[str]
    tautan: str
    tenggat: date | None
    kutipan_tenggat: str
    kutipan_syarat: str
    manfaat: str | None
    periksa: str


def baca(berkas: Path = DATA) -> list[Kurasi]:
    hasil = []
    with berkas.open(encoding="utf-8", newline="") as f:
        for baris in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if not baris or baris[0].startswith("#"):
                continue
            nama, penyelenggara, negara, jenjang, tautan, tenggat, kt, ks, manfaat, periksa = baris
            k = Kurasi(
                nama=nama,
                penyelenggara=penyelenggara,
                negara=negara,
                jenjang=jenjang.split(","),
                tautan=tautan,
                tenggat=date.fromisoformat(tenggat) if tenggat else None,
                kutipan_tenggat=kt,
                kutipan_syarat=ks,
                manfaat=manfaat or None,
                periksa=periksa,
            )
            if periksa not in PERIKSA or negara not in NEGARA_UMUM or not set(k.jenjang) <= set(JENJANG):
                raise ValueError(f"Baris tidak sah: {nama}")
            if periksa != "antre" and (not ks or bool(k.tenggat) != bool(kt)):
                raise ValueError(f"Kutipan belum lengkap: {nama}")
            if k.tenggat and str(k.tenggat.day) not in kt:
                raise ValueError(f"Kutipan tenggat tidak memuat tanggalnya: {nama}")
            hasil.append(k)
    return hasil


def alasan_antre(k: Kurasi, teks: str | None, hari_ini: date) -> str | None:
    """None bila boleh langsung terbit; selain itu alasan masuk antrean validasi."""
    if k.periksa == "antre":
        return "Kurasi tim, menunggu validasi"
    if k.tenggat and k.tenggat < hari_ini + timedelta(days=HARI_MINIMAL_TERBIT):
        return "Tenggat terlalu dekat atau sudah lewat"
    if k.periksa == "robot":
        if teks is None:
            return "Laman resmi belum bisa dibuka"
        if not ada_kutipan(k.kutipan_syarat, teks):
            return "Kutipan syarat tidak lagi ada di laman resmi"
        if k.tenggat and not ada_kutipan(k.kutipan_tenggat, teks):
            return "Kutipan tenggat tidak lagi ada di laman resmi"
    return None


def _baku(url: str) -> str:
    u = urlparse(url.lower())
    return f"{u.netloc.removeprefix('www.')}{u.path.rstrip('/')}?{u.query}"


def _laman_sama(a: str, b: str) -> bool:
    """Laman yang sama; dua bagian (#) yang berbeda di satu laman adalah program yang berbeda."""
    pa, pb = urlparse(a).fragment, urlparse(b).fragment
    return _baku(a) == _baku(b) and not (pa and pb and pa != pb)


def cari_sama(k: Kurasi, calon: list[Beasiswa]) -> Beasiswa | None:
    """Beasiswa yang sama: namanya persis, atau lamannya sama dan sebagian besar kata namanya sama."""
    kata = set(kata_pembeda(k.nama))
    dari_laman = None
    for b in calon:
        if b.nama.lower() == k.nama.lower() and b.negara == k.negara:
            return b
        if dari_laman is None and _laman_sama(b.tautan_resmi, k.tautan):
            lain = set(kata_pembeda(b.nama))
            if kata and lain and len(kata & lain) * 2 >= min(len(kata), len(lain)):
                dari_laman = b
    return dari_laman


def isi(b: Beasiswa, k: Kurasi, alasan: str | None) -> None:
    b.nama = k.nama
    b.penyelenggara = k.penyelenggara
    b.negara = k.negara
    b.jenjang = k.jenjang
    b.tautan_resmi = k.tautan
    b.manfaat = k.manfaat or b.manfaat
    b.situs_penyelenggara = situs_penyelenggara(k.nama, k.penyelenggara, k.tautan)
    b.tenggat = k.tenggat if alasan is None else None
    b.status = "menunggu_validasi" if alasan else "terbit"
    b.alasan_ditandai = alasan
    b.tanggal_diperiksa = datetime.now(UTC)


def _teks(k: Kurasi) -> str | None:
    if k.periksa != "robot":
        return None
    try:
        return laman.ambil_teks(k.tautan, maks=TEKS_MAKS)
    except (laman.LamanGagal, OSError):
        return None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    url = get_settings().database_url
    if not url:
        raise SystemExit("DATABASE_URL belum diisi")
    daftar = baca()
    with ThreadPoolExecutor(8) as kolam:
        teks = list(kolam.map(_teks, daftar))
    hitung: Counter[str] = Counter()
    with Session(create_engine(url)) as sesi:
        s = sesi.scalar(select(Sumber).where(Sumber.url == URL_SUMBER))
        if s is None:
            s = Sumber(nama="Daftar kurasi tim SMART (tautan resmi)", url=URL_SUMBER, jenis="tautan_keluar", aktif=True)
            sesi.add(s)
            sesi.flush()
        aktif = list(
            sesi.scalars(
                select(Beasiswa).where(Beasiswa.status.in_(("terbit", "menunggu_validasi"))).order_by(Beasiswa.status.desc())
            )
        )
        for k, t in zip(daftar, teks, strict=True):
            alasan = alasan_antre(k, t, date.today())
            b = cari_sama(k, aktif)
            if b is not None and (b.status == "terbit" or alasan):
                hitung["dilewati"] += 1
                print(f"dilewati  {k.negara}: {k.nama} (sudah {b.status}: {b.nama[:60]})")
                continue
            sidik = _sidik(k.nama, k.tautan)
            if b is None:
                if sesi.scalar(select(func.count()).where(Beasiswa.sumber_id == s.id, Beasiswa.sidik_isi == sidik)):
                    hitung["dilewati"] += 1
                    print(f"dilewati  {k.negara}: {k.nama} (pernah diimpor dan sudah ditutup atau ditolak)")
                    continue
                b = Beasiswa(sumber_id=s.id, sidik_isi=sidik)
                sesi.add(b)
                aksi = "baru"
            else:
                aksi = "dilengkapi"
            isi(b, k, alasan)
            sesi.flush()
            punya = select(Persyaratan.id).where(Persyaratan.beasiswa_id == b.id, Persyaratan.jenis == "jenjang")
            if sesi.scalar(punya.limit(1)) is None:
                sesi.add(
                    Persyaratan(beasiswa_id=b.id, jenis="jenjang", nilai_batas={"nilai": k.jenjang}, dapat_dikejar=False)
                )
            aktif.append(b)
            hitung[f"{aksi}, {b.status}"] += 1
            print(f"{aksi:<10}{k.negara}: {k.nama} -> {b.status}{f' ({alasan})' if alasan else ''}")
        print(dict(hitung))
        if "--terapkan" in sys.argv:
            sesi.commit()
            print("Perubahan disimpan.")
        else:
            sesi.rollback()
            print("Hanya rencana. Tambahkan --terapkan untuk menyimpan.")


if __name__ == "__main__":
    main()
