"""Profil dosen milik pengguna berperan dosen. Isian dosen sendiri; ringkasan publikasi dari OpenAlex atas permintaannya."""

import uuid
from datetime import UTC, datetime

from app.core.errors import NotFound
from app.models import Pengguna, ProfilDosen
from app.repositories.dosen import ProfilDosenRepo
from app.schemas.dosen import ProfilDosenIn
from app.services import publikasi as layanan_publikasi


def ambil(repo: ProfilDosenRepo, pengguna: Pengguna) -> ProfilDosen | None:
    return repo.milik(pengguna.id)


def simpan(repo: ProfilDosenRepo, pengguna: Pengguna, data: ProfilDosenIn) -> ProfilDosen:
    profil = repo.milik(pengguna.id)
    if profil is None:
        profil = ProfilDosen(id=uuid.uuid4(), pengguna_id=pengguna.id, asal="mandiri")
    identitas_lama = (profil.orcid, profil.openalex_id)
    for kolom, nilai in data.model_dump().items():
        setattr(profil, kolom, nilai)
    if identitas_lama != (profil.orcid, profil.openalex_id):
        # ringkasan publikasi milik identitas lama tidak lagi berlaku
        profil.publikasi = None
        profil.publikasi_diperbarui = None
    # rekomendasi tersimpan dihitung ulang bila profil pengguna berubah setelah hasil terakhir dihitung
    pengguna.diubah_pada = datetime.now(UTC)
    return repo.simpan(profil)


def segarkan_publikasi(repo: ProfilDosenRepo, pengguna: Pengguna) -> ProfilDosen:
    """Mengambil ringkasan publikasi dari OpenAlex. Bila baru diambil kurang dari 10 menit lalu, hasil tersimpan dipakai."""
    profil = repo.milik(pengguna.id)
    if profil is None:
        raise NotFound("Isi profil akademik lebih dulu.")
    if not layanan_publikasi.perlu_segar(profil):
        return profil
    profil.publikasi = layanan_publikasi.ambil_ringkasan(profil)
    profil.publikasi_diperbarui = datetime.now(UTC)
    pengguna.diubah_pada = datetime.now(UTC)
    return repo.simpan(profil)
