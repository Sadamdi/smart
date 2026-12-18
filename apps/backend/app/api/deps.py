from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import Forbidden, Unauthorized
from app.core.security import AKSES
from app.db import get_session
from app.models import Pengguna
from app.repositories.beasiswa import BeasiswaRepo, BeasiswaRepoSql
from app.repositories.dosen import ProfilDosenRepo, ProfilDosenRepoSql
from app.repositories.pengguna import PenggunaRepo, PenggunaRepoSql
from app.services.auth import pengguna_dari_token

_skema = HTTPBearer(auto_error=False, description="Token akses dari /auth/masuk")


def get_pengguna_repo(sesi: Annotated[Session, Depends(get_session)]) -> PenggunaRepo:
    return PenggunaRepoSql(sesi)


def get_beasiswa_repo(sesi: Annotated[Session, Depends(get_session)]) -> BeasiswaRepo:
    return BeasiswaRepoSql(sesi)


def get_dosen_repo(sesi: Annotated[Session, Depends(get_session)]) -> ProfilDosenRepo:
    return ProfilDosenRepoSql(sesi)


def pengguna_saat_ini(
    kredensial: Annotated[HTTPAuthorizationCredentials | None, Depends(_skema)],
    repo: Annotated[PenggunaRepo, Depends(get_pengguna_repo)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Pengguna:
    if kredensial is None:
        raise Unauthorized("Token akses diperlukan")
    return pengguna_dari_token(repo, kredensial.credentials, AKSES, settings)


PERAN_SAH = ("mahasiswa", "dosen", "admin_instansi", "admin")


def wajib_peran(*peran: str) -> Callable[[Pengguna], Pengguna]:
    """Dependensi yang menolak pengguna di luar peran yang disebut. Admin sistem tidak otomatis lolos:
    setiap endpoint menyebut sendiri peran yang boleh mengaksesnya."""
    tidak_dikenal = set(peran) - set(PERAN_SAH)
    if not peran or tidak_dikenal:
        raise ValueError(f"Peran tidak dikenal: {sorted(tidak_dikenal)}")
    boleh = frozenset(peran)

    def periksa(pengguna: Annotated[Pengguna, Depends(pengguna_saat_ini)]) -> Pengguna:
        if pengguna.peran not in boleh:
            raise Forbidden("Peran Anda tidak memiliki akses ke halaman ini")
        return pengguna

    return periksa


def wajib_admin(pengguna: Annotated[Pengguna, Depends(pengguna_saat_ini)]) -> Pengguna:
    if pengguna.peran != "admin":
        raise Forbidden("Hanya admin yang boleh mengakses")
    return pengguna
