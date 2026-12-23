import uuid
from typing import Protocol

from sqlalchemy import delete, select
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
        # kolomnya terenkripsi, jadi penyaringan dan pengurutan dikerjakan setelah dibuka; jumlahnya terbatas per instansi
        butir = self.semua(instansi_id)
        if cari:
            c = cari.lower()
            butir = [d for d in butir if c in f"{d.nama}\n{d.nomor_identitas}\n{d.email}\n{d.program_studi}".lower()]
        butir.sort(key=lambda d: d.nama.lower())
        return butir[offset : offset + batas], len(butir)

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
