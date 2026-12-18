import uuid
from typing import Protocol

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.models import DosenInstansi, Instansi, LogAudit

Halaman = tuple[list[DosenInstansi], int]


class DosenInstansiRepo(Protocol):
    def instansi(self, instansi_id: uuid.UUID) -> Instansi | None: ...
    def per_identitas(self, instansi_id: uuid.UUID) -> dict[tuple[str, str], DosenInstansi]: ...
    def semua(self, instansi_id: uuid.UUID) -> list[DosenInstansi]: ...
    def halaman(
        self, instansi_id: uuid.UUID, cari: str | None, offset: int, batas: int
    ) -> tuple[list[DosenInstansi], int]: ...
    def satu(self, instansi_id: uuid.UUID, dosen_id: uuid.UUID) -> DosenInstansi | None: ...
    def hapus(self, dosen: DosenInstansi) -> None: ...
    def tambah(self, *objek: DosenInstansi | LogAudit) -> None: ...
    def simpan(self) -> None: ...


class DosenInstansiRepoSql:
    """Setiap kueri disaring dengan instansi_id agar admin instansi hanya melihat data instansinya sendiri."""

    def __init__(self, sesi: Session) -> None:
        self.sesi = sesi

    def instansi(self, instansi_id: uuid.UUID) -> Instansi | None:
        return self.sesi.get(Instansi, instansi_id)

    def per_identitas(self, instansi_id: uuid.UUID) -> dict[tuple[str, str], DosenInstansi]:
        return {(d.jenis_identitas, d.nomor_identitas): d for d in self.semua(instansi_id)}

    def semua(self, instansi_id: uuid.UUID) -> list[DosenInstansi]:
        return list(self.sesi.scalars(select(DosenInstansi).where(DosenInstansi.instansi_id == instansi_id)))

    def halaman(self, instansi_id: uuid.UUID, cari: str | None, offset: int, batas: int) -> Halaman:
        syarat = [DosenInstansi.instansi_id == instansi_id]
        if cari:
            pola = f"%{cari.replace('%', '').replace('_', '')}%"
            syarat.append(
                or_(
                    DosenInstansi.nama.ilike(pola),
                    DosenInstansi.nomor_identitas.ilike(pola),
                    DosenInstansi.email.ilike(pola),
                    DosenInstansi.program_studi.ilike(pola),
                )
            )
        total = self.sesi.scalar(select(func.count()).select_from(DosenInstansi).where(*syarat)) or 0
        butir = self.sesi.scalars(
            select(DosenInstansi).where(*syarat).order_by(DosenInstansi.nama.asc()).offset(offset).limit(batas)
        )
        return list(butir), total

    def satu(self, instansi_id: uuid.UUID, dosen_id: uuid.UUID) -> DosenInstansi | None:
        return self.sesi.scalar(
            select(DosenInstansi).where(DosenInstansi.id == dosen_id, DosenInstansi.instansi_id == instansi_id)
        )

    def hapus(self, dosen: DosenInstansi) -> None:
        self.sesi.execute(
            delete(DosenInstansi).where(DosenInstansi.id == dosen.id, DosenInstansi.instansi_id == dosen.instansi_id)
        )

    def tambah(self, *objek: DosenInstansi | LogAudit) -> None:
        self.sesi.add_all(objek)

    def simpan(self) -> None:
        self.sesi.commit()
