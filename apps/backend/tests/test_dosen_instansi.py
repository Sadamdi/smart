"""Data dosen admin instansi: pembaca CSV dan XLSX, pratinjau, simpan semua atau tidak, cakupan instansi, ringkasan."""

import io
import uuid
import zipfile

import pytest

from app.core.errors import ValidationFailed
from app.models import Instansi
from app.services import berkas_tabel
from app.services.dosen_instansi import TEMPLAT_CSV, periksa, templat_xlsx
from tests.conftest import daftarkan, kepala

B = "/api/v1"
JUDUL = (
    "nama;email;nidn_atau_nuptk;program_studi;jabatan_fungsional;pendidikan_terakhir;bidang_ilmu;minat_riset;jenjang_target"
)
CSV_SAH = (
    JUDUL
    + "\nDr. Siti;siti@kampus.ac.id;0012345678;Informatika;Lektor;S2;Informatika;NLP, sistem rekomendasi;S3"
    + "\nBudi;;1234567890123456;Sistem Informasi;Asisten Ahli;S2;Sistem Informasi;;magister\n"
)


def _xlsx(baris: list[list[object]]) -> bytes:
    """XLSX minimal: teks sebagai inlineStr, angka sebagai sel angka seperti yang ditulis Excel."""

    def sel(r: int, c: int, v: object) -> str:
        ref = f"{chr(65 + c)}{r}"
        if isinstance(v, (int, float)):
            return f'<c r="{ref}"><v>{v}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'

    isi = "".join(
        f'<row r="{r}">' + "".join(sel(r, c, v) for c, v in enumerate(b) if v != "") + "</row>"
        for r, b in enumerate(baris, start=1)
    )
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{isi}</sheetData></worksheet>")
    return buf.getvalue()


@pytest.fixture
def admin_instansi(klien, pengguna_repo, instansi_repo):
    instansi = Instansi(id=uuid.uuid4(), nama="Universitas Contoh", jenis="perguruan_tinggi", status="terverifikasi")
    instansi_repo.tambah(instansi)
    token = daftarkan(klien, email="admin@kampus.ac.id")["token_akses"]
    akun = pengguna_repo.by_email("admin@kampus.ac.id")
    akun.peran, akun.instansi_id = "admin_instansi", instansi.id
    return kepala(token), instansi


def _unggah(klien, h, isi: bytes, nama="dosen.csv", simpan=False):
    return klien.post(
        f"{B}/instansi/dosen/unggah?simpan={'true' if simpan else 'false'}", headers=h, files={"berkas": (nama, isi)}
    )


def test_pembaca_csv_mengenali_pemisah_dan_bom():
    koma = berkas_tabel.baca("a.csv", "\ufeffnama,nidn\nA,0012345678\n".encode())
    assert koma[0][0] == ("nama", False) and koma[1][1] == ("0012345678", False)
    titik_koma = berkas_tabel.baca("a.csv", b"nama;nidn\nA;0012345678\n")
    assert titik_koma[1] == [("A", False), ("0012345678", False)]


def test_pembaca_xlsx_menandai_sel_angka():
    baris = berkas_tabel.baca("a.xlsx", _xlsx([["nama", "nidn"], ["A", 12345678], ["", ""], ["B", "0012345678"]]))
    assert baris[1] == [("A", False), ("12345678", True)]
    assert baris[2] == []
    assert baris[3][1] == ("0012345678", False)


def test_pembaca_menolak_berkas_aneh():
    with pytest.raises(ValidationFailed):
        berkas_tabel.baca("a.pdf", b"%PDF-1.4")
    with pytest.raises(ValidationFailed):
        berkas_tabel.baca("a.xlsx", b"PK bukan zip")
    with pytest.raises(ValidationFailed):
        berkas_tabel.baca("a.csv", b"x" * (berkas_tabel.UKURAN_MAKS + 1))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", '<!DOCTYPE x [<!ENTITY a "b">]><worksheet/>')
    with pytest.raises(ValidationFailed):
        berkas_tabel.baca("a.xlsx", buf.getvalue())


def test_xlsx_dengan_nomor_buatan_tidak_menghabiskan_memori():
    asli = _xlsx([["nama", "nidn"], ["Ani", 1]])
    for lama, baru in ((b'<row r="2">', b'<row r="999999999">'), (b"<v>1</v>", b"<v>1E+999999</v>")):
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(asli)) as z, zipfile.ZipFile(buf, "w") as k:
            for n in z.namelist():
                k.writestr(n, z.read(n).replace(lama, baru))
        if b"row" in lama:
            with pytest.raises(ValidationFailed, match="terlalu jauh"):
                berkas_tabel.baca("a.xlsx", buf.getvalue())
        else:
            assert berkas_tabel.baca("a.xlsx", buf.getvalue())[1][1] == ("1E+999999", True)


