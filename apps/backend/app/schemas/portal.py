"""Isi portal studi lanjut. Sumbernya app/konten/portal.json, dipakai bersama oleh web dan aplikasi HP."""

from datetime import date, datetime

from pydantic import BaseModel

from app.schemas.instansi import JumlahPerNilai


class Agenda(BaseModel):
    tanggal: date
    judul: str
    jenis: str
    keterangan: str | None = None
    tautan: str | None = None
    contoh: bool = False  # belum jadwal resmi; tampilan wajib menandainya


class Butir(BaseModel):
    judul: str
    isi: str
    tautan: str | None = None


class TanyaJawab(BaseModel):
    tanya: str
    jawab: str


class KontenPortal(BaseModel):
    agenda: list[Agenda] = []
    panduan: list[Butir] = []
    tanya: list[TanyaJawab] = []
    mentoring: list[Butir] = []
    skema: list[Butir] = []
    mitra: list[Butir] = []
    arsip: list[Butir] = []


class GrafikLaporan(BaseModel):
    judul: str
    isi: list[JumlahPerNilai]


class LaporanPortal(BaseModel):
    """Gabungan laporan yang masuk. Hanya jumlah, tanpa data perorangan."""

    jumlah_data: int
    jumlah_laporan: int
    diperbarui: datetime | None = None
    grafik: list[GrafikLaporan] = []


class KolomLaporan(BaseModel):
    judul: str
    larangan: str | None = None  # alasan kolom ini tidak boleh tampil
    disarankan: bool = False
    ragam: int
    contoh: list[JumlahPerNilai] = []


class PeriksaLaporan(BaseModel):
    jumlah_baris: int
    kolom: list[KolomLaporan]


class LaporanMasuk(BaseModel):
    id: str
    nama: str
    jumlah_baris: int
    diunggah_pada: datetime
    kolom: list[str]
