"""Dosen dan mahasiswa memakai Asisten, dokumen, dan ekspor yang sama; data dosen diambil dari profil akademiknya."""

import uuid
from datetime import date
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from app.core.config import Settings, get_settings
from app.models import Pengguna, ProfilDosen
from app.services import chat as layanan_chat
from app.services import dokumen as layanan_dokumen
from app.services import memori as layanan_memori
from tests.conftest import SETTINGS_UJI, daftarkan, kepala
from tests.test_integrasi_db import B, klien_db, sesi  # noqa: F401 (fixture)

_S = get_settings()
butuh_db = pytest.mark.skipif(not _S.database_url or _S.app_env == "prod", reason="butuh DATABASE_URL pengembangan atau uji")

PROFIL = {
    "jenis_identitas": "nidn",
    "nomor_identitas": "0012345678",
    "bidang_ilmu": "Informatika",
    "minat_riset": ["sistem rekomendasi"],
    "pendidikan_terakhir": "S2",
    "jenjang_target": "S3",
    "status_kepegawaian": "tetap_non_pns",
    "tanggal_lahir": "1990-05-17",
}


def _dosen(klien, email=None):
    r = klien.post(
        f"{B}/auth/register",
        json={
            "nama": "Dosen Uji",
            "email": email or f"d-{uuid.uuid4().hex[:8]}@example.ac.id",
            "kata_sandi": "kata-sandi-panjang",
            "peran": "dosen",
        },
    )
    assert r.status_code == 201, r.text
    return kepala(r.json()["data"]["token_akses"])


# ---------- ekspor ----------


def test_ekspor_dosen_memuat_profil_akademik(klien):
    h = _dosen(klien)
    assert klien.get(f"{B}/me/ekspor", headers=h).json()["data"]["profil_dosen"] is None
    klien.put(f"{B}/me/dosen", headers=h, json=PROFIL)
    d = klien.get(f"{B}/me/ekspor", headers=h).json()["data"]
    assert d["profil"]["peran"] == "dosen"
    assert d["profil_dosen"]["nomor_identitas"] == "0012345678" and d["profil_dosen"]["bidang_ilmu"] == "Informatika"


def test_ekspor_mahasiswa_tidak_berubah(klien):
    h = kepala(daftarkan(klien)["token_akses"])
    assert set(klien.get(f"{B}/me/ekspor", headers=h).json()["data"]) == {"profil"}


# ---------- prompt netral ----------


def test_prompt_menyebut_kedua_peran_dan_pembaca_dokumen_netral():
    assert "mahasiswa dan dosen" in layanan_chat.SISTEM
    assert "mahasiswa" not in layanan_dokumen.SISTEM_BACA
    assert "mahasiswa" not in layanan_memori._SISTEM_EKSTRAK


def test_profil_singkat_mahasiswa_memakai_program_studi():
    p = SimpleNamespace(peran="mahasiswa", jenjang="S1", semester=5, ipk=3.6, program_studi="Informatika", minat=None)
    assert layanan_chat.profil_singkat(None, p) == {
        "peran": "mahasiswa",
        "jenjang": "S1",
        "semester": 5,
        "ipk": 3.6,
        "program_studi": "Informatika",
    }


# ---------- Asisten ----------


@butuh_db
def test_asisten_membaca_profil_akademik_dosen_tanpa_data_pribadi(klien_db, sesi):
    h = _dosen(klien_db)
    p = sesi.get(Pengguna, uuid.UUID(klien_db.get(f"{B}/me", headers=h).json()["data"]["id"]))
    data, _, _ = layanan_chat.susun_data(sesi, p, "beasiswa doktor", date.today(), settings=SETTINGS_UJI)
    assert "peran=dosen" in data and "belum diisi" in data
    klien_db.put(f"{B}/me/dosen", headers=h, json=PROFIL)
    data, _, _ = layanan_chat.susun_data(sesi, p, "beasiswa doktor", date.today(), settings=SETTINGS_UJI)
    for isi in ("bidang_ilmu=Informatika", "sistem rekomendasi", "jenjang_target=S3", "status_kepegawaian=tetap_non_pns"):
        assert isi in data
    assert "semester=" not in data
    for pribadi in ("0012345678", "Dosen Uji", "1990-05-17"):
        assert pribadi not in data