def test_periksa_memberi_petunjuk_per_baris():
    baris = berkas_tabel.baca(
        "a.xlsx",
        _xlsx(
            [
                ["Nama Lengkap", "NIDN", "Jenjang", "Catatan"],
                ["A", 12345678, "S3", "x"],
                ["B", 1234567890123456, "", ""],
                ["", "0012345678", "", ""],
                ["C", "0012345679", "S1", ""],
                ["D", "0012345679", "doktor", ""],
            ]
        ),
    )
    data, galat, peringatan, total = periksa(baris)
    assert total == 5 and data == []
    pesan = {(g.baris, g.kolom): g.pesan for g in galat}
    assert "nol di depan NIDN hilang" in pesan[(2, "nidn_atau_nuptk")]
    assert "16 digit" in pesan[(3, "nidn_atau_nuptk")]
    assert (4, "nama") in pesan
    assert (5, "jenjang_target") in pesan
    assert "baris 5" in pesan[(6, "nidn_atau_nuptk")]
    assert peringatan == ["Kolom diabaikan: Catatan"]


def test_kolom_wajib_hilang_ditolak():
    with pytest.raises(ValidationFailed, match="NIDN atau NUPTK"):
        periksa(berkas_tabel.baca("a.csv", b"nama;email\nA;a@b.id\n"))


def test_baris_contoh_templat_tidak_ikut_tersimpan():
    with pytest.raises(ValidationFailed, match="belum berisi data dosen"):
        periksa(berkas_tabel.baca("t.csv", TEMPLAT_CSV.encode("utf-8-sig")))
    isi = TEMPLAT_CSV + "Ani;;0098765432;;;;;sistem rekomendasi, NLP;S3\n"
    data, galat, peringatan, total = periksa(berkas_tabel.baca("t.csv", isi.encode("utf-8-sig")))
    assert galat == [] and total == 1 and [d.nama for d in data] == ["Ani"]
    assert data[0].minat_riset == ["sistem rekomendasi", "NLP"] and data[0].jenjang_target == "S3"
    assert "Baris 2 dilewati" in peringatan[0]


def test_templat_xlsx_kosong_dan_judulnya_dikenali():
    baris = berkas_tabel.baca("t.xlsx", templat_xlsx())
    assert baris[0][2] == ("NIDN atau NUPTK", False)
    with pytest.raises(ValidationFailed, match="belum berisi data dosen"):
        periksa(baris)
    isi = zipfile.ZipFile(io.BytesIO(templat_xlsx())).read("xl/worksheets/sheet1.xml").decode()
    assert '<col min="3" max="3" width="20" style="2"' in isi  # kolom nomor berformat teks
    assert "S2,S3,pascadoktoral" in isi


@pytest.mark.parametrize(
    ("isi", "pesan"),
    [
        ("Nama;NIDN\nAni;12345678\n", "nol di depan NIDN hilang"),
        ("Nama;NUPTK\nAni;1,23457E+15\n", "1,23E+15"),
        ("Nama;NIDN\nAni;\n", "wajib diisi"),
    ],
)
def test_nomor_yang_dirusak_excel_dijelaskan(isi, pesan):
    _, galat, _, _ = periksa(berkas_tabel.baca("a.csv", isi.encode()))
    assert pesan in galat[0].pesan


def test_csv_unicode_dua_kolom_nomor_dan_nomor_baris_asli():
    isi = '\n\nNama;NIDN;NUPTK\nAni;="0098765432";\nBudi;;1234567890123456\nCici;1;\n'
    data, galat, _, _ = periksa(berkas_tabel.baca("a.csv", isi.encode("utf-16")))
    assert [(d.jenis_identitas, d.nomor_identitas) for d in data] == [("nidn", "0098765432"), ("nuptk", "1234567890123456")]
    assert [g.baris for g in galat] == [6]


