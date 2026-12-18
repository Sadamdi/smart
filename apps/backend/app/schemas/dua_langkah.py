"""Skema verifikasi dua langkah (TOTP) untuk admin sistem."""

from typing import Annotated

from pydantic import BaseModel, StringConstraints


class KodeIn(BaseModel):
    kode: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\d{3} ?\d{3}$")]


class StatusDuaLangkahOut(BaseModel):
    wajib: bool
    aktif: bool
    terverifikasi: bool


class MulaiDuaLangkahOut(BaseModel):
    rahasia: str
    uri: str
