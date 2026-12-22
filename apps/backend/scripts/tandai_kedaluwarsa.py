"""Menandai beasiswa terbit yang tenggatnya sudah lewat sebagai kedaluwarsa (tugas yang sama dijalankan penjadwal setiap
pukul 00.10 WIB bila PENJADWAL_AKTIF=true).

Pemakaian (dari apps/backend): uv run python -m scripts.tandai_kedaluwarsa [--terapkan]
Tanpa --terapkan hanya menampilkan daftar.
"""

import sys
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.services import perawatan


def main() -> None:
    hari = date.today()
    with Session(create_engine(get_settings().database_url)) as sesi:
        baris = perawatan.lewat_tenggat(sesi, hari)
        for b in baris:
            print(f"{b.tenggat}  {b.nama[:80]!r}".encode("ascii", "replace").decode())
        print(f"{len(baris)} beasiswa terbit sudah lewat tenggat per {hari}.")
        if "--terapkan" not in sys.argv:
            return
        perawatan.tandai_kedaluwarsa(sesi, hari)
        sesi.commit()
        print("diterapkan.")


if __name__ == "__main__":
    main()
