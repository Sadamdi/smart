"""Uji penyaring sasaran program: khusus warga negara atau kelompok lain ditolak saat masuk dan saat validasi, nama generik
tidak disimpan, dan program yang terbuka untuk WNI (internasional, negara berkembang, ASEAN, program Indonesia untuk
kelompok tertentu) tetap masuk. Laporan pemeriksa 22 Desember 2026: COLFUTURO, FUNED, Aboriginal dan Torres Strait
Islander, dan "research scholarship"."""

import json
from datetime import date
from types import SimpleNamespace

import pytest

from app.core.config import Settings
from app.models import Sumber
from app.rekomendasi.ganda import IndeksGanda, ciri, sama_program
from app.rekomendasi.kelayakan import GAGAL, OK, TOLERAN, ProfilKelayakan, periksa_syarat
from app.rekomendasi.sasaran import alasan_bukan_wni, nama_dengan_penyelenggara, nama_generik, penyelenggara_tertulis
from app.services import laman, llm, pemantau_ai

HARI = date(2026, 12, 22)
S = Settings(ai_base_url="http://x", ai_api_key="k", ai_model="auto")


@pytest.mark.parametrize(
    "nama",
    [
        "COLFUTURO scholarship for Colombian master's students",
        "FUNED Scholarship for Mexican students",
        "Aboriginal and Torres Strait Islander Research Scholarship",
        "Indigenous Australian Postgraduate Award",
        "Māori and Pasifika Doctoral Scholarship",
        "UK and EU students Global Scholarship",
        "Scholarship for US citizens",
        "Home Fee Scholarship for home students",
        "Mastercard Foundation Scholars Program for young Africans",
        "First Nations Graduate Award",
        "Vice-Chancellor Scholarship for Indian students",
        "Canada Graduate Research Scholarships for Canadian citizens and permanent residents",
        "Postgraduate Research Scholarship for UK nationals only",
        "King Abdullah Scholarship Program for Saudi students",
        "American Indian College Fund Scholarship",
        "Adelaide Research Scholarship for domestic students",
    ],
)
def test_program_khusus_warga_atau_kelompok_lain(nama):
    assert alasan_bukan_wni(nama)


@pytest.mark.parametrize(
    "nama",
    [
        "Chinese Government Scholarship",
        "Japanese Studies Fellowship",
        "Korean Government Scholarship Program",
        "Swiss Government Excellence Scholarships",
        "Australia Awards Indonesia",
        "Stipendium Hungaricum for international students",
        "Scholarship for students from developing countries",
        "ASEAN Undergraduate Scholarship",
        "Asian Future Leaders Scholarship",
        "Erasmus Mundus for European and non-European students",
        "Beasiswa Afirmasi Papua dan 3T",
        "Beasiswa Penyandang Disabilitas",
        "Beasiswa Santri Jawa Tengah",
        "American University of Sharjah Merit Scholarship",
        "Indigenous Knowledge Research Award",
        "Scholarship for Indonesian students",
        # Laporan pemeriksa kedua (22 Desember 2026): kebangsaan yang merujuk bahasa, bidang, atau pemerintah penyelenggara.
        "Chinese Government Scholarship for Chinese Language Students",
        "Scholarship for Japanese Language Students",
        "Taiwan Scholarship for Chinese Language Students",
        "Japanese Studies Students Scholarship",
        "MEXT Japanese Government Research Students",
        "Turkish Government Scholarship Applicants",
        "British Chevening Scholars",
        "Arabic Language Scholarship for Non-Arab Students",
        # Kata sifat tunggal dan pengecualian.
        "Estonian National Scholarships (Harno)",
        "Slovak National Scholarship Programme",
        "Chinese Graduate School Scholarship",
        "Korean Student Scholarship",
        "Fellowship for women who are not U.S. citizens",
        "Russian Language Students Scholarship",
        "Latin American Studies Graduate Fellowship",
        "English Language Teaching Students Grant",
        "Global Korea Scholarship for Korean War veterans' descendants",
    ],
)
def test_program_terbuka_untuk_wni_tidak_ditolak(nama):
    assert alasan_bukan_wni(nama) is None


