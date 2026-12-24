"""Cadangan harian: berkas ikut, dapat dibuka dengan kunci yang sama, dan ditolak dengan kunci lain."""

import gzip
import json
import uuid

import pytest
from cryptography.exceptions import InvalidTag

from app.core.config import Settings
from app.core.enkripsi import enkripsi
from app.services import foto
from scripts import cadangan


def _settings(folder, rahasia="kunci-uji-a"):
    return Settings(_env_file=None, app_env="dev", jwt_secret=rahasia, upload_dir=str(folder))


def test_berkas_dan_foto_terbuka_dengan_kunci_sama_saja(tmp_path):
    s, id_ = _settings(tmp_path / "unggahan"), uuid.uuid4()
    folder = tmp_path / "unggahan" / str(id_)
    folder.mkdir(parents=True)
    (folder / "cv.pdf").write_bytes(enkripsi(s, b"isi cv", id_.bytes))
    (folder / "foto").write_bytes(enkripsi(s, b"isi foto", foto._konteks(id_)))
    (folder / "lama.txt").write_bytes(b"polos")
    arsip = tmp_path / "berkas-1.tar.gz"
    cadangan.arsipkan_berkas(tmp_path / "unggahan", arsip)
    assert cadangan.periksa_berkas(arsip, s) == (2, 1)
    with pytest.raises(InvalidTag):
        cadangan.periksa_berkas(arsip, _settings(tmp_path, "kunci-uji-b"))


def test_nilai_polos_terhitung_dan_biner_ikut(tmp_path):
    jalur = tmp_path / "cadangan-1.json.gz"
    with gzip.open(jalur, "wt", encoding="utf-8") as f:
        json.dump({"pengguna": [{"email": "a@example.com", "nama": None}]}, f)
    assert cadangan.periksa_tabel(jalur) == (0, 1)
    assert cadangan._nilai(b"\x00\xff") == "base64:AP8="


def test_pangkas_menyisakan_yang_terbaru(tmp_path):
    for i in range(4):
        (tmp_path / f"cadangan-{i}.json.gz").touch()
        (tmp_path / f"berkas-{i}.tar.gz").touch()
    (tmp_path / "lain.dump").touch()
    assert cadangan.pangkas(tmp_path, 2) == 4
    assert sorted(x.name for x in tmp_path.iterdir()) == [
        "berkas-2.tar.gz", "berkas-3.tar.gz", "cadangan-2.json.gz", "cadangan-3.json.gz", "lain.dump",
    ]  # fmt: skip
