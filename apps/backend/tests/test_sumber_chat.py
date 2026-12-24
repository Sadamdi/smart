"""Sumber jawaban asisten hanya ditampilkan sekali (oleh aplikasi), bukan diulang di teks jawaban."""

import pytest

from app.services.chat import tanpa_baris_tautan, tanpa_blok_sumber


@pytest.mark.parametrize(
    ("jawaban", "harap"),
    [
        ("Isi.\n\nSumber: data SMART", "Isi."),
        ("Isi.\n\n**Sumber:** data SMART, laman resmi https://a.b/c", "Isi."),
        ("Isi.\n\n### Sumber data:\n- **LPDP**: https://a.b\n- data SMART\n", "Isi."),
        ("Isi.\n\nSumber:\n1. A\n\n2. B", "Isi."),
        ("Isi.\nSumber: X\n\n(Dijawab model AI di ponsel)", "Isi.\n\n(Dijawab model AI di ponsel)"),
        # bukan blok penutup: tidak boleh ikut terhapus
        ("Sumber: LPDP.\n\nSyaratnya IPK 3,25.", "Sumber: LPDP.\n\nSyaratnya IPK 3,25."),
        ("Sumber dana berasal dari negara.", "Sumber dana berasal dari negara."),
        ("Sumber: data SMART", "Sumber: data SMART"),
    ],
)
def test_blok_sumber_di_akhir_dibuang(jawaban, harap):
    assert tanpa_blok_sumber(jawaban) == harap


def test_baris_tautan_dibuang_kecuali_diminta():
    isi = "- **CSC**\n  - Tenggat: 2027-01-13\n  - Tautan: https://a.b/c.htm\n- **ISRSF**\n  - **Laman resmi:** [ISRSF](https://d.e)"
    assert tanpa_baris_tautan(isi, "beasiswa S3 untuk dosen") == "- **CSC**\n  - Tenggat: 2027-01-13\n- **ISRSF**"
    assert tanpa_baris_tautan(isi, "minta link pendaftarannya") == isi
    ekor = "- **A**, tenggat 3 Januari 2027. Tautan: https://a.b/c\n- B, S1 (laman resmi: https://d.e)\n\nPeriksa lagi."
    assert tanpa_baris_tautan(ekor, "beasiswa S1") == "- **A**, tenggat 3 Januari 2027.\n- B, S1\n\nPeriksa lagi."
    kalimat = "Daftar lewat https://a.b sebelum tenggat."
    assert tanpa_baris_tautan(kalimat, "cara daftar") == kalimat
