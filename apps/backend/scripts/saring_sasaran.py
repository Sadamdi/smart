"""Menandai beasiswa yang sudah tersimpan tetapi khusus warga negara atau kelompok lain (bukan WNI), atau bernama terlalu
umum, dengan aturan yang sama seperti saat masuk (app/rekomendasi/sasaran.py).

Pemakaian (dari apps/backend, dengan DATABASE_URL di .env):
    uv run python -m scripts.saring_sasaran                       # uji kering, hanya menunggu_validasi
    uv run python -m scripts.saring_sasaran --termasuk-terbit     # uji kering, termasuk yang sudah terbit
    uv run python -m scripts.saring_sasaran --terapkan            # ubah status menjadi ditolak dengan alasannya

Tanpa --terapkan tidak ada yang diubah. Nama sementara dari peta situs tidak diperiksa sebagai nama generik karena akan
diganti nama resmi saat validasi.
"""

import sys

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, Sumber
from app.rekomendasi.sasaran import alasan_bukan_wni, nama_generik
from app.services.pemantau_ai import ALASAN_SITEMAP


def alasan_tolak(nama: str, alasan_lama: str | None, negara: str | None = None) -> str | None:
    bukan = alasan_bukan_wni(nama, negara)
    if bukan:
        return f"Tidak terbuka untuk WNI: {bukan}. Tidak dimasukkan."
    if (alasan_lama or "") != ALASAN_SITEMAP and nama_generik(nama):
        return "Nama program terlalu umum untuk dikenali. Tidak dimasukkan."
    return None


def main(terapkan: bool = False, termasuk_terbit: bool = False) -> None:
    settings = get_settings()
    if not settings.database_url:
        raise SystemExit("DATABASE_URL belum diisi.")
    status = ("menunggu_validasi", "terbit") if termasuk_terbit else ("menunggu_validasi",)
    jumlah = {"bukan_wni": 0, "generik": 0}
    with Session(create_engine(settings.database_url)) as sesi:
        baris = sesi.execute(
            select(Beasiswa, Sumber.nama)
            .join(Sumber, Sumber.id == Beasiswa.sumber_id)
            .where(Beasiswa.status.in_(status))
            .order_by(Sumber.nama, Beasiswa.nama)
        ).all()
        for b, sumber in baris:
            alasan = alasan_tolak(b.nama, b.alasan_ditandai, b.negara)
            if not alasan:
                continue
            jumlah["bukan_wni" if alasan.startswith("Tidak terbuka") else "generik"] += 1
            print(f"{b.status:17} {sumber[:30]:30} {b.nama[:80]}  ({alasan})", flush=True)
            if terapkan:
                b.status, b.alasan_ditandai = "ditolak", alasan
        if terapkan:
            sesi.commit()
        else:
            sesi.rollback()
    print(("Diterapkan: " if terapkan else "Uji kering, tidak ada yang diubah: ") + str(jumlah))


if __name__ == "__main__":
    argumen = sys.argv[1:]
    main(terapkan="--terapkan" in argumen, termasuk_terbit="--termasuk-terbit" in argumen)
