"""data dosen unggahan admin instansi

Revision ID: 0013
Revises: 0012
Create Date: 2026-12-18

Migrasi ini hanya menambah satu tabel. Tidak ada baris yang diubah atau dihapus.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "dosen_instansi",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("diubah_pada", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column(
            "instansi_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("instansi.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("nama", sa.Text(), nullable=False),
        sa.Column("email", sa.Text()),
        sa.Column("jenis_identitas", sa.Text(), nullable=False),
        sa.Column("nomor_identitas", sa.Text(), nullable=False),
        sa.Column("program_studi", sa.Text()),
        sa.Column("jabatan_fungsional", sa.Text()),
        sa.Column("pendidikan_terakhir", sa.Text()),
        sa.Column("bidang_ilmu", sa.Text()),
        sa.Column("minat_riset", postgresql.ARRAY(sa.Text())),
        sa.Column("jenjang_target", sa.Text()),
        sa.Column("diunggah_oleh", postgresql.UUID(as_uuid=True), sa.ForeignKey("pengguna.id", ondelete="SET NULL")),
        sa.CheckConstraint("jenis_identitas in ('nidn','nuptk')", name=op.f("ck_dosen_instansi_jenis_identitas")),
        sa.CheckConstraint("nomor_identitas ~ '^[0-9]{10,16}$'", name=op.f("ck_dosen_instansi_nomor_identitas")),
        sa.CheckConstraint(
            "jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')",
            name=op.f("ck_dosen_instansi_jenjang_target"),
        ),
        sa.UniqueConstraint("instansi_id", "jenis_identitas", "nomor_identitas", name="uq_dosen_instansi_identitas"),
    )
    op.create_index("ix_dosen_instansi_instansi_id", "dosen_instansi", ["instansi_id"])


def downgrade() -> None:
    op.drop_table("dosen_instansi")
