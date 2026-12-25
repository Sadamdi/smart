"""Pengajuan peran admin instansi dan keputusannya oleh admin sistem.

Siapa pun yang sudah punya akun dapat mengajukan diri sebagai admin instansi dengan nama instansi dan alasannya. Admin
sistem memeriksa (misalnya lewat surel resmi atau kontak kampus) lalu menyetujui atau menolak. Persetujuan mengubah peran
pemohon menjadi admin_instansi, menautkannya ke instansi, dan menandai instansi terverifikasi. Setiap langkah dicatat
di log_audit.
"""

import uuid
from datetime import UTC, datetime

from app.core.config import Settings
from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.models import Instansi, LogAudit, PengajuanPeran, Pengguna
from app.repositories.instansi import InstansiRepo
from app.schemas.instansi import InstansiRingkas, KeputusanIn, PemohonRingkas, PengajuanIn, PengajuanOut
from app.services.verifikasi import wajib_email_terverifikasi

PERAN_ADMIN = ("admin_instansi", "admin")


def domain_cocok(email: str, domain: str | None) -> bool:
    if not domain:
        return False
    email, domain = email.lower(), domain.lower().removeprefix("@")
    host = email.rsplit("@", 1)[-1]
    return host == domain or host.endswith("." + domain)


def keluaran(repo: InstansiRepo, p: PengajuanPeran) -> PengajuanOut:
    instansi = repo.instansi(p.instansi_id)
    pemohon = repo.pengguna(p.pengguna_id)
    if instansi is None or pemohon is None:
        raise NotFound("Data pengajuan tidak lengkap")
    return PengajuanOut(
        id=p.id,
        status=p.status,
        alasan=p.alasan,
        catatan_keputusan=p.catatan_keputusan,
        dibuat_pada=p.dibuat_pada,
        diputuskan_pada=p.diputuskan_pada,
        instansi=InstansiRingkas.model_validate(instansi),
        pemohon=PemohonRingkas(id=pemohon.id, nama=pemohon.nama, email=pemohon.email, peran=pemohon.peran),
        domain_surel_cocok=domain_cocok(pemohon.email, instansi.domain_surel),
    )


def _audit(pelaku: Pengguna, aksi: str, p: PengajuanPeran, rincian: dict | None = None) -> LogAudit:
    return LogAudit(
        id=uuid.uuid4(),
        pelaku_id=pelaku.id,
        aksi=aksi,
        sasaran="pengajuan_peran",
        sasaran_id=p.id,
        instansi_id=p.instansi_id,
        rincian=rincian,
    )


def ajukan(repo: InstansiRepo, pengguna: Pengguna, data: PengajuanIn, settings: Settings) -> PengajuanOut:
    if pengguna.peran in PERAN_ADMIN:
        raise Conflict("Akun ini sudah memiliki peran admin")
    wajib_email_terverifikasi(pengguna, settings, "lalu ajukan lagi")
    terakhir = repo.pengajuan_terakhir(pengguna.id)
    if terakhir is not None and terakhir.status == "menunggu":
        raise Conflict("Pengajuan Anda masih menunggu keputusan")
    instansi = repo.instansi_bernama(data.nama_instansi)
    if instansi is None:
        instansi = Instansi(
            id=uuid.uuid4(), nama=data.nama_instansi, jenis=data.jenis, domain_surel=data.domain_surel, status="menunggu"
        )
        repo.tambah(instansi)
    p = PengajuanPeran(
        id=uuid.uuid4(),
        pengguna_id=pengguna.id,
        instansi_id=instansi.id,
        peran_diminta="admin_instansi",
        status="menunggu",
        alasan=data.alasan,
    )
    repo.tambah(p)
    repo.tambah(_audit(pengguna, "ajukan_admin_instansi", p))
    repo.simpan()
    return keluaran(repo, p)


def milik_saya(repo: InstansiRepo, pengguna: Pengguna) -> PengajuanOut | None:
    p = repo.pengajuan_terakhir(pengguna.id)
    return None if p is None else keluaran(repo, p)


def daftar(repo: InstansiRepo, status: str | None) -> list[PengajuanOut]:
    return [keluaran(repo, p) for p in repo.daftar_pengajuan(status)]


def putuskan(repo: InstansiRepo, admin: Pengguna, pengajuan_id: uuid.UUID, data: KeputusanIn) -> PengajuanOut:
    p = repo.pengajuan(pengajuan_id)
    if p is None:
        raise NotFound("Pengajuan tidak ditemukan")
    if p.status != "menunggu":
        raise Conflict("Pengajuan ini sudah diputuskan")
    if p.pengguna_id == admin.id:
        raise Forbidden("Pengajuan sendiri harus diputuskan admin lain")
    if not data.setujui and not data.catatan:
        raise ValidationFailed("Tuliskan alasan penolakan agar pemohon tahu langkah berikutnya")
    pemohon = repo.pengguna(p.pengguna_id)
    instansi = repo.instansi(p.instansi_id)
    if pemohon is None or instansi is None:
        raise NotFound("Data pengajuan tidak lengkap")

    p.status = "disetujui" if data.setujui else "ditolak"
    p.diputuskan_oleh = admin.id
    p.diputuskan_pada = datetime.now(UTC)
    p.catatan_keputusan = data.catatan or None
    rincian: dict = {"peran_sebelumnya": pemohon.peran}
    if data.setujui:
        instansi.status = "terverifikasi"
        pemohon.peran = "admin_instansi"
        pemohon.instansi_id = instansi.id
        rincian["peran_baru"] = "admin_instansi"
    repo.tambah(_audit(admin, "setujui_admin_instansi" if data.setujui else "tolak_admin_instansi", p, rincian))
    repo.simpan()
    return keluaran(repo, p)
