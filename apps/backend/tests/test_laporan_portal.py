"""Laporan Excel dari pengelola portal: kolom bebas, data pribadi ditolak, dan Dashboard hanya memuat jumlah."""

import json

import pytest

from app.core.config import get_settings
from app.db import get_session
from app.main import app
from app.services import berkas_tabel
from tests.conftest import SETTINGS_UJI

A = "/api/v1/pengelola/laporan"
UMUM = "/api/v1/publik/laporan"
KODE = "kode-uji-pengelola-123456"
KEPALA = {"X-Kode-Pengelola": KODE}

JUDUL = [
    "No",
    "Nama Dosen",
    "NIDN",
    "Nama Perguruan Tinggi",
    "Tahap Studi",
    "Tahun Masuk",
    "Yang Bersangkutan",
    "Tanggal Lapor",
]
TAHAP = ["Disertasi", "disertasi", "Kualifikasi", "Disertasi", ""]


def _baris(n: int = 12) -> list[list[str]]:
    return [
        [
            str(i + 1),
            f"Dosen {i}",
            f"00{i:08d}",
            f"Kampus {'AB'[i % 2]}",
            TAHAP[i % 5],
            str(2024 - i % 3),
            f"Dr. Orang {i}, M.Kom",
            "46000",
        ]
        for i in range(n)
    ]


def _xlsx(baris: list[list[str]]) -> bytes:
    return berkas_tabel.tulis_xlsx([("Laporan", baris, [20] * 8, 0, {})])


def _berkas(baris=None) -> dict:
    kop = [["LAPORAN STUDI DOKTORAL"], []]
    return {"berkas": ("laporan.xlsx", _xlsx(baris or [*kop, JUDUL, *_baris(), ["Total", "", "", "12", "5"], ["Catatan"]]))}


class SesiPalsu:
    def __init__(self):
        self.baris = None

    def get(self, _model, _kunci, **_):
        return self.baris

    def add(self, baris):
        self.baris = baris

    def commit(self):
        json.dumps(self.baris.nilai)  # isi JSONB harus dapat diserialkan


@pytest.fixture
def sesi(klien):
    s = SesiPalsu()
    app.dependency_overrides[get_session] = lambda: s
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI.model_copy(update={"kode_pengelola": KODE})
    return s


def _simpan(klien, nama="Januari", kolom=("Tahap Studi", "Tahun Masuk"), berkas=None):
    return klien.post(A, headers=KEPALA, files=berkas or _berkas(), data={"nama": nama, "kolom": list(kolom)})


def test_tertutup_tanpa_kode(klien, sesi):
    assert klien.get(A).status_code == 401
    assert klien.get(A, headers={"X-Kode-Pengelola": "salah"}).status_code == 401
    assert klien.post(A, files=_berkas(), data={"nama": "x", "kolom": ["Tahap Studi"]}).status_code == 401
    assert klien.get(A, headers=KEPALA).json()["data"] == []
    for pendek in ("", "pendek"):
        app.dependency_overrides[get_settings] = lambda p=pendek: SETTINGS_UJI.model_copy(update={"kode_pengelola": p})
        assert klien.get(A, headers={"X-Kode-Pengelola": pendek}).status_code == 403


def test_periksa_melewati_kop_dan_total_serta_menolak_data_pribadi(klien, sesi):
    d = klien.post(f"{A}/periksa", headers=KEPALA, files=_berkas()).json()["data"]
    assert d["jumlah_baris"] == 12
    kolom = {k["judul"]: k for k in d["kolom"]}
    assert {j for j, k in kolom.items() if k["larangan"] is None} == {"Nama Perguruan Tinggi", "Tahap Studi", "Tahun Masuk"}
    assert all(k["contoh"] == [] for k in kolom.values() if k["larangan"])
    assert kolom["Tahap Studi"]["disarankan"] and kolom["Tahap Studi"]["ragam"] == 2
    assert [c["nilai"] for c in kolom["Tahap Studi"]["contoh"]] == ["Disertasi", "Kualifikasi"]
    assert sesi.baris is None


