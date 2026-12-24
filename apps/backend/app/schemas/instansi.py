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


class InstansiSayaOut(InstansiRingkas):
    pass


class GalatBaris(BaseModel):
    baris: int
    kolom: str | None = None
    pesan: str


class DosenInstansiOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID | None = None
    nama: str
    email: str | None = None
    jenis_identitas: str
    nomor_identitas: str
    program_studi: str | None = None
    jabatan_fungsional: str | None = None
    pendidikan_terakhir: str | None = None
    bidang_ilmu: str | None = None
    minat_riset: list[str] | None = None
    jenjang_target: str | None = None
    diubah_pada: datetime | None = None
    # pada pratinjau unggahan: baris ini memperbarui data yang sudah ada
    sudah_ada: bool = False


class DosenInstansiIn(BaseModel):
    """Isian satu dosen. Aturan isinya sama dengan berkas unggahan dan diperiksa di layanan."""

    nama: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)]
    nidn_atau_nuptk: Annotated[str, StringConstraints(strip_whitespace=True, max_length=40)]
    email: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None = None
    program_studi: Annotated[str, StringConstraints(max_length=200)] | None = None
    jabatan_fungsional: Annotated[str, StringConstraints(max_length=200)] | None = None
    pendidikan_terakhir: Annotated[str, StringConstraints(max_length=200)] | None = None
    bidang_ilmu: Annotated[str, StringConstraints(max_length=200)] | None = None
    minat_riset: list[Annotated[str, StringConstraints(max_length=80)]] | None = None
    jenjang_target: Annotated[str, StringConstraints(max_length=40)] | None = None


class HasilUnggahOut(BaseModel):
    nama_berkas: str
    total_baris: int
    baris_sah: int
    baru: int
    diperbarui: int
    disimpan: bool
    galat: list[GalatBaris]
    peringatan: list[str]
    pratinjau: list[DosenInstansiOut]


class HalamanDosenOut(BaseModel):
    butir: list[DosenInstansiOut]
    total: int
    halaman: int
    per_halaman: int


class JumlahPerNilai(BaseModel):
    nilai: str
    jumlah: int


class RingkasanInstansiOut(BaseModel):
    instansi: InstansiRingkas
    total_dosen: int
    profil_lengkap: int
    per_jenjang_target: list[JumlahPerNilai]
    per_jabatan_fungsional: list[JumlahPerNilai]
    per_pendidikan_terakhir: list[JumlahPerNilai]
    per_program_studi: list[JumlahPerNilai]
    minat_teratas: list[JumlahPerNilai]
    diperbarui_terakhir: datetime | None = None
