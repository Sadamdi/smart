"""Peran pengguna: pendaftaran dosen, penolakan peran berhak tinggi dari formulir, dan dependensi wajib_peran."""

import os
import subprocess
import sys
import uuid

import pytest

from app.api.deps import SesiPengguna, wajib_peran
from app.core.errors import Forbidden
from app.models import Base, Pengguna
from tests.conftest import daftarkan

B = "/api/v1"
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _daftar(klien, email, peran):
    r = klien.post(
        f"{B}/auth/register",
        json={"nama": "Uji", "email": email, "kata_sandi": "kata-sandi-panjang", "peran": peran},
    )
    assert r.status_code == 201, r.text
    return r.json()["data"]["pengguna"]


def test_daftar_sebagai_dosen(klien):
    p = _daftar(klien, "dosen@example.ac.id", "Dosen")
    assert p["peran"] == "dosen"
    assert p["instansi_id"] is None


@pytest.mark.parametrize("peran", ["admin", "admin_instansi", "superadmin", ""])
def test_peran_berhak_tinggi_tidak_dapat_dipilih_saat_daftar(klien, peran):
    p = _daftar(klien, f"uji-{peran or 'kosong'}@example.com", peran)
    assert p["peran"] == "mahasiswa"


def test_daftar_tanpa_peran_tetap_mahasiswa(klien):
    assert daftarkan(klien)["pengguna"]["peran"] == "mahasiswa"


def _pengguna(peran: str) -> Pengguna:
    return Pengguna(id=uuid.uuid4(), email=f"{peran}@example.com", kata_sandi="x", nama="Uji", peran=peran)


def test_wajib_peran_meloloskan_peran_yang_disebut_saja():
    periksa = wajib_peran("dosen", "admin_instansi")
    assert periksa(SesiPengguna(_pengguna("dosen"))).peran == "dosen"
    assert periksa(SesiPengguna(_pengguna("admin_instansi"))).peran == "admin_instansi"
    for peran in ("mahasiswa", "admin"):
        with pytest.raises(Forbidden):
            periksa(SesiPengguna(_pengguna(peran)))


def test_wajib_peran_menolak_nama_peran_yang_salah_ketik():
    with pytest.raises(ValueError):
        wajib_peran("dosn")
    with pytest.raises(ValueError):
        wajib_peran()


def test_batasan_peran_dan_tabel_baru_di_model():
    t = Base.metadata.tables
    assert {"instansi", "profil_dosen", "pengajuan_peran", "log_audit"} <= set(t)
    assert "instansi_id" in t["pengguna"].columns
    cek = {c.name for c in t["pengguna"].constraints if c.name}
    assert "ck_pengguna_peran" in cek


def test_migrasi_peran_hanya_menambah():
    env = {
        **os.environ,
        "DATABASE_URL": "postgresql+psycopg://u:p@db.contoh.supabase.co:5432/postgres",
        "APP_ENV": "dev",
    }
    hasil = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "alembic", "upgrade", "0010:0011", "--sql"],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    sql = hasil.stdout
    assert "peran in ('mahasiswa','dosen','admin_instansi','admin')" in sql
    assert "uq_pengajuan_peran_menunggu" in sql
    # Nama batasan harus sama dengan yang dibuat migrasi 0001, tanpa awalan ganda dari konvensi penamaan.
    assert "DROP CONSTRAINT ck_pengguna_peran" in sql
    assert "ck_pengguna_ck_" not in sql and "ck_instansi_ck_" not in sql
    # Tidak ada baris yang diubah atau dihapus saat naik versi.
    assert "UPDATE " not in sql.upper().replace("UPDATE ALEMBIC_VERSION", "")
    assert "DELETE FROM" not in sql.upper()  # ON DELETE pada kunci asing tetap boleh
