"""Pembaca dokumen: skor yang benar, DOCX per paragraf, hasil pindai, alasan gagal, dan isi otomatis per peran."""

import io
import uuid
import zipfile

import pytest
from PIL import Image
from pypdf import PdfWriter

from app.core.config import Settings
from app.core.errors import UpstreamUnavailable
from app.models import Pengguna, ProfilDosen
from app.services import dokumen, llm


def _docx(*paragraf: str) -> bytes:
    xml = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraf)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", f"<w:document>{xml}</w:document>")
    return buf.getvalue()


def _pdf_pindaian() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (900, 1200), "white").save(buf, "PDF")
    return buf.getvalue()


def _pdf_bersandi() -> bytes:
    w = PdfWriter()
    w.add_blank_page(200, 200)
    w.encrypt("rahasia", algorithm="RC4-128")
    buf = io.BytesIO()
    w.write(buf)
    return buf.getvalue()


def _pengguna(peran="mahasiswa") -> Pengguna:
    return Pengguna(id=uuid.uuid4(), email="uji@example.com", nama="Uji Contoh", peran=peran, kata_sandi="x")


class _Sesi:
    """Sesi basis data minimal: profil dosen yang ada, lalu pemilik nomor identitas yang sama."""

    def __init__(self, *jawaban):
        self.jawaban, self.ditambah = list(jawaban), []

    def scalar(self, _):
        return self.jawaban.pop(0) if self.jawaban else None

    def add(self, x):
        self.ditambah.append(x)

    def flush(self):
        pass


@pytest.fixture
def ai(monkeypatch):
    """Layanan AI palsu: gambar dijawab `teks`, permintaan JSON dijawab `json`."""
    keadaan = {"teks": "", "json": "{}", "gambar": 0, "pertanyaan": ""}

    def tanya(_s, _sistem, isi, timeout=0, gambar_url=None, **_):
        if gambar_url:
            keadaan["gambar"] += 1
            if isinstance(keadaan["teks"], Exception):
                raise keadaan["teks"]
            return keadaan["teks"]
        keadaan["pertanyaan"] = isi
        return keadaan["json"]

    monkeypatch.setattr(llm, "tanya", tanya)
    monkeypatch.setattr(llm, "tersedia", lambda _: True)
    return keadaan


@pytest.mark.parametrize(
    ("teks", "harapan"),
    [
        ("TOEFL ITP 2025: 547", {"toefl": 547}),
        ("TOEFL ITP (12 Mei 2025) skor 547", {"toefl": 547}),
        ("IELTS 2025: 6.5", {"ielts": 6.5}),
        ("IELTS 9 Mei 2025: 6,5", {"ielts": 6.5}),
        ("IELTS Academic 7", {"ielts": 7}),
        ("TOEFL iBT 98", None),
        ("TOEFL 2025", None),
    ],
)
def test_skor_bahasa_tidak_mengambil_tahun(teks, harapan):
    assert dokumen.baca_dengan_aturan(f"CV\n{teks}\n").get("skor_bahasa") == harapan


def test_docx_per_paragraf_dan_entitas():
    teks = dokumen.ekstrak_teks("cv.docx", _docx("Riset &amp; Data", "IPK 3,71", "TOEFL 520"))
    assert teks.splitlines() == ["Riset & Data", "IPK 3,71", "TOEFL 520"]


def test_pdf_pindaian_dibaca_dari_gambarnya(ai):
    ai["teks"] = "Transkrip Nilai\nIPK 3,80\nSemester 5\nProgram Studi Teknik Informatika"
    status, hasil, _ = dokumen.baca_dokumen(Settings(), _pengguna(), "pindai.pdf", _pdf_pindaian())
    assert status == "selesai" and hasil["ipk"] == 3.8 and ai["gambar"] == 1


