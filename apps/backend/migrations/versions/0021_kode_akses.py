"""jenis dokumen transkrip dan tabel kode akses (undangan admin instansi, atur ulang kata sandi)

Revision ID: 0021
Revises: 0020
Create Date: 2026-12-24

Hanya menambah: tidak ada baris lama yang diubah.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None

JENIS_LAMA = "jenis in ('cv','sertifikat','pengalaman_organisasi')"
JENIS_BARU = "jenis in ('cv','transkrip','sertifikat','pengalaman_organisasi')"


def _ganti_jenis(syarat: str) -> None:
    op.drop_constraint(op.f("ck_dokumen_pengguna_jenis"), "dokumen_pengguna", type_="check")
    op.create_check_constraint(op.f("ck_dokumen_pengguna_jenis"), "dokumen_pengguna", syarat)


def _acuan(kolom: str, sasaran: str, saat_hapus: str) -> sa.Column:
    return sa.Column(
        kolom,
        postgresql.UUID(as_uuid=True),
        sa.ForeignKey(f"{sasaran}.id", name=op.f(f"fk_kode_akses_{kolom}_{sasaran}"), ondelete=saat_hapus),
    )


def upgrade() -> None:
    _ganti_jenis(JENIS_BARU)
    op.create_table(
        "kode_akses",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("jenis", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("email_sidik", sa.Text(), nullable=False),
        sa.Column("kode_sidik", sa.Text()),
        _acuan("instansi_id", "instansi", "CASCADE"),
        _acuan("pengguna_id", "pengguna", "CASCADE"),
        _acuan("dibuat_oleh", "pengguna", "SET NULL"),
        sa.Column("kedaluwarsa_pada", sa.DateTime(timezone=True)),
        sa.Column("dipakai_pada", sa.DateTime(timezone=True)),
        sa.Column("dicabut_pada", sa.DateTime(timezone=True)),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("diubah_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("jenis in ('undangan_admin_instansi','atur_ulang_sandi')", name=op.f("ck_kode_akses_jenis")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_kode_akses")),
        sa.UniqueConstraint("kode_sidik", name="uq_kode_akses_kode_sidik"),
    )
    op.create_index("ix_kode_akses_jenis_email", "kode_akses", ["jenis", "email_sidik"])


def downgrade() -> None:
    op.drop_table("kode_akses")
    op.execute("update dokumen_pengguna set jenis = 'cv' where jenis = 'transkrip'")
    _ganti_jenis(JENIS_LAMA)
