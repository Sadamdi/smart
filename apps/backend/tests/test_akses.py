"""Undangan admin instansi, pencabutan peran, dan lupa kata sandi dengan kode sekali pakai."""

import json
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import httpx
import pytest

from app.services import akses, surel
from tests.conftest import daftarkan, kepala
from tests.test_instansi import _admin_terverifikasi, _jam_beku  # noqa: F401

B = "/api/v1"
UNDANG = {"email": "Kepala@contoh.ac.id", "nama_instansi": "Universitas  Contoh", "domain_surel": "@contoh.ac.id"}
SANDI = "kata-sandi-baru-panjang"


@pytest.fixture(autouse=True)
def _pembatas_kosong():
    akses.pembatas_lupa_sandi._gagal.clear()
    akses.pembatas_kode_pendek._gagal.clear()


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


# ---------- email otomatis ----------


@pytest.fixture
def pos(monkeypatch):
    """Email hidup; pengantar di situs web diganti daftar permintaan yang diterimanya."""
    from tests.conftest import SETTINGS_UJI

    monkeypatch.setattr(SETTINGS_UJI, "surel_kunci", "kunci-uji-surel")
    kotak = SimpleNamespace(surat=[], status=200)

    def terima(alamat, content, headers, timeout):
        assert alamat == f"{SETTINGS_UJI.web_url}/api/surel"
        assert headers["X-Tanda"] == surel.tanda("kunci-uji-surel", headers["X-Waktu"], content)
        kotak.surat.append(json.loads(content))
        return httpx.Response(kotak.status, request=httpx.Request("POST", alamat))

    monkeypatch.setattr(surel.httpx, "post", terima)
    return kotak


def test_lupa_sandi_terkirim_otomatis(klien, admin, pos):
    daftarkan(klien)
    ada = klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    tidak = klien.post(f"{B}/auth/lupa-sandi", json={"email": "tidak-ada@example.com"})
    assert ada.json() == tidak.json() and ada.json()["data"] == {"otomatis": True}
    assert [s["ke"] for s in pos.surat] == ["mahasiswa@example.com"]
    assert ["Akun", "mahasiswa@example.com"] in pos.surat[0]["rincian"] and pos.surat[0]["catatan"]["nada"] == "awas"
    lama = pos.surat[0]["tautan"].split("#")[1]
    assert pos.surat[0]["jenis_kode"] == "otp" and len(pos.surat[0]["kode"]) == 6

    # minta lagi karena suratnya tidak ketemu: kode baru dikirim dan yang lama gugur
    klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    baru = pos.surat[1]["tautan"].split("#")[1]
    status = [klien.post(f"{B}/auth/kode/periksa", json={"kode": k}).status_code for k in (lama, baru)]
    assert status == [404, 200]
    r = klien.post(f"{B}/auth/atur-ulang-sandi", json={"kode": baru, "kata_sandi_baru": SANDI})
    assert r.status_code == 200 and pos.surat[2]["judul"] == "Kata sandi SMART Anda diganti"


def _pakai_pendek(klien, kode, email="mahasiswa@example.com"):
    return klien.post(f"{B}/auth/atur-ulang-sandi", json={"email": email, "kode": kode, "kata_sandi_baru": SANDI})


def test_lupa_sandi_dengan_kode_enam_angka(klien, pos, instansi_repo):
    daftarkan(klien)
    klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    kode = pos.surat[0]["kode"]
    assert kode not in str(vars(next(iter(instansi_repo.kode_data.values()))))
    salah = f"{(int(kode) + 1) % 10**6:06d}"
    tak_ada = _pakai_pendek(klien, kode, "tidak-ada@example.com")
    gagal = _pakai_pendek(klien, salah)
    # jawabannya sama, jadi tidak menunjukkan email mana yang terdaftar
    assert gagal.status_code == tak_ada.status_code == 422
    assert gagal.json()["error"]["message"] == tak_ada.json()["error"]["message"]
    assert klien.post(f"{B}/auth/atur-ulang-sandi", json={"kode": kode, "kata_sandi_baru": SANDI}).status_code == 422
    assert _pakai_pendek(klien, kode).status_code == 200
    assert _pakai_pendek(klien, kode).status_code == 422  # sekali pakai


