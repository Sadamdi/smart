from contextlib import asynccontextmanager
from datetime import UTC, date, datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import (
    admin,
    akses,
    aktivitas,
    auth,
    beasiswa,
    chat,
    dokumen,
    dosen,
    dua_langkah,
    health,
    instansi,
    me,
    memori,
    pengelola,
    publik,
    referensi,
    rekomendasi,
)
from app.core.config import get_settings
from app.core.errors import pasang_penangan_galat
from app.core.terowongan import TerowonganMiddleware

API_PREFIX = "/api/v1"


def _tugas_validasi() -> None:
    from app.db import sesi_baru
    from app.services import pemantau_ai

    with sesi_baru() as sesi:
        if pemantau_ai.auto_validasi_aktif(sesi):
            pemantau_ai.validasi_tanpa_ai(sesi, get_settings(), date.today(), batas=15)
            pemantau_ai.validasi_antrean(sesi, get_settings(), date.today(), batas=10)


def _tugas_rincian() -> None:
    """Rincian dari laman resmi: pemeriksaan tanpa AI dulu, lalu sebagian kecil antrean AI."""
    from app.db import sesi_baru
    from app.services import pemantau_ai, rincian

    with sesi_baru() as sesi:
        rincian.periksa_laman(sesi, date.today(), batas=25)
        if pemantau_ai.auto_validasi_aktif(sesi):
            rincian.lengkapi_ai(sesi, get_settings(), date.today(), batas=5)


def _tugas_kedaluwarsa() -> None:
    """Beasiswa terbit yang tenggatnya lewat menjadi kedaluwarsa. Sebelumnya tidak ada tugas yang melakukannya, sehingga
    beasiswa yang terbit sebelum tenggatnya lewat tetap berstatus terbit."""
    from app.db import sesi_baru
    from app.services import perawatan

    with sesi_baru() as sesi:
        perawatan.tandai_kedaluwarsa(sesi, date.today())
        perawatan.bersihkan_kode_akses(sesi, datetime.now(UTC))
        sesi.commit()


def _tugas_pengingat() -> None:
    from app.db import sesi_baru
    from app.services import aktivitas as layanan

    with sesi_baru() as sesi:
        layanan.kirim_pengingat_surel(sesi, get_settings(), date.today())


def _tugas_pantau() -> None:
    from app.db import sesi_baru
    from app.services import pemantau_ai

    _tugas_kedaluwarsa()
    with sesi_baru() as sesi:
        pemantau_ai.pantau_semua(sesi, get_settings(), date.today())


def _tugas_telusur() -> None:
    """Artikel baru di portal informasi, dicari laman resminya lalu diantrekan untuk divalidasi."""
    from app.db import sesi_baru
    from app.services import pemantau_ai, telusur_portal

    with sesi_baru() as sesi:
        if pemantau_ai.auto_validasi_aktif(sesi):
            telusur_portal.telusuri_harian(sesi, date.today())


@asynccontextmanager
async def _siklus(_: FastAPI):
    penjadwal = None
    if get_settings().database_url:
        import threading

        from app.db import hangatkan

        threading.Thread(target=lambda: hangatkan(4), daemon=True).start()
    if get_settings().penjadwal_aktif:
        from apscheduler.schedulers.background import BackgroundScheduler

        penjadwal = BackgroundScheduler(timezone="Asia/Jakarta")
        penjadwal.add_job(_tugas_validasi, "interval", minutes=10, max_instances=1, coalesce=True)
        penjadwal.add_job(_tugas_rincian, "interval", minutes=10, max_instances=1, coalesce=True)
        # Pemantauan bertahap: tiap 20 menit pukul 00.00 sampai 06.59, beberapa sumber yang jatuh tempo per putaran,
        # agar server satu proses tidak menjalankan ratusan sumber sekaligus.
        penjadwal.add_job(_tugas_pantau, "cron", hour="0-6", minute="*/20", max_instances=1, coalesce=True)
        penjadwal.add_job(_tugas_telusur, "cron", hour="1-6", minute=10, max_instances=1, coalesce=True)
        penjadwal.add_job(_tugas_kedaluwarsa, "cron", hour=0, minute=10, max_instances=1, coalesce=True)
        penjadwal.add_job(_tugas_pengingat, "cron", hour=7, minute=5, max_instances=1, coalesce=True)
        penjadwal.start()
    yield
    if penjadwal is not None:
        penjadwal.shutdown(wait=False)


def buat_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SMART API",
        version="0.1.0",
        description=(
            "API SMART (Scholarship Monitoring and Recommendation Tool). "
            "Kontrak rancangan: Dokument/02-Backend/02-API-CONTRACT.md."
        ),
        docs_url="/docs",
        redoc_url=None,
        openapi_url=f"{API_PREFIX}/openapi.json",
        lifespan=_siklus,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["ETag"],
    )
    pasang_penangan_galat(app)
    app.add_middleware(TerowonganMiddleware)
    app.include_router(health.router, prefix=API_PREFIX)
    app.include_router(auth.router, prefix=API_PREFIX)
    app.include_router(akses.router, prefix=API_PREFIX)
    app.include_router(dua_langkah.router, prefix=API_PREFIX)
    app.include_router(me.router, prefix=API_PREFIX)
    app.include_router(dosen.router, prefix=API_PREFIX)
    app.include_router(referensi.router, prefix=API_PREFIX)
    app.include_router(beasiswa.router, prefix=API_PREFIX)
    app.include_router(publik.router, prefix=API_PREFIX)
    app.include_router(pengelola.router, prefix=API_PREFIX)
    app.include_router(rekomendasi.router, prefix=API_PREFIX)
    app.include_router(dokumen.router, prefix=API_PREFIX)
    app.include_router(aktivitas.router, prefix=API_PREFIX)
    app.include_router(chat.router, prefix=API_PREFIX)
    app.include_router(memori.router, prefix=API_PREFIX)
    app.include_router(admin.router, prefix=API_PREFIX)
    app.include_router(akses.router_admin, prefix=API_PREFIX)
    app.include_router(instansi.router, prefix=API_PREFIX)
    app.include_router(instansi.router_admin, prefix=API_PREFIX)
    return app


app = buat_app()