def test_nama_generik():
    for nama in ("research scholarship", "PhD Scholarships", "International Merit Scholarship", "Tuition Fee Waiver",
                 "Graduate Research Scholarship 2027", "Beasiswa Prestasi"):  # fmt: skip
        assert nama_generik(nama), nama
    for nama in ("Adelaide Research Scholarship", "Clarendon Fund", "Beasiswa Unggulan", "Beasiswa KIP Kuliah",
                 "Ebrahim Scholarship", "Chevening Scholarships"):  # fmt: skip
        assert not nama_generik(nama), nama


@pytest.mark.parametrize(
    "nama",
    ["燕京奖学金", "中国政府奖学金", "国費外国人留学生", "정부초청장학금", "Стипендия Правительства России",
     "منحة الملك عبدالله", "Υποτροφίες ΙΚΥ", "Chinese Government Scholarship 中国政府奖学金"],
)  # fmt: skip
def test_nama_beraksara_non_latin_tidak_dianggap_generik(nama):
    """Laporan pemeriksa 22 Desember 2026: 燕京奖学金 (Yenching) dinilai generik karena tidak memuat kata Latin."""
    assert not nama_generik(nama)
    assert alasan_bukan_wni(nama) is None


def test_huruf_latin_beraksen_tetap_diperiksa_generik():
    assert nama_generik("Beca de Investigación")
    assert nama_generik("Ｒｅｓｅａｒｃｈ Scholarship")  # huruf Latin lebar penuh tetap Latin
    assert not nama_generik("Türkiye Bursları")


def test_nama_non_latin_dikenali_sama_dan_tidak_tercampur():
    assert ciri("燕京奖学金").kata == {"燕京奖学金"}
    assert ciri("Chinese Government Scholarship 中国政府奖学金").kata == {"chinese", "government"}
    domain = {"tautan_a": "https://pku.edu.cn/a", "tautan_b": "https://pku.edu.cn/b"}
    assert sama_program("燕京奖学金", "燕京奖学金", **domain)
    assert sama_program("燕京奖学金", "燕京奖学金", "北京大学", "北京大学")
    assert not sama_program("燕京奖学金", "燕京奖学金", "北京大学", "清华大学")
    assert not sama_program("燕京奖学金", "中国政府奖学金", **domain)
    assert sama_program("Chinese Government Scholarship 中国政府奖学金", "Chinese Government Scholarship")
    indeks = IndeksGanda()
    indeks.tambah("a", "燕京奖学金", tautan="https://pku.edu.cn/a")
    assert indeks.cari("燕京奖学金", tautan="https://pku.edu.cn/c") == "a"
    assert indeks.cari("中国政府奖学金", tautan="https://pku.edu.cn/c") is None


def test_syarat_kawasan_mencakup_indonesia():
    wni = ProfilKelayakan(kewarganegaraan="Indonesia")
    assert periksa_syarat("kewarganegaraan", {"nilai": ["ASEAN"]}, wni, HARI).status == OK
    assert periksa_syarat("kewarganegaraan", {"nilai": "Southeast Asia"}, wni, HARI).status == OK
    assert periksa_syarat("kewarganegaraan", {"nilai": ["Kolombia"]}, wni, HARI).status == GAGAL
    assert periksa_syarat("kewarganegaraan", {"nilai": ["South Asia"]}, wni, HARI).status == GAGAL
    negara_berkembang = {"nilai": ["Warga negara berkembang"]}
    assert periksa_syarat("kewarganegaraan", negara_berkembang, wni, HARI).status == TOLERAN


class SesiPalsu:
    def __init__(self):
        self.ditambah = []

    def scalar(self, *_a, **_k):
        return None

    def add(self, obj):
        self.ditambah.append(obj)

    def flush(self):
        pass


