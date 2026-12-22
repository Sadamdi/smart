"""jumlah gagal beruntun pada tabel sumber

Revision ID: 0016
Revises: 0015
Create Date: 2026-12-22

Migrasi ini hanya menambah satu kolom bilangan dengan nilai bawaan 0 pada tabel sumber. Tidak ada baris yang diubah atau
dihapus. Sumber yang status terakhirnya gagal dimulai dari 1 agar langsung terlihat sebagai sumber bermasalah.
"""

import sqlalchemy as sa
from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("sumber", sa.Column("gagal_beruntun", sa.Integer(), nullable=False, server_default=sa.text("0")))
    op.execute("update sumber set gagal_beruntun = 1 where status_terakhir = 'gagal'")


def downgrade() -> None:
    op.drop_column("sumber", "gagal_beruntun")
