import pytest
from fastapi.testclient import TestClient

from app.api.deps import (
    get_beasiswa_repo,
    get_dosen_instansi_repo,
    get_dosen_repo,
    get_instansi_repo,
    get_pengguna_repo,
    get_verifikasi_repo,
)
from app.api.v1.beasiswa import profil_kelayakan
from app.core.config import Settings, get_settings
from app.core.ratelimit import pembatas_login
from app.main import app
from app.rekomendasi.kelayakan import ProfilKelayakan
from tests.fakes import (
    BeasiswaRepoPalsu,
    DosenInstansiRepoPalsu,
    InstansiRepoPalsu,
    PenggunaRepoPalsu,
    ProfilDosenRepoPalsu,
    VerifikasiRepoPalsu,
)

SETTINGS_UJI = Settings(
    _env_file=None,
    app_env="test",
    jwt_secret="rahasia-uji-yang-cukup-panjang-untuk-hs256-123456",
    jwt_access_menit=15,
    jwt_refresh_hari=30,
)


@pytest.fixture
def pengguna_repo():
    return PenggunaRepoPalsu()


@pytest.fixture
def beasiswa_repo():
    return BeasiswaRepoPalsu([])


@pytest.fixture
def dosen_repo():
    return ProfilDosenRepoPalsu()


@pytest.fixture
def instansi_repo(pengguna_repo):
    return InstansiRepoPalsu(pengguna_repo)


@pytest.fixture
def dosen_instansi_repo(instansi_repo):
    return DosenInstansiRepoPalsu(instansi_repo)


@pytest.fixture
def verifikasi_repo():
    return VerifikasiRepoPalsu()


@pytest.fixture
def klien(pengguna_repo, beasiswa_repo, dosen_repo, instansi_repo, dosen_instansi_repo, verifikasi_repo):
    app.dependency_overrides[get_verifikasi_repo] = lambda: verifikasi_repo
    app.dependency_overrides[get_pengguna_repo] = lambda: pengguna_repo
    app.dependency_overrides[get_dosen_instansi_repo] = lambda: dosen_instansi_repo
    app.dependency_overrides[get_instansi_repo] = lambda: instansi_repo
    app.dependency_overrides[get_dosen_repo] = lambda: dosen_repo
    app.dependency_overrides[get_beasiswa_repo] = lambda: beasiswa_repo
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI
    app.dependency_overrides[profil_kelayakan] = lambda: ProfilKelayakan()
    pembatas_login._gagal.clear()
    yield TestClient(app)
    app.dependency_overrides.clear()


def daftarkan(klien, email="mahasiswa@example.com", nama="Mahasiswa Uji", sandi="kata-sandi-panjang"):
    r = klien.post("/api/v1/auth/register", json={"nama": nama, "email": email, "kata_sandi": sandi})
    assert r.status_code == 201, r.text
    return r.json()["data"]


def kepala(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def _syarat_minimum_satu(request, monkeypatch):
    """Uji lama menilai perilaku lain (normalisasi, toleransi) memakai satu syarat. Aturan minimum dua syarat terukur
    (keputusan 17 November 2026) diuji di test_syarat_minimum.py dengan nilai bawaan."""
    if request.module.__name__.endswith("test_syarat_minimum"):
        return
    monkeypatch.setattr("app.rekomendasi.kelayakan.SYARAT_KUAT_MINIMUM", 1)
