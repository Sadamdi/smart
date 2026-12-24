"""Undangan admin instansi, pencabutan peran, dan lupa kata sandi dengan kode sekali pakai."""

from datetime import UTC, datetime, timedelta

import pytest

from app.services import akses
from tests.conftest import daftarkan, kepala
from tests.test_instansi import _admin_terverifikasi, _jam_beku  # noqa: F401

B = "/api/v1"
UNDANG = {"email": "Kepala@contoh.ac.id", "nama_instansi": "Universitas  Contoh", "domain_surel": "@contoh.ac.id"}
SANDI = "kata-sandi-baru-panjang"


@pytest.fixture(autouse=True)
def _pembatas_kosong():
    akses.pembatas_lupa_sandi._gagal.clear()


@pytest.fixture
def admin(klien, pengguna_repo):
    return _admin_terverifikasi(klien, pengguna_repo)


def _undang(klien, admin, **lain):
    r = klien.post(f"{B}/admin/instansi/undangan", headers=admin, json=UNDANG | lain)
    assert r.status_code == 201, r.text
    return r.json()["data"]


def test_undangan_membuat_akun_admin_instansi(klien, admin, pengguna_repo, instansi_repo):
    u = _undang(klien, admin)
    assert u["email"] == "kepala@contoh.ac.id" and u["nama_instansi"] == "Universitas Contoh"
    simpanan = next(iter(instansi_repo.kode_data.values()))
    assert u["kode"] not in str(vars(simpanan))  # hanya sidiknya yang disimpan

    r = klien.post(f"{B}/auth/kode/periksa", json={"kode": u["kode"].lower().replace("-", " ")}).json()["data"]
    assert r["jenis"] == "undangan_admin_instansi" and r["sudah_punya_akun"] is False
    r = klien.post(f"{B}/auth/undangan/daftar", json={"kode": u["kode"], "nama": "Kepala", "kata_sandi": SANDI})
    assert r.status_code == 201, r.text
    h = kepala(r.json()["data"]["token_akses"])
    assert klien.get(f"{B}/instansi/ringkasan", headers=h).json()["data"]["instansi"]["nama"] == "Universitas Contoh"

    # sekali pakai
    r = klien.post(f"{B}/auth/undangan/daftar", json={"kode": u["kode"], "nama": "Lain", "kata_sandi": SANDI})
    assert r.status_code == 404
    daftar = klien.get(f"{B}/admin/instansi", headers=admin).json()["data"]
    assert daftar[0]["status"] == "terverifikasi" and daftar[0]["undangan"] == []
    assert [a["email"] for a in daftar[0]["admin"]] == ["kepala@contoh.ac.id"]
    assert klien.post(f"{B}/admin/instansi/undangan", headers=admin, json=UNDANG).status_code == 409


def test_undangan_untuk_akun_yang_sudah_ada(klien, admin, pengguna_repo):
    kode = {"kode": _undang(klien, admin)["kode"]}
    lain = kepala(daftarkan(klien, email="lain@contoh.ac.id")["token_akses"])
    assert klien.post(f"{B}/auth/undangan/terima", headers=lain, json=kode).status_code == 403
    milik = kepala(daftarkan(klien, email="kepala@contoh.ac.id")["token_akses"])
    # akun yang sudah ada tidak boleh diambil alih lewat pendaftaran dengan kode
    r = klien.post(f"{B}/auth/undangan/daftar", json=kode | {"nama": "X", "kata_sandi": SANDI})
    assert r.status_code == 409
    assert klien.post(f"{B}/auth/undangan/terima", headers=milik, json=kode).status_code == 200
    assert pengguna_repo.by_email("kepala@contoh.ac.id").peran == "admin_instansi"


def test_undangan_menjawab_pengajuan_yang_menunggu(klien, admin, instansi_repo):
    milik = kepala(daftarkan(klien, email="kepala@contoh.ac.id")["token_akses"])
    isian = {"nama_instansi": "Universitas Contoh", "alasan": "Saya mengelola data dosen kampus."}
    klien.post(f"{B}/instansi/pengajuan", headers=milik, json=isian)
    kode = _undang(klien, admin)["kode"]
    klien.post(f"{B}/auth/undangan/terima", headers=milik, json={"kode": kode})
    assert instansi_repo.pengajuan_data[0].status == "disetujui"


