"""Publikasi dosen: tautan profil riset, ringkasan OpenAlex, dan pemakaiannya dalam rekomendasi."""

from datetime import UTC, date, datetime, timedelta

import httpx
import pytest
from pydantic import ValidationError

from app.models import ProfilDosen
from app.rekomendasi.kelayakan import OK, TIDAK_DIKETAHUI, TOLERAN, ProfilKelayakan, periksa_syarat
from app.schemas.dosen import ProfilDosenIn, openalex_baku, tautan_sah
from app.services import publikasi
from tests.conftest import kepala

B = "/api/v1"
HARI = date(2026, 12, 19)

PENULIS = {
    "id": "https://openalex.org/A5023888391",
    "display_name": "Dosen Contoh",
    "works_count": 3,
    "cited_by_count": 41,
    "summary_stats": {"h_index": 2, "i10_index": 1},
    "topics": [
        {"display_name": "Recommender Systems", "field": {"display_name": "Computer Science"},
         "subfield": {"display_name": "Information Systems"}},
        {"display_name": "Natural Language Processing", "field": {"display_name": "Computer Science"},
         "subfield": {"display_name": "Artificial Intelligence"}},
    ],
    "last_known_institutions": [{"display_name": "UIN Maulana Malik Ibrahim Malang", "country_code": "ID"}],
}  # fmt: skip


def _penulis_karya(negara: str):
    return {"institutions": [{"country_code": negara}]}


KARYA = [
    {"display_name": "Sistem rekomendasi beasiswa berbasis aturan", "publication_year": 2025, "cited_by_count": 4,
     "language": "id", "keywords": [{"display_name": "beasiswa"}, {"display_name": "rekomendasi"}],
     "authorships": [_penulis_karya("ID"), _penulis_karya("MY")]},
    {"display_name": "Arabic text classification", "publication_year": 2023, "cited_by_count": 30, "language": "en",
     "keywords": [{"display_name": "rekomendasi"}], "authorships": [_penulis_karya("ID"), _penulis_karya("SA")]},
    {"display_name": "Analisis sentimen", "publication_year": 2024, "cited_by_count": 7, "language": "id",
     "keywords": [], "authorships": [_penulis_karya("ID")]},
]  # fmt: skip


def test_ringkas_membaca_angka_topik_dan_negara_mitra():
    r = publikasi.ringkas(PENULIS, KARYA)
    assert r["openalex_id"] == "A5023888391"
    assert (r["jumlah_karya"], r["jumlah_sitasi"], r["h_index"]) == (3, 41, 2)
    assert r["topik"][0] == {"nama": "Recommender Systems", "bidang": "Computer Science", "subbidang": "Information Systems"}
    assert r["kata_kunci"][0] == "rekomendasi"
    assert "Malaysia" in str(r["negara_mitra"]) and "Arab Saudi" in str(r["negara_mitra"])
    assert r["karya_kolaborasi_internasional"] == 2
    assert [k["tahun"] for k in r["karya_terbaru"]] == [2025, 2024, 2023]
    assert r["afiliasi_terakhir"][0]["nama"] == "UIN Maulana Malik Ibrahim Malang"
    teks = publikasi.teks_publikasi(r)
    assert "Recommender Systems" in teks and "beasiswa" in teks


def test_teks_publikasi_kosong_bila_belum_ada():
    assert publikasi.teks_publikasi(None) == ""


@pytest.mark.parametrize(
    ("masukan", "hasil"),
    [("A5023888391", "A5023888391"), ("https://openalex.org/A5023888391", "A5023888391"),
     ("https://openalex.org/authors/a5023888391", "A5023888391"), ("bukan id", None)],
)  # fmt: skip
def test_openalex_baku(masukan, hasil):
    assert openalex_baku(masukan) == hasil


def test_tautan_hanya_https_di_situs_yang_sesuai():
    assert tautan_sah("tautan_scopus", "https://www.scopus.com/authid/detail.uri?authorId=57200000000")
    assert tautan_sah("tautan_scholar", "https://scholar.google.co.id/citations?user=abc")
    assert tautan_sah("tautan_sinta", "https://sinta.kemdiktisaintek.go.id/authors/profile/6000000")
    assert not tautan_sah("tautan_scopus", "http://www.scopus.com/authid/detail.uri?authorId=1")
    assert not tautan_sah("tautan_scholar", "https://scholar.google.com.evil.example/citations")
    assert not tautan_sah("tautan_sinta", "https://scopus.com/authors")
    with pytest.raises(ValidationError):
        ProfilDosenIn(jenis_identitas="nidn", nomor_identitas="0012345678", tautan_scopus="https://contoh.com/x")


