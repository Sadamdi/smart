"""Rincian lengkap dari laman resmi: butir tanpa bukti dibuang, laman pendukung dan PDF ikut dibaca."""

import io
import json
from datetime import date, timedelta

import pytest

from app.rekomendasi.lokasi import provinsi_penyelenggara
from app.services import laman, rincian, urai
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
    monkeypatch.setattr(rincian, "_isi_syarat_berkas", lambda *a: None)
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
    assert b.rincian["manfaat"] == ["Beasiswa penuh"] and b.rincian["gagal"]
    assert rincian.publik(b.rincian) == {"manfaat": ["Beasiswa penuh"]}


HTML = """<html><head><title>Beasiswa Cendekia Muda 2027</title></head><body><nav><ul><li>Persyaratan pendaftaran kampus</li></ul></nav>
<form><h1>Beasiswa Cendekia Muda</h1><div><ul><li><a href="/x">Beasiswa lain yang terkait program</a></li></ul></div>
<h2>Persyaratan</h2><ul><li>Mahasiswa aktif S1</li><li>IPK minimal 3,25</li><li>Usia maksimal 23 tahun</li></ul>
<h3>Khusus jalur prestasi</h3><p>Memiliki sertifikat juara tingkat provinsi</p>
<button>Manfaat</button><p>Uang kuliah penuh<br>Uang saku Rp1.000.000 per bulan</p>
<h2>Dokumen persyaratan</h2><table><tr><td>KTP</td><td>pindaian berwarna</td></tr><tr><td>Transkrip</td><td>dilegalisasi</td></tr></table>
<h2>Jadwal</h2><p>Pendaftaran dibuka 1 Desember 2026</p><p>Batas akhir pendaftaran 14 Februari 2027</p>
<h2>Kontak</h2><p>beasiswa@contoh.example</p>
<h2>Berita terkait</h2><p>Pemenang tahun lalu diumumkan</p></form></body></html>"""
HARI = date(2026, 12, 24)


def test_urai_laman_bersusun_tanpa_ai():
    judul, blok = urai.pecah(HTML)
    h = urai.urai(blok, HARI)
    assert judul == "Beasiswa Cendekia Muda 2027"
    assert h["syarat"] == [
        {"judul": "", "teks": "Mahasiswa aktif S1"},
        {"judul": "", "teks": "IPK minimal 3,25"},
        {"judul": "", "teks": "Usia maksimal 23 tahun"},
        {"judul": "Khusus jalur prestasi", "teks": "Memiliki sertifikat juara tingkat provinsi"},
    ]
    assert h["manfaat"] == ["Uang kuliah penuh", "Uang saku Rp1.000.000 per bulan"]
    assert h["berkas"] == ["KTP: pindaian berwarna", "Transkrip: dilegalisasi"]
    assert h["kontak"] == ["beasiswa@contoh.example"] and h["_tenggat"] == date(2027, 2, 14) and h["bahasa"] == "id"
    assert h["_terukur"] == [("ipk_minimum", {"nilai": 3.25}), ("usia_maksimum", {"nilai": 23})]
    assert urai.cukup(h) and "terkait" not in json.dumps(h, default=str)


@pytest.mark.parametrize(
    ("baris", "tenggat"),
    [
        (["Application deadline: 14 February 2027"], date(2027, 2, 14)),
        (["Applications open 1 April 2027. Deadline to be announced"], None),
        (["Deadline to accept the offer: 30 April 2027"], None),
        (["Deadline: 30 April 2027", "Submit all documents by 24 February 2027"], None),  # ada tanggal lebih awal
        (["Deadline: 1 March 2027", "Deadline: 1 May 2027"], None),  # dua batas berbeda
        (["Deadline: 1 March 2026"], None),  # sudah lewat
    ],
)
def test_tenggat_hanya_bila_tidak_meragukan(baris, tenggat):
    assert urai.cari_tenggat([urai.Blok("paragraf", t) for t in baris], HARI) == tenggat


