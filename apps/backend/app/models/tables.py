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
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.core.kolom import Rahasia, sidik
from app.models.base import DIMENSI_VEKTOR, Base, IdMixin, WaktuMixin


def _fk(tabel: str, **kw):
    return mapped_column(UUID(as_uuid=True), ForeignKey(f"{tabel}.id", ondelete="CASCADE"), nullable=False, **kw)


def preferensi_awal() -> dict:
    """Pengingat lewat email mati sampai pengguna menyalakannya sendiri di Pengaturan."""
    return {"email": False, "push": True}


class Pengguna(IdMixin, WaktuMixin, Base):
    __tablename__ = "pengguna"
    __table_args__ = (CheckConstraint("peran in ('mahasiswa','dosen','admin_instansi','admin')", name="peran"),)

    email: Mapped[str] = mapped_column(Rahasia("pengguna.email"), nullable=False)
    # sidik berkunci dari email (huruf kecil): dasar pencarian saat masuk dan penjaga agar satu email satu akun
    email_sidik: Mapped[str | None] = mapped_column(Text, unique=True)
    kata_sandi: Mapped[str] = mapped_column(Text, nullable=False)
    # mahasiswa (termasuk umum), dosen, admin_instansi (perlu persetujuan admin sistem), admin (admin sistem)
    peran: Mapped[str] = mapped_column(Text, nullable=False, server_default="mahasiswa")
    # instansi tempat pengguna bernaung; wajib untuk admin_instansi, opsional untuk dosen dan mahasiswa
    instansi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("instansi.id", ondelete="SET NULL"))
    nama: Mapped[str] = mapped_column(Rahasia("pengguna.nama"), nullable=False)
    tanggal_lahir: Mapped[date | None] = mapped_column(Rahasia("pengguna.tanggal_lahir", "tanggal"))
    kota_domisili: Mapped[str | None] = mapped_column(Rahasia("pengguna.kota_domisili"))
    # domisili terstruktur: negara dari daftar referensi, provinsi hanya bila negara Indonesia (lihat rekomendasi/wilayah.py)
    negara_domisili: Mapped[str | None] = mapped_column(Rahasia("pengguna.negara_domisili"), default="Indonesia")
    provinsi_domisili: Mapped[str | None] = mapped_column(Rahasia("pengguna.provinsi_domisili"))
    kampus: Mapped[str | None] = mapped_column(Rahasia("pengguna.kampus"))
    jenis_kampus: Mapped[str | None] = mapped_column(Rahasia("pengguna.jenis_kampus"))
    program_studi: Mapped[str | None] = mapped_column(Rahasia("pengguna.program_studi"))
    jenjang: Mapped[str | None] = mapped_column(Rahasia("pengguna.jenjang"))
    semester: Mapped[int | None] = mapped_column(Rahasia("pengguna.semester", "bulat"))
    ipk: Mapped[Decimal | None] = mapped_column(Rahasia("pengguna.ipk", "desimal"))
    ips_terakhir: Mapped[Decimal | None] = mapped_column(Rahasia("pengguna.ips_terakhir", "desimal"))
    minat: Mapped[list[str] | None] = mapped_column(Rahasia("pengguna.minat", "json"))
    # kolom opsional untuk aturan kelayakan (keputusan 26 Oktober 2026)
    penghasilan_orang_tua: Mapped[int | None] = mapped_column(Rahasia("pengguna.penghasilan_orang_tua", "bulat"))
    skor_bahasa: Mapped[dict | None] = mapped_column(Rahasia("pengguna.skor_bahasa", "json"))
    kewarganegaraan: Mapped[str | None] = mapped_column(Rahasia("pengguna.kewarganegaraan"))
    # profil tambahan (sensitif): hanya dipakai untuk kemiripan dan tidak dikirim ke layanan AI
    kondisi_khusus: Mapped[list[str] | None] = mapped_column(Rahasia("pengguna.kondisi_khusus", "json"))
    catatan_tambahan: Mapped[str | None] = mapped_column(Rahasia("pengguna.catatan_tambahan"))
    # profil lanjutan: asal daerah dan sekolah, organisasi, prestasi, sertifikat, keahlian, target studi (lihat schemas.pengguna)
    profil_lanjutan: Mapped[dict | None] = mapped_column(Rahasia("pengguna.profil_lanjutan", "json"))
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
        JSONB,
        nullable=False,
        default=preferensi_awal,
        server_default=text('\'{"email": true, "push": true}\'::jsonb'),
    )
    # foto profil: waktu unggah terakhir (sekaligus versi untuk tembolok); berkasnya terenkripsi di server
    foto_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # kapan pemilik membuktikan alamat email ini miliknya lewat kode atau tautan; kosong berarti belum
    email_terverifikasi_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    @validates("email")
    def _sidik_email(self, _: str, nilai: str) -> str:
        self.email_sidik = sidik(nilai, "email")
        return nilai