def test_kode_enam_angka_mati_setelah_lima_kali_salah(klien, pos):
    daftarkan(klien)
    klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    kode, panjang = pos.surat[0]["kode"], pos.surat[0]["tautan"].split("#")[1]
    for _ in range(5):
        assert _pakai_pendek(klien, f"{(int(kode) + 1) % 10**6:06d}").status_code == 422
    assert _pakai_pendek(klien, kode).status_code == 422
    assert _pakai_pendek(klien, panjang).status_code == 200  # tautannya tetap berlaku


def test_kode_enam_angka_membuka_formulir_lalu_mati(klien, pos):
    daftarkan(klien)
    klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"})
    kode, panjang = pos.surat[0]["kode"], pos.surat[0]["tautan"].split("#")[1]

    def tukar(k, email="mahasiswa@example.com"):
        return klien.post(f"{B}/auth/lupa-sandi/kode", json={"email": email, "kode": k})

    salah, asing = tukar(f"{(int(kode) + 1) % 10**6:06d}"), tukar(kode, "tidak-ada@example.com")
    assert salah.status_code == asing.status_code == 422 and salah.json() == asing.json()
    tiket = tukar(kode).json()["data"]["kode"]
    assert tukar(kode).status_code == 422 and _pakai_pendek(klien, panjang).status_code == 404  # keduanya sekali pakai
    assert _pakai_pendek(klien, tiket).status_code == 200
    assert _pakai_pendek(klien, tiket).status_code == 404


def test_lupa_sandi_gagal_terkirim_menunggu_admin(klien, admin, pos):
    daftarkan(klien)
    pos.status = 502
    assert klien.post(f"{B}/auth/lupa-sandi", json={"email": "mahasiswa@example.com"}).status_code == 202
    daftar = klien.get(f"{B}/admin/lupa-sandi", headers=admin).json()["data"]
    assert [d["status"] for d in daftar] == ["diminta"]
    k = klien.post(f"{B}/admin/lupa-sandi/{daftar[0]['id']}/terbitkan", headers=admin).json()["data"]
    assert k["terkirim"] is False and klien.post(f"{B}/auth/kode/periksa", json={"kode": k["kode"]}).status_code == 200


def test_undangan_dan_kabar_akun_terkirim(klien, admin, pos):
    u = _undang(klien, admin)
    assert u["terkirim"] is True and pos.surat[0]["kode"] == u["kode"] and "Universitas Contoh" in pos.surat[0]["judul"]
    h = kepala(daftarkan(klien)["token_akses"])
    isian = {"email_baru": "baru@example.com", "kata_sandi": "kata-sandi-panjang"}
    v = klien.post(f"{B}/auth/verifikasi", headers=h, json=isian | {"tujuan": "ganti_email"}).json()["data"]
    surat, kabar = pos.surat[-2:]
    assert kabar["ke"] == "mahasiswa@example.com" and kabar["kode"] is None  # pemilik alamat lama diberi tahu lebih dulu
    assert surat["ke"] == "baru@example.com" and surat["jenis_kode"] == "otp" and "/verifikasi#" in surat["tautan"]
    isian |= {"verifikasi_id": v["id"], "kode": surat["kode"]}
    assert klien.post(f"{B}/auth/ganti-email", headers=h, json=isian).status_code == 200
    assert (pos.surat[-1]["ke"], pos.surat[-1]["kode"]) == ("mahasiswa@example.com", None)


def test_hasil_pengajuan_terkirim(klien, admin, pos):
    h = kepala(daftarkan(klien, email="staf@contoh.ac.id")["token_akses"])
    isian = {"nama_instansi": "Universitas Contoh", "alasan": "Saya mengelola data dosen kampus."}
    belum = klien.post(f"{B}/instansi/pengajuan", headers=h, json=isian)
    assert belum.status_code == 422 and "Verifikasi dulu emailmu" in belum.json()["error"]["message"]
    v = klien.post(f"{B}/auth/verifikasi", headers=h, json={"tujuan": "email_akun"}).json()["data"]
    bukti = {"verifikasi_id": v["id"], "kode": pos.surat[-1]["kode"]}
    assert klien.post(f"{B}/auth/verifikasi-email", headers=h, json=bukti).status_code == 200
    p = klien.post(f"{B}/instansi/pengajuan", headers=h, json=isian).json()["data"]
    jawaban = {"setujui": False, "catatan": "Lampirkan surat tugas"}
    klien.post(f"{B}/admin/pengajuan-peran/{p['id']}/putuskan", headers=admin, json=jawaban)
    assert (
        pos.surat[-1]["ke"] == "staf@contoh.ac.id" and ["Catatan admin", "Lampirkan surat tugas"] in pos.surat[-1]["rincian"]
    )
