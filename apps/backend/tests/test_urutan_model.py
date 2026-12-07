"""Urutan yang dibaca dari hasil tersimpan harus sama dengan urutan model saat dihitung."""

import uuid
from datetime import date
from types import SimpleNamespace

import numpy as np

from app.rekomendasi.kelayakan import MEMENUHI
from app.rekomendasi.mesin import HasilRekomendasi
from app.rekomendasi.peringkat import FITUR, latih, skor_tersimpan, urut_ulang


def test_urutan_tersimpan_sama_dengan_urutan_model():
    rnd = np.random.default_rng(7)
    x = rnd.random((200, len(FITUR)))
    y = (x[:, 1] * 3.99).astype(int)  # label mengikuti kemiripan
    model = latih(x, y, [20] * 10, "uji")
    hari = date(2026, 12, 7)
    hasil = [
        HasilRekomendasi(uuid.uuid4(), MEMENUHI, 0.9 - i / 100, 1.0, i / 20, ["Jenjang sesuai"], [], None)
        for i in range(12)
    ]
    urut = urut_ulang(hasil, model, hari)  # menambahkan kalimat penjelasan ke alasan
    baris = [(SimpleNamespace(**vars(h)), h.tenggat) for h in hasil]
    nilai = skor_tersimpan(model, baris, hari)
    dari_simpanan = [r.beasiswa_id for (r, _), _ in sorted(zip(baris, nilai, strict=True), key=lambda p: -p[1])]
    assert dari_simpanan == [h.beasiswa_id for h in urut]
    assert dari_simpanan != [h.beasiswa_id for h in hasil]  # berbeda dari urutan skor gabungan
