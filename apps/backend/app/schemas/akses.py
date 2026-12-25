"""Skema kode akses sekali pakai: undangan admin instansi dan atur ulang kata sandi, beserta daftar instansi untuk admin."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, StringConstraints, field_validator

from app.schemas.instansi import InstansiRingkas, JenisInstansi, Nama, PengajuanIn
from app.schemas.pengguna import KataSandi, Teks

Kode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=80)]
JenisKode = Literal["undangan_admin_instansi", "atur_ulang_sandi"]
StatusKode = Literal["diminta", "aktif", "dipakai", "dicabut", "kedaluwarsa"]


class UndanganIn(BaseModel):
    email: EmailStr
    nama_instansi: Nama
    jenis: JenisInstansi = "perguruan_tinggi"
    domain_surel: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=120)] | None = None

    _rapikan_nama = field_validator("nama_instansi")(lambda v: " ".join(v.split()))
    _domain = field_validator("domain_surel")(PengajuanIn._domain.__func__)  # aturan domain yang sama


class EmailIn(BaseModel):
    email: EmailStr


class KodeIn(BaseModel):
    kode: Kode


class TerimaUndanganIn(KodeIn):
    nama: Teks
    kata_sandi: KataSandi


class AturUlangSandiIn(BaseModel):
    # 6 angka dari email, atau kode panjang dari tautan
    kode: Annotated[str, StringConstraints(strip_whitespace=True, min_length=6, max_length=40)]
    # wajib untuk kode 6 angka; kode panjang dari tautan sudah menunjuk akunnya sendiri
    email: EmailStr | None = None
    kata_sandi_baru: KataSandi


class KodeSandiIn(BaseModel):
    email: EmailStr
    kode: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\d{6}$")]


class KodeSandiOut(BaseModel):
    """Kode panjang untuk /auth/atur-ulang-sandi. Berlaku 15 menit, sekali pakai."""

    kode: str


class CabutAdminIn(BaseModel):
    # peran sesudah dicabut; akun dan datanya sendiri tidak dihapus
    peran_baru: Literal["mahasiswa", "dosen"] = "dosen"
    alasan: Annotated[str, StringConstraints(strip_whitespace=True, min_length=5, max_length=500)]


class PeriksaKodeOut(BaseModel):
    jenis: JenisKode
    email: str
    nama_instansi: str | None = None
    # undangan untuk email yang sudah punya akun diterima dengan masuk ke akun itu
    sudah_punya_akun: bool
    kedaluwarsa_pada: datetime


class KodeOut(BaseModel):
    id: uuid.UUID
    jenis: JenisKode
    email: str
    nama: str | None = None
    status: StatusKode
    nama_instansi: str | None = None
    dibuat_pada: datetime | None = None
    kedaluwarsa_pada: datetime | None = None


class KodeBaruOut(KodeOut):
    """Satu-satunya jawaban yang memuat kodenya. Server hanya menyimpan sidiknya."""

    kode: str
    # False: email mati atau gagal, admin mengirim kodenya sendiri
    terkirim: bool = False


class LupaSandiOut(BaseModel):
    """Sama untuk email yang terdaftar maupun tidak."""

    # True: kode dikirim otomatis; False: admin yang mengirimnya
    otomatis: bool


class AdminInstansiRingkas(BaseModel):
    id: uuid.UUID
    nama: str
    email: str


class InstansiKelolaOut(InstansiRingkas):
    jumlah_dosen: int
    admin: list[AdminInstansiRingkas]
    undangan: list[KodeOut]
