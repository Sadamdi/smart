"""Kolom rahasia: nilai dienkripsi sebelum masuk basis data dan dibuka saat dibaca aplikasi.

Basis data (termasuk cadangan dan penyedianya) hanya menyimpan sandi; kuncinya hanya ada di server aplikasi. Layanan lain,
termasuk penyusun konteks asisten, tetap menerima nilai biasa sehingga tidak perlu tahu soal enkripsi.

Format teks: "smart1:" + base64url(b"SM1" + nonce + sandi). Konteks "tabel.kolom" ikut diautentikasi, jadi nilai yang
dipindah ke kolom lain gagal dibuka. Nilai lama tanpa awalan tetap terbaca sampai scripts/enkripsi_data.py dijalankan.

Kolom rahasia tidak bisa dicari dengan SQL. Pencarian persis memakai [sidik] (HMAC-SHA256 berkunci) di kolom terpisah.
"""

import base64
import hashlib
import hmac
import json
from datetime import date
from decimal import Decimal
from typing import Any, Literal

from sqlalchemy import Text
from sqlalchemy.types import TypeDecorator

from app.core.config import get_settings
from app.core.enkripsi import dekripsi, enkripsi, kunci_turunan

AWALAN = "smart1:"
Bentuk = Literal["teks", "bulat", "desimal", "tanggal", "json"]
_SEN = Decimal("0.01")


def sandikan(teks: str, konteks: str) -> str:
    return AWALAN + base64.urlsafe_b64encode(enkripsi(get_settings(), teks.encode(), konteks.encode())).decode()


def buka(nilai: str, konteks: str) -> str:
    if not nilai.startswith(AWALAN):
        return nilai  # baris lama yang belum dienkripsi
    return dekripsi(get_settings(), base64.urlsafe_b64decode(nilai[len(AWALAN) :]), konteks.encode()).decode()


def sidik(nilai: str, konteks: str) -> str:
    """Sidik berkunci untuk pencarian persis dan keunikan. Tanpa kunci server, sidik tidak bisa ditebak dari daftar email."""
    kunci = kunci_turunan(get_settings(), b"smart-sidik/v1")
    return hmac.new(kunci, f"{konteks}|{nilai.strip().lower()}".encode(), hashlib.sha256).hexdigest()


def _ke_teks(nilai: Any, bentuk: str) -> str:
    if bentuk == "json":
        return json.dumps(nilai, ensure_ascii=False, separators=(",", ":"))
    if bentuk == "tanggal":
        return nilai.isoformat()
    if bentuk == "desimal":
        return str(Decimal(str(nilai)).quantize(_SEN))
    if bentuk == "bulat":
        return str(int(nilai))
    return str(nilai)


def _dari_teks(teks: str, bentuk: str) -> Any:
    if bentuk == "json":
        return json.loads(teks)
    if bentuk == "tanggal":
        return date.fromisoformat(teks)
    if bentuk == "desimal":
        return Decimal(teks)
    if bentuk == "bulat":
        return int(teks)
    return teks


class Rahasia(TypeDecorator):
    impl = Text
    cache_ok = True

    def __init__(self, konteks: str, bentuk: Bentuk = "teks") -> None:
        super().__init__()
        self.konteks = konteks
        self.bentuk = bentuk

    def process_bind_param(self, value: Any, dialect: Any) -> str | None:
        return None if value is None else sandikan(_ke_teks(value, self.bentuk), self.konteks)

    def process_result_value(self, value: str | None, dialect: Any) -> Any:
        return None if value is None else _dari_teks(buka(value, self.konteks), self.bentuk)
