"""Verifikasi lewat email: kode 6 angka atau tautan, untuk perubahan akun yang peka."""

from datetime import timedelta

import pytest

from app.services import surel, verifikasi
from tests.conftest import SETTINGS_UJI, daftarkan, kepala

B, SANDI, BARU = "/api/v1", "kata-sandi-panjang", "kata-sandi-baru-1"


@pytest.fixture
def surat(monkeypatch):
    """Email menyala; surat ditampung, tidak dikirim. Jeda antarpermintaan ditiadakan."""
    terkirim = []
    monkeypatch.setattr(SETTINGS_UJI, "surel_kunci", "kunci-uji-surel")
    monkeypatch.setattr(
        surel, "kirim", lambda s, ke, judul, isi, **k: terkirim.append({"ke": ke, "judul": judul, **k}) or True
    )
    monkeypatch.setattr(verifikasi, "JEDA", timedelta(0))
    return terkirim


@pytest.fixture
def h(klien):
    return kepala(daftarkan(klien)["token_akses"])


def _minta(klien, h, tujuan, status=200, **lain):
    r = klien.post(f"{B}/auth/verifikasi", headers=h, json={"tujuan": tujuan, **lain})
    assert r.status_code == status, r.text
    return r.json().get("data")


def _sandi(klien, h, v=None, kode=None):
    isi = {"kata_sandi_baru": BARU, "verifikasi_id": v and v["id"], "kode": kode}
    return klien.post(f"{B}/auth/ganti-kata-sandi", headers=h, json=isi)


def _kode(klien, h, v, kode):
    return klien.post(f"{B}/auth/verifikasi/{v['id']}/kode", headers=h, json={"kode": kode})


def _tautan(klien, surat, aksi, **lain):
    return klien.post(f"{B}/auth/tautan/{aksi}", json={"rahasia": surat["tautan"].split("#")[1], **lain})


def _salah(kode):
    return f"{(int(kode) + 1) % 10**6:06d}"


def test_ganti_sandi_dengan_kode_sekali_pakai(klien, h, surat, verifikasi_repo):
    assert "kode dari email" in _sandi(klien, h).json()["error"]["message"]  # aplikasi lama mendapat petunjuk
    v = _minta(klien, h, "ganti_sandi")
    assert v["perlu"] and v["dikirim_ke"] == "ma***@example.com" and v["berlaku_detik"] == 600
    kode = surat[0]["kode"]
    assert surat[0]["ke"] == "mahasiswa@example.com" and len(kode) == 6 and kode not in surat[0]["judul"]
    simpanan = str(vars(next(iter(verifikasi_repo.data.values()))))
    assert kode not in simpanan and surat[0]["tautan"].split("#")[1] not in simpanan
    assert _sandi(klien, h, v, _salah(kode)).status_code == 422
    ok = _sandi(klien, h, v, kode)
    assert ok.status_code == 200
    baru = kepala(ok.json()["data"]["token_akses"])
    isi = {"kata_sandi_baru": SANDI, "verifikasi_id": v["id"], "kode": kode}
    assert klien.post(f"{B}/auth/ganti-kata-sandi", headers=baru, json=isi).status_code == 422


def test_ganti_sandi_lewat_tautan_tanpa_mengetik_kode(klien, h, surat):
    v = _minta(klien, h, "ganti_sandi")
    r = _tautan(klien, surat[0], "periksa").json()["data"]
    assert (r["tujuan"], r["email"], r["status"]) == ("ganti_sandi", "ma***@example.com", "menunggu")
    # membuka tautan saja belum menyetujui apa pun
    assert klien.get(f"{B}/auth/verifikasi/{v['id']}", headers=h).json()["data"]["status"] == "menunggu"
    assert _sandi(klien, h, v).status_code == 422
    assert _tautan(klien, surat[0], "putuskan", setuju=True).json()["data"]["status"] == "disetujui"
    assert klien.get(f"{B}/auth/verifikasi/{v['id']}", headers=h).json()["data"]["status"] == "disetujui"
    assert _sandi(klien, h, v).status_code == 200
    assert _tautan(klien, surat[0], "putuskan", setuju=True).status_code == 404


def test_bukan_saya_membatalkan_dan_mengakhiri_sesi(klien, h, surat, verifikasi_repo):
    v = _minta(klien, h, "hapus_akun")
    assert _tautan(klien, surat[0], "putuskan", setuju=False).json()["data"]["status"] == "ditolak"
    assert klien.get(f"{B}/me", headers=h).status_code == 401
    assert [a.aksi for a in verifikasi_repo.audit] == ["tolak_verifikasi"]
    masuk = klien.post(f"{B}/auth/login", json={"email": "mahasiswa@example.com", "kata_sandi": SANDI}).json()["data"]
    isi = {"verifikasi_id": v["id"], "kode": surat[0]["kode"]}
    assert klien.post(f"{B}/me/hapus", headers=kepala(masuk["token_akses"]), json=isi).status_code == 422


