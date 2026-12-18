"""Profil dosen: hanya peran dosen, validasi NIDN atau NUPTK dan ORCID, nomor identitas tidak boleh ganda."""

import pytest
from pydantic import ValidationError

from app.schemas.dosen import ProfilDosenIn, orcid_sah
from tests.conftest import kepala

B = "/api/v1"


def _daftar(klien, email, peran="dosen"):
    r = klien.post(
        f"{B}/auth/register",
        json={"nama": "Dosen Uji", "email": email, "kata_sandi": "kata-sandi-panjang", "peran": peran},
    )
    assert r.status_code == 201, r.text
    return r.json()["data"]["token_akses"]


PROFIL = {
    "jenis_identitas": "nidn",
    "nomor_identitas": "0012345678",
    "bidang_ilmu": "Informatika",
    "minat_riset": ["sistem rekomendasi", "sistem rekomendasi", "pemrosesan bahasa alami"],
    "jenjang_target": "S3",
    "orcid": "0000-0002-1825-0097",
}


def test_profil_kosong_lalu_disimpan(klien):
    token = _daftar(klien, "dosen@example.ac.id")
    r = klien.get(f"{B}/me/dosen", headers=kepala(token))
    assert r.status_code == 200 and r.json()["data"] is None
    r = klien.put(f"{B}/me/dosen", json=PROFIL, headers=kepala(token))
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data["minat_riset"] == ["sistem rekomendasi", "pemrosesan bahasa alami"]
    assert data["asal"] == "mandiri"
    ubah = {**PROFIL, "jenjang_target": "pascadoktoral"}
    r = klien.put(f"{B}/me/dosen", json=ubah, headers=kepala(token))
    assert r.json()["data"]["jenjang_target"] == "pascadoktoral"
    assert r.json()["data"]["id"] == data["id"]


def test_mahasiswa_tidak_dapat_membuka_profil_dosen(klien):
    token = _daftar(klien, "mhs@example.com", peran="mahasiswa")
    assert klien.get(f"{B}/me/dosen", headers=kepala(token)).status_code == 403
    assert klien.put(f"{B}/me/dosen", json=PROFIL, headers=kepala(token)).status_code == 403


def test_nomor_identitas_ganda_ditolak(klien):
    a = _daftar(klien, "a@example.ac.id")
    b = _daftar(klien, "b@example.ac.id")
    assert klien.put(f"{B}/me/dosen", json=PROFIL, headers=kepala(a)).status_code == 200
    r = klien.put(f"{B}/me/dosen", json=PROFIL, headers=kepala(b))
    assert r.status_code == 409


@pytest.mark.parametrize(
    ("jenis", "nomor"),
    [("nidn", "123"), ("nidn", "00123456789"), ("nuptk", "0012345678"), ("nidn", "00123abc78")],
)
def test_panjang_nomor_identitas_mengikuti_jenis(jenis, nomor):
    with pytest.raises(ValidationError):
        ProfilDosenIn(jenis_identitas=jenis, nomor_identitas=nomor)


def test_nuptk_16_digit_dan_spasi_dibuang():
    p = ProfilDosenIn(jenis_identitas="nuptk", nomor_identitas="1234 5678 9012 3456")
    assert p.nomor_identitas == "1234567890123456"


def test_orcid():
    assert orcid_sah("0000-0002-1825-0097")
    assert orcid_sah("0000-0002-1825-002X")
    assert not orcid_sah("0000-0002-1825-0098")
    assert not orcid_sah("1234")
    with pytest.raises(ValidationError):
        ProfilDosenIn(jenis_identitas="nidn", nomor_identitas="0012345678", orcid="0000-0002-1825-0098")
    assert ProfilDosenIn(jenis_identitas="nidn", nomor_identitas="0012345678", orcid="").orcid is None
