"""Rekomendasi untuk dosen: profil akademik dipakai mesin kelayakan dan kemiripan."""

import uuid
from datetime import date

import pytest
from pydantic import ValidationError

from app.models import ProfilDosen
from app.rekomendasi.kelayakan import (
    BELUM,
    GAGAL,
    MEMENUHI,
    OK,
    TIDAK_DIKETAHUI,
    TOLERAN,
    ProfilKelayakan,
    nilai_kelayakan,
    periksa_syarat,
)
from app.rekomendasi.mesin import MasukanBeasiswa, susun
from app.schemas.dosen import ProfilDosenIn
from app.services.rekomendasi import _jenjang_tuju_dosen

HARI = date(2026, 12, 19)


def dosen(**kw) -> ProfilKelayakan:
    dasar = {
        "jenjang": "S2",
        "jenjang_tuju": ["S3"],
        "ipk": 3.7,
        "tanggal_lahir": date(1990, 5, 17),
        "peran": "dosen",
        "status_kepegawaian": "tetap_non_pns",
        "tahun_mulai_mengabdi": 2018,
    }
    dasar.update(kw)
    return ProfilKelayakan(**dasar)


def _lainnya(teks: str, p: ProfilKelayakan):
    return periksa_syarat("lainnya", {"teks": teks}, p, HARI)


def test_program_untuk_dosen_tetap_dinilai_dari_status_kepegawaian():
    teks = "Dosen tetap pada perguruan tinggi di bawah Kemendiktisaintek"
    assert _lainnya(teks, dosen()).status == OK
    assert _lainnya(teks, dosen(status_kepegawaian="pppk")).status == OK
    assert _lainnya(teks, dosen(status_kepegawaian="tidak_tetap")).status == GAGAL
    assert _lainnya(teks, dosen(status_kepegawaian=None)).status == TIDAK_DIKETAHUI


def test_program_untuk_dosen_tanpa_kata_tetap_cukup_berperan_dosen():
    assert _lainnya("Khusus mahasiswa kelompok tertentu pada nama program: Beasiswa Dosen", dosen()).status == OK


def test_masa_kerja_minimum():
    teks = "Dosen dengan masa kerja minimal 2 tahun"
    assert _lainnya(teks, dosen(tahun_mulai_mengabdi=2018)).status == OK
    gagal = _lainnya(teks, dosen(tahun_mulai_mengabdi=2026))
    assert gagal.status == GAGAL and "2 tahun" in gagal.kekurangan
    assert _lainnya(teks, dosen(tahun_mulai_mengabdi=None)).status == TIDAK_DIKETAHUI


def test_program_calon_mahasiswa_baru_tidak_cocok_untuk_dosen():
    h = _lainnya("Lulusan SMA sederajat tahun ini", dosen())
    assert h.status == TOLERAN and h.nilai <= 0.2


def test_semester_dan_penghasilan_orang_tua_tidak_berlaku_bagi_dosen():
    assert periksa_syarat("semester_minimum", {"nilai": 3}, dosen(), HARI) is None
    assert periksa_syarat("penghasilan_maksimum", {"nilai": 4_000_000}, dosen(), HARI) is None


def test_profil_mahasiswa_tetap_seperti_semula():
    mhs = ProfilKelayakan(jenjang="S1", semester=5, ipk=3.5)
    h = _lainnya("Dosen tetap pada perguruan tinggi", mhs)
    assert h.status == TOLERAN and h.nilai == pytest.approx(0.3)


def test_dosen_s2_menuju_s3_memenuhi_beasiswa_doktor():
    syarat = [
        ("jenjang", {"nilai": ["S3"]}),
        ("usia_maksimum", {"nilai": 40}),
        ("ipk_minimum", {"nilai": 3.25}),
        ("lainnya", {"teks": "Dosen tetap"}),
    ]
    h = nilai_kelayakan(syarat, dosen(), HARI)
    assert h.kategori == MEMENUHI
    tua = nilai_kelayakan(syarat, dosen(tanggal_lahir=date(1980, 1, 1)), HARI)
    assert tua.kategori == BELUM and any("usia" in c.lower() for c in tua.catatan_kekurangan)


def test_tujuan_studi_mendahulukan_wilayah_yang_dipilih():
    def b(nama: str, negara: str | None) -> MasukanBeasiswa:
        return MasukanBeasiswa(uuid.uuid4(), nama, "Penyelenggara", None, date(2027, 3, 1), [], negara)

    dalam = b("Beasiswa Doktor Dalam Negeri", "Indonesia")
    luar = b("Beasiswa Doktor Luar Negeri", "Jepang")
    hasil = susun(dosen(tujuan_studi="luar_negeri"), None, None, [dalam, luar], HARI)
    assert [h.beasiswa_id for h in hasil] == [luar.id, dalam.id]
    catatan = {h.beasiswa_id: h.catatan_kekurangan for h in hasil}
    assert any("luar negeri" in c for c in catatan[dalam.id])
    assert not any("tujuan studi" in c for c in catatan[luar.id])
    keduanya = susun(dosen(tujuan_studi="keduanya"), None, None, [dalam, luar], HARI)
    assert all(not any("tujuan studi" in c for c in h.catatan_kekurangan) for h in keduanya)


PROFIL = {"jenis_identitas": "nidn", "nomor_identitas": "0012345678"}


def test_skema_negara_tujuan_dibakukan_dan_dibatasi():
    p = ProfilDosenIn(**PROFIL, negara_tujuan=["Japan", "Jepang", "Belanda"], skor_bahasa={"TOEFL ": 550})
    assert p.negara_tujuan == ["Jepang", "Belanda"]
    assert p.skor_bahasa == {"toefl": 550}
    with pytest.raises(ValidationError):
        ProfilDosenIn(**PROFIL, negara_tujuan=["Negeri Antah Berantah"])
    with pytest.raises(ValidationError):
        ProfilDosenIn(**PROFIL, negara_tujuan=["Jepang", "Belanda", "Jerman", "Inggris", "Australia", "Kanada"])


def test_skema_tahun_mengabdi_dan_status():
    with pytest.raises(ValidationError):
        ProfilDosenIn(**PROFIL, tahun_mulai_mengabdi=date.today().year + 1)
    with pytest.raises(ValidationError):
        ProfilDosenIn(**PROFIL, status_kepegawaian="honorer")
    assert ProfilDosenIn(**PROFIL, status_kepegawaian="pppk", ipk_terakhir="3.70").ipk_terakhir is not None


def test_jenjang_dosen_adalah_jenjang_berikutnya():
    assert _jenjang_tuju_dosen(ProfilDosen(jenjang_target="S3", pendidikan_terakhir="S2")) == ["S3"]
    assert _jenjang_tuju_dosen(ProfilDosen(jenjang_target="pascadoktoral", pendidikan_terakhir="S3")) == ["S3"]
    assert _jenjang_tuju_dosen(ProfilDosen(pendidikan_terakhir="S2")) == ["S3"]
    assert _jenjang_tuju_dosen(ProfilDosen(pendidikan_terakhir="s1")) == ["S2"]
    assert _jenjang_tuju_dosen(ProfilDosen()) == []


def test_beasiswa_jenjang_yang_sudah_ditamatkan_tidak_berlaku_bagi_dosen():
    # profil dosen tanpa jenjang saat ini: beasiswa S2 tidak berlaku bagi dosen yang menuju S3
    h = periksa_syarat("jenjang", {"nilai": ["S2"]}, dosen(jenjang=None), HARI)
    assert h.status == GAGAL
