import uuid
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import Conflict
from app.models import ProfilDosen


class ProfilDosenRepo(Protocol):
    def milik(self, pengguna_id: uuid.UUID) -> ProfilDosen | None: ...
    def simpan(self, profil: ProfilDosen) -> ProfilDosen: ...


class ProfilDosenRepoSql:
    """Satu-satunya lapisan yang menyentuh tabel profil_dosen."""

    def __init__(self, sesi: Session) -> None:
        self.sesi = sesi

    def milik(self, pengguna_id: uuid.UUID) -> ProfilDosen | None:
        return self.sesi.scalar(select(ProfilDosen).where(ProfilDosen.pengguna_id == pengguna_id))

    def simpan(self, profil: ProfilDosen) -> ProfilDosen:
        self.sesi.add(profil)
        try:
            self.sesi.commit()
        except IntegrityError as exc:  # nomor identitas sudah dipakai akun lain
            self.sesi.rollback()
            raise Conflict("Nomor identitas ini sudah terdaftar pada akun lain") from exc
        self.sesi.refresh(profil)
        return profil
