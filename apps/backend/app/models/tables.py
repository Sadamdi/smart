"""Model 20 tabel SMART (13 tabel rancangan, pengaturan sistem, sesi chat, memori, tugas, perangkat, dan empat tabel peran). Sumber: Dokument/01-Arsitektur/02-SKEMA-DATABASE.md dan Dokumen Perancangan DP-SM-001.

Enumerasi disimpan sebagai text dengan CheckConstraint (bukan tipe enum) agar nilai baru mudah ditambahkan lewat migrasi.
"""

import uuid
from datetime import date, datetime
from decimal import Decimal

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    SmallInteger,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import DIMENSI_VEKTOR, Base, IdMixin, WaktuMixin


def _fk(tabel: str, **kw):
    return mapped_column(UUID(as_uuid=True), ForeignKey(f"{tabel}.id", ondelete="CASCADE"), nullable=False, **kw)


class Pengguna(IdMixin, WaktuMixin, Base):
    __tablename__ = "pengguna"
    __table_args__ = (
        CheckConstraint("peran in ('mahasiswa','dosen','admin_instansi','admin')", name="peran"),
        CheckConstraint("jenis_kampus is null or jenis_kampus in ('negeri','swasta')", name="jenis_kampus"),
        CheckConstraint("jenjang is null or jenjang in ('D3','D4','S1','S2','S3')", name="jenjang"),
        CheckConstraint("semester is null or semester between 1 and 14", name="semester"),
        CheckConstraint("ipk is null or ipk between 0 and 4", name="ipk"),
        CheckConstraint("ips_terakhir is null or ips_terakhir between 0 and 4", name="ips_terakhir"),
    )

    email: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    kata_sandi: Mapped[str] = mapped_column(Text, nullable=False)
    # mahasiswa (termasuk umum), dosen, admin_instansi (perlu persetujuan admin sistem), admin (admin sistem)
    peran: Mapped[str] = mapped_column(Text, nullable=False, server_default="mahasiswa")
    # instansi tempat pengguna bernaung; wajib untuk admin_instansi, opsional untuk dosen dan mahasiswa
    instansi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("instansi.id", ondelete="SET NULL"))
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    tanggal_lahir: Mapped[date | None] = mapped_column(Date)
    kota_domisili: Mapped[str | None] = mapped_column(Text)
    # domisili terstruktur: negara dari daftar referensi, provinsi hanya bila negara Indonesia (lihat rekomendasi/wilayah.py)
    negara_domisili: Mapped[str | None] = mapped_column(Text, server_default="Indonesia")
    provinsi_domisili: Mapped[str | None] = mapped_column(Text)
    kampus: Mapped[str | None] = mapped_column(Text)
    jenis_kampus: Mapped[str | None] = mapped_column(Text)
    program_studi: Mapped[str | None] = mapped_column(Text)
    jenjang: Mapped[str | None] = mapped_column(Text)
    semester: Mapped[int | None] = mapped_column(SmallInteger)
    ipk: Mapped[Decimal | None] = mapped_column(Numeric(3, 2))
    ips_terakhir: Mapped[Decimal | None] = mapped_column(Numeric(3, 2))
    minat: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    # kolom opsional untuk aturan kelayakan (keputusan 26 Oktober 2026)
    penghasilan_orang_tua: Mapped[int | None] = mapped_column()
    skor_bahasa: Mapped[dict | None] = mapped_column(JSONB)
    kewarganegaraan: Mapped[str | None] = mapped_column(Text)
    # profil tambahan (sensitif): hanya dipakai untuk kemiripan dan tidak dikirim ke layanan AI
    kondisi_khusus: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    catatan_tambahan: Mapped[str | None] = mapped_column(Text)
    # profil lanjutan: asal daerah dan sekolah, organisasi, prestasi, sertifikat, keahlian, target studi (lihat schemas.pengguna)
    profil_lanjutan: Mapped[dict | None] = mapped_column(JSONB)
    vektor_profil = mapped_column(Vector(DIMENSI_VEKTOR))
    # dinaikkan saat logout atau ganti kata sandi sehingga semua token lama tidak berlaku lagi
    versi_token: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    # verifikasi dua langkah (TOTP): rahasia terenkripsi AES-GCM, langkah waktu terakhir dipakai agar kode tidak bisa diulang
    totp_rahasia: Mapped[bytes | None] = mapped_column(LargeBinary)
    totp_aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    totp_langkah_terakhir: Mapped[int | None] = mapped_column(BigInteger)
    # saklar utama memori: bila mati, chatbot tidak memakai memori sama sekali
    memori_aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    preferensi_notifikasi: Mapped[dict] = mapped_column(
        JSONB, nullable=False, server_default=text('\'{"email": true, "push": true}\'::jsonb')
    )


