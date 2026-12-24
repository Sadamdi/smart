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
    assert t.nama == "Cendekia Global Scholarship 2027"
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


def test_embel_embel_judul_artikel_dibuang():
    kasus = {
        "Horizon Fellowship 2027 in UK": "Horizon Fellowship 2027",
        "Elkana Fellowship 2027: Fully Funded PhD in Hungary": "Elkana Fellowship 2027",
        "Cendekia Fellowships 2027 in the USA | Receive funding up to $100,000": "Cendekia Fellowships 2027",
        "Marine Scholarship 2027 in Norway (Fully Funded)": "Marine Scholarship 2027",
        "Fellowship for Research in Biology": "Fellowship for Research in Biology",
    }
    for judul, nama in kasus.items():
        assert temuan_portal.nama_program(judul) == nama
    daftar = ARTIKEL.replace("Cendekia Global Scholarship 2027 in Canada", "Top 10 Scholarships in Canada")
    assert temuan_portal.baca_artikel(daftar, "https://portal.example/top") is None


def test_menu_panjang_tidak_menutupi_nama_program():
    menu = "<nav>" + "".join(f"<a href='/{i}'>Menu nomor {i}</a>" for i in range(300)) + "</nav>"
    d = laman.Dokumen("Menu nomor " * 300 + "Cendekia Global Scholarship", menu + RESMI)
    assert temuan_portal.laman_program("Cendekia Global Scholarship", d)
    assert not temuan_portal.laman_program("Samudra Marine Fellowship", d)


def test_penyelenggara_bukan_tanggal():
    f = temuan_portal.penyelenggara_dari
    assert f("Merit Scholarships at Contoh College", "March 1, 2027") == "Contoh College"
    assert f("Merit Scholarships at Contoh College", "Applications accepted year-round") == "Contoh College"
    assert f("Cendekia Fellowship", "Yayasan Contoh | Yayasan Lain") == "Yayasan Contoh"
    assert f("Cendekia Fellowship", None) is None
    assert f("Cendekia Fellowship at Contoh University 2027/2028", None) == "Contoh University"
    assert (
        temuan_portal.nama_program("Merit Scholarship at Contoh College (Full Tuition)")
        == "Merit Scholarship at Contoh College"
    )
