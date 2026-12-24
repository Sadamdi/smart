"""kolom pribadi menjadi teks terenkripsi, sidik pencarian, foto profil, dan situs penyelenggara

Revision ID: 0020
Revises: 0019
Create Date: 2026-12-23

Isi baris tidak hilang: kolom angka, tanggal, larik, dan JSON hanya diubah menjadi teks dengan nilai yang sama. Baris lama
dienkripsi sesudahnya oleh `python -m scripts.enkripsi_data --terapkan`; sebelum itu aplikasi tetap bisa membacanya.
"""

import sqlalchemy as sa
from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None

# tabel: {kolom: tipe lama}
UBAH = {
    "pengguna": {
        "tanggal_lahir": "date",
        "semester": "smallint",
        "ipk": "numeric(3,2)",
        "ips_terakhir": "numeric(3,2)",
        "minat": "text[]",
        "penghasilan_orang_tua": "integer",
        "skor_bahasa": "jsonb",
        "kondisi_khusus": "text[]",
        "profil_lanjutan": "jsonb",
    },
    "dokumen_pengguna": {"hasil_baca": "jsonb"},
    "rekomendasi": {"alasan": "jsonb", "catatan_kekurangan": "jsonb"},
    "profil_dosen": {
        "minat_riset": "text[]",
        "tanggal_lahir": "date",
        "ipk_terakhir": "numeric(3,2)",
        "skor_bahasa": "jsonb",
        "negara_tujuan": "text[]",
        "tahun_mulai_mengabdi": "integer",
        "publikasi": "jsonb",
    },
    "dosen_instansi": {"minat_riset": "text[]"},
}
# batasan nilai yang tidak bisa diperiksa pada teks terenkripsi; skema masukan API tetap memeriksanya
BATASAN = {
    "pengguna": {
        "jenis_kampus": "jenis_kampus is null or jenis_kampus in ('negeri','swasta')",
        "jenjang": "jenjang is null or jenjang in ('D3','D4','S1','S2','S3')",
        "semester": "semester is null or semester between 1 and 14",
        "ipk": "ipk is null or ipk between 0 and 4",
        "ips_terakhir": "ips_terakhir is null or ips_terakhir between 0 and 4",
    },
    "percakapan": {"pesan_maks": "char_length(pesan) <= 2000"},
    "memori_pengguna": {"isi_maks": "char_length(isi) <= 500"},
    "profil_dosen": {
        "nomor_identitas": "nomor_identitas ~ '^[0-9]{10,16}$'",
        "jenjang_target": "jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')",
        "status_kepegawaian": "status_kepegawaian is null or status_kepegawaian in ('tetap_pns','tetap_non_pns','pppk','tidak_tetap')",
        "jenis_kampus": "jenis_kampus is null or jenis_kampus in ('negeri','swasta')",
        "ipk_terakhir": "ipk_terakhir is null or (ipk_terakhir >= 0 and ipk_terakhir <= 4)",
        "tujuan_studi": "tujuan_studi is null or tujuan_studi in ('dalam_negeri','luar_negeri','keduanya')",
        "tahun_mulai_mengabdi": "tahun_mulai_mengabdi is null or (tahun_mulai_mengabdi between 1950 and 2100)",
        "openalex_id": "openalex_id is null or openalex_id ~ '^A[0-9]+$'",
    },
    "dosen_instansi": {
        "nomor_identitas": "nomor_identitas ~ '^[0-9]{10,16}$'",
        "jenjang_target": "jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')",
    },
}


def upgrade() -> None:
    for tabel, daftar in BATASAN.items():
        for nama in daftar:
            op.execute(f"alter table {tabel} drop constraint if exists ck_{tabel}_{nama}")
    for tabel, kolom in UBAH.items():
        ganti = ", ".join(
            f"alter column {k} type text using " + (f"to_jsonb({k})::text" if tipe.endswith("[]") else f"{k}::text")
            for k, tipe in kolom.items()
        )
        op.execute(f"alter table {tabel} {ganti}")
    op.execute("alter table pengguna alter column negara_domisili drop default")
    op.execute("alter table sesi_chat alter column judul drop default")

    op.add_column("pengguna", sa.Column("email_sidik", sa.Text()))
    op.add_column("pengguna", sa.Column("foto_pada", sa.DateTime(timezone=True)))
    op.create_unique_constraint("uq_pengguna_email_sidik", "pengguna", ["email_sidik"])
    op.drop_constraint("uq_pengguna_email", "pengguna", type_="unique")

    op.add_column("profil_dosen", sa.Column("nomor_sidik", sa.Text()))
    op.drop_constraint("uq_profil_dosen_identitas", "profil_dosen", type_="unique")
    op.create_unique_constraint("uq_profil_dosen_identitas", "profil_dosen", ["jenis_identitas", "nomor_sidik"])
    op.add_column("dosen_instansi", sa.Column("nomor_sidik", sa.Text()))
    op.drop_constraint("uq_dosen_instansi_identitas", "dosen_instansi", type_="unique")
    op.create_unique_constraint(
        "uq_dosen_instansi_identitas", "dosen_instansi", ["instansi_id", "jenis_identitas", "nomor_sidik"]
    )

    op.add_column("beasiswa", sa.Column("situs_penyelenggara", sa.Text()))


def downgrade() -> None:
    """Hanya untuk basis yang sudah dibuka lagi dengan `python -m scripts.enkripsi_data --buka --terapkan`; bila masih ada
    nilai terenkripsi, perubahan tipe gagal dan seluruh transaksi dibatalkan."""
    op.drop_column("beasiswa", "situs_penyelenggara")
    op.drop_constraint("uq_dosen_instansi_identitas", "dosen_instansi", type_="unique")
    op.drop_constraint("uq_profil_dosen_identitas", "profil_dosen", type_="unique")
    op.drop_column("dosen_instansi", "nomor_sidik")
    op.drop_column("profil_dosen", "nomor_sidik")
    op.create_unique_constraint("uq_profil_dosen_identitas", "profil_dosen", ["jenis_identitas", "nomor_identitas"])
    op.create_unique_constraint(
        "uq_dosen_instansi_identitas", "dosen_instansi", ["instansi_id", "jenis_identitas", "nomor_identitas"]
    )
    op.create_unique_constraint("uq_pengguna_email", "pengguna", ["email"])
    op.drop_column("pengguna", "foto_pada")
    op.drop_column("pengguna", "email_sidik")
    op.execute("alter table pengguna alter column negara_domisili set default 'Indonesia'")
    op.execute("alter table sesi_chat alter column judul set default 'Percakapan baru'")
    op.execute(
        "create function pg_temp.ke_larik(t text) returns text[] language sql as "
        "$$ select case when t is null or t = 'null' then null else array(select jsonb_array_elements_text(t::jsonb)) end $$"
    )
    for tabel, kolom in UBAH.items():
        ganti = ", ".join(
            f"alter column {k} type {tipe} using " + (f"pg_temp.ke_larik({k})" if tipe.endswith("[]") else f"{k}::{tipe}")
            for k, tipe in kolom.items()
        )
        op.execute(f"alter table {tabel} {ganti}")
    for tabel, daftar in BATASAN.items():
        for nama, syarat in daftar.items():
            op.create_check_constraint(op.f(f"ck_{tabel}_{nama}"), tabel, syarat)
