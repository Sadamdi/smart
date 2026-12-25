from datetime import date, timedelta

from app.models import Persyaratan
from tests.fakes import buat_beasiswa

P = "/api/v1/publik"
HARI_INI = date.today()


def test_pengunjung_hanya_melihat_yang_terbit(klien, beasiswa_repo):
    beasiswa_repo.semua += [
        buat_beasiswa("Doktor Jepang", HARI_INI + timedelta(days=3), jenjang=["S2", "S3"], negara="Jepang"),
        buat_beasiswa("Doktor Indonesia", HARI_INI + timedelta(days=90), jenjang=["S3"]),
        buat_beasiswa("Sarjana", HARI_INI + timedelta(days=4), jenjang=["S1"]),
        buat_beasiswa("Antrean", HARI_INI + timedelta(days=5), jenjang=["S3"], status="menunggu_validasi"),
        buat_beasiswa("Lewat", HARI_INI - timedelta(days=1), jenjang=["S3"]),
    ]
    r = klien.get(f"{P}/beasiswa?jenjang=S3")
    assert r.status_code == 200 and "public" in r.headers["cache-control"]
    assert [b["nama"] for b in r.json()["data"]] == ["Doktor Jepang", "Doktor Indonesia"]
    ringkas = klien.get(f"{P}/ringkasan?jenjang=S3").json()["data"]
    assert (ringkas["jumlah"], ringkas["segera_tutup"]) == (2, 1)
    assert {n["negara"]: n["luar_negeri"] for n in ringkas["negara"]} == {"Jepang": True, "Indonesia": False}
    assert klien.get(f"{P}/ringkasan").json()["data"]["jumlah"] == 3
    assert klien.get(f"{P}/beasiswa?jenjang=S9").status_code == 422


def test_detail_publik_tanpa_penilaian_profil(klien, beasiswa_repo):
    b = buat_beasiswa("Doktor", HARI_INI + timedelta(days=3), jenjang=["S3"])
    antre = buat_beasiswa("Antrean", HARI_INI + timedelta(days=3), status="menunggu_validasi")
    beasiswa_repo.semua += [b, antre]
    beasiswa_repo.syarat[b.id] = [Persyaratan(jenis="ipk", nilai_batas={"min": 3.25}, dapat_dikejar=True)]
    d = klien.get(f"{P}/beasiswa/{b.id}").json()["data"]
    assert d["persyaratan"] == [{"jenis": "ipk", "nilai_batas": {"min": 3.25}}]
    assert not {"kategori", "estimasi_peluang", "alasan", "skor_kelayakan"} & d.keys()
    assert klien.get(f"{P}/beasiswa/{antre.id}").status_code == 404


def test_pintu_publik_hanya_membaca(klien):
    for jalur in ("beasiswa", "ringkasan"):
        assert klien.post(f"{P}/{jalur}").status_code == 405


def test_konten_portal_terbaca_tanpa_akun(klien):
    d = klien.get(f"{P}/konten").json()["data"]
    assert d["panduan"] and d["tanya"] and d["skema"]
    assert [a["tanggal"] for a in d["agenda"]] == sorted(a["tanggal"] for a in d["agenda"])
