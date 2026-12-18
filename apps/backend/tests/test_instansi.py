"""Pengajuan admin instansi: diajukan pengguna, diputuskan admin sistem yang sudah verifikasi dua langkah."""

import pytest

from app.core import totp
from app.services.dua_langkah import pembatas_dua_langkah
from app.services.instansi import domain_cocok
from tests.conftest import daftarkan, kepala

B = "/api/v1"
ISIAN = {
    "nama_instansi": "  Universitas   Contoh  ",
    "jenis": "perguruan_tinggi",
    "domain_surel": "@Contoh.ac.id",
    "alasan": "Saya staf akademik yang mengelola data dosen di kampus ini.",
}


@pytest.fixture(autouse=True)
def _jam_beku(monkeypatch):
    beku = totp.langkah_kini()
    monkeypatch.setattr(
        totp, "langkah_kini", lambda sekarang=None: beku if sekarang is None else int(sekarang // totp.PERIODE)
    )
    pembatas_dua_langkah._gagal.clear()
    yield
    pembatas_dua_langkah._gagal.clear()


def _admin_terverifikasi(klien, pengguna_repo, email="admin@example.com") -> dict:
    token = daftarkan(klien, email=email)["token_akses"]
    pengguna_repo.by_email(email).peran = "admin"
    h = kepala(token)
    rahasia = klien.post(f"{B}/auth/dua-langkah/mulai", headers=h).json()["data"]["rahasia"]
    r = klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": totp.kode_pada(rahasia, totp.langkah_kini())})
    assert r.status_code == 200, r.text
    return kepala(r.json()["data"]["token_akses"])


def test_domain_cocok():
    assert domain_cocok("dosen@contoh.ac.id", "contoh.ac.id")
    assert domain_cocok("dosen@ti.contoh.ac.id", "@contoh.ac.id")
    assert not domain_cocok("dosen@bukancontoh.ac.id", "contoh.ac.id")
    assert not domain_cocok("dosen@gmail.com", None)


def test_ajukan_lalu_disetujui(klien, pengguna_repo, instansi_repo):
    pemohon = daftarkan(klien, email="staf@contoh.ac.id")
    hp = kepala(pemohon["token_akses"])
    r = klien.post(f"{B}/instansi/pengajuan", headers=hp, json=ISIAN)
    assert r.status_code == 201, r.text
    data = r.json()["data"]
    assert data["status"] == "menunggu"
    assert data["instansi"]["nama"] == "Universitas Contoh"
    assert data["instansi"]["domain_surel"] == "contoh.ac.id"
    assert data["domain_surel_cocok"] is True

    # Pengajuan kedua selama masih menunggu ditolak.
    assert klien.post(f"{B}/instansi/pengajuan", headers=hp, json=ISIAN).status_code == 409
    assert klien.get(f"{B}/instansi/pengajuan/saya", headers=hp).json()["data"]["id"] == data["id"]

    ha = _admin_terverifikasi(klien, pengguna_repo)
    daftar = klien.get(f"{B}/admin/pengajuan-peran", headers=ha).json()["data"]
    assert [d["id"] for d in daftar] == [data["id"]]

    r = klien.post(f"{B}/admin/pengajuan-peran/{data['id']}/putuskan", headers=ha, json={"setujui": True})
    assert r.status_code == 200, r.text
    assert r.json()["data"]["status"] == "disetujui"
    akun = pengguna_repo.by_email("staf@contoh.ac.id")
    assert akun.peran == "admin_instansi"
    assert str(akun.instansi_id) == data["instansi"]["id"]
    assert next(iter(instansi_repo.instansi_data.values())).status == "terverifikasi"
    assert [a.aksi for a in instansi_repo.audit] == ["ajukan_admin_instansi", "setujui_admin_instansi"]
    assert instansi_repo.audit[-1].rincian == {"peran_sebelumnya": "mahasiswa", "peran_baru": "admin_instansi"}

    # Sudah diputuskan, tidak dapat diputuskan lagi; daftar menunggu kosong.
    ulang = klien.post(
        f"{B}/admin/pengajuan-peran/{data['id']}/putuskan", headers=ha, json={"setujui": False, "catatan": "x"}
    )
    assert ulang.status_code == 409
    assert klien.get(f"{B}/admin/pengajuan-peran", headers=ha).json()["data"] == []
    assert len(klien.get(f"{B}/admin/pengajuan-peran?status=semua", headers=ha).json()["data"]) == 1


def test_penolakan_wajib_beralasan_dan_boleh_mengajukan_lagi(klien, pengguna_repo):
    hp = kepala(daftarkan(klien, email="staf@gmail.com")["token_akses"])
    pid = klien.post(f"{B}/instansi/pengajuan", headers=hp, json=ISIAN).json()["data"]["id"]
    ha = _admin_terverifikasi(klien, pengguna_repo)
    url = f"{B}/admin/pengajuan-peran/{pid}/putuskan"

    assert klien.post(url, headers=ha, json={"setujui": False}).status_code == 422
    r = klien.post(url, headers=ha, json={"setujui": False, "catatan": "Mohon kirim surat tugas dari kampus."})
    assert r.status_code == 200
    assert r.json()["data"]["status"] == "ditolak"
    assert r.json()["data"]["domain_surel_cocok"] is False
    assert pengguna_repo.by_email("staf@gmail.com").peran == "mahasiswa"

    # Setelah ditolak, pemohon dapat mengajukan lagi dan instansi yang sama dipakai ulang.
    lagi = klien.post(f"{B}/instansi/pengajuan", headers=hp, json={**ISIAN, "nama_instansi": "universitas contoh"})
    assert lagi.status_code == 201
    assert lagi.json()["data"]["instansi"]["id"] == r.json()["data"]["instansi"]["id"]


def test_admin_tanpa_dua_langkah_dan_bukan_admin_ditolak(klien, pengguna_repo):
    hp = kepala(daftarkan(klien)["token_akses"])
    assert klien.get(f"{B}/admin/pengajuan-peran", headers=hp).status_code == 403
    ha = kepala(daftarkan(klien, email="admin@example.com")["token_akses"])
    pengguna_repo.by_email("admin@example.com").peran = "admin"
    r = klien.get(f"{B}/admin/pengajuan-peran", headers=ha)
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "DUA_LANGKAH_BELUM_AKTIF"


def test_admin_tidak_memutuskan_pengajuannya_sendiri(klien, pengguna_repo, instansi_repo):
    ha = _admin_terverifikasi(klien, pengguna_repo)
    admin = pengguna_repo.by_email("admin@example.com")
    # Admin sistem tidak dapat mengajukan diri.
    assert klien.post(f"{B}/instansi/pengajuan", headers=ha, json=ISIAN).status_code == 409
    # Pengajuan lama sebelum menjadi admin tetap tidak boleh diputuskan sendiri.
    admin.peran = "mahasiswa"
    pid = klien.post(f"{B}/instansi/pengajuan", headers=ha, json=ISIAN).json()["data"]["id"]
    admin.peran = "admin"
    assert klien.post(f"{B}/admin/pengajuan-peran/{pid}/putuskan", headers=ha, json={"setujui": True}).status_code == 403


def test_validasi_isian(klien):
    hp = kepala(daftarkan(klien)["token_akses"])
    assert klien.post(f"{B}/instansi/pengajuan", headers=hp, json={**ISIAN, "alasan": "pendek"}).status_code == 422
    assert (
        klien.post(f"{B}/instansi/pengajuan", headers=hp, json={**ISIAN, "domain_surel": "bukan domain"}).status_code == 422
    )
    assert klien.post(f"{B}/instansi/pengajuan", headers=hp, json={**ISIAN, "jenis": "sekolah"}).status_code == 422
    assert klien.get(f"{B}/instansi/pengajuan/saya", headers=hp).json()["data"] is None
