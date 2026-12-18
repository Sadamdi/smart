"""verifikasi dua langkah (TOTP) untuk admin sistem

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-18

Migrasi ini hanya menambah tiga kolom pada tabel pengguna. Admin yang sudah ada perlu mengaktifkan verifikasi dua langkah
dari panel admin sebelum dapat membuka endpoint admin lagi.
"""

import sqlalchemy as sa
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("pengguna", sa.Column("totp_rahasia", sa.LargeBinary(), nullable=True))
    op.add_column("pengguna", sa.Column("totp_aktif", sa.Boolean(), server_default=sa.text("false"), nullable=False))
    op.add_column("pengguna", sa.Column("totp_langkah_terakhir", sa.BigInteger(), nullable=True))


def downgrade() -> None:
    op.drop_column("pengguna", "totp_langkah_terakhir")
    op.drop_column("pengguna", "totp_aktif")
    op.drop_column("pengguna", "totp_rahasia")
