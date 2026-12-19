"""tautan profil riset dan ringkasan publikasi dosen

Revision ID: 0015
Revises: 0014
Create Date: 2026-12-19

Migrasi ini hanya menambah kolom yang boleh kosong pada tabel profil_dosen. Tidak ada baris yang diubah atau dihapus.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None

_KOLOM = ("tautan_scopus", "tautan_scholar", "tautan_sinta", "openalex_id", "publikasi", "publikasi_diperbarui")


def upgrade() -> None:
    op.add_column("profil_dosen", sa.Column("tautan_scopus", sa.Text()))
    op.add_column("profil_dosen", sa.Column("tautan_scholar", sa.Text()))
    op.add_column("profil_dosen", sa.Column("tautan_sinta", sa.Text()))
    op.add_column("profil_dosen", sa.Column("openalex_id", sa.Text()))
    op.add_column("profil_dosen", sa.Column("publikasi", postgresql.JSONB()))
    op.add_column("profil_dosen", sa.Column("publikasi_diperbarui", sa.DateTime(timezone=True)))
    op.create_check_constraint(
        op.f("ck_profil_dosen_openalex_id"), "profil_dosen", "openalex_id is null or openalex_id ~ '^A[0-9]+$'"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_profil_dosen_openalex_id"), "profil_dosen", type_="check")
    for kolom in reversed(_KOLOM):
        op.drop_column("profil_dosen", kolom)
