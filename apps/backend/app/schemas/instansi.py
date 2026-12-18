"""Skema pengajuan admin instansi dan keputusannya oleh admin sistem."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints, field_validator

Nama = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
Alasan = Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=1000)]
JenisInstansi = Literal["perguruan_tinggi", "lembaga", "asosiasi"]


class PengajuanIn(BaseModel):
    nama_instansi: Nama
    jenis: JenisInstansi = "perguruan_tinggi"
    domain_surel: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=120)] | None = None
    alasan: Alasan

    @field_validator("nama_instansi")
    @classmethod
    def _rapikan_nama(cls, v: str) -> str:
        return " ".join(v.split())

    @field_validator("domain_surel")
    @classmethod
    def _domain(cls, v: str | None) -> str | None:
        if not v:
            return None
        v = v.removeprefix("@")
        bagian = v.split(".")
        if len(bagian) < 2 or not all(b and all(c.isalnum() or c == "-" for c in b) for b in bagian):
            raise ValueError("Domain surel tidak valid, contoh: uin-malang.ac.id")
        return v


class KeputusanIn(BaseModel):
    setujui: bool
    catatan: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None = None


class InstansiRingkas(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    nama: str
    jenis: str
    domain_surel: str | None = None
    status: str


class PemohonRingkas(BaseModel):
    id: uuid.UUID
    nama: str
    email: str
    peran: str


class PengajuanOut(BaseModel):
    id: uuid.UUID
    status: str
    alasan: str | None = None
    catatan_keputusan: str | None = None
    dibuat_pada: datetime | None = None
    diputuskan_pada: datetime | None = None
    instansi: InstansiRingkas
    pemohon: PemohonRingkas
    # surel pemohon memakai domain resmi instansi; hanya petunjuk bagi admin sistem, bukan bukti
    domain_surel_cocok: bool
