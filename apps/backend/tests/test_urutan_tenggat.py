from datetime import date
from types import SimpleNamespace

from app.api.v1.rekomendasi import urutkan


def _r(nama, kategori, tenggat, peluang=None):
    return SimpleNamespace(nama=nama, kategori=kategori, tenggat=tenggat, estimasi_peluang=peluang)


def test_urut_tenggat_mendahulukan_kategori_lalu_tenggat_terdekat():
    item = [
        _r("belum_dekat", "belum_memenuhi", date(2027, 1, 2)),
        _r("hampir_jauh", "hampir_memenuhi", date(2027, 6, 1)),
        _r("memenuhi_tanpa", "memenuhi", None),
        _r("memenuhi_jauh", "memenuhi", date(2027, 5, 1)),
        _r("hampir_dekat", "hampir_memenuhi", date(2027, 1, 10)),
        _r("memenuhi_dekat", "memenuhi", date(2027, 2, 1)),
    ]
    hasil = [x.nama for x in urutkan(item, "tenggat")]
    assert hasil == [
        "memenuhi_dekat",
        "memenuhi_jauh",
        "memenuhi_tanpa",
        "hampir_dekat",
        "hampir_jauh",
        "belum_dekat",
    ]


def test_urut_kecocokan_tidak_mengubah_urutan_bawaan():
    item = [_r("b", "memenuhi", date(2027, 5, 1)), _r("a", "memenuhi", date(2027, 1, 1))]
    assert [x.nama for x in urutkan(item, "kecocokan")] == ["b", "a"]


def test_urut_tenggat_stabil_untuk_tenggat_sama():
    hari = date(2027, 3, 1)
    item = [_r("pertama", "memenuhi", hari), _r("kedua", "memenuhi", hari)]
    assert [x.nama for x in urutkan(item, "tenggat")] == ["pertama", "kedua"]
