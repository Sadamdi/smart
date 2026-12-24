"""Portal hanya penunjuk jalan: nama, tautan resmi, dan keterangan pendukung. Datanya dari laman resmi."""

from datetime import date

from app.services import laman, temuan_portal, validasi_aturan
from tests.fakes import buat_beasiswa

HARI = date(2026, 12, 25)
ARTIKEL = """<title>Cendekia | Portal</title><h1>Cendekia Global Scholarship 2027 in Canada (Fully Funded)</h1>
<ul><li>Provider: Universitas Contoh</li><li>Degree level: Master, PhD</li><li>Eligible Nationalities: All nationalities</li></ul>
<p>Deadline: 1 March 2027</p><a href="https://www.facebook.com/x">Apply</a><a href="/lain">Apply here</a>
<a href="https://contoh.example/">Universitas</a>
<a href="https://contoh.example/scholarships/cendekia-global?utm_source=portal">Official Website</a>"""
RESMI = """<meta property="og:site_name" content="University of Contoh"><title>Cendekia Global Scholarship</title>
<h1>Cendekia Global Scholarship</h1><h2>Eligibility</h2><ul><li>Hold a degree</li><li>Strong record</li><li>Two references</li></ul>
<h2>Benefits</h2><ul><li>Full tuition</li></ul><h2>Key dates</h2><p>Round one: 1 March 2027</p><p>Round two: 1 May 2027</p>"""


def test_artikel_menjadi_petunjuk():
    t = temuan_portal.baca_artikel(ARTIKEL, "https://portal.example/cendekia-global")
    assert t.nama == "Cendekia Global Scholarship 2027 in Canada"
    assert t.tautan == ["https://contoh.example/scholarships/cendekia-global"]
    p = t.petunjuk
    assert (p.penyelenggara, p.jenjang, p.terbuka_wni, p.tenggat) == (
        "Universitas Contoh",
        ["S2", "S3"],
        True,
        {date(2027, 3, 1)},
    )
    assert temuan_portal.masih_buka(t, HARI) and not temuan_portal.masih_buka(t, date(2027, 3, 1))


def test_tenggat_portal_hanya_dipakai_bila_tertulis_di_laman_resmi():
    t = temuan_portal.baca_artikel(ARTIKEL, "https://portal.example/cendekia-global")
    b = buat_beasiswa("Cendekia Global Scholarship", None, penyelenggara=None, negara=None)
    b.jenjang, b.tautan_resmi = None, t.tautan[0]
    d = validasi_aturan.baca(b, laman.Dokumen("", RESMI), HARI, t.petunjuk)
    assert d["_tenggat"] == date(2027, 3, 1) and d["jenjang"] == ["S2", "S3"] and d["penyelenggara"] == "Universitas Contoh"
    assert validasi_aturan.baca(b, laman.Dokumen("", RESMI.replace("1 March", "9 March")), HARI, t.petunjuk) is None
    assert validasi_aturan.baca(b, laman.Dokumen("", RESMI), HARI) is None  # tanpa sumber kedua: diserahkan ke AI
    assert validasi_aturan.nama_situs(RESMI, "") == "University of Contoh"
