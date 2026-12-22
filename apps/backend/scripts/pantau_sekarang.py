"""Memantau sumber otomatis sekarang. Tanpa argumen: hanya sumber yang belum pernah dipantau. Dengan --semua: semuanya.

Pemakaian (dari apps/backend): uv run python -m scripts.pantau_sekarang [--semua] [--batas N]

--batas N membatasi jumlah sumber dalam satu jalan (misalnya 20 untuk pemantauan pertama sumber baru secara bertahap).
Jalan berhenti bila batas AI harian pemantau (AI_BATAS_HARIAN_PEMANTAU) tercapai atau layanan AI gagal beberapa kali
berturut-turut; sisanya dapat dijalankan esok hari.
"""

import sys
from datetime import UTC, date, datetime

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import UpstreamUnavailable
from app.models import Sumber
from app.services import pemantau_ai
from app.services.pemantau_ai import BATAS_GAGAL_AI, KuotaAIHabis
from app.services.perawatan import catat_hasil_sumber, tunda_karena_ai


def main() -> None:
    settings = get_settings()
    with Session(create_engine(settings.database_url)) as sesi:
        stmt = select(Sumber).where(Sumber.jenis == "pantau_otomatis", Sumber.aktif.is_(True))
        if "--semua" not in sys.argv:
            stmt = stmt.where(Sumber.status_terakhir == "belum_pernah")
        daftar = list(sesi.scalars(stmt.order_by(Sumber.nama)))
        if "--batas" in sys.argv:
            daftar = daftar[: int(sys.argv[sys.argv.index("--batas") + 1])]
        indeks = pemantau_ai.indeks_ganda(sesi)
        gagal_ai = 0  # berturut-turut
        for s in daftar:
            try:
                r = pemantau_ai.pantau_sumber(sesi, settings, s, date.today(), indeks=indeks)  # mencatat hasil sendiri
                gagal_ai = 0
            except KuotaAIHabis:
                sesi.rollback()
                print("Batas AI harian pemantau tercapai. Lanjutkan esok hari.", flush=True)
                break
            except UpstreamUnavailable as exc:  # gangguan layanan AI bukan kesalahan sumber: tunda, jangan dihitung gagal
                sesi.rollback()
                tunda_karena_ai(s, datetime.now(UTC))
                gagal_ai += 1
                r = f"tertunda: {exc.message}"
            except Exception as exc:  # satu sumber gagal tidak menghentikan yang lain
                sesi.rollback()
                s = sesi.get(Sumber, s.id)
                catat_hasil_sumber(s, berhasil=False)  # catatan di dalam pantau_sumber ikut dibatalkan rollback
                s.dipantau_pada = datetime.now(UTC)
                r = f"gagal: {str(exc)[:80]}"
            sesi.commit()
            print(s.nama, r, flush=True)
            if gagal_ai >= BATAS_GAGAL_AI:
                print(f"Layanan AI gagal {gagal_ai} kali berturut-turut. Periksa layanan AI lalu jalankan lagi.", flush=True)
                break


if __name__ == "__main__":
    main()
