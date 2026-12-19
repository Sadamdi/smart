"""Perbaikan dari laporan pemeriksaan 19 Desember 2026: program ganda, program kelompok khusus, jenjang pascadoktoral,
alasan berulang, dan beasiswa dengan syarat terbaca sedikit yang mengungguli beasiswa bersyarat lengkap."""

import uuid
from datetime import date

from app.rekomendasi.kelayakan import (
    GAGAL,
    HAMPIR,
    MEMENUHI,
    OK,
    TOLERAN,
    ProfilKelayakan,
    dengan_jenjang_beasiswa,
    nilai_kelayakan,
    periksa_syarat,
    program_pascadoktoral,
)
from app.rekomendasi.mesin import MasukanBeasiswa, kepercayaan, kunci_nama, susun
from app.services.rekomendasi import _turunan

HARI = date(2026, 12, 19)


def mahasiswa(**kw) -> ProfilKelayakan:
    dasar = {"jenjang": "S1", "semester": 5, "ipk": 3.6, "jenis_kampus": "negeri", "kewarganegaraan": "Indonesia"}
    return ProfilKelayakan(**{**dasar, **kw})


def beasiswa(nama: str, syarat, manfaat: str | None = None) -> MasukanBeasiswa:
    return MasukanBeasiswa(uuid.uuid4(), nama, None, manfaat, None, syarat)


LENGKAP = [
    ("ipk_minimum", {"nilai": 3.0}),
    ("jenjang", {"nilai": ["S1"]}),
    ("kewarganegaraan", {"nilai": "Indonesia"}),
    ("jenis_kampus", {"nilai": "negeri"}),
]


def test_program_ganda_hanya_tampil_sekali():
    daftar = [
        beasiswa("AWS AI Academy", LENGKAP),
        beasiswa("AWS AI Academy 2026", LENGKAP),
        beasiswa("Beasiswa AWS AI Academy", LENGKAP),
        beasiswa("Beasiswa Unggulan", LENGKAP),
    ]
    hasil = susun(mahasiswa(), ["teknologi"], "Teknik Informatika", daftar, HARI)
    nama = {b.id: b.nama for b in daftar}
    tampil = [nama[h.beasiswa_id] for h in hasil]
    assert sum("AWS" in n for n in tampil) == 1
    assert "Beasiswa Unggulan" in tampil


def test_jenjang_berbeda_tidak_dianggap_ganda():
    assert kunci_nama("LPDP Master Scholarship 2026") != kunci_nama("LPDP Doctoral Scholarship 2026")
    daftar = [beasiswa("Chevening Master Programme in UK", LENGKAP), beasiswa("Chevening Doctoral Programme in UK", LENGKAP)]
    assert len(susun(mahasiswa(jenjang_tuju=["S2", "S3"]), None, None, daftar, HARI)) == 2


def test_syarat_sedikit_tidak_mengungguli_syarat_lengkap():
    assert kepercayaan(1) < kepercayaan(2) < kepercayaan(3) == kepercayaan(5) == 1.0
    tipis = beasiswa("Program Satu Syarat", [("kewarganegaraan", {"nilai": "Indonesia"})])
    lengkap = beasiswa("Program Syarat Lengkap", LENGKAP)
    hasil = susun(mahasiswa(), None, None, [tipis, lengkap], HARI)
    assert [h.beasiswa_id for h in hasil] == [lengkap.id, tipis.id]
    assert all(h.kategori == MEMENUHI for h in hasil)


def test_program_kelompok_khusus_tidak_lagi_memenuhi():
    syarat = [("kewarganegaraan", {"nilai": "Indonesia"})]
    for nama, manfaat in [
        ("PAUSE Programme", "Dukungan bagi ilmuwan dalam pengasingan"),
        ("World Press Institute Fellowship", "Fellowship for journalists"),
    ]:
        turunan = _turunan(nama, None, syarat, manfaat)
        assert any(str(b["teks"]).startswith("Ditujukan bagi kelompok khusus") for j, b in turunan if j == "lainnya")
        k = nilai_kelayakan(syarat + turunan, mahasiswa(), HARI)
        assert k.kategori == HAMPIR
        assert any("kelompok khusus" in c for c in k.catatan_kekurangan)
    assert _turunan("Beasiswa Unggulan Kemendikbud", None, syarat, "Biaya kuliah penuh") == []


def test_postdoc_berjenjang_pascadoktoral():
    assert program_pascadoktoral("Banting Postdoctoral Fellowships")
    assert program_pascadoktoral("Program Pascadoktoral BRIN")
    assert not program_pascadoktoral("Beasiswa Doktoral Dosen Vokasi")
    syarat = dengan_jenjang_beasiswa([("jenjang", {"nilai": ["S2"]})], ["S2"], "Banting Postdoctoral Fellowships")
    assert syarat == [("jenjang", {"nilai": ["pascadoktoral"]})]
    dosen_s2 = ProfilKelayakan(jenjang="S2", jenjang_tuju=["S3"], peran="dosen")
    assert periksa_syarat("jenjang", {"nilai": ["pascadoktoral"]}, dosen_s2, HARI).status == GAGAL
    doktor = ProfilKelayakan(jenjang="S3", peran="dosen")
    assert periksa_syarat("jenjang", {"nilai": ["pascadoktoral"]}, doktor, HARI).status == OK
    menuju = ProfilKelayakan(jenjang="S2", jenjang_tuju=["pascadoktoral"], peran="dosen")
    assert periksa_syarat("jenjang", {"nilai": ["pascadoktoral"]}, menuju, HARI).status == OK


def test_alasan_tidak_berulang():
    dosen = ProfilKelayakan(jenjang="S2", jenjang_tuju=["S3"], peran="dosen", status_kepegawaian="tetap_pns")
    syarat = [
        ("lainnya", {"teks": "Dosen tetap perguruan tinggi vokasi"}),
        ("lainnya", {"teks": "Diperuntukkan bagi dosen pada perguruan tinggi vokasi"}),
        ("jenjang", {"nilai": ["S3"]}),
    ]
    k = nilai_kelayakan(syarat, dosen, HARI)
    assert k.alasan.count("Program ditujukan bagi dosen") == 1
    assert len(k.alasan) == len(set(k.alasan))


def test_toleran_kelompok_khusus_berlaku_juga_untuk_dosen():
    dosen = ProfilKelayakan(jenjang="S3", peran="dosen")
    h = periksa_syarat("lainnya", {"teks": "Ditujukan bagi kelompok khusus pada program: PAUSE"}, dosen, HARI)
    assert h.status == TOLERAN