@butuh_db
def test_saran_pertanyaan_memakai_profil_sesuai_peran(klien_db, sesi, monkeypatch):
    terkirim = {}

    def palsu(settings, sistem, pesan, **kw):
        terkirim.update(sistem=sistem, pesan=pesan)
        return "Beasiswa S3 apa yang cocok?"

    monkeypatch.setattr("app.services.llm.tersedia", lambda s: True)
    monkeypatch.setattr("app.services.llm.tanya", palsu)
    h = _dosen(klien_db)
    klien_db.put(f"{B}/me/dosen", headers=h, json=PROFIL)
    p = sesi.get(Pengguna, uuid.UUID(klien_db.get(f"{B}/me", headers=h).json()["data"]["id"]))
    assert layanan_chat.saran(sesi, p, None, SETTINGS_UJI) == ["Beasiswa S3 apa yang cocok?"]
    assert "untuk dosen pencari beasiswa" in terkirim["sistem"] and "bidang_ilmu=Informatika" in terkirim["pesan"]

    m = kepala(daftarkan(klien_db, email=f"m-{uuid.uuid4().hex[:8]}@example.com")["token_akses"])
    klien_db.put(f"{B}/me/profil", headers=m, json={"program_studi": "Biologi"})
    p = sesi.get(Pengguna, uuid.UUID(klien_db.get(f"{B}/me", headers=m).json()["data"]["id"]))
    layanan_chat.saran(sesi, p, None, SETTINGS_UJI)
    assert "untuk mahasiswa pencari beasiswa" in terkirim["sistem"] and "program_studi=Biologi" in terkirim["pesan"]


# ---------- dokumen ----------


def _unggah_cv(klien, h):
    cv = "IPK 3,80 dari 4,00\nSemester 5\nTOEFL ITP 520\n"
    r = klien.post(
        f"{B}/me/dokumen", headers=h, data={"jenis": "cv"}, files={"berkas": ("cv.txt", cv.encode(), "text/plain")}
    )
    assert r.status_code == 201, r.text
    return r.json()["data"]["id"]


@butuh_db
def test_dokumen_dosen_mengisi_profil_akademik_tanpa_menimpa(klien_db, sesi, tmp_path):
    from app.main import app

    app.dependency_overrides[get_settings] = lambda: Settings(**{**SETTINGS_UJI.model_dump(), "upload_dir": str(tmp_path)})
    h = _dosen(klien_db)
    did = _unggah_cv(klien_db, h)
    # Tanpa profil akademik belum ada tempat untuk IPK dan skor bahasa: pengguna diberi tahu langkahnya.
    t = klien_db.post(f"{B}/me/dokumen/{did}/terapkan-ke-profil", headers=h).json()["data"]
    assert "ipk_terakhir" not in t["kolom_terisi"] and "NIDN atau NUPTK" in t["catatan"]

    klien_db.put(f"{B}/me/dosen", headers=h, json=PROFIL)
    t = klien_db.post(f"{B}/me/dokumen/{did}/terapkan-ke-profil", headers=h).json()["data"]
    assert {"ipk_terakhir", "skor_bahasa"} <= set(t["kolom_terisi"]) and t["catatan"] is None
    d = klien_db.get(f"{B}/me/dosen", headers=h).json()["data"]
    assert d["ipk_terakhir"] == "3.80" and d["skor_bahasa"] == {"toefl": 520.0}
    akun = klien_db.get(f"{B}/me", headers=h).json()["data"]
    assert akun["ipk"] is None and akun["semester"] is None

    # Isian dosen sendiri tidak ditimpa.
    klien_db.put(f"{B}/me/dosen", headers=h, json={**PROFIL, "ipk_terakhir": "3.10", "skor_bahasa": {"ielts": 7}})
    t = klien_db.post(f"{B}/me/dokumen/{did}/terapkan-ke-profil", headers=h).json()["data"]
    assert "ipk_terakhir" not in t["kolom_terisi"] and "skor_bahasa" not in t["kolom_terisi"]
    baris = sesi.scalar(select(ProfilDosen).where(ProfilDosen.pengguna_id == uuid.UUID(akun["id"])))
    assert float(baris.ipk_terakhir) == 3.1
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI
