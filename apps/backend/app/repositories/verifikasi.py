import uuid
from datetime import datetime
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Verifikasi


class VerifikasiRepo(Protocol):
    def ambil(self, verifikasi_id: uuid.UUID) -> Verifikasi | None: ...
    def bertautan(self, tautan_sidik: str) -> Verifikasi | None: ...
    def sejak(self, pengguna_id: uuid.UUID, waktu: datetime) -> list[Verifikasi]: ...
    def tambah(self, *objek: object) -> None: ...
    def simpan(self) -> None: ...


class VerifikasiRepoSql:
    """Baris dikunci saat dibaca, supaya satu kode tidak terpakai dua kali oleh permintaan serentak."""

    def __init__(self, sesi: Session) -> None:
        self.sesi = sesi

    def ambil(self, verifikasi_id: uuid.UUID) -> Verifikasi | None:
        return self.sesi.get(Verifikasi, verifikasi_id, with_for_update=True, populate_existing=True)

    def bertautan(self, tautan_sidik: str) -> Verifikasi | None:
        return self.sesi.scalar(select(Verifikasi).where(Verifikasi.tautan_sidik == tautan_sidik).with_for_update())

    def sejak(self, pengguna_id: uuid.UUID, waktu: datetime) -> list[Verifikasi]:
        """Terbaru lebih dulu."""
        q = select(Verifikasi).where(Verifikasi.pengguna_id == pengguna_id, Verifikasi.dibuat_pada > waktu)
        return list(self.sesi.scalars(q.order_by(Verifikasi.dibuat_pada.desc())))

    def tambah(self, *objek: object) -> None:
        self.sesi.add_all(objek)

    def simpan(self) -> None:
        self.sesi.commit()