def test_dashboard_mengikuti_laporan_tanpa_menyimpan_data_pribadi(klien, sesi):
    assert klien.get(UMUM).json()["data"] == {"jumlah_data": 0, "jumlah_laporan": 0, "diperbarui": None, "grafik": []}
    assert _simpan(klien).status_code == 201
    r = klien.get(UMUM)
    assert "s-maxage=20" in r.headers["cache-control"]
    d = r.json()["data"]
    assert (d["jumlah_data"], d["jumlah_laporan"]) == (12, 1)
    tahap, tahun = d["grafik"]
    assert [(x["nilai"], x["jumlah"]) for x in tahap["isi"]] == [("Disertasi", 8), ("Kualifikasi", 2), ("Belum diisi", 2)]
    assert [x["nilai"] for x in tahun["isi"]] == ["2022", "2023", "2024"]
    tersimpan = json.dumps(sesi.baris.nilai)
    assert "Dosen 1" not in tersimpan and "0000000001" not in tersimpan and "Orang" not in tersimpan


def test_nama_sama_diganti_nama_lain_dijumlahkan_lalu_dihapus(klien, sesi):
    _simpan(klien)
    _simpan(klien, nama="januari ")
    assert klien.get(UMUM).json()["data"]["jumlah_data"] == 12
    lain = [["TAHAP STUDI", "Kampus"], ["DISERTASI", "C"], ["Proposal", "C"]]
    baru = _simpan(klien, nama="Februari", kolom=["TAHAP STUDI"], berkas=_berkas(lain)).json()["data"]
    d = klien.get(UMUM).json()["data"]
    assert (d["jumlah_data"], d["jumlah_laporan"]) == (14, 2)
    assert [(x["nilai"], x["jumlah"]) for x in d["grafik"][0]["isi"]][:2] == [("Disertasi", 9), ("Kualifikasi", 2)]
    assert [x["nama"] for x in klien.get(A, headers=KEPALA).json()["data"]] == ["Februari", "januari"]
    assert klien.delete(f"{A}/{baru['id']}", headers=KEPALA).status_code == 200
    assert klien.delete(f"{A}/{baru['id']}", headers=KEPALA).status_code == 404
    assert klien.get(UMUM).json()["data"]["jumlah_data"] == 12


@pytest.mark.parametrize("kolom", [["Nama Dosen"], ["NIDN"], ["Yang Bersangkutan"], ["Tidak Ada"]])
def test_kolom_terlarang_ditolak_saat_disimpan(klien, sesi, kolom):
    assert _simpan(klien, kolom=kolom).status_code == 422
    assert sesi.baris is None


def test_berkas_rusak_atau_kosong_ditolak_dengan_pesan(klien, sesi):
    for nama, isi in (("a.xls", b"\xd0\xcf\x11\xe0"), ("a.xlsx", b"PKrusak"), ("a.csv", b" "), ("a.csv", b"Kampus;Tahap\n")):
        r = klien.post(f"{A}/periksa", headers=KEPALA, files={"berkas": (nama, isi)})
        assert r.status_code == 422 and r.json()["error"]["message"]


def test_nilai_berlebih_masuk_lainnya(klien, sesi):
    baris = [["Kampus", "Status"], *[[f"Kampus {i % 20}", "Aktif"] for i in range(60)]]
    _simpan(klien, kolom=["Kampus"], berkas=_berkas(baris))
    isi = klien.get(UMUM).json()["data"]["grafik"][0]["isi"]
    assert len(isi) == 13 and isi[-1] == {"nilai": "Lainnya", "jumlah": 24}


def test_tahun_akademik_bukan_data_pribadi_tetapi_nomor_telepon_ya(klien, sesi):
    baris = [["Periode", "Hubungi"], *[["2023-2024", "0812 3456 789"]] * 4]
    d = klien.post(f"{A}/periksa", headers=KEPALA, files=_berkas(baris)).json()["data"]
    assert [bool(k["larangan"]) for k in d["kolom"]] == [False, True]