def test_pratinjau_lalu_simpan_lalu_perbarui(klien, admin_instansi, dosen_instansi_repo):
    h, instansi = admin_instansi
    r = _unggah(klien, h, CSV_SAH.encode())
    assert r.status_code == 200, r.text
    hasil = r.json()["data"]
    assert (hasil["total_baris"], hasil["baris_sah"], hasil["baru"], hasil["disimpan"]) == (2, 2, 2, False)
    assert hasil["pratinjau"][1]["jenis_identitas"] == "nuptk"
    assert hasil["pratinjau"][1]["jenjang_target"] == "S2"
    assert dosen_instansi_repo.data == {}

    r = _unggah(klien, h, CSV_SAH.encode(), simpan=True)
    assert r.json()["data"]["disimpan"] is True
    assert len(dosen_instansi_repo.data) == 2
    assert all(d.instansi_id == instansi.id for d in dosen_instansi_repo.data.values())

    # Unggah ulang dengan data berubah memperbarui, tidak menggandakan.
    ubah = CSV_SAH.replace("Lektor", "Lektor Kepala")
    hasil = _unggah(klien, h, ubah.encode(), simpan=True).json()["data"]
    assert (hasil["baru"], hasil["diperbarui"]) == (0, 2)
    assert len(dosen_instansi_repo.data) == 2
    assert {d.jabatan_fungsional for d in dosen_instansi_repo.data.values()} == {"Lektor Kepala", "Asisten Ahli"}
    assert [a.aksi for a in dosen_instansi_repo.audit] == ["unggah_dosen_instansi"] * 2


def test_satu_baris_salah_tidak_menyimpan_apa_pun(klien, admin_instansi, dosen_instansi_repo):
    h, _ = admin_instansi
    isi = CSV_SAH + "Salah;bukan-email;123;;;;;;\n"
    hasil = _unggah(klien, h, isi.encode(), simpan=True).json()["data"]
    assert hasil["disimpan"] is False and hasil["baris_sah"] == 2
    assert {g["kolom"] for g in hasil["galat"]} == {"email", "nidn_atau_nuptk"}
    assert dosen_instansi_repo.data == {} and dosen_instansi_repo.jumlah_simpan == 0


def test_xlsx_lewat_api(klien, admin_instansi):
    h, _ = admin_instansi
    isi = _xlsx([["nama", "nidn_atau_nuptk", "jenjang_target"], ["Ani", "0098765432", "S3"]])
    hasil = _unggah(klien, h, isi, nama="dosen.xlsx").json()["data"]
    assert hasil["baris_sah"] == 1 and hasil["galat"] == []


def test_daftar_cari_hapus_dan_ringkasan(klien, admin_instansi, dosen_instansi_repo):
    h, instansi = admin_instansi
    _unggah(klien, h, CSV_SAH.encode(), simpan=True)
    hal = klien.get(f"{B}/instansi/dosen?per_halaman=1", headers=h).json()["data"]
    assert hal["total"] == 2 and [d["nama"] for d in hal["butir"]] == ["Budi"]
    cari = klien.get(f"{B}/instansi/dosen?cari=siti", headers=h).json()["data"]
    assert [d["nama"] for d in cari["butir"]] == ["Dr. Siti"]

    rk = klien.get(f"{B}/instansi/ringkasan", headers=h).json()["data"]
    assert rk["instansi"]["nama"] == instansi.nama
    assert rk["total_dosen"] == 2 and rk["profil_lengkap"] == 1
    assert {(j["nilai"], j["jumlah"]) for j in rk["per_jenjang_target"]} == {("S3", 1), ("S2", 1)}
    assert {j["nilai"] for j in rk["minat_teratas"]} == {"nlp", "sistem rekomendasi"}

    siti = cari["butir"][0]["id"]
    assert klien.delete(f"{B}/instansi/dosen/{siti}", headers=h).status_code == 200
    assert klien.delete(f"{B}/instansi/dosen/{siti}", headers=h).status_code == 404
    assert klien.get(f"{B}/instansi/ringkasan", headers=h).json()["data"]["total_dosen"] == 1
    assert dosen_instansi_repo.audit[-1].aksi == "hapus_dosen_instansi"


def test_data_instansi_lain_tidak_terlihat(klien, admin_instansi, pengguna_repo, instansi_repo, dosen_instansi_repo):
    h, _ = admin_instansi
    _unggah(klien, h, CSV_SAH.encode(), simpan=True)
    lain = Instansi(id=uuid.uuid4(), nama="Kampus Lain", jenis="perguruan_tinggi", status="terverifikasi")
    instansi_repo.tambah(lain)
    h2 = kepala(daftarkan(klien, email="admin@lain.ac.id")["token_akses"])
    akun = pengguna_repo.by_email("admin@lain.ac.id")
    akun.peran, akun.instansi_id = "admin_instansi", lain.id
    assert klien.get(f"{B}/instansi/dosen", headers=h2).json()["data"]["total"] == 0
    satu = next(iter(dosen_instansi_repo.data))
    assert klien.delete(f"{B}/instansi/dosen/{satu}", headers=h2).status_code == 404
    assert klien.get(f"{B}/instansi/ringkasan", headers=h2).json()["data"]["total_dosen"] == 0


