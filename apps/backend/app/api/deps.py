from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import DuaLangkahBelumAktif, DuaLangkahDiperlukan, Forbidden, Unauthorized
from app.core.security import AKSES
from app.db import get_session
from app.models import Pengguna
from app.repositories.beasiswa import BeasiswaRepo, BeasiswaRepoSql
from app.repositories.dosen import ProfilDosenRepo, ProfilDosenRepoSql
from app.repositories.dosen_instansi import DosenInstansiRepo, DosenInstansiRepoSql
from app.repositories.instansi import InstansiRepo, InstansiRepoSql
from app.repositories.pengguna import PenggunaRepo, PenggunaRepoSql
from app.repositories.verifikasi import VerifikasiRepo, VerifikasiRepoSql
from app.services.auth import sesi_dari_token

_skema = HTTPBearer(auto_error=False, description="Token akses dari /auth/masuk")


def get_pengguna_repo(sesi: Annotated[Session, Depends(get_session)]) -> PenggunaRepo:
    return PenggunaRepoSql(sesi)


def get_beasiswa_repo(sesi: Annotated[Session, Depends(get_session)]) -> BeasiswaRepo:
    return BeasiswaRepoSql(sesi)


def get_dosen_repo(sesi: Annotated[Session, Depends(get_session)]) -> ProfilDosenRepo:
    return ProfilDosenRepoSql(sesi)


def get_instansi_repo(sesi: Annotated[Session, Depends(get_session)]) -> InstansiRepo:
    return InstansiRepoSql(sesi)


def get_dosen_instansi_repo(sesi: Annotated[Session, Depends(get_session)]) -> DosenInstansiRepo:
    return DosenInstansiRepoSql(sesi)


def get_verifikasi_repo(sesi: Annotated[Session, Depends(get_session)]) -> VerifikasiRepo:
    return VerifikasiRepoSql(sesi)


@dataclass(frozen=True)
class SesiPengguna:
    """Pengguna pemilik token akses dan batas waktu verifikasi dua langkahnya (None bila belum terverifikasi)."""

    pengguna: Pengguna
    mfa_sampai: int | None = None


def sesi_saat_ini(
    kredensial: Annotated[HTTPAuthorizationCredentials | None, Depends(_skema)],
    repo: Annotated[PenggunaRepo, Depends(get_pengguna_repo)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> SesiPengguna:
    if kredensial is None:
        raise Unauthorized("Token akses diperlukan")
    pengguna, mfa_sampai = sesi_dari_token(repo, kredensial.credentials, AKSES, settings)
    return SesiPengguna(pengguna, mfa_sampai)


def pengguna_saat_ini(sesi: Annotated[SesiPengguna, Depends(sesi_saat_ini)]) -> Pengguna:
    return sesi.pengguna


PERAN_SAH = ("mahasiswa", "dosen", "admin_instansi", "admin")
# Peran yang harus lolos verifikasi dua langkah sebelum membuka endpoint khusus perannya.
PERAN_DUA_LANGKAH = frozenset({"admin"})


def _wajib_dua_langkah(sesi: SesiPengguna) -> None:
    if sesi.pengguna.peran not in PERAN_DUA_LANGKAH:
        return
    if not sesi.pengguna.totp_aktif:
        raise DuaLangkahBelumAktif("Aktifkan verifikasi dua langkah untuk membuka panel admin")
    if sesi.mfa_sampai is None:
        raise DuaLangkahDiperlukan("Masukkan kode verifikasi dari aplikasi autentikator")


def wajib_peran(*peran: str) -> Callable[[SesiPengguna], Pengguna]:
    """Dependensi yang menolak pengguna di luar peran yang disebut. Admin sistem tidak otomatis lolos:
    setiap endpoint menyebut sendiri peran yang boleh mengaksesnya. Admin sistem juga wajib lolos verifikasi dua langkah."""
    tidak_dikenal = set(peran) - set(PERAN_SAH)
    if not peran or tidak_dikenal:
        raise ValueError(f"Peran tidak dikenal: {sorted(tidak_dikenal)}")
    boleh = frozenset(peran)

    def periksa(sesi: Annotated[SesiPengguna, Depends(sesi_saat_ini)]) -> Pengguna:
        if sesi.pengguna.peran not in boleh:
            raise Forbidden("Peran Anda tidak memiliki akses ke halaman ini")
        _wajib_dua_langkah(sesi)
        return sesi.pengguna

    return periksa


def wajib_admin(sesi: Annotated[SesiPengguna, Depends(sesi_saat_ini)]) -> Pengguna:
    if sesi.pengguna.peran != "admin":
        raise Forbidden("Hanya admin yang boleh mengakses")
    _wajib_dua_langkah(sesi)
    return sesi.pengguna
