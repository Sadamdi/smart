"""Cadangan harian seluruh tabel basis data dan berkas unggahan, dengan uji buka dan pemangkasan otomatis.

- <tujuan>/cadangan-YYYYMMDD-HHMM.json.gz: semua tabel. Kolom vektor dilewati (dapat dibangun ulang dari teks).
- <tujuan>/berkas-YYYYMMDD-HHMM.tar.gz: folder unggahan. Isinya sudah terenkripsi di disk.

Data pribadi tersimpan terenkripsi seperti di basis data, jadi pemulihan memerlukan KUNCI_ENKRIPSI yang sama. Kuncinya
sengaja tidak ikut di dalam cadangan. Sesudah ditulis, cadangan dibaca ulang dan setiap nilai rahasia dicoba dibuka.
Cadangan lama hanya dipangkas bila uji buka itu berhasil.

Pemakaian (dari apps/backend):
    python -m scripts.cadangan [--tujuan /opt/smart/cadangan] [--simpan 14]
    python -m scripts.cadangan --periksa /opt/smart/cadangan/cadangan-YYYYMMDD-HHMM.json.gz
Dijadwalkan lewat cron: lihat apps/docs/CADANGAN.md.
"""

import argparse
import base64
import gzip
import json
import os
import tarfile
import warnings
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from uuid import UUID

from cryptography.exceptions import InvalidTag
from sqlalchemy import MetaData, create_engine, select

from app.core.config import Settings, get_settings
from app.core.enkripsi import dekripsi, terenkripsi
from app.core.kolom import AWALAN, buka
from scripts.enkripsi_data import kolom_rahasia

BINER = "base64:"


def _nilai(v):
    if isinstance(v, (datetime, date, time)):
        return v.isoformat()
    if isinstance(v, (UUID, Decimal)):
        return str(v)
    if isinstance(v, (bytes, memoryview)):
        return BINER + base64.b64encode(bytes(v)).decode()
    return v


def periksa_tabel(jalur: Path) -> tuple[int, int]:
    """(nilai rahasia yang berhasil dibuka, nilai yang masih polos). Gagal membuka berarti kunci atau berkasnya salah."""
    with gzip.open(jalur, "rt", encoding="utf-8") as f:
        isi = json.load(f)
    terbuka = polos = 0
    for tabel, kolom in kolom_rahasia().items():
        for baris in isi.get(tabel, []):
            for k, konteks in kolom.items():
                v = baris.get(k)
                if v is None:
                    continue
                if str(v).startswith(AWALAN):
                    buka(v, konteks)
                    terbuka += 1
                else:
                    polos += 1
    return terbuka, polos


def periksa_berkas(jalur: Path, settings: Settings) -> tuple[int, int]:
    """(berkas yang berhasil dibuka, berkas polos) di arsip unggahan. Konteks enkripsinya adalah id pemilik (nama folder), foto berawalan foto."""
    terbuka = polos = 0
    with tarfile.open(jalur, "r:gz") as t:
        for m in t:
            if not m.isfile():
                continue
            data = t.extractfile(m).read()
            if terenkripsi(data):
                pemilik = UUID(Path(m.name).parent.name).bytes
                try:
                    dekripsi(settings, data, pemilik)
                except InvalidTag:
                    dekripsi(settings, data, pemilik + b"/foto")
                terbuka += 1
            else:
                polos += 1
    return terbuka, polos


def arsipkan_berkas(asal: Path, jalur: Path) -> None:
    with tarfile.open(jalur, "w:gz") as t:
        if asal.is_dir():
            t.add(asal, arcname="unggahan")
    os.chmod(jalur, 0o600)


def pangkas(tujuan: Path, simpan: int) -> int:
    n = 0
    for awalan in ("cadangan-", "berkas-"):
        for x in sorted(p for p in tujuan.iterdir() if p.name.startswith(awalan))[:-simpan]:
            x.unlink()
            n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tujuan", default="/opt/smart/cadangan")
    ap.add_argument("--simpan", type=int, default=14)
    ap.add_argument("--periksa", help="hanya menguji buka satu cadangan tabel")
    a = ap.parse_args()
    if a.periksa:
        print("terbuka {}, polos {}".format(*periksa_tabel(Path(a.periksa))))
        return
    if a.simpan < 1:
        raise SystemExit("--simpan minimal 1")
    settings = get_settings()
    tujuan = Path(a.tujuan)
    tujuan.mkdir(mode=0o700, parents=True, exist_ok=True)
    mesin = create_engine(settings.database_url)
    meta = MetaData()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # tipe vector tidak dikenal SQLAlchemy dan memang dilewati
        meta.reflect(bind=mesin)
    hasil: dict[str, list] = {}
    with mesin.connect() as c:
        for nama, t in meta.tables.items():
            kolom = [k for k in t.columns if k.name not in ("vektor", "vektor_profil")]
            hasil[nama] = [{k: _nilai(v) for k, v in b.items()} for b in c.execute(select(*kolom)).mappings()]
    cap = datetime.now().strftime("%Y%m%d-%H%M")
    jalur, berkas = tujuan / f"cadangan-{cap}.json.gz", tujuan / f"berkas-{cap}.tar.gz"
    with gzip.open(jalur, "wt", encoding="utf-8") as f:
        json.dump(hasil, f, ensure_ascii=False, default=str)
    os.chmod(jalur, 0o600)
    arsipkan_berkas(Path(settings.upload_dir), berkas)
    nilai, polos = periksa_tabel(jalur)
    dibuka, berkas_polos = periksa_berkas(berkas, settings)
    dihapus = pangkas(tujuan, a.simpan)
    print(
        jalur, sum(len(v) for v in hasil.values()), "baris", len(hasil), "tabel", nilai, "nilai terbuka", polos, "polos |",
        berkas.name, dibuka, "berkas terbuka", berkas_polos, "polos | dihapus", dihapus,
    )  # fmt: skip


if __name__ == "__main__":
    main()