def test_hanya_admin_instansi_yang_tertaut(klien, pengguna_repo):
    h = kepala(daftarkan(klien)["token_akses"])
    assert klien.get(f"{B}/instansi/ringkasan", headers=h).status_code == 403
    pengguna_repo.by_email("mahasiswa@example.com").peran = "admin_instansi"
    r = klien.get(f"{B}/instansi/ringkasan", headers=h)
    assert r.status_code == 403 and "belum tertaut" in r.json()["error"]["message"]


def test_templat_diunduh(klien, admin_instansi):
    h, _ = admin_instansi
    r = klien.get(f"{B}/instansi/dosen/templat", headers=h)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert "NIDN atau NUPTK" in r.text
    r = klien.get(f"{B}/instansi/dosen/templat?bentuk=xlsx", headers=h)
    assert r.status_code == 200 and r.content[:2] == b"PK" and "xlsx" in r.headers["content-disposition"]


def test_sel_kosong_tidak_menghapus_isian_lama(klien, admin_instansi, dosen_instansi_repo):
    h, _ = admin_instansi
    _unggah(klien, h, CSV_SAH.encode(), simpan=True)
    r = _unggah(klien, h, b"Nama;NIDN;Jabatan\nDr. Siti Baru;0012345678;\n", simpan=True).json()["data"]
    assert (r["baru"], r["diperbarui"]) == (0, 1) and r["pratinjau"][0]["sudah_ada"] is True
    siti = next(d for d in dosen_instansi_repo.data.values() if d.nomor_identitas == "0012345678")
    assert (siti.nama, siti.jabatan_fungsional, siti.email) == ("Dr. Siti Baru", "Lektor", "siti@kampus.ac.id")


def test_ekspor_bisa_diunggah_kembali(klien, admin_instansi, dosen_instansi_repo):
    h, _ = admin_instansi
    _unggah(klien, h, CSV_SAH.encode(), simpan=True)
    r = klien.get(f"{B}/instansi/dosen/ekspor", headers=h)
    assert r.status_code == 200 and r.headers["cache-control"] == "private, no-store"
    hasil = _unggah(klien, h, r.content, nama="data-dosen.xlsx", simpan=True).json()["data"]
    assert (hasil["disimpan"], hasil["baru"], hasil["diperbarui"], hasil["galat"]) == (True, 0, 2, [])


def test_tambah_dan_ubah_satu_dosen(klien, admin_instansi, dosen_instansi_repo):
    h, _ = admin_instansi
    isian = {"nama": "Ani", "nidn_atau_nuptk": "0098765432", "minat_riset": ["NLP"], "jenjang_target": "S3"}
    r = klien.post(f"{B}/instansi/dosen", headers=h, json=isian)
    assert r.status_code == 201, r.text
    dosen_id = r.json()["data"]["id"]
    assert klien.post(f"{B}/instansi/dosen", headers=h, json=isian).status_code == 409
    r = klien.post(f"{B}/instansi/dosen", headers=h, json=isian | {"nidn_atau_nuptk": "12"})
    assert r.status_code == 422 and "10 digit" in r.json()["error"]["message"]

    # formulir ubah menampilkan semua kolom, jadi yang dikosongkan memang dihapus
    r = klien.put(f"{B}/instansi/dosen/{dosen_id}", headers=h, json={"nama": "Ani B", "nidn_atau_nuptk": "0098765432"})
    assert r.status_code == 200 and r.json()["data"]["minat_riset"] is None
    lain = klien.post(f"{B}/instansi/dosen", headers=h, json={"nama": "Budi", "nidn_atau_nuptk": "0011111111"}).json()
    r = klien.put(f"{B}/instansi/dosen/{lain['data']['id']}", headers=h, json=isian)
    assert r.status_code == 409
    assert klien.put(f"{B}/instansi/dosen/{uuid.uuid4()}", headers=h, json=isian).status_code == 404
    assert [a.aksi for a in dosen_instansi_repo.audit][:2] == ["tambah_dosen_instansi", "ubah_dosen_instansi"]
