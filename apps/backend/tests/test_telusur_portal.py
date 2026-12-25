from datetime import date

from sqlalchemy import select

from app.models import Beasiswa, Pengaturan
from app.services import laman, pemantau_ai, telusur_portal
from tests.test_integrasi_db import pytestmark as butuh_db
from tests.test_integrasi_db import sesi  # noqa: F401 (fixture)

HARI = date(2026, 12, 25)


def _temuan(nama: str, tautan: str, hasil: str = "antre") -> dict:
    petunjuk = {"penyelenggara": "Universitas Contoh", "jenjang": ["S2"], "terbuka_wni": True, "tenggat": []}
    return {"nama": nama, "judul": nama, "artikel": "x", "petunjuk": petunjuk, "hasil": hasil, "tautan": tautan}


def test_alamat_sama_walau_beda_penulisan():
    k = telusur_portal.kunci_alamat
    assert k("https://www.contoh.example/Beasiswa/") == k("http://contoh.example/beasiswa")


def test_sasaran_portal_keliru_diabaikan(monkeypatch):
    html = """<h1>Merit Scholarship at Contoh College</h1><p>Eligible nationalities: All nationalities</p>
    <a href="https://contoh.example/merit-scholarship">Official website</a>"""
    monkeypatch.setattr(laman, "ambil_dokumen", lambda u, **_: laman.Dokumen("", html))
    for host, wni in (("www.wemakescholars.com", False), ("portal.example", True)):
        r = telusur_portal.periksa(f"https://{host}/scholarship/merit", lambda *_: True, HARI)
        assert r["petunjuk"]["terbuka_wni"] is wni


def test_katalog_kampus_hanya_yang_terbuka_bagi_pelamar_internasional(monkeypatch):
    artikel = """<h1>Alumni Award at Contoh College</h1>
    <a href="https://contoh.academicworks.com/opportunities/12">Official website</a>"""
    program = "<title>Alumni Award</title><h1>Alumni Award at Contoh College</h1><p>{}</p>" + "<p>Scholarship. </p>" * 20
    for isi, hasil in (
        ("Awarded to juniors in the College of Business.", "laman resmi tidak jelas"),
        ("New international students are eligible to receive this award.", "antre"),
    ):
        laman_resmi = laman.Dokumen("Alumni Award at Contoh College.\n" + isi, program.format(isi))
        monkeypatch.setattr(
            laman, "ambil_dokumen", lambda u, d=laman_resmi, **_: laman.Dokumen("", artikel) if "portal" in u else d
        )
        r = telusur_portal.periksa("https://portal.example/scholarship/alumni", lambda *_: False, HARI, True)
        assert r["hasil"] == hasil
        assert bool(r.get("terbukti")) is (hasil == "antre")
    assert not telusur_portal.katalog_internal("https://www.contoh.example/academicworks.com")


def test_temuan_portal_wajib_terbukti_menerima_pelamar_asing():
    teks = "Applicants of any nationality. Applicants must be currently enrolled at Contoh College."
    nama = "Merit Award at Contoh College"
    tahan = pemantau_ai.alasan_temuan_ditahan
    buka = {"terbuka_untuk_wni": True, "kutipan_kewarganegaraan": "Applicants of any nationality"}
    assert tahan(nama, buka, teks) is None
    assert tahan(nama, {"_syarat": [], "terbuka_untuk_wni": True}, teks) is None  # sudah dibuktikan oleh aturan
    assert tahan("International Student Award at Contoh College", {}, teks) is None
    assert "tidak menyebut" in tahan(nama, {"terbuka_untuk_wni": None}, teks)
    assert "tidak menyebut" in tahan(nama, {**buka, "kutipan_kewarganegaraan": "tidak ada di laman"}, teks)
    khusus = {**buka, "khusus_warga_kampus": True, "kutipan_khusus": "must be currently enrolled at Contoh College"}
    assert "sudah terdaftar" in tahan(nama, khusus, teks)


def test_kumpulan_program_bukan_satu_beasiswa():
    k = pemantau_ai.laman_kumpulan
    assert k("60 Master's, PhD Scholarships and Fellowship Opportunities Currently Open", "https://a.example/60")
    assert k("Scholarships in South Korea", "https://a.example/korea")
    assert k("Top 10+ International Scholarships for Women", "https://a.example/women")
    assert k("View all scholarships in Germany \u2192", "https://a.example/jerman")
    assert k("Contoh Award", "https://www.scholarshipsads.com/search?country=contoh")
    assert not k("Top Achiever Scholarship", "https://a.example/top")
    assert not k("2026 CMSP Senior Postdoctoral Fellowship", "https://a.example/cmsp")
    assert not k("Scholarships for Contoh bachelor's graduates", "https://a.example/kategori/satu")


def test_kalimat_terbuka_bukan_dari_menu_atau_pengecualian():
    k = pemantau_ai.kalimat_terbuka
    assert k("Biaya penuh. The award is open to applicants from all countries.")
    assert not k("International Students\nApply\nInternational applicants")
    assert not k("Awards are available to students who complete the International Baccalaureate Diploma.")
    assert not k("Send the form to us [https://contoh.example/international-students] once you are eligible to enroll.")
    assert not k("International students are not eligible for this need based award.")


@butuh_db
def test_harian_hanya_artikel_baru_dan_sekali_sehari(sesi, monkeypatch):  # noqa: F811
    diminta = []
    monkeypatch.setattr(telusur_portal.time, "sleep", lambda _: None)
    monkeypatch.setattr(telusur_portal, "peta_situs", lambda host, sejak: diminta.append((host, sejak)) or ["a", "b", "c"])

    def periksa(u, kenal, hari_ini, tanpa_tenggat):
        if u == "b":
            raise laman.LamanGagal("mati")
        if u == "c":
            return {"hasil": "laman resmi tidak jelas"}
        return _temuan("Cendekia Nusantara Fellowship Uji", "https://contoh.example/cendekia-nusantara")

    monkeypatch.setattr(telusur_portal, "periksa", periksa)
    h = telusur_portal.telusuri_harian(sesi, HARI, portal=("p1.example", "p2.example"), sekali=1)
    assert (h["antre"], h["gagal dibuka"]) == (1, 1)
    b = sesi.scalar(select(Beasiswa).where(Beasiswa.nama == "Cendekia Nusantara Fellowship Uji"))
    assert b.status == "menunggu_validasi" and b.jenjang == ["S2"]
    # portal kedua mendapat giliran berikutnya; temuan yang sama tidak digandakan
    assert telusur_portal.telusuri_harian(sesi, HARI, portal=("p1.example", "p2.example"), sekali=1)["sudah ada"] == 1
    assert not telusur_portal.telusuri_harian(sesi, HARI, portal=("p1.example", "p2.example"), sekali=1)
    telusur_portal.telusuri_harian(sesi, date(2026, 12, 26), portal=("p1.example",))
    assert diminta == [("p1.example", "2026-12-22"), ("p2.example", "2026-12-22"), ("p1.example", "2026-12-25")]
