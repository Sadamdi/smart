"""Verifikasi dua langkah admin: TOTP sesuai RFC 6238, alur aktifkan dan verifikasi, penjaga endpoint admin."""

import base64
import os
import subprocess
import sys
import uuid

import pytest

from app.api.deps import SesiPengguna, wajib_admin, wajib_peran
from app.core import totp
from app.core.errors import DuaLangkahBelumAktif, DuaLangkahDiperlukan, Forbidden
from app.models import Base, Pengguna
from app.services.dua_langkah import pembatas_dua_langkah
from tests.conftest import daftarkan, kepala

B = "/api/v1"
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Rahasia uji dari RFC 6238 lampiran B ("12345678901234567890" untuk SHA-1).
RAHASIA_RFC = base64.b32encode(b"12345678901234567890").decode()


@pytest.fixture
def jam_beku(monkeypatch):
    """Membekukan langkah waktu TOTP agar uji tidak goyah saat melewati batas 30 detik."""
    beku = totp.langkah_kini()
    monkeypatch.setattr(
        totp, "langkah_kini", lambda sekarang=None: beku if sekarang is None else int(sekarang // totp.PERIODE)
    )
    return beku


@pytest.fixture(autouse=True)
def _bersihkan_pembatas():
    pembatas_dua_langkah._gagal.clear()
    yield
    pembatas_dua_langkah._gagal.clear()


def test_kode_sesuai_vektor_uji_rfc6238():
    # Nilai 8 digit di RFC adalah 94287082 dan 07081804; aplikasi autentikator memakai 6 digit terakhir.
    assert totp.kode_pada(RAHASIA_RFC, totp.langkah_kini(59)) == "287082"
    assert totp.kode_pada(RAHASIA_RFC, totp.langkah_kini(1111111109)) == "081804"


def test_cocokkan_menoleransi_satu_langkah_dan_menolak_pengulangan():
    t = 1_000_000_000.0
    langkah = totp.langkah_kini(t)
    assert totp.cocokkan(RAHASIA_RFC, totp.kode_pada(RAHASIA_RFC, langkah), t) == langkah
    assert totp.cocokkan(RAHASIA_RFC, totp.kode_pada(RAHASIA_RFC, langkah - 1), t) == langkah - 1
    assert totp.cocokkan(RAHASIA_RFC, totp.kode_pada(RAHASIA_RFC, langkah - 2), t) is None
    kode = totp.kode_pada(RAHASIA_RFC, langkah)
    assert totp.cocokkan(RAHASIA_RFC, kode[:3] + " " + kode[3:], t) == langkah
    assert totp.cocokkan(RAHASIA_RFC, kode, t, terakhir=langkah) is None
    assert totp.cocokkan(RAHASIA_RFC, "12a456", t) is None


def test_uri_otpauth_memuat_rahasia_dan_penerbit():
    uri = totp.uri_otpauth("ABCDEF", "admin@example.com")
    assert uri.startswith("otpauth://totp/SMART%3Aadmin%40example.com?")
    assert "secret=ABCDEF" in uri and "issuer=SMART" in uri


def _admin(pengguna_repo, peran="admin") -> Pengguna:
    p = next(iter(pengguna_repo.data.values()))
    p.peran = peran
    return p


def _kode(rahasia: str, geser: int = 0) -> str:
    return totp.kode_pada(rahasia, totp.langkah_kini() + geser)


def test_alur_aktifkan_lalu_verifikasi(klien, pengguna_repo, jam_beku):
    lama = daftarkan(klien, email="admin@example.com")
    pengguna = _admin(pengguna_repo)
    h = kepala(lama["token_akses"])

    s = klien.get(f"{B}/auth/dua-langkah/status", headers=h).json()["data"]
    assert s == {"wajib": True, "aktif": False, "terverifikasi": False}

    mulai = klien.post(f"{B}/auth/dua-langkah/mulai", headers=h).json()["data"]
    rahasia = mulai["rahasia"]
    assert len(rahasia) == 32 and rahasia in mulai["uri"]
    # Rahasia tidak tersimpan polos.
    assert rahasia.encode() not in pengguna.totp_rahasia

    salah = klien.post(
        f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": "000000" if _kode(rahasia) != "000000" else "111111"}
    )
    assert salah.status_code == 422
    r = klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": _kode(rahasia)})
    assert r.status_code == 200, r.text
    baru = r.json()["data"]
    assert pengguna.totp_aktif is True

    # Token sebelum aktivasi dicabut; token baru sudah terverifikasi dan tetap terverifikasi setelah disegarkan.
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=h).status_code == 401
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=kepala(baru["token_akses"])).json()["data"]["terverifikasi"]
    segar = klien.post(f"{B}/auth/refresh", json={"token_penyegar": baru["token_penyegar"]}).json()["data"]
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=kepala(segar["token_akses"])).json()["data"]["terverifikasi"]
    assert klien.post(f"{B}/auth/dua-langkah/mulai", headers=kepala(segar["token_akses"])).status_code == 409

    # Masuk lagi: sesi baru belum terverifikasi; kode yang sudah dipakai ditolak, kode langkah berikutnya diterima.
    masuk = klien.post(f"{B}/auth/login", json={"email": "admin@example.com", "kata_sandi": "kata-sandi-panjang"}).json()[
        "data"
    ]
    h2 = kepala(masuk["token_akses"])
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=h2).json()["data"]["terverifikasi"] is False
    assert klien.post(f"{B}/auth/dua-langkah/verifikasi", headers=h2, json={"kode": _kode(rahasia)}).status_code == 422
    v = klien.post(f"{B}/auth/dua-langkah/verifikasi", headers=h2, json={"kode": _kode(rahasia, 1)})
    assert v.status_code == 200, v.text
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=kepala(v.json()["data"]["token_akses"])).json()["data"][
        "terverifikasi"
    ]