def test_pemantau_tidak_menyimpan_program_bukan_wni_dan_nama_generik(monkeypatch):
    laman_daftar = (
        "COLFUTURO scholarship for Colombian master's students [https://aalto.fi/en/colfuturo]\n"
        "FUNED Scholarship for Mexican students [https://aalto.fi/en/funed]\n"
        "Aalto Excellence Scholarship [https://aalto.fi/en/excellence]\n"
        "Aboriginal and Torres Strait Islander Research Scholarship [https://aalto.fi/en/atsi]\n"
        "Research Scholarship [https://aalto.fi/en/research]\n"
        "Aalto University Scholarship for ASEAN students [https://aalto.fi/en/asean]\n"
    )
    monkeypatch.setattr(laman, "ambil_teks", lambda url, klien=None, maks=0: laman_daftar)
    s = Sumber(nama="Aalto", url="https://aalto.fi/en/scholarships", jenis="pantau_otomatis", negara="Finlandia")
    sesi = SesiPalsu()
    r = pemantau_ai.pantau_sumber(sesi, S, s, HARI, indeks=IndeksGanda())
    # "Research Scholarship" punya laman sendiri: disimpan dan dilengkapi nama penyelenggara saat validasi
    assert (r["ditemukan"], r["baru"], r["bukan_wni"], r["generik_ditunda"]) == (6, 3, 3, 1)
    assert len(sesi.ditambah) == 3


def _beasiswa(nama="Program Beasiswa Contoh"):
    return SimpleNamespace(id="b1", nama=nama, tautan_resmi="https://contoh.org/program", status="menunggu_validasi",
                           alasan_ditandai=None, penyelenggara=None, negara=None, manfaat=None, jenjang=None,
                           tenggat=None, sumber_id=None)  # fmt: skip


def _validasi(monkeypatch, jawaban: dict, teks: str, nama: str = "Program Beasiswa Contoh") -> SimpleNamespace:
    monkeypatch.setattr(llm, "tanya", lambda *a, **k: json.dumps({"ini_beasiswa": True, "manfaat": "Biaya penuh",
                                                                   **jawaban}))  # fmt: skip
    monkeypatch.setattr(pemantau_ai, "_simpan_syarat", lambda *a, **k: None)
    b = _beasiswa(nama)
    pemantau_ai.validasi_beasiswa(None, S, b, HARI, teks=teks)
    return b


def test_validasi_menolak_bila_laman_membatasi_kewarganegaraan_lain(monkeypatch):
    teks = "Program Beasiswa Contoh. Applicants must be Colombian citizens holding a bachelor degree. " * 3
    b = _validasi(monkeypatch, {"terbuka_untuk_wni": False, "kutipan_kewarganegaraan": "must be Colombian citizens"}, teks)
    assert b.status == "ditolak" and "Tidak terbuka untuk WNI" in b.alasan_ditandai


def test_validasi_menolak_dari_syarat_kewarganegaraan_terukur(monkeypatch):
    teks = "Program Beasiswa Contoh hanya untuk warga negara Meksiko yang diterima di program magister. " * 3
    syarat = [{"jenis": "kewarganegaraan", "nilai": ["Meksiko"], "kutipan": "hanya untuk warga negara Meksiko"}]
    b = _validasi(monkeypatch, {"persyaratan": syarat}, teks)
    assert b.status == "ditolak" and "Meksiko" in b.alasan_ditandai


def test_validasi_menolak_nama_resmi_kelompok_lain(monkeypatch):
    teks = "Aboriginal and Torres Strait Islander Research Scholarship untuk riset doktoral. " * 3
    b = _validasi(monkeypatch, {}, teks, nama="Aboriginal and Torres Strait Islander Research Scholarship")
    assert b.status == "ditolak"


@pytest.mark.parametrize(
    ("jawaban", "teks"),
    [
        ({"terbuka_untuk_wni": True, "kutipan_kewarganegaraan": "open to all nationalities"},
         "Program Beasiswa Contoh is open to all nationalities. "),
        ({"terbuka_untuk_wni": False, "kutipan_kewarganegaraan": "citizens of ASEAN member states"},
         "Program Beasiswa Contoh for citizens of ASEAN member states. "),
        ({"terbuka_untuk_wni": False, "kutipan_kewarganegaraan": "tidak ada di laman"},
         "Program Beasiswa Contoh untuk mahasiswa magister. "),
        ({"persyaratan": [{"jenis": "kewarganegaraan", "nilai": ["citizens of eligible developing countries"],
                           "kutipan": "citizens of eligible developing countries"}]},
         "Program Beasiswa Contoh for citizens of eligible developing countries. "),
        ({"persyaratan": [{"jenis": "kewarganegaraan", "nilai": ["ASEAN"], "kutipan": "nationals of ASEAN"}]},
         "Program Beasiswa Contoh for nationals of ASEAN countries. "),
    ],
)  # fmt: skip
def test_validasi_tidak_menolak_program_yang_terbuka_atau_tidak_pasti(monkeypatch, jawaban, teks):
    b = _validasi(monkeypatch, jawaban, teks * 3)
    assert b.status == "terbit"


