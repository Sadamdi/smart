import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, StringConstraints


class BuktiVerifikasi(BaseModel):
    """Permintaan dari /auth/verifikasi. Kode boleh kosong bila sudah disetujui lewat kode atau tautan sebelumnya."""

    verifikasi_id: uuid.UUID | None = None
    # hanya dipakai bila pengiriman email di server dimatikan
    kata_sandi: Annotated[str, StringConstraints(min_length=1, max_length=128)] | None = None
    kode: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\d{6}$")] | None = None


class KodeVerifikasiIn(BaseModel):
    kode: Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\d{6}$")]


class MintaVerifikasiIn(BaseModel):
    """Ganti email dua langkah: tanpa `email_baru` kodenya ke alamat lama, lalu dengan `email_baru` ke alamat baru.
    Langkah kedua memerlukan `izin_id` dari langkah pertama, atau kata sandi bila alamat lama belum pernah terbukti."""

    tujuan: Literal["email_akun", "ganti_sandi", "ganti_email", "hapus_akun"]
    email_baru: EmailStr | None = None
    izin_id: uuid.UUID | None = None
    kata_sandi: Annotated[str, StringConstraints(min_length=1, max_length=128)] | None = None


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
    # langkah kedua ganti email: surat ini sampai di alamat baru, bukan di alamat akun
    alamat_baru: bool = False