def test_bukan_admin_tidak_dapat_memulai(klien):
    h = kepala(daftarkan(klien)["token_akses"])
    assert klien.get(f"{B}/auth/dua-langkah/status", headers=h).json()["data"]["wajib"] is False
    assert klien.post(f"{B}/auth/dua-langkah/mulai", headers=h).status_code == 403
    assert klien.post(f"{B}/auth/dua-langkah/verifikasi", headers=h, json={"kode": "123456"}).status_code == 409


def test_kode_salah_berulang_dibatasi(klien, pengguna_repo, jam_beku):
    h = kepala(daftarkan(klien, email="admin@example.com")["token_akses"])
    _admin(pengguna_repo)
    rahasia = klien.post(f"{B}/auth/dua-langkah/mulai", headers=h).json()["data"]["rahasia"]
    benar = {_kode(rahasia, g) for g in (-1, 0, 1)}
    salah = next(k for k in ("000000", "111111", "222222", "333333") if k not in benar)
    for _ in range(5):
        assert klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": salah}).status_code == 422
    assert klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": _kode(rahasia)}).status_code == 429


def test_format_kode_divalidasi(klien, pengguna_repo):
    h = kepala(daftarkan(klien, email="admin@example.com")["token_akses"])
    _admin(pengguna_repo)
    assert klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": "12345"}).status_code == 422


def _pengguna(peran: str, aktif: bool = False) -> Pengguna:
    return Pengguna(id=uuid.uuid4(), email=f"{peran}@example.com", kata_sandi="x", nama="Uji", peran=peran, totp_aktif=aktif)


def test_penjaga_admin_mewajibkan_dua_langkah():
    with pytest.raises(DuaLangkahBelumAktif):
        wajib_admin(SesiPengguna(_pengguna("admin")))
    with pytest.raises(DuaLangkahDiperlukan):
        wajib_admin(SesiPengguna(_pengguna("admin", aktif=True)))
    assert wajib_admin(SesiPengguna(_pengguna("admin", aktif=True), mfa_sampai=2_000_000_000)).peran == "admin"
    with pytest.raises(Forbidden):
        wajib_admin(SesiPengguna(_pengguna("mahasiswa")))
    # wajib_peran memakai aturan yang sama untuk admin, dan tidak membebani peran lain.
    periksa = wajib_peran("admin", "dosen")
    with pytest.raises(DuaLangkahDiperlukan):
        periksa(SesiPengguna(_pengguna("admin", aktif=True)))
    assert periksa(SesiPengguna(_pengguna("dosen"))).peran == "dosen"


def test_kolom_dan_migrasi_dua_langkah():
    kolom = Base.metadata.tables["pengguna"].columns
    assert {"totp_rahasia", "totp_aktif", "totp_langkah_terakhir"} <= set(kolom.keys())
    env = {**os.environ, "DATABASE_URL": "postgresql+psycopg://u:p@db.contoh.supabase.co:5432/postgres", "APP_ENV": "dev"}
    hasil = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "alembic", "upgrade", "0011:0012", "--sql"],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    sql = hasil.stdout
    assert "ADD COLUMN totp_aktif BOOLEAN DEFAULT false NOT NULL" in sql
    assert "UPDATE " not in sql.upper().replace("UPDATE ALEMBIC_VERSION", "")
