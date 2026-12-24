"""Rincian lengkap dari laman resmi: butir tanpa bukti dibuang, laman pendukung dan PDF ikut dibaca."""

import io
import json
from datetime import date, timedelta

import pytest

from app.rekomendasi.lokasi import provinsi_penyelenggara
from app.services import laman, rincian
from tests.conftest import daftarkan, kepala
from tests.fakes import buat_beasiswa

TEKS = """Chinese Government Scholarship 2027/2028
The Embassy offers 20 places with full scholarship. International travel expenses are not covered.
Applicants for undergraduate studies must be under the age of 25. Master applicants must be under the age of 35.
Applicants must hold a valid HSK Level 4 certificate for Chinese-taught programs.
Application Form for Chinese Government Scholarship in duplicate.
Apply online at www.campuschina.org with agency number 3602 before February 14, 2027.
From February 15 to March 1, 2027 the Embassy forwards the documents to CSC.
Contact: edukasi@contoh.example"""


def _x(teks, kutipan, **lain):
    return {"teks": teks, "kutipan": kutipan, **lain}


def test_butir_terbukti_disimpan_dan_yang_mengarang_dibuang():
    data = {
        "manfaat": [
            _x("Beasiswa penuh", "full scholarship"),
            _x("Uang saku 3.000 yuan", "full scholarship"),  # angka tidak ada di kutipan
            _x("Tiket pesawat internasional tidak ditanggung", "International travel expenses are not covered"),
            _x("Laptop gratis", "a free laptop for everyone"),  # kutipan tidak ada di laman
        ],
        "syarat": [
            _x("Di bawah 25 tahun", "undergraduate studies must be under the age of 25", judul="Usia S1"),
            _x("Di bawah 40 tahun", "Master applicants must be under the age of 35", judul="Usia S2"),
        ],
        "jadwal": [
            _x("Daftar daring, nomor agensi 3602", "agency number 3602 before February 14, 2027", waktu="Sampai 14 Februari 2027"),
            _x("Kedutaan meneruskan berkas", "From February 15 to March 1, 2027 the Embassy", waktu=""),
        ],
        "kuota": _x("20 penerima", "offers 20 places"),
        "kontak": "bukan daftar",
    }  # fmt: skip
    hasil = rincian.saring(data, TEKS)
    assert hasil["manfaat"] == ["Beasiswa penuh", "Tiket pesawat internasional tidak ditanggung"]
    assert hasil["syarat"] == [{"judul": "Usia S1", "teks": "Di bawah 25 tahun"}]
    assert hasil["jadwal"] == [{"waktu": "Sampai 14 Februari 2027", "teks": "Daftar daring, nomor agensi 3602"}]
    assert hasil["kuota"] == "20 penerima" and "kontak" not in hasil


def test_kata_bilangan_dan_pemisah_ribuan_disamakan():
    lp = rincian._polos("Two recommendation letters. Monthly stipend of 3,000 yuan.")
    assert rincian.terbukti("2 surat rekomendasi", "Two recommendation letters", lp)
    assert rincian.terbukti("Uang saku 3.000 yuan per bulan", "Monthly stipend of 3,000 yuan", lp)
    assert not rincian.terbukti("Uang saku 30.000 yuan", "Monthly stipend of 3,000 yuan", lp)


def test_tautan_turunan_hanya_dari_situs_yang_sama():
    teks = (
        "How to apply [https://contoh.example/beasiswa/how-to-apply]\nEligibility [https://lain.example/beasiswa/eligibility]\n"
        "Berita [https://contoh.example/beasiswa/berita]\nPanduan Cendekia Muda [https://contoh.example/unduh/panduan-cendekia.pdf]"
    )
    assert rincian.tautan_turunan(teks, "https://contoh.example/beasiswa", "Beasiswa Cendekia Muda") == [
        "https://contoh.example/beasiswa/how-to-apply",
        "https://contoh.example/unduh/panduan-cendekia.pdf",
    ]


