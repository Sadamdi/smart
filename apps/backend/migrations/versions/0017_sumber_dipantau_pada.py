"""waktu pemantauan terakhir pada tabel sumber

Revision ID: 0017
Revises: 0016
Create Date: 2026-12-22

Migrasi ini hanya menambah satu kolom waktu yang boleh kosong pada tabel sumber. Tidak ada baris yang diubah atau dihapus.
Kolom ini dipakai penjadwal untuk memantau sumber secara bertahap sesuai kolom jadwal masing-masing.
"""

import sqlalchemy as sa
from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("sumber", sa.Column("dipantau_pada", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("sumber", "dipantau_pada")
