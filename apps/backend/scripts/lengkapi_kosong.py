"""Melengkapi jenjang dan tenggat yang kosong pada beasiswa terbit. Hanya mengisi kolom yang kosong, tidak menimpa isian.

Dua tahap:
1. Aturan (tanpa AI): jenjang dibaca dari nama program, misalnya "Magister dan Doktor" menjadi S2 dan S3.
2. Dengan --ai: laman resmi dibaca ulang dengan pembaca AI yang sama dengan validasi. Jenjang diisi dari jawaban AI,
   tenggat hanya diisi bila disertai kutipan persis dari laman, dan syarat ditambahkan bila beasiswa belum punya syarat.
   Dibatasi --batas N beasiswa per jalan (bawaan 20) agar kuota layanan AI tidak habis.

Pemakaian (dari apps/backend):
    uv run python -m scripts.lengkapi_kosong                       # rencana tahap aturan
    uv run python -m scripts.lengkapi_kosong --terapkan            # terapkan tahap aturan
    uv run python -m scripts.lengkapi_kosong --ai --batas 20       # rencana tahap AI (membaca laman, belum menyimpan)
    uv run python -m scripts.lengkapi_kosong --ai --batas 20 --terapkan
"""

import sys
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.services import perawatan


def _angka(argumen: str, bawaan: int) -> int:
    if argumen in sys.argv:
        i = sys.argv.index(argumen)
        if i + 1 < len(sys.argv) and sys.argv[i + 1].isdigit():
            return int(sys.argv[i + 1])
    return bawaan


def main() -> None:
    terapkan = "--terapkan" in sys.argv
    settings = get_settings()
    hari = date.today()
    with Session(create_engine(settings.database_url)) as sesi:
        if "--ai" in sys.argv:
            rencana = perawatan.lengkapi_dengan_ai(sesi, settings, hari, _angka("--batas", 20))
        else:
            rencana = perawatan.lengkapi_dengan_aturan(sesi)
        for b, ubah in rencana:
            ringkas = ", ".join(f"{k}: {v}" for k, v in ubah.items())
            print(f"{b.nama[:60]!r:64} {ringkas[:100]}".encode("ascii", "replace").decode())
        print(f"{len(rencana)} beasiswa dapat dilengkapi.")
        if not terapkan:
            sesi.rollback()
            return
        sesi.commit()
        print("diterapkan.")


if __name__ == "__main__":
    main()
