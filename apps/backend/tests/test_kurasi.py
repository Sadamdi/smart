from datetime import date
from types import SimpleNamespace

from app.rekomendasi.tautan import alamat_umum_portal
from scripts.impor_kurasi import Kurasi, alasan_antre, baca, cari_sama

HARI = date(2026, 12, 24)


def _k(**ubah) -> Kurasi:
    dasar = dict(
        nama="Contoh Excellence Scholarship",
        penyelenggara="Contoh University",
        negara="Austria",
        jenjang=["S2"],
        tautan="https://contoh.ac.at/excellence",
        tenggat=date(2027, 3, 1),
        kutipan_tenggat="until 1 March 2027",
        kutipan_syarat="open to all nationalities",
        manfaat=None,
        periksa="robot",
    )
    return Kurasi(**(dasar | ubah))


def _b(nama: str, tautan: str, status: str = "terbit", negara: str = "Austria"):
    return SimpleNamespace(nama=nama, tautan_resmi=tautan, status=status, negara=negara)


def test_data_kurasi_sah_dan_tidak_ganda():
    data = baca()
    assert len(data) >= 40
    assert len({k.nama.lower() for k in data}) == len(data)
    assert not [k.nama for k in data if k.periksa != "antre" and alamat_umum_portal(k.tautan)]


def test_terbit_hanya_bila_kutipan_masih_ada():
    teks = "Scholarships are open to all nationalities. Apply until 1 March 2027."
    assert alasan_antre(_k(), teks, HARI) is None
    assert "tenggat" in alasan_antre(_k(), "Scholarships are open to all nationalities.", HARI)
    assert "syarat" in alasan_antre(_k(), "Apply until 1 March 2027.", HARI)
    assert "belum bisa dibuka" in alasan_antre(_k(), None, HARI)


def test_tenggat_dekat_dan_baris_antre_tidak_terbit():
    teks = "open to all nationalities until 1 March 2027"
    assert alasan_antre(_k(), teks, date(2027, 2, 28))
    assert alasan_antre(_k(periksa="antre"), teks, HARI)
    assert alasan_antre(_k(periksa="peramban"), None, HARI) is None


def test_bagian_berbeda_di_satu_laman_adalah_program_berbeda():
    k = _k(nama="Contoh Rector Scholarship", tautan="https://contoh.ac.at/beasiswa#rektor")
    assert cari_sama(k, [_b("Contoh Bank Scholarship", "https://contoh.ac.at/beasiswa#bank")]) is None
    tanpa_bagian = _b("Contoh Rector Scholarship 2027", "https://contoh.ac.at/beasiswa")
    assert cari_sama(k, [tanpa_bagian]) is tanpa_bagian


def test_cari_sama_tidak_salah_ambil_program_lain_di_laman_yang_sama():
    lain = _b("Student Housing Grant", "https://www.contoh.ac.at/excellence/")
    sama = _b("Contoh Excellence Scholarship Programme", "https://www.contoh.ac.at/excellence/")
    assert cari_sama(_k(), [lain]) is None
    assert cari_sama(_k(), [lain, sama]) is sama
    beda_negara = _b("Contoh Excellence Scholarship", "https://lain.org/x", negara="Swiss")
    assert cari_sama(_k(), [beda_negara]) is None