def _dosen(**kw) -> ProfilKelayakan:
    dasar = {"jenjang": "S2", "jenjang_tuju": ["S3"], "peran": "dosen", "status_kepegawaian": "tetap_pns"}
    return ProfilKelayakan(**{**dasar, **kw})


def test_syarat_publikasi_dinilai_dari_jumlah_karya():
    teks = "Dosen tetap dengan publikasi di jurnal internasional bereputasi"
    lainnya = lambda p: periksa_syarat("lainnya", {"teks": teks}, p, HARI)  # noqa: E731
    assert lainnya(_dosen(jumlah_publikasi=12)).status == OK
    nol = lainnya(_dosen(jumlah_publikasi=0))
    assert nol.status == TOLERAN and "belum ada karya" in nol.kekurangan
    kosong = lainnya(_dosen())
    assert kosong.status == TIDAK_DIKETAHUI and "ORCID" in kosong.kekurangan


class _Jawab:
    def __init__(self, status: int, data: dict | None = None):
        self.status_code, self._data = status, data or {}

    def json(self):
        return self._data


def test_ambil_ringkasan_dengan_orcid(monkeypatch):
    dipanggil = []

    def palsu(settings, jalur, params):
        dipanggil.append(jalur)
        if jalur.startswith("/authors/"):
            return _Jawab(200, PENULIS)
        return _Jawab(200, {"results": KARYA})

    monkeypatch.setattr(publikasi, "_klien_get", palsu)
    profil = ProfilDosen(orcid="0000-0002-1825-0097")
    r = publikasi.ambil_ringkasan(profil)
    assert dipanggil[0] == "/authors/orcid:0000-0002-1825-0097"
    assert r["jumlah_karya"] == 3


def test_ambil_ringkasan_tanpa_pengenal_ditolak():
    from app.core.errors import ValidationFailed

    with pytest.raises(ValidationFailed):
        publikasi.ambil_ringkasan(ProfilDosen())


def test_openalex_tidak_terjangkau(monkeypatch):
    from app.core.errors import UpstreamUnavailable

    def gagal(settings, jalur, params):
        raise httpx.ConnectError("putus")

    monkeypatch.setattr(publikasi, "_klien_get", gagal)
    with pytest.raises(UpstreamUnavailable):
        publikasi.ambil_ringkasan(ProfilDosen(openalex_id="A1"))


def test_perlu_segar_memberi_jeda():
    sekarang = datetime(2026, 12, 19, 10, tzinfo=UTC)
    assert publikasi.perlu_segar(ProfilDosen(), sekarang)
    baru = ProfilDosen(publikasi={"jumlah_karya": 1}, publikasi_diperbarui=sekarang - timedelta(minutes=3))
    assert not publikasi.perlu_segar(baru, sekarang)
    lama = ProfilDosen(publikasi={"jumlah_karya": 1}, publikasi_diperbarui=sekarang - timedelta(hours=1))
    assert publikasi.perlu_segar(lama, sekarang)


def _daftar(klien, email):
    r = klien.post(
        f"{B}/auth/register",
        json={"nama": "Dosen Uji", "email": email, "kata_sandi": "kata-sandi-panjang", "peran": "dosen"},
    )
    assert r.status_code == 201, r.text
    return r.json()["data"]["token_akses"]


def test_endpoint_ambil_publikasi_lalu_ganti_orcid_menghapus_ringkasan(klien, monkeypatch):
    monkeypatch.setattr(publikasi, "ambil_ringkasan", lambda profil, settings=None: publikasi.ringkas(PENULIS, KARYA))
    token = _daftar(klien, "pub@example.ac.id")
    assert klien.post(f"{B}/me/dosen/publikasi", headers=kepala(token)).status_code == 404
    profil = {
        "jenis_identitas": "nidn",
        "nomor_identitas": "0012345679",
        "orcid": "0000-0002-1825-0097",
        "tautan_scholar": "https://scholar.google.com/citations?user=abc",
    }
    r = klien.put(f"{B}/me/dosen", json=profil, headers=kepala(token))
    assert r.status_code == 200, r.text
    assert r.json()["data"]["tautan_scholar"].startswith("https://scholar.google.com")
    r = klien.post(f"{B}/me/dosen/publikasi", headers=kepala(token))
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data["publikasi"]["jumlah_karya"] == 3 and data["publikasi_diperbarui"]
    r = klien.put(f"{B}/me/dosen", json={**profil, "orcid": "0000-0002-1825-002X"}, headers=kepala(token))
    assert r.json()["data"]["publikasi"] is None
