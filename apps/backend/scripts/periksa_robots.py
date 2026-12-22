"""Memeriksa dari server sumber daftar riset yang masuk nonaktif karena robots.txt belum terbaca dari lingkungan
pengembang, lalu (dengan --terapkan) mengaktifkan yang boleh diambil dan lamannya terbaca.

Pemakaian (dari apps/backend, dengan DATABASE_URL di .env):
    uv run python -m scripts.periksa_robots              # uji kering: hanya mencetak hasil, tidak mengubah apa pun
    uv run python -m scripts.periksa_robots --terapkan   # mengaktifkan sumber yang lolos

Syarat aktif: jenis pantau_otomatis, robots.txt terbaca dan mengizinkan (atau tidak ada, 404), dan laman memuat teks yang
cukup. Sumber yang dilarang robots.txt diubah menjadi tautan keluar. Sumber yang tidak terbaca dibiarkan nonaktif.
"""

import sys
import time

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Sumber
from app.services import laman
from scripts.seed_sumber import baca_riset


def main(terapkan: bool = False) -> None:
    settings = get_settings()
    if not settings.database_url:
        raise SystemExit("DATABASE_URL belum diisi.")
    calon = [r["url"] for r in baca_riset() if r["jenis"] == "pantau_otomatis" and r["aktif"] != "ya"]
    hitung = {"diaktifkan": 0, "dilarang": 0, "dibiarkan": 0, "tidak_ada_di_basis_data": 0}
    with Session(create_engine(settings.database_url)) as sesi:
        for url in calon:
            s = sesi.scalar(select(Sumber).where(Sumber.url == url))
            if s is None:
                hitung["tidak_ada_di_basis_data"] += 1
                continue
            if s.aktif or s.jenis != "pantau_otomatis":
                continue  # sudah diubah admin; tidak disentuh
            status = laman.status_robots(url)
            panjang = 0
            if status in ("diizinkan", "tidak_ada"):
                try:
                    panjang = len(laman.ambil_teks(url).strip())
                except laman.LamanGagal:
                    panjang = 0
            if status in ("diizinkan", "tidak_ada") and panjang >= 80:
                hasil = "diaktifkan"
                if terapkan:
                    s.aktif = True
            elif status == "dilarang":
                hasil = "dilarang"
                if terapkan:
                    s.jenis, s.jadwal = "tautan_keluar", None
            else:
                hasil = "dibiarkan"
            hitung[hasil] += 1
            print(f"{hasil:10} robots={status:13} teks={panjang:6} {s.nama}", flush=True)
            time.sleep(1)
        if terapkan:
            sesi.commit()
        else:
            sesi.rollback()
    print(("Diterapkan: " if terapkan else "Uji kering, tidak ada yang diubah: ") + str(hitung))


if __name__ == "__main__":
    main(terapkan="--terapkan" in sys.argv[1:])
