"""Skrip rapikan_terbit: pasangan dari uji kering produksi 19 Desember 2026 yang ternyata program berbeda."""

import uuid
from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from app.rekomendasi.ganda import ciri, sama_program, tahun_terbaru
from scripts.rapikan_terbit import susun_rencana, terapkan

HARI = date(2026, 12, 22)


def b(nama, penyelenggara=None, tautan="https://contoh.id/x", tenggat=None, dibuat=1, jenjang=None):
    return SimpleNamespace(
        id=uuid.uuid4(),
        nama=nama,
        penyelenggara=penyelenggara,
        tautan_resmi=tautan,
        tenggat=tenggat,
        dibuat_pada=datetime(2026, 12, dibuat, tzinfo=UTC),
        jenjang=jenjang,
        status="terbit",
        alasan_ditandai=None,
    )


@pytest.mark.parametrize(
    ("a", "b_"),
    [
        ("Beasiswa Reguler 75% STMIK Kuwera", "Beasiswa Reguler 25% STMIK Kuwera"),
        ("Beasiswa Reguler 50 STMIK Kuwera", "Beasiswa Reguler 25% STMIK Kuwera"),
        ("Beasiswa Bayan Peduli Batch III", "Beasiswa Bayan Peduli Batch IV"),
        ("Swiss Government Excellence Scholarships for Research", "Swiss Government Excellence Scholarships for Art"),
        ("Swiss Government Excellence Scholarships Research", "Swiss Government Excellence Art Scholarships"),
        ("Australia Awards Short Courses 2026", "Australia Awards Short Courses 2027-2028"),
    ],
)
def test_program_berbeda_bukan_duplikat(a, b_):
    assert not sama_program(a, b_)


def test_nama_generik_beda_kampus_bukan_duplikat():
    assert not sama_program(
        "Beasiswa Prestasi", "Beasiswa Prestasi", "Universitas Brawijaya", "Universitas Airlangga",
        "https://ub.ac.id/beasiswa", "https://unair.ac.id/beasiswa",
    )  # fmt: skip
    assert sama_program(
        "Beasiswa Prestasi", "Beasiswa Prestasi 2026", "Universitas Brawijaya", None,
        "https://ub.ac.id/a", "https://www.ub.ac.id/b",
    )  # fmt: skip
    assert not sama_program("Beasiswa Prestasi", "Beasiswa Prestasi")  # tanpa penyelenggara dan domain tidak dipastikan


def test_satu_program_beda_penulisan_tetap_duplikat():
    assert sama_program("AWS AI Academy", "AWS AI Academy 2026")
    assert sama_program("Beasiswa Sobat Bumi Kalimantan", "Beasiswa Sobat Bumi Kalimantan 2026")
    assert sama_program("YTB-IsDB Joint Scholarship Program 2025", "YTB–IsDB Joint Scholarship Program")
    assert sama_program("Türkiye Scholarships (Graduate)", "Türkiye Scholarships: Graduate")
    assert sama_program("Australia Awards", "Australia Awards 2026")
    assert not sama_program("Beasiswa Prestasi Akademik", "Beasiswa Prestasi Akademik", "Univ A", "Univ B")


def test_ciri_dan_tahun():
    c = ciri("Bayan Peduli Batch IV 2026 Reguler 25%")
    assert c.romawi == {"iv"} and c.angka == {"25"} and c.tahun == {"2026"}
    assert tahun_terbaru("Short Courses 2027-2028") == 2028
    assert tahun_terbaru("Tanpa tahun") == 0


def test_rencana_menyisakan_periode_terbaru_dan_menjaga_program_berbeda():
    lama = b("Beasiswa Sobat Bumi Kalimantan", dibuat=1)
    baru = b("Beasiswa Sobat Bumi Kalimantan 2026", dibuat=5)
    kuwera = [b("Beasiswa Reguler 75% STMIK Kuwera"), b("Beasiswa Reguler 25% STMIK Kuwera")]
    bayan = [b("Bayan Peduli Batch III"), b("Bayan Peduli Batch IV")]
    rencana = susun_rencana([lama, baru, *kuwera, *bayan], HARI)
    ditolak = [x for aksi, x, _ in rencana if aksi == "tolak"]
    assert ditolak == [lama]
    assert "Sobat Bumi Kalimantan 2026" in next(ket for aksi, x, ket in rencana if x is lama)


def test_aman_dijalankan_ulang():
    daftar = [b("AWS AI Academy"), b("AWS AI Academy 2026", dibuat=3), b("Banting Postdoctoral Fellowships", jenjang=["S2"])]
    pertama = susun_rencana(daftar, HARI)
    terapkan(pertama)
    sisa = [x for x in daftar if x.status == "terbit"]
    assert susun_rencana(sisa, HARI) == []
    assert daftar[2].jenjang == ["pascadoktoral"]
