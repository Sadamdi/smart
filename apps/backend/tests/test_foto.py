"""Foto profil: dikodekan ulang tanpa EXIF, terenkripsi di disk, hanya untuk pemiliknya, dan hilang saat dihapus."""

import io
from pathlib import Path

import pytest
from PIL import Image

from app.core.config import Settings, get_settings
from app.main import app
from tests.conftest import SETTINGS_UJI, daftarkan, kepala

URL = "/api/v1/me/foto"


def _gambar(format_="JPEG", ukuran=(900, 600), exif=False) -> bytes:
    im = Image.new("RGB", ukuran, (20, 90, 200))
    b = io.BytesIO()
    e = im.getexif()
    if exif:
        e[0x010E] = "LOKASI-RAHASIA"
    im.save(b, format_, exif=e)
    return b.getvalue()


@pytest.fixture
def akun(klien, tmp_path):
    app.dependency_overrides[get_settings] = lambda: Settings(**{**SETTINGS_UJI.model_dump(), "upload_dir": str(tmp_path)})
    return klien, kepala(daftarkan(klien)["token_akses"]), tmp_path


def _berkas(folder) -> list[Path]:
    return [p for p in Path(folder).rglob("*") if p.is_file()]


def test_pasang_ambil_hapus(akun):
    klien, h, folder = akun
    assert klien.get(URL, headers=h).status_code == 404
    r = klien.post(URL, headers=h, files={"berkas": ("a.jpg", _gambar(exif=True), "image/jpeg")})
    assert r.status_code == 200 and r.json()["data"]["foto_pada"]
    berkas = _berkas(folder)
    assert len(berkas) == 1 and berkas[0].read_bytes().startswith(b"SM1")
    g = klien.get(URL, headers=h)
    assert g.headers["content-type"] == "image/jpeg" and "no-store" in g.headers["cache-control"]
    assert b"LOKASI-RAHASIA" not in g.content
    im = Image.open(io.BytesIO(g.content))
    assert im.size == (512, 512) and not dict(im.getexif())
    assert klien.delete(URL, headers=h).json()["data"]["foto_pada"] is None
    assert klien.get(URL, headers=h).status_code == 404 and not _berkas(folder)


@pytest.mark.parametrize(
    "isi",
    [b"", b"bukan gambar", _gambar()[:200], _gambar("GIF"), b"x" * (5 * 1024 * 1024 + 1)],
    ids=["kosong", "teks", "terpotong", "gif", "terlalu-besar"],
)
def test_berkas_tidak_sah_ditolak(akun, isi):
    klien, h, folder = akun
    assert klien.post(URL, headers=h, files={"berkas": ("a.jpg", isi, "image/jpeg")}).status_code == 422
    assert not _berkas(folder)


def test_tanpa_masuk_ditolak_dan_akun_lain_tidak_melihatnya(akun):
    klien, h, _ = akun
    klien.post(URL, headers=h, files={"berkas": ("a.png", _gambar("PNG"), "image/png")})
    assert klien.get(URL).status_code == 401
    lain = kepala(daftarkan(klien, email="lain@example.com")["token_akses"])
    assert klien.get(URL, headers=lain).status_code == 404
