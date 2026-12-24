"""Negara tujuan dan situs penyelenggara dikenali dari bukti; program lintas negara tidak dipaksa ke satu negara."""

from datetime import date, timedelta

import pytest

from app.rekomendasi.penyelenggara import situs_penyelenggara, tebak_negara
from tests.conftest import daftarkan, kepala
from tests.fakes import buat_beasiswa

B = "/api/v1/beasiswa"
IND = "https://indbeasiswa.com/x"
S4D = "https://www.scholars4dev.com/1/x"


@pytest.mark.parametrize(
    ("nama", "penyelenggara", "tautan", "sekarang", "harap"),
    [
        ("Beasiswa S1 di Jepang ABP Shizuoka", None, IND, "Indonesia", "Jepang"),
        ("Pertukaran Mahasiswa YSEALI ke Amerika Serikat", None, IND, "Indonesia", "Amerika Serikat"),
        ("KTH Scholarships", "KTH", S4D, "Internasional", "Swedia"),
        ("NIG Summer Internship 2027 in Japan (Funded)", None, S4D, "Internasional", "Jepang"),
        ("Youth Empowerment Fellowship Türkiye 2027 (Fully Funded)", None, S4D, "Internasional", "Turki"),
        ("Research Grant", None, "https://www.unimelb.edu.au/x", "Internasional", "Australia"),
        # tetap: memang lintas negara, atau negaranya sudah pasti dari sumber resmi
        ("Rotary Peace Fellowship 2026", "Rotary International", S4D, "Internasional", "Internasional"),
        ("Beasiswa STEM AFS ke Brazil, Mesir, India untuk Pelajar", "AFS", IND, "Indonesia", "Internasional"),
        ("Erasmus Mundus Joint Master Degrees", None, "https://erasmus-plus.ec.europa.eu/x", "Uni Eropa", "Uni Eropa"),
        ("Beasiswa Bank Indonesia 2026", "Bank Indonesia", IND, "Indonesia", "Indonesia"),
        ("Scholarship for students from Japan", None, "https://www.nus.edu.sg/x", "Singapura", "Singapura"),
        ("Beasiswa Unggulan untuk mahasiswa Indonesia", None, IND, "Indonesia", "Indonesia"),
    ],
)
def test_tebak_negara(nama, penyelenggara, tautan, sekarang, harap):
    assert tebak_negara(nama, penyelenggara, tautan, sekarang) == harap


def test_situs_penyelenggara_hanya_untuk_tautan_portal():
    assert situs_penyelenggara("KTH Scholarships", "KTH", S4D) == "kth.se"
    assert situs_penyelenggara("KTH Scholarships", "KTH", "https://www.kth.se/x") is None
    assert situs_penyelenggara("Program Tak Dikenal", None, S4D) is None


def test_daftar_negara_dan_jumlahnya(klien, beasiswa_repo):
    nanti, lewat = date.today() + timedelta(days=9), date.today() - timedelta(days=1)
    beasiswa_repo.semua += [
        buat_beasiswa("A", nanti, negara="Jepang"),
        buat_beasiswa("B", nanti, negara="Jepang"),
        buat_beasiswa("C", nanti, negara="Indonesia"),
        buat_beasiswa("D", lewat, negara="Italia"),
        buat_beasiswa("E", nanti, status="menunggu_validasi", negara="Prancis"),
    ]
    assert klien.get(f"{B}/negara").status_code == 401
    data = klien.get(f"{B}/negara", headers=kepala(daftarkan(klien)["token_akses"])).json()["data"]
    assert data == [
        {"negara": "Jepang", "jumlah": 2, "luar_negeri": True},
        {"negara": "Indonesia", "jumlah": 1, "luar_negeri": False},
    ]


@pytest.mark.parametrize(
    ("nama", "penyelenggara", "tautan", "harap"),
    [
        ("Beasiswa S1 di Korea Selatan oleh KAIST", "KAIST", "https://admission.kaist.ac.kr/intl", "Korea Selatan"),
        ("Beasiswa 2026 DAAD EPOS", "DAAD", "https://www2.daad.de/deutschland", "Jerman"),
        ("Beasiswa S2 Qatar Tahun 2027", "Doha Institute", "https://www.dohainstitute.edu.qa/en", "Qatar"),
        ("Beasiswa ke Mesir", "Kementerian Agama", "https://beasiswa.kemenag.go.id/x", "Mesir"),
        ("Beasiswa Unggulan", "Kemendikdasmen", "https://beasiswaunggulan.kemendikdasmen.go.id", "Indonesia"),
    ],
)
def test_program_luar_dari_laman_indonesia_masuk_negara_tujuannya(nama, penyelenggara, tautan, harap):
    assert tebak_negara(nama, penyelenggara, tautan, "Indonesia") == harap