def test_undang_ulang_cabut_dan_kedaluwarsa(klien, admin, instansi_repo):
    lama, baru = _undang(klien, admin), _undang(klien, admin)

    def periksa(kode):
        return klien.post(f"{B}/auth/kode/periksa", json={"kode": kode}).status_code

    assert (periksa(lama["kode"]), periksa(baru["kode"])) == (404, 200)
    instansi_repo.kode_data[next(k for k in instansi_repo.kode_data if str(k) == baru["id"])].kedaluwarsa_pada = (
        datetime.now(UTC) - timedelta(seconds=1)
    )
    assert periksa(baru["kode"]) == 404
    assert klien.get(f"{B}/admin/instansi", headers=admin).json()["data"][0]["undangan"][0]["status"] == "kedaluwarsa"
    assert klien.delete(f"{B}/admin/kode-akses/{baru['id']}", headers=admin).status_code == 200
    assert klien.delete(f"{B}/admin/kode-akses/{baru['id']}", headers=admin).status_code == 409


def test_cabut_peran_mengakhiri_sesi(klien, admin, pengguna_repo, instansi_repo):
    kode = _undang(klien, admin)["kode"]
    r = klien.post(f"{B}/auth/undangan/daftar", json={"kode": kode, "nama": "Kepala", "kata_sandi": SANDI})
    h = kepala(r.json()["data"]["token_akses"])
    akun = pengguna_repo.by_email("kepala@contoh.ac.id")
    alamat = f"{B}/admin/instansi/admin/{akun.id}/cabut"
    assert klien.post(alamat, headers=admin, json={"alasan": ""}).status_code == 422
    assert klien.post(alamat, headers=admin, json={"alasan": "Sudah pindah tugas"}).status_code == 200
    assert (akun.peran, akun.instansi_id) == ("dosen", None)
    assert klien.get(f"{B}/instansi/ringkasan", headers=h).status_code == 401
    assert klien.post(alamat, headers=admin, json={"alasan": "Sudah pindah tugas"}).status_code == 404
    assert instansi_repo.audit[-1].rincian == {"alasan": "Sudah pindah tugas"}


def test_lupa_sandi_sampai_masuk_lagi(klien, admin):
    lama = kepala(daftarkan(klien)["token_akses"])
    ada = klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    tidak = klien.post(f"{B}/auth/lupa-sandi", json={"email": "tidak-ada@example.com"})
    assert ada.status_code == tidak.status_code == 202 and ada.json() == tidak.json()
    klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})  # tidak menggandakan permintaan
    daftar = klien.get(f"{B}/admin/lupa-sandi", headers=admin).json()["data"]
    assert [(d["email"], d["status"]) for d in daftar] == [("mahasiswa@example.com", "diminta")]

    kode = klien.post(f"{B}/admin/lupa-sandi/{daftar[0]['id']}/terbitkan", headers=admin).json()["data"]["kode"]
    # kode kata sandi tidak bisa dipakai sebagai undangan
    r = klien.post(f"{B}/auth/undangan/terima", headers=lama, json={"kode": kode})
    assert r.status_code == 404
    r = klien.post(f"{B}/auth/atur-ulang-sandi", json={"kode": kode, "kata_sandi_baru": SANDI})
    assert r.status_code == 200, r.text
    assert klien.get(f"{B}/me", headers=lama).status_code == 401
    r = klien.post(f"{B}/auth/login", json={"email": "mahasiswa@example.com", "kata_sandi": SANDI})
    assert r.status_code == 200
    assert klien.post(f"{B}/auth/atur-ulang-sandi", json={"kode": kode, "kata_sandi_baru": SANDI}).status_code == 404
    assert klien.get(f"{B}/admin/lupa-sandi", headers=admin).json()["data"] == []


def test_lupa_sandi_admin_sistem_dan_batas_percobaan(klien, admin, instansi_repo):
    for _ in range(3):
        assert klien.post(f"{B}/auth/lupa-sandi", json={"email": "admin@example.com"}).status_code == 202
    assert klien.post(f"{B}/auth/lupa-sandi", json={"email": "ADMIN@example.com"}).status_code == 429
    assert instansi_repo.kode_data == {}


def test_hanya_admin_sistem(klien):
    h = kepala(daftarkan(klien)["token_akses"])
    assert klien.get(f"{B}/admin/instansi", headers=h).status_code == 403
    assert klien.post(f"{B}/admin/instansi/undangan", headers=h, json=UNDANG).status_code == 403
    assert klien.get(f"{B}/admin/lupa-sandi", headers=h).status_code == 403
    assert klien.get(f"{B}/admin/instansi").status_code == 401
