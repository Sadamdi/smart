"""Membuat semua tabel SMART di basis data uji laptop. Dipanggil basis-data-uji.sh; menolak selain port 55432."""
import app.models as m
from app.core.config import get_settings
from pgvector.sqlalchemy import Vector
from sqlalchemy import create_engine
from sqlalchemy.ext.compiler import compiles


@compiles(Vector)
def _teks(*_a, **_k):
    return "TEXT"


alamat = get_settings().database_url
if "@127.0.0.1:55432/" not in alamat:
    raise SystemExit("Berhenti: bukan basis data uji. Muat agents/tools/env-uji.sh dulu.")
for tabel in m.Base.metadata.tables.values():
    for indeks in list(tabel.indexes):
        if indeks.dialect_options["postgresql"].get("using") in ("hnsw", "ivfflat"):
            tabel.indexes.discard(indeks)
m.Base.metadata.create_all(create_engine(alamat))
print("basis data uji siap,", len(m.Base.metadata.tables), "tabel")
