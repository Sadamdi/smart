"""Tulisan bebas dari dokumen dijadikan nilai yang dikenal formulir dan mesin rekomendasi."""

import pytest

from app.schemas.dosen import jabatan_baku, pendidikan_baku
from app.services.dokumen import bersihkan_hasil


@pytest.mark.parametrize(
    ("teks", "baku"),
    [
        ("S2 Informatika", "S2"),
        ("Magister Komputer", "S2"),
        ("Doktor Ilmu Komputer", "S3"),
        ("Ph.D in Physics", "S3"),
        ("Sarjana Pendidikan", "S1"),
        ("Strata Dua", "S2"),
        ("S3", "S3"),
        ("SMA", None),
        (None, None),
    ],
)
def test_pendidikan_baku(teks, baku):
    assert pendidikan_baku(teks) == baku


def test_jabatan_baku():
    teks = ["Lektor Kepala (IV/a)", "lektor", "Guru Besar", "Asisten Ahli 150", "Staf tata usaha"]
    assert [jabatan_baku(t) for t in teks] == ["Lektor Kepala", "Lektor", "Profesor", "Asisten Ahli", None]


def test_hasil_baca_dokumen_memakai_nilai_baku():
    hasil = bersihkan_hasil({"pendidikan_terakhir": "S2 Informatika", "jabatan_fungsional": "Staf", "bidang_ilmu": "Fisika"})
    assert hasil == {"pendidikan_terakhir": "S2", "bidang_ilmu": "Fisika"}
