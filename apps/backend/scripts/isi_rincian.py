"""Membaca ulang laman resmi beasiswa terbit dan mengisi rincian lengkapnya. Pakai: python -m scripts.isi_rincian [--batas N]
[--id UUID] [--ulang]. Tanpa --ulang hanya yang belum punya rincian. Berhenti sendiri saat kuota AI harian habis."""

import argparse
import uuid
from datetime import date

from sqlalchemy import null

from app.core.config import get_settings
from app.db import sesi_baru
from app.models import Beasiswa
from app.services import rincian


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batas", type=int, default=20)
    p.add_argument("--id", type=uuid.UUID)
    p.add_argument("--ulang", action="store_true", help="hapus tanda gagal agar dicoba lagi sekarang")
    a = p.parse_args()
    with sesi_baru() as sesi:
        if a.id:
            b = sesi.get(Beasiswa, a.id)
            if b is None:
                raise SystemExit("Beasiswa tidak ditemukan")
            print(b.nama, rincian.isi_rincian(sesi, get_settings(), b, date.today()))
            sesi.commit()
            return
        if a.ulang:
            sesi.query(Beasiswa).filter(Beasiswa.rincian.has_key("gagal")).update(
                {Beasiswa.rincian: null()}, synchronize_session=False
            )
            sesi.commit()
        print(rincian.lengkapi_rincian(sesi, get_settings(), date.today(), a.batas))


if __name__ == "__main__":
    main()