def _baris(nama, status="terbit", alasan=None, divalidasi=HARI, negara=None):
    return SimpleNamespace(nama=nama, status=status, alasan_ditandai=alasan, divalidasi_ai_pada=divalidasi,
                           negara=negara)  # fmt: skip


def test_skrip_saring_sasaran_memakai_aturan_yang_sama():
    from scripts.saring_sasaran import ALASAN_GENERIK_LAMA, alasan_tolak, tindakan

    assert alasan_tolak("FUNED Scholarship for Mexican students", None).startswith("Tidak terbuka untuk WNI")
    assert alasan_tolak("Aalto Excellence Scholarship", None) is None
    assert tindakan(_baris("FUNED Scholarship for Mexican students"))[0] == "tolak"
    # nama umum yang sudah terbit atau sudah divalidasi: divalidasi ulang agar dilengkapi penyelenggara dari laman
    assert tindakan(_baris("research scholarship"))[0] == "validasi_ulang"
    assert tindakan(_baris("Excellence Scholarship", "menunggu_validasi", "Validasi AI: ..."))[0] == "validasi_ulang"
    # belum diproses AI atau nama sementara peta situs: validasi berikutnya sudah menanganinya
    assert tindakan(_baris("Research Scholarship", "menunggu_validasi", "Hasil pemantauan", None)) is None
    assert tindakan(_baris("Research Scholarship", "menunggu_validasi", pemantau_ai.ALASAN_SITEMAP)) is None
    # ditolak versi skrip sebelumnya karena nama umum: dipulihkan untuk divalidasi ulang, yang lain dibiarkan
    assert tindakan(_baris("Excellence Scholarship", "ditolak", ALASAN_GENERIK_LAMA))[0] == "validasi_ulang"
    assert tindakan(_baris("Excellence Scholarship", "ditolak", "Program yang sama sudah terbit (x).")) is None
    assert tindakan(_baris("Aalto Excellence Scholarship")) is None
    assert tindakan(_baris("燕京奖学金")) is None


def test_nama_generik_dilengkapi_nama_penyelenggara():
    assert nama_dengan_penyelenggara("Excellence Scholarship", "Aalto University") == (
        "Aalto University Excellence Scholarship"
    )
    assert nama_dengan_penyelenggara("Beasiswa Prestasi", "Universitas Diponegoro") == (
        "Beasiswa Prestasi Universitas Diponegoro"
    )
    assert nama_dengan_penyelenggara("Research Scholarship", "The University of Adelaide, Graduate Centre") == (
        "University of Adelaide Research Scholarship"
    )
    assert nama_dengan_penyelenggara("Research Scholarship", None) is None
    assert nama_dengan_penyelenggara("Research Scholarship", "Graduate School") is None  # tetap generik
    # nama sudah memuat penyelenggara: tidak diulang
    assert nama_dengan_penyelenggara("Adelaide Research Scholarship", "Adelaide") == "Adelaide Research Scholarship"


def test_penyelenggara_hanya_dipakai_bila_tertulis_di_laman():
    assert penyelenggara_tertulis("The University of Adelaide", "Scholarships at the University of Adelaide") == (
        "University of Adelaide"
    )
    assert penyelenggara_tertulis("Universitas Diponegoro", "Beasiswa UNIVERSITAS  DIPONEGORO") == "Universitas Diponegoro"
    assert penyelenggara_tertulis("Universität Wien", "Stipendien der Universitat Wien") == "Universität Wien"
    assert penyelenggara_tertulis("Aalto University", "Scholarships for international students") is None
    assert penyelenggara_tertulis(None, "Aalto University") is None


class SesiTersimpan(SesiPalsu):
    """Sesi palsu yang mengenali sidik temuan yang sudah tersimpan, seperti pemeriksaan sidik di basis data."""

    def scalar(self, stmt, *_a, **_k):
        teks = str(stmt.compile(compile_kwargs={"literal_binds": True}))
        return next((b.id or "ada" for b in self.ditambah if b.sidik_isi and b.sidik_isi in teks), None)


