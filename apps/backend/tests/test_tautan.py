"""Tautan beasiswa harus membuka beasiswanya sendiri, bukan beranda, laman daftar, atau portal."""

import uuid
from datetime import date
from types import SimpleNamespace

import pytest

from app.core.errors import ValidationFailed
from app.rekomendasi import tautan as t
from app.schemas.beasiswa import BeasiswaRingkas
from app.services import laman
from app.services.admin import periksa_boleh_terbit
from app.services.pemantau_ai import masalah_tautan_atau_jenjang, tautan_detail
from scripts import perbaiki_tautan as skrip


@pytest.mark.parametrize(
    "url",
    [
        "https://www.scholars4dev.com/",
        "https://indbeasiswa.com/daftar-beasiswa-2027/",
        "https://indbeasiswa.com/daftar-beasiswa-s1/",
        "https://kemahasiswaan.itb.ac.id/announcement",
        "https://kampus.ac.id/id/beasiswa",
        "https://nawa.gov.pl/en/",
        "https://situs.org/index.php",
        "https://www.universiteitleiden.nl/en/scholarships",
    ],
)
def test_alamat_umum(url):
    assert t.alamat_umum(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://nawa.gov.pl/en/scientists/the-bekker-programme",
        "https://kemahasiswaan.itb.ac.id/announcement/2714",
        "https://indbeasiswa.com/beasiswa-orbit",
        "https://situs.org/?p=2584",
        "https://www.chevening.org/scholarship/indonesia/",
        "https://www.uopeople.edu/tuition-free/",
    ],
)
def test_alamat_khusus(url):
    assert not t.alamat_umum(url)


def test_jenis_tautan_untuk_label():
    assert t.jenis_tautan("https://indbeasiswa.com/beasiswa-orbit", "Beasiswa Orbit") == "informasi"
    assert t.jenis_tautan("https://indbeasiswa.com/", "Beasiswa Orbit") == "situs"
    assert t.jenis_tautan("https://lpdp.kemenkeu.go.id/", "Beasiswa Co-Funding") == "situs"
    # beranda situs yang memang milik programnya adalah laman beasiswanya
    assert t.jenis_tautan("https://stipendiumhungaricum.hu/", "Stipendium Hungaricum") == "beasiswa"
    b = BeasiswaRingkas(id=uuid.uuid4(), nama="Beasiswa Orbit", tautan_resmi="https://indbeasiswa.com/beasiswa-orbit")
    assert b.model_dump()["jenis_tautan"] == "informasi"


def test_tautan_umum_tidak_terbit_kecuali_lamannya_memuat_program():
    m = masalah_tautan_atau_jenjang
    assert "portal" in m("https://www.scholars4dev.com/", "ASEAN Undergraduate Scholarship")
    assert m("https://kampus.ac.id/beasiswa", "Beasiswa Djarum Plus", "Daftar berita kampus") is not None
    assert m("https://murcs.eu/", "Master of Urban Climate and Sustainability", "Urban Climate and Sustainability") is None
    assert m("https://kampus.ac.id/beasiswa/djarum-plus", "Beasiswa Djarum Plus", "") is None


def test_detail_tidak_boleh_laman_daftar_lagi():
    teks = (
        "Beasiswa Djarum Plus 2027 [https://kampus.ac.id/beasiswa] Djarum Plus [https://kampus.ac.id/beasiswa/djarum-plus]"
    )
    assert (
        tautan_detail(teks, "Beasiswa Djarum Plus", "https://kampus.ac.id/") == "https://kampus.ac.id/beasiswa/djarum-plus"
    )


def test_admin_tidak_bisa_menerbitkan_beranda_portal():
    b = SimpleNamespace(tautan_resmi="https://indbeasiswa.com/", tenggat=None)
    with pytest.raises(ValidationFailed, match="portal"):
        periksa_boleh_terbit(b, date(2026, 12, 24))
    b.tautan_resmi = "https://indbeasiswa.com/beasiswa-orbit"
    periksa_boleh_terbit(b, date(2026, 12, 24))


def test_pengalihan_ke_beranda_dikenali():
    f = laman.dialihkan_ke_beranda
    assert f("https://situs.org/beasiswa/lama", "https://www.situs.org/en/")
    assert not f("https://situs.org/beasiswa/lama", "https://situs.org/beasiswa/baru")
    assert not f("https://situs.org/", "https://situs.org/en/")
    assert not f("https://s.id/abc", "https://programlain.org/")


def test_data_perbaikan_sah_dan_tidak_menimpa_suntingan():
    semua = skrip.baca_keputusan()
    assert len({(k["id"], k["aksi"]) for k in semua}) == len(semua) > 100
    akhir = [k["id"] for k in semua if k["aksi"] in skrip.STATUS]
    assert len(set(akhir)) == len(akhir)
    k = {"id": uuid.uuid4(), "aksi": "tautan", "lama": "https://a.org/", "nilai": "https://a.org/program"}
    b = SimpleNamespace(
        status="terbit", tautan_resmi="https://a.org/", nama="X", penyelenggara=None, situs_penyelenggara=None,
        tanggal_diperiksa=None, alasan_ditandai=None,
    )  # fmt: skip
    assert skrip.terapkan(b, k) == "tautan" and b.tautan_resmi == "https://a.org/program"
    assert "berubah" in skrip.terapkan(b, k)  # dijalankan ulang: tidak ada yang berubah
    jenjang = k | {"aksi": "jenjang", "lama": "https://a.org/program", "nilai": "S2,S3"}
    b.jenjang = ["D3"]
    assert skrip.terapkan(b, jenjang) == "jenjang" and b.jenjang == ["S2", "S3"]
    assert "sudah benar" in skrip.terapkan(b, jenjang)
    antre = SimpleNamespace(**vars(b))
    assert skrip.terapkan(antre, jenjang | {"aksi": "antre", "nilai": "Tautan belum tepat"}) == "antre"
    assert antre.status == "menunggu_validasi"
    tolak = k | {"aksi": "tolak", "lama": "https://a.org/program", "nilai": "Ganda"}
    assert skrip.terapkan(b, tolak) == "tolak" and (b.status, b.alasan_ditandai) == ("ditolak", "Ganda")
    assert "terbit" in skrip.terapkan(b, tolak)
