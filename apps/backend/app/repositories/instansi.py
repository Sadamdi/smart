import uuid
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import Conflict
from app.models import Instansi, PengajuanPeran, Pengguna


class InstansiRepo(Protocol):
    def instansi_bernama(self, nama: str) -> Instansi | None: ...
    def instansi(self, instansi_id: uuid.UUID) -> Instansi | None: ...
    def pengguna(self, pengguna_id: uuid.UUID) -> Pengguna | None: ...
    def pengajuan(self, pengajuan_id: uuid.UUID) -> PengajuanPeran | None: ...
    def pengajuan_terakhir(self, pengguna_id: uuid.UUID) -> PengajuanPeran | None: ...
    def daftar_pengajuan(self, status: str | None) -> list[PengajuanPeran]: ...
    def tambah(self, *objek: object) -> None: ...
    def simpan(self) -> None: ...


class InstansiRepoSql:
    """Lapisan yang menyentuh tabel instansi, pengajuan_peran, dan log_audit."""

    def __init__(self, sesi: Session) -> None:
        self.sesi = sesi

    def instansi_bernama(self, nama: str) -> Instansi | None:
        return self.sesi.scalar(select(Instansi).where(func.lower(Instansi.nama) == nama.lower()))

    def instansi(self, instansi_id: uuid.UUID) -> Instansi | None:
        return self.sesi.get(Instansi, instansi_id)

    def pengguna(self, pengguna_id: uuid.UUID) -> Pengguna | None:
        return self.sesi.get(Pengguna, pengguna_id)

    def pengajuan(self, pengajuan_id: uuid.UUID) -> PengajuanPeran | None:
        return self.sesi.get(PengajuanPeran, pengajuan_id)

    def pengajuan_terakhir(self, pengguna_id: uuid.UUID) -> PengajuanPeran | None:
        return self.sesi.scalar(
            select(PengajuanPeran)
            .where(PengajuanPeran.pengguna_id == pengguna_id)
            .order_by(PengajuanPeran.dibuat_pada.desc())
            .limit(1)
        )

    def daftar_pengajuan(self, status: str | None) -> list[PengajuanPeran]:
        q = select(PengajuanPeran).order_by(PengajuanPeran.dibuat_pada.asc())
        if status:
            q = q.where(PengajuanPeran.status == status)
        return list(self.sesi.scalars(q.limit(500)))

    def tambah(self, *objek: object) -> None:
        self.sesi.add_all(objek)
        self.sesi.flush()

    def simpan(self) -> None:
        try:
            self.sesi.commit()
        except IntegrityError as exc:  # pengajuan ganda yang lolos pemeriksaan awal
            self.sesi.rollback()
            raise Conflict("Pengajuan Anda masih menunggu keputusan") from exc