def test_kode_membuka_formulir_dan_tidak_bisa_dipakai_lagi(klien, h, surat):
    v = _minta(klien, h, "ganti_sandi")
    kode = surat[0]["kode"]
    assert _kode(klien, h, v, _salah(kode)).status_code == 422
    assert _sandi(klien, h, v).status_code == 422  # formulirnya belum terbuka
    assert _kode(klien, h, v, kode).json()["data"]["status"] == "disetujui"
    assert _tautan(klien, surat[0], "putuskan", setuju=True).status_code == 404  # tautannya ikut mati
    lain = _minta(klien, h, "hapus_akun")
    ok = _sandi(klien, h, v)
    assert ok.status_code == 200
    baru = kepala(ok.json()["data"]["token_akses"])
    assert _sandi(klien, baru, v).status_code == 422
    # kode lain yang masih terbuka ikut mati sesudah kata sandinya berubah
    bukti = {"verifikasi_id": lain["id"], "kode": surat[1]["kode"]}
    assert klien.post(f"{B}/me/hapus", headers=baru, json=bukti).status_code == 422


def test_bukan_saya_masih_bisa_sesudah_disetujui(klien, h, surat):
    v = _minta(klien, h, "ganti_sandi")
    _tautan(klien, surat[0], "putuskan", setuju=True)
    assert _tautan(klien, surat[0], "putuskan", setuju=False).json()["data"]["status"] == "ditolak"
    assert _sandi(klien, h, v).status_code == 401  # sesinya sudah berakhir


def _buktikan_email(klien, h, surat):
    v = _minta(klien, h, "email_akun")
    assert klien.post(f"{B}/auth/verifikasi-email", headers=h, json={"verifikasi_id": v["id"], "kode": surat[-1]["kode"]})
    surat.clear()


def test_ganti_email_lewat_alamat_lama_lalu_alamat_baru(klien, h, surat):
    _buktikan_email(klien, h, surat)
    daftarkan(klien, email="lain@example.com", nama="Lain")
    # sesi dan kata sandi saja tidak cukup untuk memindahkan akun
    _minta(klien, h, "ganti_email", status=422, email_baru="baru@example.com", kata_sandi=SANDI)
    izin = _minta(klien, h, "ganti_email")
    lanjut = {"izin_id": izin["id"]}
    _minta(klien, h, "ganti_email", status=422, email_baru="baru@example.com", **lanjut)  # izinnya belum disetujui
    _kode(klien, h, izin, surat[0]["kode"])
    _minta(klien, h, "ganti_email", status=409, email_baru="lain@example.com", **lanjut)
    _minta(klien, h, "ganti_email", status=422, email_baru="Mahasiswa@example.com", **lanjut)
    _minta(klien, h, "ganti_email", email_baru="salah@example.com", **lanjut)
    v = _minta(klien, h, "ganti_email", email_baru="Baru@example.com", **lanjut)
    assert [s["ke"] for s in surat] == ["mahasiswa@example.com", "salah@example.com", "baru@example.com"]
    assert _tautan(klien, surat[0], "periksa").json()["data"]["alamat_baru"] is False
    assert _tautan(klien, surat[2], "periksa").json()["data"]["alamat_baru"] is True

    def ganti(email, bukti, kode=None):
        isi = {"email_baru": email, "verifikasi_id": bukti["id"], "kode": kode}
        return klien.post(f"{B}/auth/ganti-email", headers=h, json=isi)

    assert ganti("baru@example.com", izin).status_code == 422  # izin alamat lama bukan bukti alamat baru
    assert ganti("lain2@example.com", v, surat[2]["kode"]).status_code == 422
    ok = ganti("baru@example.com", v, surat[2]["kode"])
    assert ok.status_code == 200
    baru = kepala(ok.json()["data"]["token_akses"])
    saya = klien.get(f"{B}/me", headers=baru).json()["data"]
    assert saya["email"] == "baru@example.com" and saya["email_terverifikasi_pada"]
    _minta(klien, baru, "ganti_email", status=422, email_baru="lagi@example.com", **lanjut)  # izinnya sekali pakai


def test_alamat_lama_belum_terbukti_memakai_kata_sandi(klien, h, surat):
    _minta(klien, h, "ganti_email", status=403, email_baru="baru@example.com")
    _minta(klien, h, "ganti_email", status=403, email_baru="baru@example.com", kata_sandi="bukan-ini")
    v = _minta(klien, h, "ganti_email", email_baru="baru@example.com", kata_sandi=SANDI)
    assert [s["ke"] for s in surat] == ["baru@example.com", "mahasiswa@example.com"]  # pemilik alamat lama diberi tahu
    # alamat baru milik orang lain: penolakannya tidak mengeluarkan pemilik akun
    assert _tautan(klien, surat[0], "putuskan", setuju=False).json()["data"]["status"] == "ditolak"
    assert klien.get(f"{B}/me", headers=h).status_code == 200
    isi = {"email_baru": "baru@example.com", "verifikasi_id": v["id"], "kode": surat[0]["kode"]}
    assert klien.post(f"{B}/auth/ganti-email", headers=h, json=isi).status_code == 422


