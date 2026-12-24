"""Mengisi atau memeriksa ulang rincian beasiswa terbit dari laman resminya. Pakai: python -m scripts.isi_rincian [--batas N]
[--ai] [--id UUID] [--ulang]. Tanpa --ai hanya pengurai aturan yang bekerja; laman yang tidak bersusun masuk antrean AI.
Dengan --ai antrean itu dikerjakan sampai jatah hariannya habis."""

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
    p.add_argument("--pekerja", type=int, default=8, help="jumlah situs yang dibaca bersamaan")
    p.add_argument("--ai", action="store_true", help="kerjakan antrean AI")
    p.add_argument("--ulang", action="store_true", help="hapus tanda gagal agar dicoba lagi sekarang")
    a = p.parse_args()
    with sesi_baru() as sesi:
        if a.id:
            b = sesi.get(Beasiswa, a.id)
            if b is None:
                raise SystemExit("Beasiswa tidak ditemukan")
            hasil = rincian.periksa(sesi, b, date.today())
            if a.ai and hasil == "antre":
                hasil = rincian.isi_rincian(sesi, get_settings(), b, date.today())
            print(b.nama, hasil)
            sesi.commit()
            return
        if a.ulang:
            sesi.query(Beasiswa).filter(Beasiswa.rincian.has_key("gagal")).update(
                {Beasiswa.rincian: null()}, synchronize_session=False
            )
            sesi.commit()
        if a.ai:
            print(rincian.lengkapi_ai(sesi, get_settings(), date.today(), a.batas))
        else:
            print(dict(rincian.periksa_paralel(sesi_baru, date.today(), a.batas, a.pekerja)))


if __name__ == "__main__":
    main()