def test_daftar_pengecualian_tidak_terbalik_maknanya():
    _, blok = urai.pecah(
        "<h2>Eligibility</h2><p>Applicants must:</p><ul><li>Be Indonesian citizens</li><li>Hold a GPA of 4.0 on the ECTS scale</li></ul>"
        "<p>Applicants are not eligible if they:</p><ul><li>Are permanent residents of the US</li></ul>"
        "<h2>Benefits</h2><ul><li>Full tuition fees</li><li>Monthly stipend</li></ul>"
        "<p>The scholarship does not cover:</p><ul><li>International travel</li><li>" + "Sangat panjang sekali. " * 30 + "</li></ul>"
    )  # fmt: skip
    h = urai.urai(blok, HARI)
    assert h["syarat"][2] == {"judul": "Applicants are not eligible if they", "teks": "Are permanent residents of the US"}
    assert h["manfaat"][:3] == [
        "Full tuition fees",
        "Monthly stipend",
        "The scholarship does not cover: International travel",
    ]
    assert len(h["manfaat"]) == 5 and "_terukur" not in h  # butir panjang dipecah, bukan dibuang; skala ECTS bukan IPK


def test_jadwal_tidak_dipasangkan_dengan_kalimat_yang_tidak_berkaitan():
    _, blok = urai.pecah(
        "<h2>Time Frames</h2><p>1) February 15 to March 1, 2027</p><p>The embassy sends all applications to the council.</p>"
        "<p>1 April 2027: Results announced</p><p>Graduation ceremony in Stockholm City Hall</p>"
        "<h2>Reminder</h2><p>Recipients may not hold another government scholarship at the same time.</p>"
        "<h2>Eligibility</h2><ul><li>Any citizen</li><li>Bachelor degree</li></ul><p>“Thanks to the scholarship I could focus on study and life”</p><p>Nama, Negara</p>"
    )  # fmt: skip
    h = urai.urai(blok, HARI)
    assert h["jadwal"] == [
        {"waktu": "February 15 to March 1, 2027", "teks": "The embassy sends all applications to the council."},
        {"waktu": "1 April 2027", "teks": "1 April 2027: Results announced"},
    ]
    assert h["lainnya"][0]["judul"] == "Reminder" and [x["teks"] for x in h["syarat"]] == ["Any citizen", "Bachelor degree"]


def test_beasiswa_yang_tutup_dan_periode_baru(monkeypatch):
    monkeypatch.setattr(rincian, "_isi_syarat_berkas", lambda *a: None)
    b = _beasiswa()
    lama = HTML.replace("14 Februari 2027", "14 Februari 2026").replace("Muda 2027", "Muda").replace("1 Desember 2026", "")
    _laman(monkeypatch, lama)
    rincian.periksa(None, b, HARI)
    assert b.tenggat == date(2026, 2, 14)  # tugas harian menandainya kedaluwarsa
    b.status = "kedaluwarsa"
    _laman(monkeypatch, HTML)
    rincian.periksa(None, b, HARI)
    assert b.status == "terbit" and b.tenggat == date(2027, 2, 14)
    c = _beasiswa()
    c.status, c.tenggat, c.rincian = "kedaluwarsa", date(2026, 1, 1), None
    rincian.periksa(None, c, HARI)
    assert c.status == "menunggu_validasi" and c.tenggat == date(2027, 2, 14)


def _laman(monkeypatch, html):
    d = laman.Dokumen(laman.html_ke_teks(html, "https://contoh.example/cendekia"), html)
    monkeypatch.setattr(rincian.laman, "ambil_dokumen", lambda *a, **k: d)


def _beasiswa():
    b = buat_beasiswa("Beasiswa Cendekia Muda", None)
    b.tautan_resmi = "https://contoh.example/cendekia"
    return b


def test_periksa_membaca_tanpa_ai_dan_mengikuti_perubahan(monkeypatch):
    monkeypatch.setattr(rincian, "_isi_syarat_berkas", lambda *a: None)
    monkeypatch.setattr(rincian.pemantau_ai, "tanya_ai", lambda *a, **k: pytest.fail("AI tidak boleh dipanggil"))
    b = _beasiswa()
    _laman(monkeypatch, HTML)
    assert rincian.periksa(None, b, HARI) == "aturan" and b.tenggat == date(2027, 2, 14)
    dibaca = b.rincian["dibaca_pada"]
    assert rincian.periksa(None, b, HARI) == "tetap" and b.rincian["dibaca_pada"] == dibaca
    _laman(monkeypatch, HTML.replace("14 Februari 2027", "28 Februari 2027").replace("3,25", "3,50"))
    assert rincian.periksa(None, b, HARI) == "aturan" and b.tenggat == date(2027, 2, 28)
    assert b.rincian["syarat"][1]["teks"] == "IPK minimal 3,50"
    b.tenggat = date(2027, 1, 20)  # diubah admin: tidak ditimpa
    rincian.periksa(None, b, HARI)
    assert b.tenggat == date(2027, 1, 20)