@pytest.mark.parametrize(
    ("nama", "isi", "teks_ai", "alasan"),
    [
        ("a.pdf", _pdf_bersandi(), "", "bersandi"),
        ("a.pdf", b"%PDF-1.4 rusak", "", "rusak"),
        ("a.docx", b"PK rusak", "", "rusak"),
        ("a.png", b"\x89PNG", "", "kosong"),
        ("a.png", b"\x89PNG", UpstreamUnavailable("mati"), "layanan"),
    ],
)
def test_alasan_gagal(ai, nama, isi, teks_ai, alasan):
    ai["teks"] = teks_ai
    status, hasil, _ = dokumen.baca_dokumen(Settings(), _pengguna(), nama, isi)
    assert status == "gagal" and hasil["alasan_gagal"] == dokumen.ALASAN_GAGAL[alasan]


def test_isi_otomatis_mahasiswa_hanya_kolom_kosong(ai):
    ai["json"] = (
        '{"kampus": "Universitas Contoh", "program_studi": "Informatika", "jenjang": "S1", "jenis_kampus": "x",'
        ' "ipk": 2.1, "semester": 40, "jabatan_fungsional": null}'
    )
    p = _pengguna()
    p.program_studi = "Sistem Informasi"
    _, hasil, _ = dokumen.baca_dokumen(Settings(), p, "cv.txt", b"Curriculum vitae mahasiswa aktif, IPK 3,75 dari 4,00")
    terisi = dokumen.terapkan_ke_profil(_Sesi(), p, hasil)
    assert set(terisi) == {"kampus", "jenjang", "ipk"}
    assert (p.kampus, p.program_studi, float(p.ipk), p.jenis_kampus) == (
        "Universitas Contoh",
        "Sistem Informasi",
        3.75,
        None,
    )


CV_DOSEN = b"Dr. Uji Contoh, dosen tetap. NIDN: 0012345678. Bidang ilmu Informatika. IELTS 2025: 6.5"
AI_DOSEN = (
    '{"kampus": "Institut Contoh", "jabatan_fungsional": "Lektor", "bidang_ilmu": "Informatika", "minat_riset": ["NLP"],'
    ' "jenjang_target": "S3", "negara_tujuan": ["Jepang", "Atlantis"], "tahun_mulai_mengabdi": 2018, "semester": 3}'
)


def test_isi_otomatis_dosen_membuat_profil(ai):
    ai["json"] = AI_DOSEN
    p, sesi = _pengguna("dosen"), _Sesi(None, None)
    _, hasil, _ = dokumen.baca_dokumen(Settings(), p, "cv.txt", CV_DOSEN)
    assert "0012345678" not in ai["pertanyaan"]  # nomor identitas disamarkan sebelum ke AI
    assert "semester" not in hasil
    terisi = dokumen.terapkan_ke_profil(sesi, p, hasil)
    d = sesi.ditambah[0]
    assert (d.jenis_identitas, d.nomor_identitas, d.jabatan_fungsional) == ("nidn", "0012345678", "Lektor")
    assert d.skor_bahasa == {"ielts": 6.5} and d.negara_tujuan == ["Jepang"] and d.tahun_mulai_mengabdi == 2018
    assert p.kampus == "Institut Contoh" and p.semester is None and "nomor_identitas" in terisi


def test_nidn_milik_akun_lain_tidak_dipakai():
    p, sesi = _pengguna("dosen"), _Sesi(None, uuid.uuid4())
    dokumen.terapkan_ke_profil(sesi, p, {"jenis_identitas": "nidn", "nomor_identitas": "0012345678", "ipk": 3.5})
    assert sesi.ditambah == []


def test_profil_dosen_yang_terisi_tidak_ditimpa():
    p = _pengguna("dosen")
    d = ProfilDosen(pengguna_id=p.id, jenis_identitas="nidn", nomor_identitas="0099999999", bidang_ilmu="Fisika")
    terisi = dokumen.terapkan_ke_profil(
        _Sesi(d), p, {"nomor_identitas": "0012345678", "jenis_identitas": "nidn", "bidang_ilmu": "Kimia", "ipk": 3.5}
    )
    assert (d.nomor_identitas, d.bidang_ilmu, float(d.ipk_terakhir)) == ("0099999999", "Fisika", 3.5)
    assert terisi == ["ipk_terakhir"]
