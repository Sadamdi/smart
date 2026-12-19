"""kolom syarat beasiswa pada profil dosen

Revision ID: 0014
Revises: 0013
Create Date: 2026-12-19

Migrasi ini hanya menambah kolom yang boleh kosong pada tabel profil_dosen. Tidak ada baris yang diubah atau dihapus.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None

_KOLOM = (
    "tanggal_lahir",
    "status_kepegawaian",
    "jenis_kampus",
    "ipk_terakhir",
    "skor_bahasa",
    "tujuan_studi",
    "negara_tujuan",
    "tahun_mulai_mengabdi",
)

_CEK = {
    "status_kepegawaian": "status_kepegawaian is null or status_kepegawaian in "
    "('tetap_pns','tetap_non_pns','pppk','tidak_tetap')",
    "jenis_kampus": "jenis_kampus is null or jenis_kampus in ('negeri','swasta')",
    "ipk_terakhir": "ipk_terakhir is null or (ipk_terakhir >= 0 and ipk_terakhir <= 4)",
    "tujuan_studi": "tujuan_studi is null or tujuan_studi in ('dalam_negeri','luar_negeri','keduanya')",
    "tahun_mulai_mengabdi": "tahun_mulai_mengabdi is null or (tahun_mulai_mengabdi between 1950 and 2100)",
}


def upgrade() -> None:
    op.add_column("profil_dosen", sa.Column("tanggal_lahir", sa.Date()))
    op.add_column("profil_dosen", sa.Column("status_kepegawaian", sa.Text()))
    op.add_column("profil_dosen", sa.Column("jenis_kampus", sa.Text()))
    op.add_column("profil_dosen", sa.Column("ipk_terakhir", sa.Numeric(3, 2)))
    op.add_column("profil_dosen", sa.Column("skor_bahasa", postgresql.JSONB()))
    op.add_column("profil_dosen", sa.Column("tujuan_studi", sa.Text()))
    op.add_column("profil_dosen", sa.Column("negara_tujuan", postgresql.ARRAY(sa.Text())))
    op.add_column("profil_dosen", sa.Column("tahun_mulai_mengabdi", sa.Integer()))
    for nama, syarat in _CEK.items():
        op.create_check_constraint(op.f(f"ck_profil_dosen_{nama}"), "profil_dosen", syarat)


def downgrade() -> None:
    for nama in _CEK:
        op.drop_constraint(op.f(f"ck_profil_dosen_{nama}"), "profil_dosen", type_="check")
    for kolom in reversed(_KOLOM):
        op.drop_column("profil_dosen", kolom)