def test_laman_tak_bersusun_antre_ai_dan_tidak_dibaca_ulang_bila_tetap(monkeypatch):
    monkeypatch.setattr(rincian, "_isi_syarat_berkas", lambda *a: None)
    b = _beasiswa()
    cerita = "<p>Beasiswa Cendekia Muda memberi uang kuliah penuh bagi penerimanya setiap tahun.</p>"
    isi = (
        "<title>Beasiswa Cendekia Muda</title>"
        + cerita
        + "<p>Yayasan ini berdiri lama dan terus membina penerimanya.</p>" * 14
    )
    _laman(monkeypatch, isi)
    assert rincian.periksa(None, b, HARI) == "antre" and b.rincian["antre_ai"] and rincian.publik(b.rincian) is None
    jawab = {"manfaat": [_x("Uang kuliah penuh", "memberi uang kuliah penuh")]}
    monkeypatch.setattr(rincian.pemantau_ai, "tanya_ai", lambda *a, **k: json.dumps(jawab))
    assert rincian.isi_rincian(None, None, b, HARI) == "lengkap" and "antre_ai" not in b.rincian
    assert rincian.periksa(None, b, HARI) == "tetap"
    _laman(monkeypatch, isi.replace("uang kuliah penuh", "setengah biaya kuliah"))
    assert rincian.periksa(None, b, HARI) == "antre" and b.rincian["manfaat"] == ["Uang kuliah penuh"]


def test_pengisian_paralel_menangani_semua_antrean(monkeypatch):
    semua = {i: buat_beasiswa(f"Beasiswa {i}", None) for i in range(5)}
    for i, b in semua.items():
        b.id, b.tautan_resmi = i, f"https://s{i % 2}.example/{i}"

    class Sesi:
        __enter__, __exit__ = lambda s: s, lambda s, *a: None
        scalars, get = lambda s, q: semua.values(), lambda s, m, i: semua[i]
        commit = rollback = lambda s: None

    monkeypatch.setattr(rincian, "periksa", lambda s, b, h: 1 / 0 if b.id == 3 else "aturan")
    assert rincian.periksa_paralel(Sesi, HARI, 10, 2) == {"aturan": 4, "gagal": 1}
    assert semua[3].rincian["gagal"] == "Laman tidak dapat diuraikan"


def test_laman_yang_perlu_masuk_tidak_dikirim_ke_ai(monkeypatch):
    b = _beasiswa()
    _laman(
        monkeypatch,
        "<h1>Beasiswa Cendekia Muda</h1><p>Masuk untuk melihat detail beasiswa. " + "Persyaratan. " * 60 + "</p>",
    )
    assert rincian.periksa(None, b, HARI) == "gagal" and "masuk akun" in b.rincian["gagal"]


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


def test_nama_berkas_pendek_untuk_checklist():
    panjang = "Passport Home Page: Applicants are required to submit a clear scanned copy of the information page of ordinary passports."
    assert rincian.nama_berkas([panjang, "Transkrip nilai", "Transkrip nilai", "Pelamar harus mengirim dokumen asli"]) == [
        "Passport Home Page",
        "Transkrip nilai",
    ]


def test_pengumuman_libur_kampus_bukan_tenggat():
    libur = "<h3>Winter Break Campus Closure</h3><p>The campus will close at noon Dec. 23. Business hours resume Monday, Jan. 4, 2027.</p>"
    hari = date(2026, 12, 25)
    assert urai.cari_tenggat(urai.pecah(libur)[1], hari) is None
    blok = urai.pecah(libur + "<p>Application deadline: 1 March 2027</p>")[1]
    assert urai.cari_tenggat(blok, hari) == date(2027, 3, 1)
