"""Merapikan beasiswa terbit hasil validasi AI dengan aturan yang dapat diulang (tanpa memanggil AI).

Aturan:
1. Duplikat: disisakan satu, sisanya ditolak. Program dianggap sama menurut app/rekomendasi/ganda.py: angka,
   nomor angkatan, kata jalur atau bidang, dan tahun yang berbeda berarti program berbeda, sedangkan nama generik pendek
   hanya duplikat bila penyelenggara atau domain tautan resminya sama. Yang disisakan adalah periode terbaru (tahun
   terbesar pada nama, lalu tenggat terbaru), lalu yang lebih dulu tercatat.
2. Program tahun lampau tanpa tenggat (tahun terbesar pada nama kurang dari tahun ini) menjadi kedaluwarsa.
3. Bukan beasiswa (pelatihan, sertifikasi, sesi informasi) ditolak.
4. Nama terlalu pendek (satu atau dua kata) diberi awalan penyelenggara supaya jelas.
5. Penyelenggara yang diwarisi dari laman sumber UIN Malang pada tautan luar dikosongkan (tidak diketahui).
6. Program yang namanya menyebut postdoc diberi jenjang pascadoktoral.

Aman dijalankan ulang: hanya beasiswa berstatus terbit yang diperiksa, dan hasil yang sudah rapi tidak berubah lagi.

Pemakaian (dari apps/backend): uv run python -m scripts.rapikan_terbit [--terapkan]
Tanpa --terapkan hanya menampilkan rencana.
"""

import re
import sys
from datetime import date
from urllib.parse import urlparse

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa
from app.rekomendasi.ganda import sama_program, tahun_terbaru
from app.rekomendasi.kelayakan import program_pascadoktoral

BUKAN_BEASISWA = ("certification", "sertifikasi", "information session", "sesi informasi")
NAMA_UMUM = {"graduate", "under graduate", "undergraduate", "research", "grants", "beasiswa"}


def _kunci(nama: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", nama.lower()).strip()


def _urutan_simpan(b) -> tuple:
    """Periode terbaru lebih dulu: tahun terbesar pada nama, lalu tenggat terbaru, lalu yang lebih dulu tercatat."""
    tenggat = b.tenggat.toordinal() if b.tenggat else 0
    dibuat = b.dibuat_pada.timestamp() if b.dibuat_pada else 0.0
    return (-tahun_terbaru(b.nama), -tenggat, dibuat)


def susun_rencana(baris: list, hari: date) -> list[tuple[str, object, str]]:
    """Rencana perubahan untuk daftar beasiswa terbit. Murni agar dapat diuji tanpa basis data."""
    rencana: list[tuple[str, object, str]] = []
    sudah: set = set()
    # 3 dan 2 lebih dulu supaya tidak ikut dihitung sebagai duplikat
    for b in baris:
        k = _kunci(b.nama)
        pelatihan_saja = "pelatihan" in k and "beasiswa" not in k and "scholarship" not in k and "full" not in k
        if pelatihan_saja or any(x in k for x in BUKAN_BEASISWA):
            rencana.append(("tolak", b, "Bukan beasiswa (pelatihan, sertifikasi, atau sesi informasi)"))
            sudah.add(b.id)
            continue
        tahun = [int(t) for t in re.findall(r"\b(20\d\d)\b", b.nama)]
        if b.tenggat is None and tahun and max(tahun) < hari.year:
            rencana.append(("kedaluwarsa", b, f"Program tahun {max(tahun)} sudah lampau"))
            sudah.add(b.id)
    sisa = sorted((b for b in baris if b.id not in sudah), key=_urutan_simpan)
    simpan: list = []
    for b in sisa:
        pasangan = next(
            (
                s
                for s in simpan
                if sama_program(b.nama, s.nama, b.penyelenggara, s.penyelenggara, b.tautan_resmi, s.tautan_resmi)
            ),
            None,
        )
        if pasangan is not None:
            rencana.append(("tolak", b, f"Duplikat dari: {pasangan.nama[:60]}"))
        else:
            simpan.append(b)
    for b in simpan:
        pny = b.penyelenggara or ""
        umum = len(b.nama.split()) <= 1 or _kunci(b.nama) in NAMA_UMUM
        if umum and pny and len(pny) <= 40 and _kunci(pny) not in _kunci(b.nama) and _kunci(b.nama) not in _kunci(pny):
            rencana.append(("nama", b, f"{b.penyelenggara}: {b.nama}"))
        host = urlparse(b.tautan_resmi or "").netloc
        if b.penyelenggara == "Kemahasiswaan UIN Malang" and "uin-malang" not in host:
            rencana.append(("penyelenggara", b, ""))
        if program_pascadoktoral(b.nama) and (b.jenjang or []) != ["pascadoktoral"]:
            rencana.append(("jenjang", b, f"{', '.join(b.jenjang or []) or 'kosong'} menjadi pascadoktoral"))
    return rencana


def terapkan(rencana: list[tuple[str, object, str]]) -> None:
    for aksi, b, ket in rencana:
        if aksi == "tolak":
            b.status, b.alasan_ditandai = "ditolak", ket
        elif aksi == "kedaluwarsa":
            b.status, b.alasan_ditandai = "kedaluwarsa", None
        elif aksi == "nama":
            b.nama = ket[:300]
        elif aksi == "penyelenggara":
            b.penyelenggara = None
        elif aksi == "jenjang":
            b.jenjang = ["pascadoktoral"]


def main() -> None:
    jalankan = "--terapkan" in sys.argv
    hari = date.today()
    with Session(create_engine(get_settings().database_url)) as sesi:
        baris = list(sesi.scalars(select(Beasiswa).where(Beasiswa.status == "terbit").order_by(Beasiswa.dibuat_pada)))
        rencana = susun_rencana(baris, hari)
        for aksi, b, ket in rencana:
            print(f"{aksi:13} {b.nama[:60]!r:64} {ket[:70]}".encode("ascii", "replace").decode())
        print(f"{len(rencana)} perubahan direncanakan dari {len(baris)} beasiswa terbit.")
        if not jalankan:
            return
        terapkan(rencana)
        sesi.commit()
        print("diterapkan.")


if __name__ == "__main__":
    main()
