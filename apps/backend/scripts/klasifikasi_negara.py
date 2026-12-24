"""Memperbaiki kolom negara dan mengisi situs penyelenggara (untuk logo) pada beasiswa yang sudah tersimpan.

python -m scripts.klasifikasi_negara             # tampilkan rencana saja
python -m scripts.klasifikasi_negara --terapkan  # simpan; nilai lama dicetak agar bisa dikembalikan
"""

import argparse
from collections import Counter

from sqlalchemy import bindparam, create_engine, select, update

from app.core.config import get_settings
from app.models import Beasiswa
from app.rekomendasi.penyelenggara import situs_penyelenggara, tebak_negara

T = Beasiswa.__table__


def rencana(koneksi) -> list[dict]:
    kolom = (T.c.id, T.c.nama, T.c.penyelenggara, T.c.negara, T.c.tautan_resmi, T.c.situs_penyelenggara, T.c.status)
    hasil = []
    for b in koneksi.execute(select(*kolom)).all():
        negara = tebak_negara(b.nama, b.penyelenggara, b.tautan_resmi, b.negara)
        situs = situs_penyelenggara(b.nama, b.penyelenggara, b.tautan_resmi)
        if negara != b.negara or situs != b.situs_penyelenggara:
            hasil.append(
                {"b_id": b.id, "negara": negara, "situs": situs, "lama": b.negara, "nama": b.nama, "status": b.status}
            )
    return hasil


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--terapkan", action="store_true")
    a = ap.parse_args()
    url = get_settings().database_url
    if not url:
        raise SystemExit("DATABASE_URL belum diisi")
    with create_engine(url).begin() as c:
        ubah = rencana(c)
        for u in ubah:
            if u["negara"] != u["lama"]:
                print(f"{u['b_id']} [{u['status']}] {u['lama'] or '-'} menjadi {u['negara'] or '-'}: {u['nama'][:80]}")
        if a.terapkan and ubah:
            # diubah_pada dipertahankan agar beasiswa lama tidak tampak baru
            c.execute(
                update(T)
                .where(T.c.id == bindparam("b_id"))
                .values(negara=bindparam("n"), situs_penyelenggara=bindparam("s"), diubah_pada=T.c.diubah_pada),
                [{"b_id": u["b_id"], "n": u["negara"], "s": u["situs"]} for u in ubah],
            )
    pindah = Counter(u["negara"] for u in ubah if u["negara"] != u["lama"])
    print("Pindah negara:", sum(pindah.values()), dict(pindah.most_common()))
    print("Situs terisi:", sum(1 for u in ubah if u["situs"]))
    print("diterapkan" if a.terapkan else "belum diterapkan (tambahkan --terapkan)")


if __name__ == "__main__":
    main()
