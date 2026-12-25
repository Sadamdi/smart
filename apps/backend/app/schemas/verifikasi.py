import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, StringConstraints


class BuktiVerifikasi(BaseModel):
    """Permintaan dari /auth/verifikasi beserta kodenya. Kode boleh kosong bila sudah disetujui lewat tautan."""

    verifikasi_id: uuid.UUID | None = None
    kode: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\d{6}$")] | None = None


class MintaVerifikasiIn(BaseModel):
    tujuan: Literal["email_akun", "ganti_sandi", "ganti_email", "hapus_akun"]
    kata_sandi: Annotated[str, StringConstraints(min_length=1, max_length=128)] | None = None
    email_baru: EmailStr | None = None


class VerifikasiOut(BaseModel):
    perlu: bool
    id: uuid.UUID | None = None
    dikirim_ke: str | None = None
    berlaku_detik: int = 0
    jeda_detik: int = 0


class KeadaanOut(BaseModel):
    status: Literal["menunggu", "disetujui", "ditolak", "kedaluwarsa", "dipakai"]


class TautanIn(BaseModel):
    rahasia: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]


class PutusanIn(TautanIn):
    setuju: bool


class TautanOut(KeadaanOut):
    tujuan: str
    email: str
    diminta_pada: datetime
