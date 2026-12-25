"""Validasi tanpa AI hanya meloloskan laman yang tidak meragukan."""

from datetime import date

import pytest

from app.services import laman, validasi_aturan
from tests.fakes import buat_beasiswa

HARI = date(2026, 12, 25)
HTML = """<title>Cendekia Global Master Scholarship | Universitas Contoh</title><h1>Cendekia Global Master Scholarship</h1>
<h2>Eligibility</h2><ul><li>{warga}</li><li>Hold a bachelor degree</li><li>GPA of 3.25 out of 4.00</li></ul>
<h2>Benefits</h2><ul><li>Full tuition fees</li><li>Monthly stipend</li></ul>
<h2>Deadline</h2><p>{tenggat}</p>"""


def _baca(warga="Open to international students", tenggat="Application deadline: 1 March 2027", **ubah):
    b = buat_beasiswa("Cendekia Global Master Scholarship", None, penyelenggara="Universitas Contoh", negara="Kanada")
    b.jenjang = None
    b.tautan_resmi = "https://contoh.example/cendekia-global"
    for k, v in ubah.items():
        setattr(b, k, v)
    return validasi_aturan.baca(b, laman.Dokumen("", HTML.format(warga=warga, tenggat=tenggat)), HARI)


def test_daftar_negara_disatukan_dan_indonesia_dikenali():
    negara = "Albania Algeria Angola Argentina Armenia Bahrain Brazil Chile Cuba Egypt Fiji Ghana Indonesia Japan".split()
    isi = "</li><li>".join(negara)
    d = _baca(warga=f"Eligible countries:<ul><li>{isi}</li></ul>")
    assert d is not None
    tanpa = isi.replace("</li><li>Indonesia", "")
    assert _baca(warga=f"Eligible countries:<ul><li>{tanpa}</li></ul>") is None


def test_laman_jelas_terbaca_tanpa_ai():
    d = _baca()
    assert (
        d["jenjang"] == ["S2"] and d["_tenggat"] == date(2027, 3, 1) and d["manfaat"] == "Full tuition fees. Monthly stipend"
    )
    assert d["_syarat"] == [("ipk_minimum", {"nilai": 3.25})]
    assert _baca(penyelenggara=None)["penyelenggara"] == "Universitas Contoh"  # dari judul situs
    assert _baca(tenggat="Application deadline: 1 March 2026")["_tenggat"] == date(2026, 3, 1)  # sudah tutup


@pytest.mark.parametrize(
    "ubah",
    [
        {"warga": "Must be a citizen of Canada"},  # khusus warga negara lain
        {"warga": "Be a Canadian national (and classified as International for fee purposes)"},
        {"warga": "Be classified as a UK (Home) student for tuition fee purposes. International students see here"},
        {"warga": "International students who are asylum seekers in the UK"},  # kelompok khusus
        {"warga": "Have the nationality of one of the selected Global South countries (see country list)"},
        {"warga": "Must have a strong academic record"},  # kewarganegaraan tidak disebut
        {"tenggat": "Round 1 deadline: 1 March 2027. Round 2 deadline: 1 May 2027"},  # batas meragukan
        {"nama": "Top 10 Master Scholarships"},  # artikel daftar
        {"nama": "Beasiswa Garuda Nusantara Magister"},  # laman membahas program lain
    ],
)
def test_yang_meragukan_diserahkan_ke_ai(ubah):
    assert _baca(**ubah) is None
