"""rincian lengkap beasiswa dari laman resminya

Revision ID: 0022
Revises: 0021
Create Date: 2026-12-24

Hanya menambah satu kolom kosong: tidak ada baris lama yang diubah.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("beasiswa", sa.Column("rincian", postgresql.JSONB(), nullable=True))


def downgrade() -> None:
    op.drop_column("beasiswa", "rincian")
