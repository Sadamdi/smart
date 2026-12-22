"""Perawatan data: beasiswa lewat tenggat menjadi kedaluwarsa, gagal beruntun sumber, dan pelengkapan jenjang atau tenggat
kosong (laporan pemeriksaan produksi 19 Desember 2026)."""

import json
import uuid
from datetime import date
from types import SimpleNamespace

from app.core.config import Settings
from app.models import Sumber
from app.services import perawatan

HARI = date(2026, 12, 22)


class SesiPalsu:
    def flush(self):
        pass

    def scalar(self, *_a, **_k):
        return None


def b(nama, **kw):
    dasar = {"id": uuid.uuid4(), "nama": nama, "status": "terbit", "jenjang": None, "tenggat": None,
             "tautan_resmi": "https://contoh.go.id/beasiswa"}  # fmt: skip
    return SimpleNamespace(**{**dasar, **kw})


def test_beasiswa_lewat_tenggat_menjadi_kedaluwarsa(monkeypatch):
    lewat = [b("Beasiswa A", tenggat=date(2026, 12, 1)), b("Beasiswa B", tenggat=date(2026, 12, 21))]
    monkeypatch.setattr(perawatan, "lewat_tenggat", lambda sesi, hari: lewat)
    assert perawatan.tandai_kedaluwarsa(SesiPalsu(), HARI) == 2
    assert all(x.status == "kedaluwarsa" for x in lewat)


def test_gagal_beruntun_bertambah_lalu_kembali_nol():
    s = Sumber(nama="Contoh", url="https://contoh.go.id", jenis="pantau_otomatis", gagal_beruntun=0)
    perawatan.catat_hasil_sumber(s, berhasil=False)
    perawatan.catat_hasil_sumber(s, berhasil=False)
    assert (s.status_terakhir, s.gagal_beruntun) == ("gagal", 2)
    perawatan.catat_hasil_sumber(s, berhasil=True)
    assert (s.status_terakhir, s.gagal_beruntun) == ("berhasil", 0)


def test_jenjang_dari_nama():
    assert perawatan.jenjang_dari_nama("Beasiswa Unggulan Keagamaan Magister dan Doktor") == ["S2", "S3"]
    assert perawatan.jenjang_dari_nama("Beasiswa Pendidikan Doktor untuk Dosen Indonesia") == ["S3"]
    assert perawatan.jenjang_dari_nama("Doktoral Dosen Vokasi") == ["S3"]
    assert perawatan.jenjang_dari_nama("Türkiye Scholarships (Under Graduate)") == ["S1"]
    assert perawatan.jenjang_dari_nama("Banting Postdoctoral Fellowships") == ["pascadoktoral"]
    assert perawatan.jenjang_dari_nama("Beasiswa Indonesia Bangkit") is None


def test_lengkapi_dengan_aturan_hanya_mengisi_yang_kosong(monkeypatch):
    kosong = b("Beasiswa Unggulan Keagamaan Magister dan Doktor")
    terisi = b("Program Doktor A", jenjang=["S2"])
    tanpa = b("Beasiswa Indonesia Bangkit")
    monkeypatch.setattr(perawatan, "_kosong", lambda sesi: [kosong, terisi, tanpa])
    rencana = perawatan.lengkapi_dengan_aturan(SesiPalsu())
    assert [(x.nama, u) for x, u in rencana] == [(kosong.nama, {"jenjang": ["S2", "S3"]})]
    assert terisi.jenjang == ["S2"] and tanpa.jenjang is None


def test_lengkapi_dengan_ai_tenggat_wajib_berkutipan(monkeypatch):
    from app.services import laman, llm
    from app.services import pemantau_ai as p

    teks = (
        "Beasiswa Indonesia Bangkit dibuka untuk jenjang magister dan doktor. Pendaftaran dibuka 1 April "
        "dan ditutup 31 Mei 2027. Pelamar wajib memiliki IPK minimal 3,00 dan berkewarganegaraan Indonesia."
    )
    satu = b("Beasiswa Indonesia Bangkit")
    dua = b("Beasiswa Tanpa Kutipan")
    monkeypatch.setattr(perawatan, "_kosong", lambda sesi: [satu, dua])
    monkeypatch.setattr(laman, "ambil_teks", lambda url, maks=0: teks)
    monkeypatch.setattr(p, "_cuplikan", lambda penuh, nama: penuh)
    jawaban = {
        "Beasiswa Indonesia Bangkit": {
            "ini_beasiswa": True, "jenjang": ["S2", "S3"], "tenggat": "2027-05-31",
            "kutipan_tenggat": "ditutup 31 Mei 2027",
            "persyaratan": [{"jenis": "ipk_minimum", "nilai": 3.0, "kutipan": "IPK minimal 3,00"}],
        },
        "Beasiswa Tanpa Kutipan": {"ini_beasiswa": True, "jenjang": [], "tenggat": "2027-01-01", "kutipan_tenggat": "x"},
    }  # fmt: skip
    monkeypatch.setattr(llm, "tanya", lambda settings, sistem, prompt, timeout=0: json.dumps(
        next(v for k, v in jawaban.items() if f"Beasiswa yang dimaksud: {k}\n" in prompt)))  # fmt: skip
    disimpan = []
    monkeypatch.setattr(p, "_simpan_syarat", lambda sesi, bs, syarat, berkas: disimpan.append((bs.nama, syarat)))
    rencana = perawatan.lengkapi_dengan_ai(
        SesiPalsu(), Settings(ai_base_url="http://x", ai_api_key="k", ai_model="m"), HARI, batas=5
    )
    assert len(rencana) == 1
    x, ubah = rencana[0]
    assert x is satu and ubah["jenjang"] == ["S2", "S3"] and ubah["tenggat"] == "2027-05-31"
    assert satu.tenggat == date(2027, 5, 31) and dua.tenggat is None
    assert disimpan and disimpan[0][0] == "Beasiswa Indonesia Bangkit"