def test_kode_terikat_pada_tujuan_dan_pemiliknya(klien, h, surat):
    v = _minta(klien, h, "ganti_sandi")
    bukti = {"verifikasi_id": v["id"], "kode": surat[0]["kode"]}
    assert klien.post(f"{B}/me/hapus", headers=h, json=bukti).status_code == 422
    assert klien.delete(f"{B}/me", headers=h).status_code == 422
    lain = kepala(daftarkan(klien, email="lain@example.com", nama="Lain")["token_akses"])
    assert _sandi(klien, lain, v, surat[0]["kode"]).status_code == 422
    assert klien.get(f"{B}/auth/verifikasi/{v['id']}", headers=lain).status_code == 404


def test_hapus_akun(klien, h, surat):
    v = _minta(klien, h, "hapus_akun")
    r = klien.post(f"{B}/me/hapus", headers=h, json={"verifikasi_id": v["id"], "kode": surat[0]["kode"]})
    assert r.status_code == 200 and klien.get(f"{B}/me", headers=h).status_code == 401


def test_lima_kali_salah_membatalkan_kode(klien, h, surat):
    v = _minta(klien, h, "ganti_sandi")
    kode = surat[0]["kode"]
    for _ in range(5):
        assert _sandi(klien, h, v, _salah(kode)).status_code == 422
    r = _sandi(klien, h, v, kode)
    assert r.status_code == 422 and "Terlalu banyak" in r.json()["error"]["message"]


def test_permintaan_dibatasi_dan_kode_baru_membatalkan_yang_lama(klien, h, surat, monkeypatch):
    lama = _minta(klien, h, "ganti_sandi")
    monkeypatch.setattr(verifikasi, "JEDA", timedelta(seconds=45))
    _minta(klien, h, "ganti_sandi", status=429)
    _minta(klien, h, "ganti_email")  # keperluan lain tidak perlu menunggu
    monkeypatch.setattr(verifikasi, "JEDA", timedelta(0))
    baru = _minta(klien, h, "ganti_sandi")
    assert _sandi(klien, h, lama, surat[0]["kode"]).status_code == 422
    for _ in range(5):
        _minta(klien, h, "hapus_akun")
    _minta(klien, h, "ganti_sandi", status=429)
    assert _sandi(klien, h, baru, surat[2]["kode"]).status_code == 200


def test_kedaluwarsa_dan_email_gagal(klien, h, surat, monkeypatch):
    v = _minta(klien, h, "ganti_sandi")
    monkeypatch.setattr(verifikasi, "_kini", lambda asal=verifikasi._kini: asal() + timedelta(minutes=11))
    assert _sandi(klien, h, v, surat[0]["kode"]).status_code == 422
    assert _tautan(klien, surat[0], "putuskan", setuju=True).status_code == 404
    monkeypatch.setattr(surel, "kirim", lambda *a, **k: False)
    _minta(klien, h, "ganti_sandi", status=503)


def test_verifikasi_email_akun(klien, h, surat):
    pref = {"email": True, "push": True}
    r = klien.put(f"{B}/me/preferensi-notifikasi", headers=h, json=pref)
    assert r.status_code == 422 and "Verifikasi dulu emailmu" in r.json()["error"]["message"]
    r = klien.post(f"{B}/auth/verifikasi", headers=h, json={"tujuan": "email_akun"})  # tanpa kata sandi
    assert r.status_code == 200
    assert _tautan(klien, surat[0], "putuskan", setuju=True).json()["data"]["status"] == "dipakai"  # tautan langsung selesai
    assert klien.get(f"{B}/me", headers=h).json()["data"]["email_terverifikasi_pada"]
    assert klien.put(f"{B}/me/preferensi-notifikasi", headers=h, json=pref).status_code == 200
    _minta(klien, h, "email_akun", status=409)


def test_salah_alamat_saat_mendaftar_tidak_mengakhiri_sesi(klien, h, surat):
    _minta(klien, h, "email_akun")
    _tautan(klien, surat[0], "putuskan", setuju=False)
    assert klien.get(f"{B}/me", headers=h).status_code == 200


def test_tanpa_pengiriman_email_verifikasi_tidak_diminta(klien, h):
    assert _minta(klien, h, "ganti_sandi")["perlu"] is False
    assert klien.post(f"{B}/auth/verifikasi-email", headers=h, json={}).status_code == 409  # tidak ditandai tanpa bukti
    assert _sandi(klien, h).status_code == 403  # buktinya kata sandi akun
    isi = {"kata_sandi_baru": BARU, "kata_sandi": SANDI}
    assert klien.post(f"{B}/auth/ganti-kata-sandi", headers=h, json=isi).status_code == 200


def test_tautan_palsu_ditolak(klien, surat):
    for rahasia, status in (("0" * 64, 404), ("bukan", 422)):
        assert klien.post(f"{B}/auth/tautan/periksa", json={"rahasia": rahasia}).status_code == status
