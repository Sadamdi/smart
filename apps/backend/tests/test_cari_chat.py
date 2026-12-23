from datetime import date
from types import SimpleNamespace

from app.services.cari_chat import khusus, urutkan


def _b(nama, negara="Indonesia", jenjang=("S1",), tenggat=None, penyelenggara=None):
    return SimpleNamespace(nama=nama, penyelenggara=penyelenggara, negara=negara, jenjang=list(jenjang), tenggat=tenggat)


DATA = [
    _b("Beasiswa Atlet", tenggat=date(2027, 1, 1)),
    _b("Beasiswa Reguler", tenggat=date(2027, 1, 2)),
    _b("Beasiswa Bank Mega", penyelenggara="Bank Mega Syariah"),
    _b("Beasiswa ABP Shizuoka", "Jepang"),
    _b("Honjo Foundation", "Jepang", ("S2", "S3")),
    _b("DAAD EPOS", "Jerman", ("S2",), penyelenggara="DAAD"),
]


def _nama(pesan, batas=5):
    return [b.nama for b in urutkan(pesan, DATA, batas)]


def test_negara_yang_disebut_menjadi_saringan():
    assert set(_nama("Halo, sebutkan satu beasiswa di Jepang")) == {"Beasiswa ABP Shizuoka", "Honjo Foundation"}
    assert _nama("scholarship in japan for S2")[0] == "Honjo Foundation"


def test_negara_tanpa_data_tidak_diganti_negara_lain():
    assert _nama("beasiswa di Brasil") == []


def test_kata_umum_tidak_ikut_mencari_dan_nama_khusus_didahulukan():
    assert _nama("tolong carikan info beasiswa DAAD") == ["DAAD EPOS"]
    assert _nama("syarat beasiswa bank mega apa saja") == ["Beasiswa Bank Mega"]


def test_pertanyaan_umum_memakai_tenggat_terdekat():
    assert _nama("Beasiswa apa yang tenggatnya paling dekat?", 2) == ["Beasiswa Atlet", "Beasiswa Reguler"]


def test_rekomendasi_hanya_dilewati_untuk_pertanyaan_khusus():
    assert khusus("beasiswa di Jepang") and khusus("syarat DAAD")
    assert not khusus("Beasiswa apa yang tenggatnya paling dekat?")
    assert not khusus("Beasiswa S2 apa yang sesuai dengan IPK saya?")


def test_jenjang_saja():
    assert set(_nama("beasiswa S2")) == {"Honjo Foundation", "DAAD EPOS"}
