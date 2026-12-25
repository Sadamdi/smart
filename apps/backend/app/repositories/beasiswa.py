import base64
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from sqlalchemy import and_, func, or_, select, tuple_
from sqlalchemy.orm import Session

from app.core.errors import ValidationFailed
from app.models import Beasiswa, BerkasWajib, Persyaratan
from app.rekomendasi.lokasi import provinsi_penyelenggara
from app.rekomendasi.wilayah import negara_kanonik


@dataclass
class FilterBeasiswa:
    q: str | None = None
    jenjang: str | None = None
    negara: str | None = None
    wilayah: str | None = None  # "dalam" atau "luar" negeri
    provinsi: str | None = None  # provinsi kantor penyelenggara, hanya beasiswa dalam negeri


@dataclass
class HalamanBeasiswa:
    item: list[Beasiswa]
    kursor_berikut: str | None


@dataclass
class DetailBeasiswa:
    beasiswa: Beasiswa
    persyaratan: list[Persyaratan]
    berkas_wajib: list[BerkasWajib]


class BeasiswaRepo(Protocol):
    def daftar(self, filter_: FilterBeasiswa, kursor: str | None, batas: int, hari_ini: date) -> HalamanBeasiswa: ...
    def detail(self, beasiswa_id: uuid.UUID, hari_ini: date) -> DetailBeasiswa | None: ...
    def per_negara(self, hari_ini: date, jenjang: str | None = None) -> list[tuple[str, int]]: ...
    def jumlah(self, hari_ini: date, jenjang: str | None = None, sampai: date | None = None) -> int: ...
    def per_provinsi(self, hari_ini: date) -> list[tuple[str, int]]: ...


def kodekan_kursor(tenggat: date | None, beasiswa_id: uuid.UUID) -> str:
    return base64.urlsafe_b64encode(f"{(tenggat or TANPA_TENGGAT).isoformat()}|{beasiswa_id}".encode()).decode()


def baca_kursor(kursor: str) -> tuple[date, uuid.UUID]:
    try:
        tgl, ident = base64.urlsafe_b64decode(kursor.encode()).decode().split("|")
        return date.fromisoformat(tgl), uuid.UUID(ident)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValidationFailed("kursor tidak valid") from exc


TANPA_TENGGAT = date.max  # beasiswa tanpa tenggat tertulis diurutkan paling akhir


def _urut_tenggat():
    return func.coalesce(Beasiswa.tenggat, TANPA_TENGGAT)


def _terlihat(hari_ini: date):
    return Beasiswa.status == "terbit", or_(Beasiswa.tenggat.is_(None), Beasiswa.tenggat >= hari_ini)


def saring_wilayah(wilayah: str | None):
    """Sama dengan kartu.luar_negeri: luar negeri bila negara tercatat dan bukan Indonesia. None berarti tanpa saringan."""
    luar = and_(
        func.length(func.trim(func.coalesce(Beasiswa.negara, ""))) > 0, ~func.lower(Beasiswa.negara).like("%indonesia%")
    )
    return {"luar": luar, "dalam": ~luar}.get(wilayah or "")


def _berjenjang(jenjang: str | None) -> list:
    return [Beasiswa.jenjang.contains([jenjang])] if jenjang else []


