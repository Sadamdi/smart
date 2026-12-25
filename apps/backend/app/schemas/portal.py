"""Isi portal studi lanjut. Sumbernya app/konten/portal.json, dipakai bersama oleh web dan aplikasi HP."""

from datetime import date

from pydantic import BaseModel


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
