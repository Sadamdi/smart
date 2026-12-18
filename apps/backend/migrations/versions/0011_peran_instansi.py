"""peran dosen dan admin instansi: tabel instansi, profil dosen, pengajuan peran, log audit

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-18

Migrasi ini hanya menambah. Tidak ada baris yang diubah atau dihapus: pengguna lama tetap berperan mahasiswa atau admin.
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def _id_dan_waktu() -> list[sa.Column]:
    return [
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("diubah_pada", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    ]


def _ke(tabel: str, ondelete: str = "CASCADE") -> sa.ForeignKey:
    return sa.ForeignKey(f"{tabel}.id", ondelete=ondelete)


# Nama batasan ditandai op.f agar tidak diberi awalan lagi oleh konvensi penamaan di app.models.base.
def upgrade() -> None:
    op.drop_constraint(op.f("ck_pengguna_peran"), "pengguna", type_="check")
    op.create_check_constraint(
        op.f("ck_pengguna_peran"), "pengguna", "peran in ('mahasiswa','dosen','admin_instansi','admin')"
    )

    op.create_table(
        "instansi",
        *_id_dan_waktu(),
        sa.Column("nama", sa.Text(), nullable=False),
        sa.Column("jenis", sa.Text(), nullable=False, server_default="perguruan_tinggi"),
        sa.Column("domain_surel", sa.Text()),
        sa.Column("status", sa.Text(), nullable=False, server_default="menunggu"),
        sa.CheckConstraint("jenis in ('perguruan_tinggi','lembaga','asosiasi')", name=op.f("ck_instansi_jenis")),
        sa.CheckConstraint("status in ('menunggu','terverifikasi','ditolak')", name=op.f("ck_instansi_status")),
        sa.UniqueConstraint("nama", name="uq_instansi_nama"),
    )

    op.add_column(
        "pengguna",
        sa.Column("instansi_id", postgresql.UUID(as_uuid=True), _ke("instansi", "SET NULL"), nullable=True),
    )

    op.create_table(
        "profil_dosen",
        *_id_dan_waktu(),
        sa.Column("pengguna_id", postgresql.UUID(as_uuid=True), _ke("pengguna"), nullable=False),
        sa.Column("jenis_identitas", sa.Text(), nullable=False),
        sa.Column("nomor_identitas", sa.Text(), nullable=False),
        sa.Column("jabatan_fungsional", sa.Text()),
        sa.Column("pendidikan_terakhir", sa.Text()),
        sa.Column("bidang_ilmu", sa.Text()),
        sa.Column("minat_riset", postgresql.ARRAY(sa.Text())),
        sa.Column("jenjang_target", sa.Text()),
        sa.Column("orcid", sa.Text()),
        sa.Column("asal", sa.Text(), nullable=False, server_default="mandiri"),
        sa.CheckConstraint("jenis_identitas in ('nidn','nuptk')", name=op.f("ck_profil_dosen_jenis_identitas")),
        sa.CheckConstraint("nomor_identitas ~ '^[0-9]{10,16}$'", name=op.f("ck_profil_dosen_nomor_identitas")),
        sa.CheckConstraint(
            "jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')",
            name=op.f("ck_profil_dosen_jenjang_target"),
        ),
        sa.CheckConstraint("asal in ('mandiri','unggahan_instansi')", name=op.f("ck_profil_dosen_asal")),
        sa.UniqueConstraint("pengguna_id", name="uq_profil_dosen_pengguna_id"),
        sa.UniqueConstraint("jenis_identitas", "nomor_identitas", name="uq_profil_dosen_identitas"),
    )

    op.create_table(
        "pengajuan_peran",
        *_id_dan_waktu(),
        sa.Column("pengguna_id", postgresql.UUID(as_uuid=True), _ke("pengguna"), nullable=False),
        sa.Column("instansi_id", postgresql.UUID(as_uuid=True), _ke("instansi"), nullable=False),
        sa.Column("peran_diminta", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="menunggu"),
        sa.Column("alasan", sa.Text()),
        sa.Column("diputuskan_oleh", postgresql.UUID(as_uuid=True), _ke("pengguna", "SET NULL")),
        sa.Column("diputuskan_pada", sa.DateTime(timezone=True)),
        sa.Column("catatan_keputusan", sa.Text()),
        sa.CheckConstraint("peran_diminta in ('admin_instansi')", name=op.f("ck_pengajuan_peran_peran_diminta")),
        sa.CheckConstraint("status in ('menunggu','disetujui','ditolak')", name=op.f("ck_pengajuan_peran_status")),
    )
    op.create_index("ix_pengajuan_peran_status", "pengajuan_peran", ["status"])
    op.create_index(
        "uq_pengajuan_peran_menunggu",
        "pengajuan_peran",
        ["pengguna_id", "peran_diminta"],
        unique=True,
        postgresql_where=sa.text("status = 'menunggu'"),
    )

    op.create_table(
        "log_audit",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("pelaku_id", postgresql.UUID(as_uuid=True), _ke("pengguna", "SET NULL")),
        sa.Column("aksi", sa.Text(), nullable=False),
        sa.Column("sasaran", sa.Text()),
        sa.Column("sasaran_id", postgresql.UUID(as_uuid=True)),
        sa.Column("instansi_id", postgresql.UUID(as_uuid=True), _ke("instansi", "SET NULL")),
        sa.Column("rincian", postgresql.JSONB()),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_log_audit_dibuat_pada", "log_audit", ["dibuat_pada"])
    op.create_index("ix_log_audit_pelaku_id", "log_audit", ["pelaku_id"])


def downgrade() -> None:
    op.drop_table("log_audit")
    op.drop_table("pengajuan_peran")
    op.drop_table("profil_dosen")
    op.drop_column("pengguna", "instansi_id")
    op.drop_table("instansi")
    # Pengguna berperan baru dikembalikan ke mahasiswa agar batasan lama dapat dipasang lagi.
    op.execute("update pengguna set peran = 'mahasiswa' where peran in ('dosen','admin_instansi')")
    op.drop_constraint(op.f("ck_pengguna_peran"), "pengguna", type_="check")
    op.create_check_constraint(op.f("ck_pengguna_peran"), "pengguna", "peran in ('mahasiswa','admin')")
