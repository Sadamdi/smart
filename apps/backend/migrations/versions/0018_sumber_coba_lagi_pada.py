"""waktu coba lagi sumber setelah gangguan layanan AI

Revision ID: 0018
Revises: 0017
Create Date: 2026-12-22

Migrasi ini hanya menambah satu kolom waktu yang boleh kosong pada tabel sumber. Tidak ada baris yang diubah atau dihapus.
Kolom ini diisi bila layanan AI gagal saat sumber dibaca, agar sumber pindah ke belakang antrean tetapi tetap dicoba lagi
pada malam berikutnya tanpa menunggu jadwal mingguannya.
"""

import sqlalchemy as sa
from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("sumber", sa.Column("coba_lagi_pada", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    op.drop_column("sumber", "coba_lagi_pada")
