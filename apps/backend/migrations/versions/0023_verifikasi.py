"""tabel verifikasi (kode dan tautan sekali pakai lewat email) dan tanda email terverifikasi

Revision ID: 0023
Revises: 0022
Create Date: 2026-12-25

Hanya menambah: tidak ada baris lama yang diubah.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def _waktu(nama: str, **lain) -> sa.Column:
    return sa.Column(nama, sa.DateTime(timezone=True), **lain)


def upgrade() -> None:
    op.add_column("pengguna", _waktu("email_terverifikasi_pada"))
    # kode 6 angka untuk lupa kata sandi, pendamping tautannya
    op.add_column("kode_akses", sa.Column("pendek_sidik", sa.Text()))
    op.add_column("kode_akses", _waktu("pendek_sampai"))
    op.add_column("kode_akses", sa.Column("percobaan", sa.Integer(), server_default=sa.text("0"), nullable=False))
    op.create_table(
        "verifikasi",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column(
            "pengguna_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("pengguna.id", name=op.f("fk_verifikasi_pengguna_id_pengguna"), ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("tujuan", sa.Text(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("kode_sidik", sa.Text(), nullable=False),
        sa.Column("tautan_sidik", sa.Text(), nullable=False),
        sa.Column("percobaan", sa.Integer(), server_default=sa.text("0"), nullable=False),
        _waktu("kedaluwarsa_pada", nullable=False),
        _waktu("disetujui_pada"),
        _waktu("ditolak_pada"),
        _waktu("dipakai_pada"),
        _waktu("dibuat_pada", server_default=sa.func.now(), nullable=False),
        _waktu("diubah_pada", server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint(
            "tujuan in ('email_akun','ganti_sandi','ganti_email','hapus_akun')", name=op.f("ck_verifikasi_tujuan")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_verifikasi")),
        sa.UniqueConstraint("tautan_sidik", name="uq_verifikasi_tautan_sidik"),
    )
    op.create_index("ix_verifikasi_pengguna_id", "verifikasi", ["pengguna_id", "dibuat_pada"])


def downgrade() -> None:
    op.drop_table("verifikasi")
    for kolom in ("percobaan", "pendek_sampai", "pendek_sidik"):
        op.drop_column("kode_akses", kolom)
    op.drop_column("pengguna", "email_terverifikasi_pada")