class DokumenPengguna(IdMixin, WaktuMixin, Base):
    __tablename__ = "dokumen_pengguna"
    __table_args__ = (
        CheckConstraint("jenis in ('cv','sertifikat','pengalaman_organisasi')", name="jenis"),
        CheckConstraint("status_baca in ('menunggu','selesai','gagal')", name="status_baca"),
        CheckConstraint("asal in ('profil','chat')", name="asal"),
        Index("ix_dokumen_pengguna_pengguna_id", "pengguna_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    nama_berkas: Mapped[str] = mapped_column(Text, nullable=False)
    lokasi_penyimpanan: Mapped[str] = mapped_column(Text, nullable=False)
    hasil_baca: Mapped[dict | None] = mapped_column(JSONB)
    status_baca: Mapped[str] = mapped_column(Text, nullable=False, server_default="menunggu")
    tanggal_unggah: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"), nullable=False)
    # 'profil': diunggah dari halaman Dokumen (tidak dihapus otomatis); 'chat': lampiran chat (dibersihkan bila tak dipakai)
    asal: Mapped[str] = mapped_column(Text, nullable=False, server_default="profil")
    terakhir_dipakai: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Sumber(IdMixin, WaktuMixin, Base):
    __tablename__ = "sumber"
    __table_args__ = (
        CheckConstraint("jenis in ('pantau_otomatis','tautan_keluar','input_manual','rujukan')", name="jenis"),
        CheckConstraint("status_terakhir in ('berhasil','gagal','belum_pernah')", name="status_terakhir"),
    )

    nama: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    negara: Mapped[str | None] = mapped_column(Text)
    jadwal: Mapped[str | None] = mapped_column(Text)  # ekspresi cron, kosong bila tidak dipantau
    status_terakhir: Mapped[str] = mapped_column(Text, nullable=False, server_default="belum_pernah")
    aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    # jumlah perayapan gagal berturut-turut; kembali nol setelah berhasil, untuk melacak sumber bermasalah
    gagal_beruntun: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    # waktu pemantauan terakhir (berhasil atau gagal); bersama kolom jadwal menentukan kapan sumber dipantau lagi
    dipantau_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # diisi hanya bila layanan AI terganggu saat sumber ini dibaca: dicoba lagi mulai waktu ini tanpa menunggu jadwalnya
    coba_lagi_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Beasiswa(IdMixin, WaktuMixin, Base):
    __tablename__ = "beasiswa"
    __table_args__ = (
        CheckConstraint("status in ('menunggu_validasi','terbit','kedaluwarsa','ditolak')", name="status"),
        UniqueConstraint("sumber_id", "sidik_isi", name="uq_beasiswa_sumber_id_sidik_isi"),
        Index("ix_beasiswa_status_tenggat", "status", "tenggat"),
        Index("ix_beasiswa_sumber_id", "sumber_id"),
        Index(
            "ix_beasiswa_vektor",
            "vektor",
            postgresql_using="hnsw",
            postgresql_with={"m": 16, "ef_construction": 64},
            postgresql_ops={"vektor": "vector_cosine_ops"},
        ),
    )

    sumber_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sumber.id"), nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    penyelenggara: Mapped[str | None] = mapped_column(Text)
    negara: Mapped[str | None] = mapped_column(Text)
    jenjang: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    manfaat: Mapped[str | None] = mapped_column(Text)
    tenggat: Mapped[date | None] = mapped_column(Date)
    tautan_resmi: Mapped[str] = mapped_column(Text, nullable=False)
    tanggal_diperiksa: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="menunggu_validasi")
    alasan_ditandai: Mapped[str | None] = mapped_column(Text)
    sidik_isi: Mapped[str | None] = mapped_column(Text)
    # diisi sekali saat validasi AI selesai; beasiswa yang sama tidak diproses ulang
    divalidasi_ai_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    vektor = mapped_column(Vector(DIMENSI_VEKTOR))


class Persyaratan(IdMixin, WaktuMixin, Base):
    __tablename__ = "persyaratan"
    __table_args__ = (
        CheckConstraint(
            "jenis in ('ipk_minimum','semester_minimum','semester_maksimum','jenjang','jenis_kampus','domisili',"
            "'usia_maksimum','sertifikat_bahasa','penghasilan_maksimum','kewarganegaraan','berkas_pendukung','lainnya')",
            name="jenis",
        ),
        Index("ix_persyaratan_beasiswa_id", "beasiswa_id"),
    )

    beasiswa_id: Mapped[uuid.UUID] = _fk("beasiswa")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    nilai_batas: Mapped[dict | None] = mapped_column(JSONB)
    dapat_dikejar: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class BerkasWajib(IdMixin, WaktuMixin, Base):
    __tablename__ = "berkas_wajib"
    __table_args__ = (Index("ix_berkas_wajib_beasiswa_id", "beasiswa_id"),)

    beasiswa_id: Mapped[uuid.UUID] = _fk("beasiswa")
    nama_berkas: Mapped[str] = mapped_column(Text, nullable=False)


class ChecklistPengguna(IdMixin, WaktuMixin, Base):
    __tablename__ = "checklist_pengguna"
    __table_args__ = (UniqueConstraint("pengguna_id", "berkas_wajib_id", name="uq_checklist_pengguna_pengguna_berkas"),)

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    berkas_wajib_id: Mapped[uuid.UUID] = _fk("berkas_wajib")
    selesai: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class Rekomendasi(IdMixin, WaktuMixin, Base):
    __tablename__ = "rekomendasi"
    __table_args__ = (
        CheckConstraint("kategori in ('memenuhi','hampir_memenuhi','belum_memenuhi')", name="kategori"),
        CheckConstraint("skor between 0 and 1", name="skor"),
        UniqueConstraint("pengguna_id", "beasiswa_id", name="uq_rekomendasi_pengguna_beasiswa"),
        Index("ix_rekomendasi_pengguna_kategori", "pengguna_id", "kategori"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    beasiswa_id: Mapped[uuid.UUID] = _fk("beasiswa")
    skor: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    skor_kelayakan: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    skor_kemiripan: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    kategori: Mapped[str] = mapped_column(Text, nullable=False)
    alasan: Mapped[list | None] = mapped_column(JSONB)
    catatan_kekurangan: Mapped[list | None] = mapped_column(JSONB)
    versi_model: Mapped[str | None] = mapped_column(Text)


class Interaksi(IdMixin, WaktuMixin, Base):
    __tablename__ = "interaksi"
    __table_args__ = (
        CheckConstraint("aksi in ('klik','simpan','rencana_daftar','lewati')", name="aksi"),
        CheckConstraint(
            "status_rencana is null or status_rencana in ('akan_daftar','sudah_daftar','tidak_jadi')",
            name="status_rencana",
        ),
        Index("ix_interaksi_pengguna_beasiswa", "pengguna_id", "beasiswa_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    beasiswa_id: Mapped[uuid.UUID] = _fk("beasiswa")
    aksi: Mapped[str] = mapped_column(Text, nullable=False)
    status_rencana: Mapped[str | None] = mapped_column(Text)
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"), nullable=False)


class Notifikasi(IdMixin, WaktuMixin, Base):
    __tablename__ = "notifikasi"
    __table_args__ = (
        CheckConstraint("jenis in ('tenggat','beasiswa_baru')", name="jenis"),
        CheckConstraint("kanal in ('email','push')", name="kanal"),
        # satu pengingat per pengguna, beasiswa, jenis, kanal, dan tanggal acuan agar tidak terkirim ganda
        UniqueConstraint("pengguna_id", "beasiswa_id", "jenis", "kanal", "tanggal_acuan", name="uq_notifikasi_pengingat"),
        Index("ix_notifikasi_pengguna_dibaca", "pengguna_id", "dibaca"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    beasiswa_id: Mapped[uuid.UUID] = _fk("beasiswa")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    kanal: Mapped[str] = mapped_column(Text, nullable=False)
    tanggal_acuan: Mapped[date] = mapped_column(Date, nullable=False)
    waktu_kirim: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    dibaca: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class SesiChat(IdMixin, WaktuMixin, Base):
    """Satu percakapan bernama (seperti utas di ChatGPT). Judul dibuat AI dari topik setelah tanya jawab pertama selama
    pengguna belum mengubahnya sendiri. [klien_id] memetakan sesi yang dibuat di ponsel saat luring agar sinkron idempoten."""

    __tablename__ = "sesi_chat"
    __table_args__ = (
        Index("ix_sesi_chat_pengguna_id", "pengguna_id"),
        Index("uq_sesi_chat_klien", "pengguna_id", "klien_id", unique=True, postgresql_where=text("klien_id is not null")),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    judul: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'Percakapan baru'"))
    judul_otomatis: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    klien_id: Mapped[str | None] = mapped_column(Text)


class Percakapan(IdMixin, WaktuMixin, Base):
    __tablename__ = "percakapan"
    __table_args__ = (
        CheckConstraint("char_length(pesan) <= 2000", name="pesan_maks"),
        Index("ix_percakapan_pengguna_id", "pengguna_id"),
        Index("ix_percakapan_sesi_id", "sesi_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    sesi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("sesi_chat.id", ondelete="CASCADE"))
    pesan: Mapped[str] = mapped_column(Text, nullable=False)
    jawaban: Mapped[str | None] = mapped_column(Text)
    rujukan_beasiswa_id: Mapped[list[uuid.UUID] | None] = mapped_column(ARRAY(UUID(as_uuid=True)))
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"), nullable=False)


class MemoriPengguna(IdMixin, WaktuMixin, Base):
    """Fakta tentang pengguna yang dipelajari dari dokumen (CV, sertifikat, penghargaan) dan percakapan; dipakai chatbot
    dan rekomendasi. Pengguna dapat melihat dan menghapusnya."""

    __tablename__ = "memori_pengguna"
    __table_args__ = (
        CheckConstraint(
            "jenis in ('keahlian','prestasi','organisasi','sertifikat','pengalaman','minat','kepribadian','lainnya')",
            name="jenis",
        ),
        CheckConstraint("char_length(isi) <= 500", name="isi_maks"),
        Index("ix_memori_pengguna_pengguna_id", "pengguna_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    isi: Mapped[str] = mapped_column(Text, nullable=False)
    # asal fakta: id dokumen atau "chat"
    sumber: Mapped[str | None] = mapped_column(Text)
    # dapat dimatikan per butir: butir nonaktif tidak dipakai chatbot (lebih cepat, tetapi kurang personal)
    aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    # terakhir masuk ke konteks chatbot; dasar pembersihan butir otomatis yang dinonaktifkan dan tak terpakai
    terakhir_dipakai: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TugasPribadi(IdMixin, WaktuMixin, Base):
    __tablename__ = "tugas_pribadi"
    __table_args__ = (Index("ix_tugas_pribadi_pengguna_tanggal", "pengguna_id", "tanggal"),)

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    judul: Mapped[str] = mapped_column(Text, nullable=False)
    tanggal: Mapped[date] = mapped_column(Date, nullable=False)
    selesai: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class PerangkatPush(IdMixin, WaktuMixin, Base):
    __tablename__ = "perangkat_push"
    __table_args__ = (
        CheckConstraint("platform in ('android','ios','web')", name="platform"),
        UniqueConstraint("token", name="uq_perangkat_push_token"),
        Index("ix_perangkat_push_pengguna_id", "pengguna_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    token: Mapped[str] = mapped_column(Text, nullable=False)
    platform: Mapped[str] = mapped_column(Text, nullable=False)
    aktif: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class Pengaturan(Base):
    """Pengaturan sistem berbentuk kunci dan nilai, misalnya saklar validasi otomatis oleh AI."""

    __tablename__ = "pengaturan"

    kunci: Mapped[str] = mapped_column(Text, primary_key=True)
    nilai: Mapped[dict] = mapped_column(JSONB, nullable=False)
    diubah_pada: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class Instansi(IdMixin, WaktuMixin, Base):
    """Perguruan tinggi atau lembaga. Data dosen yang diunggah admin instansi hanya terlihat untuk instansinya sendiri."""

    __tablename__ = "instansi"
    __table_args__ = (
        CheckConstraint("jenis in ('perguruan_tinggi','lembaga','asosiasi')", name="jenis"),
        CheckConstraint("status in ('menunggu','terverifikasi','ditolak')", name="status"),
        UniqueConstraint("nama", name="uq_instansi_nama"),
    )

    nama: Mapped[str] = mapped_column(Text, nullable=False)
    jenis: Mapped[str] = mapped_column(Text, nullable=False, server_default="perguruan_tinggi")
    # domain surel resmi, dipakai admin sistem saat memeriksa pengajuan admin instansi
    domain_surel: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="menunggu")


class ProfilDosen(IdMixin, WaktuMixin, Base):
    """Profil akademik dosen. Nomor identitas boleh NIDN atau NUPTK; diisi dosen sendiri atau oleh admin instansinya."""

    __tablename__ = "profil_dosen"
    __table_args__ = (
        CheckConstraint("jenis_identitas in ('nidn','nuptk')", name="jenis_identitas"),
        CheckConstraint("nomor_identitas ~ '^[0-9]{10,16}$'", name="nomor_identitas"),
        CheckConstraint("jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')", name="jenjang_target"),
        CheckConstraint("asal in ('mandiri','unggahan_instansi')", name="asal"),
        CheckConstraint(
            "status_kepegawaian is null or status_kepegawaian in ('tetap_pns','tetap_non_pns','pppk','tidak_tetap')",
            name="status_kepegawaian",
        ),
        CheckConstraint("jenis_kampus is null or jenis_kampus in ('negeri','swasta')", name="jenis_kampus"),
        CheckConstraint("ipk_terakhir is null or (ipk_terakhir >= 0 and ipk_terakhir <= 4)", name="ipk_terakhir"),
        CheckConstraint(
            "tujuan_studi is null or tujuan_studi in ('dalam_negeri','luar_negeri','keduanya')", name="tujuan_studi"
        ),
        CheckConstraint(
            "tahun_mulai_mengabdi is null or (tahun_mulai_mengabdi between 1950 and 2100)", name="tahun_mulai_mengabdi"
        ),
        CheckConstraint("openalex_id is null or openalex_id ~ '^A[0-9]+$'", name="openalex_id"),
        UniqueConstraint("pengguna_id", name="uq_profil_dosen_pengguna_id"),
        UniqueConstraint("jenis_identitas", "nomor_identitas", name="uq_profil_dosen_identitas"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    nomor_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    jabatan_fungsional: Mapped[str | None] = mapped_column(Text)
    pendidikan_terakhir: Mapped[str | None] = mapped_column(Text)
    bidang_ilmu: Mapped[str | None] = mapped_column(Text)
    minat_riset: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    jenjang_target: Mapped[str | None] = mapped_column(Text)
    # ORCID diisi dosen sendiri dengan persetujuannya; tidak diambil otomatis dari PDDikti atau SINTA
    orcid: Mapped[str | None] = mapped_column(Text)
    asal: Mapped[str] = mapped_column(Text, nullable=False, server_default="mandiri")
    # Kolom di bawah dipakai mesin rekomendasi untuk memeriksa syarat beasiswa dosen.
    tanggal_lahir: Mapped[date | None] = mapped_column(Date)
    status_kepegawaian: Mapped[str | None] = mapped_column(Text)
    jenis_kampus: Mapped[str | None] = mapped_column(Text)
    ipk_terakhir: Mapped[Decimal | None] = mapped_column(Numeric(3, 2))
    skor_bahasa: Mapped[dict | None] = mapped_column(JSONB)
    tujuan_studi: Mapped[str | None] = mapped_column(Text)
    negara_tujuan: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    tahun_mulai_mengabdi: Mapped[int | None] = mapped_column(Integer)
    # Tautan profil riset hanya disimpan dan ditampilkan; tidak diambil otomatis karena Scopus butuh langganan institusi,
    # sedangkan Google Scholar dan SINTA tidak menyediakan API publik.
    tautan_scopus: Mapped[str | None] = mapped_column(Text)
    tautan_scholar: Mapped[str | None] = mapped_column(Text)
    tautan_sinta: Mapped[str | None] = mapped_column(Text)
    # Ringkasan publikasi diambil dari OpenAlex (API terbuka) memakai ORCID atau ID OpenAlex atas permintaan dosen.
    openalex_id: Mapped[str | None] = mapped_column(Text)
    publikasi: Mapped[dict | None] = mapped_column(JSONB)
    publikasi_diperbarui: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class DosenInstansi(IdMixin, WaktuMixin, Base):
    """Data dosen yang diunggah admin instansi. Hanya terlihat oleh admin instansi yang sama.

    Baris ini bukan akun. Dosen tetap mendaftar sendiri dan mengisi profilnya; data unggahan dipakai untuk ringkasan
    instansi dan kelak untuk menawarkan isian awal kepada dosen yang bersangkutan.
    """

    __tablename__ = "dosen_instansi"
    __table_args__ = (
        CheckConstraint("jenis_identitas in ('nidn','nuptk')", name="jenis_identitas"),
        CheckConstraint("nomor_identitas ~ '^[0-9]{10,16}$'", name="nomor_identitas"),
        CheckConstraint("jenjang_target is null or jenjang_target in ('S2','S3','pascadoktoral')", name="jenjang_target"),
        UniqueConstraint("instansi_id", "jenis_identitas", "nomor_identitas", name="uq_dosen_instansi_identitas"),
        Index("ix_dosen_instansi_instansi_id", "instansi_id"),
    )

    instansi_id: Mapped[uuid.UUID] = _fk("instansi")
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str | None] = mapped_column(Text)
    jenis_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    nomor_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    program_studi: Mapped[str | None] = mapped_column(Text)
    jabatan_fungsional: Mapped[str | None] = mapped_column(Text)
    pendidikan_terakhir: Mapped[str | None] = mapped_column(Text)
    bidang_ilmu: Mapped[str | None] = mapped_column(Text)
    minat_riset: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    jenjang_target: Mapped[str | None] = mapped_column(Text)
    diunggah_oleh: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL")
    )


class PengajuanPeran(IdMixin, WaktuMixin, Base):
    """Pengajuan peran yang perlu diputuskan admin sistem, misalnya admin instansi."""

    __tablename__ = "pengajuan_peran"
    __table_args__ = (
        CheckConstraint("peran_diminta in ('admin_instansi')", name="peran_diminta"),
        CheckConstraint("status in ('menunggu','disetujui','ditolak')", name="status"),
        Index("ix_pengajuan_peran_status", "status"),
        Index(
            "uq_pengajuan_peran_menunggu",
            "pengguna_id",
            "peran_diminta",
            unique=True,
            postgresql_where=text("status = 'menunggu'"),
        ),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    instansi_id: Mapped[uuid.UUID] = _fk("instansi")
    peran_diminta: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="menunggu")
    alasan: Mapped[str | None] = mapped_column(Text)
    diputuskan_oleh: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL")
    )
    diputuskan_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    catatan_keputusan: Mapped[str | None] = mapped_column(Text)


class LogAudit(IdMixin, Base):
    """Jejak tindakan berhak tinggi (persetujuan peran, unggah massal, perubahan sumber). Hanya ditambah, tidak diubah."""

    __tablename__ = "log_audit"
    __table_args__ = (
        Index("ix_log_audit_dibuat_pada", "dibuat_pada"),
        Index("ix_log_audit_pelaku_id", "pelaku_id"),
    )

    pelaku_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL"))
    aksi: Mapped[str] = mapped_column(Text, nullable=False)
    sasaran: Mapped[str | None] = mapped_column(Text)
    sasaran_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    instansi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("instansi.id", ondelete="SET NULL"))
    rincian: Mapped[dict | None] = mapped_column(JSONB)
    dibuat_pada: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


TABEL_SMART = [
    "pengguna",
    "dokumen_pengguna",
    "sumber",
    "beasiswa",
    "persyaratan",
    "berkas_wajib",
    "checklist_pengguna",
    "rekomendasi",
    "interaksi",
    "notifikasi",
    "sesi_chat",
    "percakapan",
    "memori_pengguna",
    "tugas_pribadi",
    "perangkat_push",
    "pengaturan",
    "instansi",
    "profil_dosen",
    "pengajuan_peran",
    "log_audit",
    "dosen_instansi",
]
