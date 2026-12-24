import uuid
from typing import Protocol

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import Conflict
from app.core.kolom import sidik
from app.models import DosenInstansi, Instansi, KodeAkses, PengajuanPeran, Pengguna
from app.repositories.pengguna import PenggunaRepoSql


class InstansiRepo(Protocol):
    def instansi_bernama(self, nama: str) -> Instansi | None: ...
    def instansi(self, instansi_id: uuid.UUID) -> Instansi | None: ...
    def pengguna(self, pengguna_id: uuid.UUID) -> Pengguna | None: ...
    def pengajuan(self, pengajuan_id: uuid.UUID) -> PengajuanPeran | None: ...
    def pengajuan_terakhir(self, pengguna_id: uuid.UUID) -> PengajuanPeran | None: ...
    def daftar_pengajuan(self, status: str | None) -> list[PengajuanPeran]: ...
    def pengguna_beremail(self, email: str) -> Pengguna | None: ...
    def semua_instansi(self) -> list[Instansi]: ...
    def para_admin_instansi(self) -> list[Pengguna]: ...
    def jumlah_dosen(self) -> dict[uuid.UUID, int]: ...
    def kode(self, kode_id: uuid.UUID) -> KodeAkses | None: ...
    def kode_bersidik(self, kode_sidik: str) -> KodeAkses | None: ...
    def kode_terbuka(self, jenis: str, email: str) -> list[KodeAkses]: ...
    def daftar_kode(self, jenis: str) -> list[KodeAkses]: ...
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

    def pengguna_beremail(self, email: str) -> Pengguna | None:
        return PenggunaRepoSql(self.sesi).by_email(email)

    def semua_instansi(self) -> list[Instansi]:
        return list(self.sesi.scalars(select(Instansi).order_by(func.lower(Instansi.nama)).limit(1000)))

    def para_admin_instansi(self) -> list[Pengguna]:
        return list(self.sesi.scalars(select(Pengguna).where(Pengguna.peran == "admin_instansi")))

    def jumlah_dosen(self) -> dict[uuid.UUID, int]:
        q = select(DosenInstansi.instansi_id, func.count()).group_by(DosenInstansi.instansi_id)
        return {i: n for i, n in self.sesi.execute(q)}

    def kode(self, kode_id: uuid.UUID) -> KodeAkses | None:
        return self.sesi.get(KodeAkses, kode_id, with_for_update=True)

    def kode_bersidik(self, kode_sidik: str) -> KodeAkses | None:
        # baris dikunci sampai transaksi selesai agar satu kode tidak terpakai dua kali oleh permintaan serentak
        return self.sesi.scalar(select(KodeAkses).where(KodeAkses.kode_sidik == kode_sidik).with_for_update())

    def kode_terbuka(self, jenis: str, email: str) -> list[KodeAkses]:
        """Belum dipakai, belum dicabut, dan belum lewat batas waktunya (atau belum diterbitkan)."""
        belum_lewat = or_(KodeAkses.kedaluwarsa_pada.is_(None), KodeAkses.kedaluwarsa_pada > func.now())
        q = select(KodeAkses).where(
            KodeAkses.jenis == jenis,
            KodeAkses.email_sidik == sidik(email, "email"),
            KodeAkses.dipakai_pada.is_(None),
            KodeAkses.dicabut_pada.is_(None),
            belum_lewat,
        )
        return list(self.sesi.scalars(q))

    def daftar_kode(self, jenis: str) -> list[KodeAkses]:
        q = select(KodeAkses).where(
            KodeAkses.jenis == jenis, KodeAkses.dipakai_pada.is_(None), KodeAkses.dicabut_pada.is_(None)
        )
        return list(self.sesi.scalars(q.order_by(KodeAkses.dibuat_pada.desc()).limit(500)))

    def tambah(self, *objek: object) -> None:
        self.sesi.add_all(objek)
        try:
            self.sesi.flush()
        except IntegrityError as exc:
            self.sesi.rollback()
            raise Conflict("Data ini baru saja diproses. Muat ulang halaman lalu periksa lagi") from exc

    def simpan(self) -> None:
        try:
            self.sesi.commit()
        except IntegrityError as exc:  # permintaan serentak yang lolos pemeriksaan awal
            self.sesi.rollback()
            raise Conflict("Data ini baru saja diproses. Muat ulang halaman lalu periksa lagi") from exc