def test_isi_rincian_melengkapi_tanpa_menimpa(monkeypatch):
    b = buat_beasiswa("Chinese Government Scholarship", None)
    b.manfaat = None
    jawaban = {
        "manfaat": [_x("Beasiswa penuh", "full scholarship")],
        "tenggat": "2027-02-14",
        "kutipan_tenggat": "before February 14, 2027",
    }
    monkeypatch.setattr(rincian.pemantau_ai, "tanya_ai", lambda *a, **k: json.dumps(jawaban))
    monkeypatch.setattr(rincian, "_lengkapi_syarat", lambda *a: None)
    assert rincian.isi_rincian(None, None, b, date(2026, 12, 24), TEKS) == "lengkap"
    assert b.tenggat == date(2027, 2, 14) and b.manfaat == "Beasiswa penuh." and b.rincian["sumber"] == [b.tautan_resmi]
    b.tenggat, b.manfaat = date(2027, 1, 1), "x" * 90
    rincian.isi_rincian(None, None, b, date(2026, 12, 24), TEKS)
    assert b.tenggat == date(2027, 1, 1) and b.manfaat == "x" * 90


def test_kegagalan_tidak_menghapus_rincian_lama():
    b = buat_beasiswa("Contoh", None)
    assert rincian.isi_rincian(None, None, b, date(2026, 12, 24), "pendek") == "gagal" and b.rincian["gagal"]
    b.rincian = {"manfaat": ["Beasiswa penuh"]}
    rincian.isi_rincian(None, None, b, date(2026, 12, 24), "pendek")
    assert b.rincian == {"manfaat": ["Beasiswa penuh"]}


def test_ringkas_untuk_asisten():
    r = {
        "kuota": "20 penerima",
        "syarat": [{"judul": "Usia S1", "teks": "di bawah 25 tahun"}],
        "kontak": ["a@contoh.example"],
    }
    assert rincian.ringkas(r) == "kuota: 20 penerima. syarat: Usia S1: di bawah 25 tahun. kontak: a@contoh.example"
    assert rincian.ringkas({"gagal": "x"}) == "" == rincian.ringkas(None)


def test_pdf_tanpa_teks_atau_rusak_ditolak():
    from pypdf import PdfWriter

    w, buf = PdfWriter(), io.BytesIO()
    w.add_blank_page(200, 200)
    w.write(buf)
    for isi in (b"bukan pdf", buf.getvalue()):
        with pytest.raises(laman.LamanGagal):
            laman.pdf_ke_teks(isi)


@pytest.mark.parametrize(
    ("nama", "penyelenggara", "tautan", "provinsi"),
    [
        ("Beasiswa Prestasi", "Pemerintah Provinsi Jawa Timur", "https://contoh.example", "Jawa Timur"),
        ("LPDP Reguler", "LPDP", "https://lpdp.kemenkeu.go.id/x", "DKI Jakarta"),
        ("Beasiswa Alumni", None, "https://alumni.ugm.ac.id/beasiswa", "DI Yogyakarta"),
        ("Beasiswa Tanpa Alamat", "Yayasan Contoh", "https://contoh.example", None),
    ],
)
def test_provinsi_penyelenggara(nama, penyelenggara, tautan, provinsi):
    assert provinsi_penyelenggara(nama, penyelenggara, tautan) == provinsi


def test_endpoint_provinsi_saringan_dan_rincian(klien, beasiswa_repo):
    besok = date.today() + timedelta(days=9)
    a = buat_beasiswa("Beasiswa A", besok, penyelenggara="Pemerintah Provinsi Bali", negara="Indonesia")
    a.rincian = {"manfaat": ["Beasiswa penuh"], "jadwal": [{"waktu": "Maret", "teks": "Seleksi"}]}
    b = buat_beasiswa("Beasiswa B", besok, penyelenggara="LPDP", negara="Indonesia")
    b.rincian = {"gagal": "laman mati"}
    beasiswa_repo.semua += [a, b, buat_beasiswa("Beasiswa C", besok, penyelenggara="MEXT", negara="Jepang")]
    h = kepala(daftarkan(klien)["token_akses"])
    assert klien.get("/api/v1/beasiswa/provinsi", headers=h).json()["data"] == [
        {"provinsi": "Bali", "jumlah": 1},
        {"provinsi": "DKI Jakarta", "jumlah": 1},
    ]
    assert [x["nama"] for x in klien.get("/api/v1/beasiswa?provinsi=Bali", headers=h).json()["data"]] == ["Beasiswa A"]
    detail = klien.get(f"/api/v1/beasiswa/{a.id}", headers=h).json()["data"]["rincian"]
    assert detail["manfaat"] == ["Beasiswa penuh"] and detail["jadwal"][0]["waktu"] == "Maret"
    assert klien.get(f"/api/v1/beasiswa/{b.id}", headers=h).json()["data"]["rincian"] is None
