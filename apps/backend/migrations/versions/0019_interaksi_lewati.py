"""aksi interaksi "lewati" untuk kartu rekomendasi

Revision ID: 0019
Revises: 0018
Create Date: 2026-12-23

Migrasi ini hanya memperluas daftar nilai yang diizinkan pada kolom interaksi.aksi. Tidak ada baris yang diubah.
"""

from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None

LAMA = "aksi in ('klik','simpan','rencana_daftar')"
BARU = "aksi in ('klik','simpan','rencana_daftar','lewati')"


def upgrade() -> None:
    op.drop_constraint(op.f("ck_interaksi_aksi"), "interaksi", type_="check")
    op.create_check_constraint(op.f("ck_interaksi_aksi"), "interaksi", BARU)


def downgrade() -> None:
    op.execute("delete from interaksi where aksi = 'lewati'")
    op.drop_constraint(op.f("ck_interaksi_aksi"), "interaksi", type_="check")
    op.create_check_constraint(op.f("ck_interaksi_aksi"), "interaksi", LAMA)
