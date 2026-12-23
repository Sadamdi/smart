"""Foto profil: diperiksa, dipotong persegi, dikodekan ulang, lalu disimpan terenkripsi di server SMART."""

import io
import shutil
import uuid
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.config import Settings
from app.core.enkripsi import dekripsi, enkripsi
from app.core.errors import NotFound, ValidationFailed
from app.models import Pengguna
from app.repositories.pengguna import PenggunaRepo

SISI = 512
BYTE_MAKS = 5 * 1024 * 1024
PIKSEL_MAKS = 40_000_000  # gambar kecil di berkas tetapi raksasa saat dibuka ditolak sebelum memenuhi memori
FORMAT = ("JPEG", "PNG", "WEBP")


def _lokasi(settings: Settings, pengguna_id: uuid.UUID) -> Path:
    return Path(settings.upload_dir) / str(pengguna_id) / "foto.bin"


def _konteks(pengguna_id: uuid.UUID) -> bytes:
    return pengguna_id.bytes + b"/foto"


def rapikan(isi: bytes) -> bytes:
    """JPEG persegi 512 piksel. Pengodean ulang membuang EXIF (termasuk lokasi GPS) dan apa pun yang menumpang di berkas."""
    if not isi:
        raise ValidationFailed("Berkas foto kosong")
    if len(isi) > BYTE_MAKS:
        raise ValidationFailed("Ukuran foto maksimal 5 MB")
    try:
        gambar = Image.open(io.BytesIO(isi), formats=FORMAT)
        if gambar.width * gambar.height > PIKSEL_MAKS:
            raise ValidationFailed("Dimensi foto terlalu besar")
        gambar = ImageOps.exif_transpose(gambar).convert("RGBA")
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ValidationFailed("Foto harus berupa gambar JPG, PNG, atau WebP yang utuh") from exc
    persegi = ImageOps.fit(gambar, (SISI, SISI), Image.Resampling.LANCZOS)
    latar = Image.new("RGB", persegi.size, "white")
    latar.paste(persegi, mask=persegi.getchannel("A"))
    keluar = io.BytesIO()
    latar.save(keluar, "JPEG", quality=85, optimize=True)
    return keluar.getvalue()


def simpan(repo: PenggunaRepo, p: Pengguna, isi: bytes, settings: Settings) -> Pengguna:
    data = enkripsi(settings, rapikan(isi), _konteks(p.id))
    lokasi = _lokasi(settings, p.id)
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    sementara = lokasi.with_suffix(".baru")
    sementara.write_bytes(data)
    sementara.replace(lokasi)  # ganti sekaligus: foto lama tidak pernah tinggal setengah
    p.foto_pada = datetime.now(UTC)
    return repo.simpan(p)


def ambil(p: Pengguna, settings: Settings) -> bytes:
    lokasi = _lokasi(settings, p.id)
    if p.foto_pada is None or not lokasi.exists():
        raise NotFound("Foto profil belum ada")
    return dekripsi(settings, lokasi.read_bytes(), _konteks(p.id))


def hapus(repo: PenggunaRepo, p: Pengguna, settings: Settings) -> Pengguna:
    _lokasi(settings, p.id).unlink(missing_ok=True)
    p.foto_pada = None
    return repo.simpan(p)


def hapus_semua_berkas(settings: Settings, pengguna_id: uuid.UUID) -> None:
    """Dipanggil setelah akun dihapus: foto, dokumen, dan teks hasil bacanya ikut hilang dari server."""
    shutil.rmtree(Path(settings.upload_dir) / str(pengguna_id), ignore_errors=True)