def _escape_like(teks: str) -> str:
    return teks.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class BeasiswaRepoSql:
    """Hanya beasiswa berstatus terbit dengan tenggat belum lewat yang terlihat oleh mahasiswa (FR-SM-03)."""

    def __init__(self, sesi: Session) -> None:
        self.sesi = sesi

    def daftar(self, filter_: FilterBeasiswa, kursor: str | None, batas: int, hari_ini: date) -> HalamanBeasiswa:
        stmt = select(Beasiswa).where(*_terlihat(hari_ini))
        if filter_.q:
            pola = f"%{_escape_like(filter_.q)}%"
            # nama negara dalam bahasa Inggris ("Japan") juga menemukan beasiswa di negara itu
            stmt = stmt.where(
                or_(
                    Beasiswa.nama.ilike(pola, escape="\\"),
                    Beasiswa.penyelenggara.ilike(pola, escape="\\"),
                    Beasiswa.negara.ilike(pola, escape="\\"),
                    Beasiswa.negara == negara_kanonik(filter_.q),
                )
            )
        stmt = stmt.where(*_berjenjang(filter_.jenjang))
        if filter_.negara:
            stmt = stmt.where(Beasiswa.negara == filter_.negara)
        saring = saring_wilayah(filter_.wilayah)
        if saring is not None:
            stmt = stmt.where(saring)
        if filter_.provinsi:
            peta = self._provinsi(hari_ini)
            stmt = stmt.where(Beasiswa.id.in_([i for i, p in peta.items() if p == filter_.provinsi]))
        if kursor:
            tgl, ident = baca_kursor(kursor)
            stmt = stmt.where(tuple_(_urut_tenggat(), Beasiswa.id) > tuple_(tgl, ident))
        stmt = stmt.order_by(_urut_tenggat(), Beasiswa.id).limit(batas + 1)
        baris = list(self.sesi.scalars(stmt))
        berikut = None
        if len(baris) > batas:
            baris = baris[:batas]
            terakhir = baris[-1]
            berikut = kodekan_kursor(terakhir.tenggat, terakhir.id)
        return HalamanBeasiswa(item=baris, kursor_berikut=berikut)

    def detail(self, beasiswa_id: uuid.UUID, hari_ini: date) -> DetailBeasiswa | None:
        b = self.sesi.scalar(select(Beasiswa).where(Beasiswa.id == beasiswa_id, *_terlihat(hari_ini)))
        if b is None:
            return None
        syarat = list(self.sesi.scalars(select(Persyaratan).where(Persyaratan.beasiswa_id == b.id)))
        berkas = list(self.sesi.scalars(select(BerkasWajib).where(BerkasWajib.beasiswa_id == b.id)))
        return DetailBeasiswa(beasiswa=b, persyaratan=syarat, berkas_wajib=berkas)

    def jumlah(self, hari_ini: date, jenjang: str | None = None, sampai: date | None = None) -> int:
        """`sampai`: hanya yang tenggatnya paling lambat tanggal itu."""
        stmt = select(func.count()).select_from(Beasiswa).where(*_terlihat(hari_ini), *_berjenjang(jenjang))
        if sampai:
            stmt = stmt.where(Beasiswa.tenggat <= sampai)
        return int(self.sesi.scalar(stmt) or 0)

    def per_negara(self, hari_ini: date, jenjang: str | None = None) -> list[tuple[str, int]]:
        jumlah = func.count()
        stmt = (
            select(Beasiswa.negara, jumlah)
            .where(*_terlihat(hari_ini), *_berjenjang(jenjang), func.trim(func.coalesce(Beasiswa.negara, "")) != "")
            .group_by(Beasiswa.negara)
            .order_by(jumlah.desc(), Beasiswa.negara)
        )
        return [(n, int(j)) for n, j in self.sesi.execute(stmt)]

    def _provinsi(self, hari_ini: date) -> dict[uuid.UUID, str | None]:
        """Dihitung per permintaan: beasiswa dalam negeri hanya ratusan baris dan fungsinya memakai tembolok."""
        stmt = select(Beasiswa.id, Beasiswa.nama, Beasiswa.penyelenggara, Beasiswa.tautan_resmi).where(
            *_terlihat(hari_ini), saring_wilayah("dalam")
        )
        return {i: provinsi_penyelenggara(n, p, t) for i, n, p, t in self.sesi.execute(stmt)}

    def per_provinsi(self, hari_ini: date) -> list[tuple[str, int]]:
        hitung = Counter(p for p in self._provinsi(hari_ini).values() if p)
        return sorted(hitung.items(), key=lambda x: (-x[1], x[0]))
