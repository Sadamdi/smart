"""Profil dosen milik pengguna berperan dosen. Data hanya dari isian dosen sendiri; tidak diambil dari PDDikti atau SINTA."""

import uuid

from app.models import Pengguna, ProfilDosen
from app.repositories.dosen import ProfilDosenRepo
from app.schemas.dosen import ProfilDosenIn


def ambil(repo: ProfilDosenRepo, pengguna: Pengguna) -> ProfilDosen | None:
    return repo.milik(pengguna.id)


def simpan(repo: ProfilDosenRepo, pengguna: Pengguna, data: ProfilDosenIn) -> ProfilDosen:
    profil = repo.milik(pengguna.id)
    if profil is None:
        profil = ProfilDosen(id=uuid.uuid4(), pengguna_id=pengguna.id, asal="mandiri")
    for kolom, nilai in data.model_dump().items():
        setattr(profil, kolom, nilai)
    return repo.simpan(profil)
