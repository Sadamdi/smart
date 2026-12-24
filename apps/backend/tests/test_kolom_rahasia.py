"""Kolom rahasia: isi basis data berupa sandi, aplikasi tetap menerima nilai biasa, nilai lama tetap terbaca."""

from datetime import date
from decimal import Decimal

import pytest

from app.core.kolom import AWALAN, Rahasia, buka, sandikan, sidik
from app.models import Pengguna


@pytest.mark.parametrize(
    ("bentuk", "nilai"),
    [
        ("teks", "Siti Nurhaliza, S.Kom."),
        ("bulat", 5),
        ("desimal", Decimal("3.72")),
        ("tanggal", date(2004, 2, 29)),
        ("json", {"toefl": 520, "daftar": ["a,b", 'c "d"']}),
    ],
)
def test_bolak_balik_tiap_bentuk(bentuk, nilai):
    k = Rahasia("pengguna.uji", bentuk)
    tersimpan = k.process_bind_param(nilai, None)
    assert tersimpan.startswith(AWALAN)
    assert k.process_result_value(tersimpan, None) == nilai
    assert k.process_bind_param(None, None) is None and k.process_result_value(None, None) is None


def test_teks_asli_tidak_tampak_dan_sandi_selalu_berbeda():
    a, b = sandikan("Siti Nurhaliza", "a.b"), sandikan("Siti Nurhaliza", "a.b")
    assert "Siti" not in a and a != b


def test_sandi_yang_dipindah_ke_kolom_lain_ditolak():
    with pytest.raises(Exception):  # noqa: B017 - galat autentikasi dari pustaka kripto
        buka(sandikan("0012345678", "profil_dosen.nidn"), "pengguna.nama")


def test_nilai_lama_tanpa_enkripsi_tetap_terbaca():
    assert Rahasia("pengguna.ipk", "desimal").process_result_value("3.60", None) == Decimal("3.60")
    assert Rahasia("pengguna.nama").process_result_value("Nama Lama", None) == "Nama Lama"


def test_sidik_email_mengabaikan_huruf_besar_dan_ikut_terisi():
    assert sidik("Siti@Contoh.id ", "email") == sidik("siti@contoh.id", "email") != sidik("siti@contoh.id", "lain")
    assert Pengguna(email="Siti@Contoh.id").email_sidik == sidik("siti@contoh.id", "email")
