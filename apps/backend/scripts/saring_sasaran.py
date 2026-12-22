"""Menandai beasiswa yang sudah tersimpan tetapi khusus warga negara atau kelompok lain (bukan WNI), atau bernama terlalu
umum, dengan aturan yang sama seperti saat masuk dan validasi (app/rekomendasi/sasaran.py).

Pemakaian (dari apps/backend, dengan DATABASE_URL di .env):
    uv run python -m scripts.saring_sasaran                       # uji kering, hanya menunggu_validasi
    uv run python -m scripts.saring_sasaran --termasuk-terbit     # uji kering, termasuk yang sudah terbit
    uv run python -m scripts.saring_sasaran --terapkan            # terapkan perubahan

Tanpa --terapkan tidak ada yang diubah. Tindakannya:
- khusus kelompok lain: ditolak;
- nama terlalu umum ("Excellence Scholarship"): divalidasi ulang, yaitu kembali menunggu_validasi dan belum diproses AI,
  sehingga validasi membaca laman detailnya, melengkapi nama dengan penyelenggara yang tertulis di laman, atau menolaknya
  bila penyelenggara tidak tertulis. Nama sementara dari peta situs tidak diperiksa karena diganti nama resmi saat
  validasi; menunggu_validasi yang belum diproses AI dibiarkan karena validasi berikutnya sudah memeriksanya;
- ditolak karena nama terlalu umum oleh versi skrip sebelumnya: ikut divalidasi ulang dengan aturan yang sama.
"""

import sys

from sqlalchemy import create_engine, or_, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, Sumber
from app.rekomendasi.sasaran import alasan_bukan_wni, nama_generik
from app.services.pemantau_ai import ALASAN_SITEMAP

ALASAN_GENERIK_LAMA = "Nama program terlalu umum untuk dikenali. Tidak dimasukkan."
ALASAN_VALIDASI_ULANG = "Nama program umum, divalidasi ulang untuk dilengkapi nama penyelenggara dari laman"


def alasan_tolak(nama: str, alasan_lama: str | None, negara: str | None = None) -> str | None:
    """Alasan penolakan untuk program khusus kelompok lain, atau None."""
    bukan = alasan_bukan_wni(nama, negara)
    return f"Tidak terbuka untuk WNI: {bukan}. Tidak dimasukkan." if bukan else None


def tindakan(b: Beasiswa) -> tuple[str, str] | None:
    """("tolak", alasan), ("validasi_ulang", alasan), atau None bila beasiswa dibiarkan."""
    if b.status == "ditolak":
        if b.alasan_ditandai == ALASAN_GENERIK_LAMA and not alasan_tolak(b.nama, None, b.negara):
            return "validasi_ulang", ALASAN_VALIDASI_ULANG
        return None
    alasan = alasan_tolak(b.nama, b.alasan_ditandai, b.negara)
    if alasan:
        return "tolak", alasan
    belum_divalidasi = b.status == "menunggu_validasi" and b.divalidasi_ai_pada is None
    if (b.alasan_ditandai or "") != ALASAN_SITEMAP and not belum_divalidasi and nama_generik(b.nama):
        return "validasi_ulang", ALASAN_VALIDASI_ULANG
    return None


def main(terapkan: bool = False, termasuk_terbit: bool = False) -> None:
    settings = get_settings()
    if not settings.database_url:
        raise SystemExit("DATABASE_URL belum diisi.")
    status = ("menunggu_validasi", "terbit") if termasuk_terbit else ("menunggu_validasi",)
    jumlah = {"bukan_wni": 0, "validasi_ulang": 0}
    with Session(create_engine(settings.database_url)) as sesi:
        baris = sesi.execute(
            select(Beasiswa, Sumber.nama)
            .join(Sumber, Sumber.id == Beasiswa.sumber_id)
            .where(
                or_(
                    Beasiswa.status.in_(status),
                    (Beasiswa.status == "ditolak") & (Beasiswa.alasan_ditandai == ALASAN_GENERIK_LAMA),
                )
            )
            .order_by(Sumber.nama, Beasiswa.nama)
        ).all()
        for b, sumber in baris:
            t = tindakan(b)
            if not t:
                continue
            jenis, alasan = t
            jumlah["bukan_wni" if jenis == "tolak" else "validasi_ulang"] += 1
            print(f"{b.status:17} {jenis:14} {sumber[:30]:30} {b.nama[:80]}  ({alasan})", flush=True)
            if not terapkan:
                continue
            if jenis == "tolak":
                b.status, b.alasan_ditandai = "ditolak", alasan
            else:
                b.status, b.alasan_ditandai, b.divalidasi_ai_pada = "menunggu_validasi", alasan, None
        if terapkan:
            sesi.commit()
        else:
            sesi.rollback()
    print(("Diterapkan: " if terapkan else "Uji kering, tidak ada yang diubah: ") + str(jumlah))


if __name__ == "__main__":
    argumen = sys.argv[1:]
    main(terapkan="--terapkan" in argumen, termasuk_terbit="--termasuk-terbit" in argumen)