def test_pemantau_melengkapi_nama_generik_dan_tidak_menggandakan_saat_dipantau_ulang(monkeypatch):
    teks = (
        "Aalto University scholarships for international students. "
        "Excellence Scholarship [https://aalto.fi/en/excellence] "
        "Tuition Fee Waiver [https://aalto.fi/en/waiver] Research Scholarship "
        "Aalto Doctoral Programme Grant [https://aalto.fi/en/doctoral]" + " isi laman" * 20
    )
    item = [
        {"nama": "Excellence Scholarship", "tautan": "https://aalto.fi/en/excellence", "penyelenggara": "Aalto University"},
        {"nama": "Tuition Fee Waiver", "tautan": "https://aalto.fi/en/waiver"},
        {"nama": "Research Scholarship", "penyelenggara": "Helsinki Institute"},  # tidak tertulis, tanpa laman sendiri
        {"nama": "Aalto Doctoral Programme Grant", "tautan": "https://aalto.fi/en/doctoral"},
    ]
    monkeypatch.setattr(laman, "ambil_teks", lambda url, klien=None, maks=0: teks)
    monkeypatch.setattr(pemantau_ai, "ekstrak_aturan", lambda teks, url: [dict(x) for x in item])
    s = Sumber(nama="Aalto", url="https://aalto.fi/en/scholarships", jenis="pantau_otomatis", negara="Finlandia")
    sesi, indeks = SesiTersimpan(), IndeksGanda()
    r = pemantau_ai.pantau_sumber(sesi, S, s, HARI, indeks=indeks)
    assert (r["baru"], r["diberi_penyelenggara"], r["generik_ditunda"], r["generik"]) == (3, 1, 1, 1)
    assert sorted(b.nama for b in sesi.ditambah) == [
        "Aalto Doctoral Programme Grant",
        "Aalto University Excellence Scholarship",
        "Tuition Fee Waiver",
    ]
    # pemantauan berikutnya, kali ini penyelenggara tidak terbaca: sidik nama asli tetap mengenali temuan yang sama
    item[0].pop("penyelenggara")
    r = pemantau_ai.pantau_sumber(sesi, S, s, HARI, indeks=indeks)
    assert r["baru"] == 0 and len(sesi.ditambah) == 3
    # sumber lain menulis nama lengkapnya: dikenali sebagai program yang sama
    assert indeks.cari("Aalto University Excellence Scholarship", tautan="https://studyinfinland.fi/x") is not None


@pytest.mark.parametrize(
    ("jawaban", "teks", "nama_akhir", "status"),
    [
        ({"penyelenggara": "The University of Adelaide"}, "Research Scholarship at the University of Adelaide is open to all international students.",
         "University of Adelaide Research Scholarship", "terbit"),
        ({"penyelenggara": "University of Melbourne"}, "Research Scholarship for international students.",
         "Research Scholarship", "ditolak"),
        ({}, "Research Scholarship for international students.", "Research Scholarship", "ditolak"),
    ],
)  # fmt: skip
def test_validasi_melengkapi_atau_menolak_nama_generik(monkeypatch, jawaban, teks, nama_akhir, status):
    b = _validasi(monkeypatch, jawaban, teks + " Biaya penuh." * 10, nama="Research Scholarship")
    assert b.nama == nama_akhir
    assert b.status == status
    if status == "ditolak":
        assert b.alasan_ditandai == pemantau_ai.ALASAN_GENERIK_VALIDASI


def test_domestic_students_di_penyelenggara_indonesia_tidak_ditolak():
    assert alasan_bukan_wni("Domestic Student Scholarship", "Indonesia") is None
    assert alasan_bukan_wni("Domestic Student Scholarship", "Australia")
    assert alasan_bukan_wni("Scholarship for Mexican students", "Indonesia")  # kebangsaan lain tetap ditolak


def test_nama_sumber_terdaftar_tidak_ada_yang_ditolak():
    """Semua sumber dipilih karena terbuka untuk WNI, jadi namanya tidak boleh terkena aturan sasaran."""
    from scripts.seed_sumber import semua_sumber

    ditolak = [n for n, _u, _j, negara, _jd, _a in semua_sumber() if alasan_bukan_wni(n, negara)]
    assert not ditolak
