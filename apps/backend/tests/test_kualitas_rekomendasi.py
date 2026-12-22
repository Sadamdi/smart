"""Kualitas lima teratas dari uji tiga profil pada commit 33da825: konferensi dan program pelajar, program ganda lintas
bahasa, syarat dosen perguruan tinggi vokasi, dan alasan jenjang mengikuti target dosen."""

import uuid
from datetime import date

from app.rekomendasi.kelayakan import MEMENUHI, OK, TIDAK_DIKETAHUI, ProfilKelayakan, nilai_kelayakan, periksa_syarat
from app.rekomendasi.mesin import MasukanBeasiswa, susun
from app.services.rekomendasi import _BUKAN_KULIAH, _turunan

HARI = date(2026, 12, 22)


def dosen(**kw) -> ProfilKelayakan:
    dasar = {"jenjang": "S2", "jenjang_tuju": ["S3"], "peran": "dosen", "status_kepegawaian": "tetap_pns"}
    return ProfilKelayakan(**{**dasar, **kw})


def test_konferensi_dan_program_pelajar_bukan_beasiswa_studi_lanjut():
    for nama in ["Global Change Summit 2027 in Germany", "International Conference on AI", "Program Indonesia Pintar"]:
        assert _BUKAN_KULIAH.search(nama.lower()), nama
    for nama in ["KIP Kuliah Jalur SNBP", "Beasiswa Unggulan", "LPDP Doctoral"]:
        assert not _BUKAN_KULIAH.search(nama.lower()), nama


def test_program_ganda_lintas_bahasa_tampil_sekali():
    syarat = [("kewarganegaraan", {"nilai": "Indonesia"}), ("ipk_minimum", {"nilai": 3.0}), ("jenjang", {"nilai": ["S3"]})]

    def b(nama, tautan):
        return MasukanBeasiswa(uuid.uuid4(), nama, None, None, None, syarat, None, tautan)

    daftar = [
        b("Türkiye Bursları Research Program", "https://www.turkiyeburslari.gov.tr/research"),
        b("Türkiye Scholarships: Research", "https://turkiyeburslari.gov.tr/en"),
        b("Türkiye Scholarships: Graduate", "https://turkiyeburslari.gov.tr/en"),
    ]
    p = ProfilKelayakan(jenjang="S2", ipk=3.5, kewarganegaraan="Indonesia", jenjang_tuju=["S3"])
    hasil = susun(p, None, None, daftar, HARI)
    nama = {x.id: x.nama for x in daftar}
    tampil = [nama[h.beasiswa_id] for h in hasil]
    assert sum("Research" in n for n in tampil) == 1
    assert "Türkiye Scholarships: Graduate" in tampil


def test_program_dosen_vokasi_hanya_terpenuhi_untuk_kampus_vokasi():
    nama = "Beasiswa Pendidikan Dosen Perguruan Tinggi Vokasi"
    turunan = _turunan(nama, None, [])
    assert turunan, "nama program dosen menghasilkan syarat turunan"
    teks = turunan[0][1]
    umum = periksa_syarat("lainnya", teks, dosen(kampus="Universitas Islam Negeri Maulana Malik Ibrahim Malang"), HARI)
    assert umum.status == TIDAK_DIKETAHUI and "vokasi" in umum.kekurangan
    assert periksa_syarat("lainnya", teks, dosen(), HARI).status == TIDAK_DIKETAHUI
    poltek = periksa_syarat("lainnya", teks, dosen(kampus="Politeknik Negeri Malang"), HARI)
    assert poltek.status == OK


def test_alasan_jenjang_mengikuti_target_dosen():
    h = periksa_syarat("jenjang", {"nilai": ["S2", "S3"]}, dosen(), HARI)
    assert h.status == OK and h.alasan == "Jenjang tujuan S3 sesuai"
    sejenjang = periksa_syarat("jenjang", {"nilai": ["S2"]}, dosen(), HARI)
    assert sejenjang.status == OK and "pendidikan terakhir" in sejenjang.alasan


def test_program_sesuai_target_didahulukan_bagi_dosen():
    syarat_s2 = [("kewarganegaraan", {"nilai": "Indonesia"}), ("jenjang", {"nilai": ["S2"]})]
    syarat_s3 = [("kewarganegaraan", {"nilai": "Indonesia"}), ("jenjang", {"nilai": ["S3"]})]
    s2 = MasukanBeasiswa(uuid.uuid4(), "Program Magister A", None, None, None, syarat_s2)
    s3 = MasukanBeasiswa(uuid.uuid4(), "Program Doktor B", None, None, None, syarat_s3)
    hasil = susun(dosen(kewarganegaraan="Indonesia"), None, None, [s2, s3], HARI)
    assert [h.beasiswa_id for h in hasil] == [s3.id, s2.id]
    assert all(h.kategori == MEMENUHI for h in hasil)  # sejenjang tetap boleh diambil
    assert any("target Anda S3" in c for c in hasil[1].catatan_kekurangan)
    assert nilai_kelayakan(syarat_s2, dosen(kewarganegaraan="Indonesia"), HARI).kategori == MEMENUHI
