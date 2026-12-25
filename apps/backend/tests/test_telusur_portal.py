from datetime import date

from sqlalchemy import select

from app.models import Beasiswa, Pengaturan
from app.services import laman, telusur_portal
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