class DokumenPengguna(IdMixin, WaktuMixin, Base):
    __tablename__ = "dokumen_pengguna"
    __table_args__ = (
        CheckConstraint("jenis in ('cv','transkrip','sertifikat','pengalaman_organisasi')", name="jenis"),
        CheckConstraint("status_baca in ('menunggu','selesai','gagal')", name="status_baca"),
        CheckConstraint("asal in ('profil','chat')", name="asal"),
        Index("ix_dokumen_pengguna_pengguna_id", "pengguna_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    nama_berkas: Mapped[str] = mapped_column(Rahasia("dokumen_pengguna.nama_berkas"), nullable=False)
    lokasi_penyimpanan: Mapped[str] = mapped_column(Text, nullable=False)
    hasil_baca: Mapped[dict | None] = mapped_column(Rahasia("dokumen_pengguna.hasil_baca", "json"))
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
    # manfaat, syarat, berkas, cara mendaftar, jadwal, kuota, kontak, catatan, sumber, dibaca_pada (services/rincian.py)
    rincian: Mapped[dict | None] = mapped_column(JSONB)
    tenggat: Mapped[date | None] = mapped_column(Date)
    tautan_resmi: Mapped[str] = mapped_column(Text, nullable=False)
    # domain penyelenggara (mis. "u-tokyo.ac.jp") untuk logo; diisi bila tautan resmi mengarah ke portal informasi
    situs_penyelenggara: Mapped[str | None] = mapped_column(Text)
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
    alasan: Mapped[list | None] = mapped_column(Rahasia("rekomendasi.alasan", "json"))
    catatan_kekurangan: Mapped[list | None] = mapped_column(Rahasia("rekomendasi.catatan_kekurangan", "json"))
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
    judul: Mapped[str] = mapped_column(Rahasia("sesi_chat.judul"), nullable=False)
    judul_otomatis: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    klien_id: Mapped[str | None] = mapped_column(Text)


class Percakapan(IdMixin, WaktuMixin, Base):
    __tablename__ = "percakapan"
    __table_args__ = (
        Index("ix_percakapan_pengguna_id", "pengguna_id"),
        Index("ix_percakapan_sesi_id", "sesi_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    sesi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("sesi_chat.id", ondelete="CASCADE"))
    pesan: Mapped[str] = mapped_column(Rahasia("percakapan.pesan"), nullable=False)
    jawaban: Mapped[str | None] = mapped_column(Rahasia("percakapan.jawaban"))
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
        Index("ix_memori_pengguna_pengguna_id", "pengguna_id"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    isi: Mapped[str] = mapped_column(Rahasia("memori_pengguna.isi"), nullable=False)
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
    judul: Mapped[str] = mapped_column(Rahasia("tugas_pribadi.judul"), nullable=False)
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
        CheckConstraint("asal in ('mandiri','unggahan_instansi')", name="asal"),
        UniqueConstraint("pengguna_id", name="uq_profil_dosen_pengguna_id"),
        UniqueConstraint("jenis_identitas", "nomor_sidik", name="uq_profil_dosen_identitas"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    jenis_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    nomor_identitas: Mapped[str] = mapped_column(Rahasia("profil_dosen.nomor_identitas"), nullable=False)
    # sidik berkunci dari nomor identitas, penjaga keunikan karena nomornya sendiri dienkripsi
    nomor_sidik: Mapped[str | None] = mapped_column(Text)
    jabatan_fungsional: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.jabatan_fungsional"))
    pendidikan_terakhir: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.pendidikan_terakhir"))
    bidang_ilmu: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.bidang_ilmu"))
    minat_riset: Mapped[list[str] | None] = mapped_column(Rahasia("profil_dosen.minat_riset", "json"))
    jenjang_target: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.jenjang_target"))
    # ORCID diisi dosen sendiri dengan persetujuannya; tidak diambil otomatis dari PDDikti atau SINTA
    orcid: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.orcid"))
    asal: Mapped[str] = mapped_column(Text, nullable=False, server_default="mandiri")
    # Kolom di bawah dipakai mesin rekomendasi untuk memeriksa syarat beasiswa dosen.
    tanggal_lahir: Mapped[date | None] = mapped_column(Rahasia("profil_dosen.tanggal_lahir", "tanggal"))
    status_kepegawaian: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.status_kepegawaian"))
    jenis_kampus: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.jenis_kampus"))
    ipk_terakhir: Mapped[Decimal | None] = mapped_column(Rahasia("profil_dosen.ipk_terakhir", "desimal"))
    skor_bahasa: Mapped[dict | None] = mapped_column(Rahasia("profil_dosen.skor_bahasa", "json"))
    tujuan_studi: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.tujuan_studi"))
    negara_tujuan: Mapped[list[str] | None] = mapped_column(Rahasia("profil_dosen.negara_tujuan", "json"))
    tahun_mulai_mengabdi: Mapped[int | None] = mapped_column(Rahasia("profil_dosen.tahun_mulai_mengabdi", "bulat"))
    # Tautan profil riset hanya disimpan dan ditampilkan; tidak diambil otomatis karena Scopus butuh langganan institusi,
    # sedangkan Google Scholar dan SINTA tidak menyediakan API publik.
    tautan_scopus: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.tautan_scopus"))
    tautan_scholar: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.tautan_scholar"))
    tautan_sinta: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.tautan_sinta"))
    # Ringkasan publikasi diambil dari OpenAlex (API terbuka) memakai ORCID atau ID OpenAlex atas permintaan dosen.
    openalex_id: Mapped[str | None] = mapped_column(Rahasia("profil_dosen.openalex_id"))
    publikasi: Mapped[dict | None] = mapped_column(Rahasia("profil_dosen.publikasi", "json"))
    publikasi_diperbarui: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    @validates("nomor_identitas")
    def _sidik_nomor(self, _: str, nilai: str) -> str:
        self.nomor_sidik = sidik(nilai, "nomor_identitas")
        return nilai


class DosenInstansi(IdMixin, WaktuMixin, Base):
    """Data dosen yang diunggah admin instansi. Hanya terlihat oleh admin instansi yang sama.

    Baris ini bukan akun. Dosen tetap mendaftar sendiri dan mengisi profilnya; data unggahan dipakai untuk ringkasan
    instansi dan kelak untuk menawarkan isian awal kepada dosen yang bersangkutan.
    """

    __tablename__ = "dosen_instansi"
    __table_args__ = (
        CheckConstraint("jenis_identitas in ('nidn','nuptk')", name="jenis_identitas"),
        UniqueConstraint("instansi_id", "jenis_identitas", "nomor_sidik", name="uq_dosen_instansi_identitas"),
        Index("ix_dosen_instansi_instansi_id", "instansi_id"),
    )

    instansi_id: Mapped[uuid.UUID] = _fk("instansi")
    nama: Mapped[str] = mapped_column(Rahasia("dosen_instansi.nama"), nullable=False)
    email: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.email"))
    jenis_identitas: Mapped[str] = mapped_column(Text, nullable=False)
    nomor_identitas: Mapped[str] = mapped_column(Rahasia("dosen_instansi.nomor_identitas"), nullable=False)
    # sidik berkunci dari nomor identitas, penjaga keunikan karena nomornya sendiri dienkripsi
    nomor_sidik: Mapped[str | None] = mapped_column(Text)
    program_studi: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.program_studi"))
    jabatan_fungsional: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.jabatan_fungsional"))
    pendidikan_terakhir: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.pendidikan_terakhir"))
    bidang_ilmu: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.bidang_ilmu"))
    minat_riset: Mapped[list[str] | None] = mapped_column(Rahasia("dosen_instansi.minat_riset", "json"))
    jenjang_target: Mapped[str | None] = mapped_column(Rahasia("dosen_instansi.jenjang_target"))
    diunggah_oleh: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL")
    )

    @validates("nomor_identitas")
    def _sidik_nomor(self, _: str, nilai: str) -> str:
        self.nomor_sidik = sidik(nilai, "nomor_identitas")
        return nilai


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
    alasan: Mapped[str | None] = mapped_column(Rahasia("pengajuan_peran.alasan"))
    diputuskan_oleh: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL")
    )
    diputuskan_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    catatan_keputusan: Mapped[str | None] = mapped_column(Rahasia("pengajuan_peran.catatan_keputusan"))


class Verifikasi(IdMixin, WaktuMixin, Base):
    """Permintaan verifikasi lewat email (kode 6 angka atau tautan) untuk perubahan akun yang peka. Hanya sidiknya disimpan."""

    __tablename__ = "verifikasi"
    __table_args__ = (
        CheckConstraint("tujuan in ('email_akun','ganti_sandi','ganti_email','hapus_akun')", name="tujuan"),
        UniqueConstraint("tautan_sidik", name="uq_verifikasi_tautan_sidik"),
        Index("ix_verifikasi_pengguna_id", "pengguna_id", "dibuat_pada"),
    )

    pengguna_id: Mapped[uuid.UUID] = _fk("pengguna")
    tujuan: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(Rahasia("verifikasi.email"), nullable=False)
    kode_sidik: Mapped[str] = mapped_column(Text, nullable=False)
    tautan_sidik: Mapped[str] = mapped_column(Text, nullable=False)
    percobaan: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    kedaluwarsa_pada: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    disetujui_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ditolak_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    dipakai_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class KodeAkses(IdMixin, WaktuMixin, Base):
    """Kode sekali pakai untuk undangan admin instansi dan atur ulang kata sandi.

    Hanya sidik kodenya yang disimpan. Permintaan lupa kata sandi yang belum dijawab admin belum punya kode."""

    __tablename__ = "kode_akses"
    __table_args__ = (
        CheckConstraint("jenis in ('undangan_admin_instansi','atur_ulang_sandi')", name="jenis"),
        UniqueConstraint("kode_sidik", name="uq_kode_akses_kode_sidik"),
        Index("ix_kode_akses_jenis_email", "jenis", "email_sidik"),
    )

    jenis: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(Rahasia("kode_akses.email"), nullable=False)
    email_sidik: Mapped[str] = mapped_column(Text, nullable=False)
    kode_sidik: Mapped[str | None] = mapped_column(Text)
    # kode 6 angka untuk lupa kata sandi: umurnya lebih pendek dan jumlah salahnya dibatasi
    pendek_sidik: Mapped[str | None] = mapped_column(Text)
    pendek_sampai: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    percobaan: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    instansi_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("instansi.id", ondelete="CASCADE"))
    pengguna_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="CASCADE"))
    dibuat_oleh: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("pengguna.id", ondelete="SET NULL"))
    kedaluwarsa_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    dipakai_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    dicabut_pada: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    @validates("email")
    def _sidik_email(self, _: str, nilai: str) -> str:
        self.email_sidik = sidik(nilai, "email")
        return nilai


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
    "kode_akses",
    "verifikasi",
]
