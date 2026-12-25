"""Kode akses sekali pakai: undangan admin instansi dan atur ulang kata sandi.

Kode dikirim otomatis ke email yang terikat. Bila email mati atau gagal, admin sistem yang mengirimkannya.
Aturannya:
- kode acak 100 bit, hanya ditampilkan sekali, dan server hanya menyimpan sidik berkuncinya;
- terikat pada satu email, sekali pakai, punya batas waktu, dan bisa dicabut;
- kata sandi selalu dibuat penerima, admin tidak pernah mengetahuinya;
- halaman lupa kata sandi menjawab sama untuk email yang terdaftar maupun tidak;
- akun admin sistem tidak bisa diatur ulang lewat jalur ini.
"""

import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from app.core.config import Settings
from app.core.errors import Conflict, Forbidden, NotFound, RateLimited, ValidationFailed
from app.core.kolom import sidik
from app.core.ratelimit import PembatasPercobaan
from app.core.security import hash_sandi
from app.models import Instansi, KodeAkses, LogAudit, Pengguna
from app.models.tables import preferensi_awal
from app.repositories.instansi import InstansiRepo
from app.schemas.akses import (
    AdminInstansiRingkas,
    AturUlangSandiIn,
    CabutAdminIn,
    InstansiKelolaOut,
    KodeBaruOut,
    KodeOut,
    PeriksaKodeOut,
    TerimaUndanganIn,
    UndanganIn,
)
from app.schemas.pengguna import TokenOut
from app.services import surel
from app.services.auth import token_untuk

UNDANGAN, SANDI = "undangan_admin_instansi", "atur_ulang_sandi"
MASA = {UNDANGAN: timedelta(days=7), SANDI: timedelta(hours=24)}
_HURUF = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # tanpa I, O, 0, 1 yang mudah tertukar
_TIDAK_BERLAKU = "Kode tidak berlaku. Periksa kembali kodenya atau minta kode baru"

MASA_PENDEK = timedelta(minutes=30)
MASA_ISI = timedelta(minutes=15)  # mengisi kata sandi baru sesudah kode 6 angkanya benar
MAKS_SALAH = 5
_PENDEK_SALAH = "Kode salah atau sudah tidak berlaku. Periksa email terakhir dari SMART, atau minta kode baru"

# batas tebakan kode 6 angka per email dalam sehari, di luar batas lima kali per kode
pembatas_kode_pendek = PembatasPercobaan(maks=15, jendela_detik=86400)
pembatas_lupa_sandi = PembatasPercobaan(maks=3, jendela_detik=3600)


def _kode_baru() -> str:
    return "-".join("".join(secrets.choice(_HURUF) for _ in range(5)) for _ in range(4))


def _sidik_kode(kode: str) -> str:
    return sidik("".join(c for c in kode.upper() if c.isalnum()), "kode_akses")


def _sidik_pendek(k: KodeAkses, kode: str) -> str:
    return sidik(f"{k.id}|{kode}", "kode_akses.pendek")


def status(k: KodeAkses) -> str:
    if k.dipakai_pada:
        return "dipakai"
    if k.dicabut_pada:
        return "dicabut"
    if k.kode_sidik is None:
        return "diminta"
    return "aktif" if k.kedaluwarsa_pada and k.kedaluwarsa_pada > datetime.now(UTC) else "kedaluwarsa"


def _data(repo: InstansiRepo, k: KodeAkses) -> dict:
    instansi = repo.instansi(k.instansi_id) if k.instansi_id else None
    pemilik = repo.pengguna(k.pengguna_id) if k.pengguna_id else None
    return {
        "id": k.id,
        "jenis": k.jenis,
        "email": k.email,
        "nama": pemilik.nama if pemilik else None,
        "status": status(k),
        "nama_instansi": instansi.nama if instansi else None,
        "dibuat_pada": k.dibuat_pada,
        "kedaluwarsa_pada": k.kedaluwarsa_pada,
    }


def _audit(pelaku_id: uuid.UUID | None, aksi: str, sasaran: str, sasaran_id: uuid.UUID, **lain) -> LogAudit:
    instansi_id = lain.pop("instansi_id", None)
    return LogAudit(
        id=uuid.uuid4(),
        pelaku_id=pelaku_id,
        aksi=aksi,
        sasaran=sasaran,
        sasaran_id=sasaran_id,
        instansi_id=instansi_id,
        rincian=lain or None,
    )


def _pasang(k: KodeAkses, kode: str) -> None:
    k.kode_sidik = _sidik_kode(kode)
    k.kedaluwarsa_pada = datetime.now(UTC) + MASA[k.jenis]
    k.pendek_sidik = k.pendek_sampai = None


def _terbitkan(repo: InstansiRepo, admin: Pengguna, k: KodeAkses, aksi: str) -> KodeBaruOut:
    kode = _kode_baru()
    _pasang(k, kode)
    k.dibuat_oleh = admin.id
    repo.tambah(k, _audit(admin.id, aksi, "kode_akses", k.id, instansi_id=k.instansi_id))
    repo.simpan()
    return KodeBaruOut(**_data(repo, k), kode=kode)


def _ambil_aktif(repo: InstansiRepo, kode: str, jenis: str | None = None) -> KodeAkses:
    k = repo.kode_bersidik(_sidik_kode(kode))
    if k is None or status(k) != "aktif" or (jenis and k.jenis != jenis):
        raise NotFound(_TIDAK_BERLAKU)
    return k


# ---------- admin sistem ----------


def undang(repo: InstansiRepo, admin: Pengguna, data: UndanganIn, settings: Settings) -> KodeBaruOut:
    email = data.email.lower()
    pemilik = repo.pengguna_beremail(email)
    if pemilik is not None and pemilik.peran in ("admin", "admin_instansi"):
        raise Conflict("Akun dengan email ini sudah memiliki peran admin")
    instansi = repo.instansi_bernama(data.nama_instansi)
    if instansi is None:
        instansi = Instansi(id=uuid.uuid4(), nama=data.nama_instansi, jenis=data.jenis, domain_surel=data.domain_surel)
        repo.tambah(instansi)
    instansi.status = "terverifikasi"
    for lama in repo.kode_terbuka(UNDANGAN, email):  # undangan ulang menggantikan yang lama
        lama.dicabut_pada = datetime.now(UTC)
    k = KodeAkses(id=uuid.uuid4(), jenis=UNDANGAN, email=email, instansi_id=instansi.id)
    baru = _terbitkan(repo, admin, k, "undang_admin_instansi")
    baru.terkirim = surel.undangan(settings, email, baru.kode, instansi.nama)
    return baru


def daftar(repo: InstansiRepo, jenis: str) -> list[KodeOut]:
    """Kode yang masih perlu tindakan: permintaan yang belum dijawab dan kode yang belum dipakai."""
    semua = [KodeOut(**_data(repo, k)) for k in repo.daftar_kode(jenis)]
    return [k for k in semua if k.status in ("diminta", "aktif", "kedaluwarsa")]


def terbitkan_sandi(repo: InstansiRepo, admin: Pengguna, kode_id: uuid.UUID, settings: Settings) -> KodeBaruOut:
    k = repo.kode(kode_id)
    if k is None or k.jenis != SANDI:
        raise NotFound("Permintaan tidak ditemukan")
    if status(k) in ("dipakai", "dicabut"):
        raise Conflict("Permintaan ini sudah selesai")
    baru = _terbitkan(repo, admin, k, "terbitkan_kode_sandi")
    baru.terkirim = surel.kode_sandi(settings, k.email, baru.kode)
    return baru


def cabut(repo: InstansiRepo, admin: Pengguna, kode_id: uuid.UUID) -> None:
    k = repo.kode(kode_id)
    if k is None:
        raise NotFound("Kode tidak ditemukan")
    if status(k) in ("dipakai", "dicabut"):
        raise Conflict("Kode ini sudah tidak berlaku")
    k.dicabut_pada = datetime.now(UTC)
    repo.tambah(_audit(admin.id, "cabut_kode_akses", "kode_akses", k.id, instansi_id=k.instansi_id, jenis=k.jenis))
    repo.simpan()


def kelola_instansi(repo: InstansiRepo) -> list[InstansiKelolaOut]:
    jumlah = repo.jumlah_dosen()
    admin: dict[uuid.UUID, list[AdminInstansiRingkas]] = {}
    for p in repo.para_admin_instansi():
        if p.instansi_id:
            admin.setdefault(p.instansi_id, []).append(AdminInstansiRingkas(id=p.id, nama=p.nama, email=p.email))
    undangan: dict[uuid.UUID, list[KodeOut]] = {}
    for k in repo.daftar_kode(UNDANGAN):
        if k.instansi_id and status(k) in ("aktif", "kedaluwarsa"):
            undangan.setdefault(k.instansi_id, []).append(KodeOut(**_data(repo, k)))
    return [
        InstansiKelolaOut(
            id=i.id,
            nama=i.nama,
            jenis=i.jenis,
            domain_surel=i.domain_surel,
            status=i.status,
            jumlah_dosen=jumlah.get(i.id, 0),
            admin=admin.get(i.id, []),
            undangan=undangan.get(i.id, []),
        )
        for i in repo.semua_instansi()
    ]


def cabut_admin(repo: InstansiRepo, admin: Pengguna, pengguna_id: uuid.UUID, data: CabutAdminIn) -> None:
    """Mengembalikan admin instansi menjadi pengguna biasa. Data dosen instansinya tetap ada untuk admin berikutnya."""
    p = repo.pengguna(pengguna_id)
    if p is None or p.peran != "admin_instansi":
        raise NotFound("Admin instansi tidak ditemukan")
    instansi_id = p.instansi_id
    p.peran, p.instansi_id = data.peran_baru, None
    p.versi_token = (p.versi_token or 0) + 1  # sesi yang sedang berjalan langsung berakhir
    repo.tambah(_audit(admin.id, "cabut_admin_instansi", "pengguna", p.id, instansi_id=instansi_id, alasan=data.alasan))
    repo.simpan()


# ---------- penerima kode ----------


def periksa(repo: InstansiRepo, kode: str) -> PeriksaKodeOut:
    k = _ambil_aktif(repo, kode)
    d = _data(repo, k)
    return PeriksaKodeOut(
        jenis=k.jenis,
        email=k.email,
        nama_instansi=d["nama_instansi"],
        sudah_punya_akun=repo.pengguna_beremail(k.email) is not None,
        kedaluwarsa_pada=k.kedaluwarsa_pada,
    )


def _jadikan_admin(repo: InstansiRepo, p: Pengguna, k: KodeAkses) -> None:
    kini = datetime.now(UTC)
    p.peran, p.instansi_id = "admin_instansi", k.instansi_id
    k.dipakai_pada, k.pengguna_id = kini, p.id
    p.email_terverifikasi_pada = p.email_terverifikasi_pada or kini  # kodenya hanya sampai ke pemilik alamat ini
    pengajuan = repo.pengajuan_terakhir(p.id)
    if pengajuan is not None and pengajuan.status == "menunggu":  # pengajuannya terjawab oleh undangan ini
        pengajuan.status, pengajuan.diputuskan_oleh, pengajuan.diputuskan_pada = "disetujui", k.dibuat_oleh, kini
    repo.tambah(_audit(p.id, "terima_undangan_admin_instansi", "pengguna", p.id, instansi_id=k.instansi_id))


def terima_baru(repo: InstansiRepo, data: TerimaUndanganIn, settings: Settings) -> TokenOut:
    k = _ambil_aktif(repo, data.kode, UNDANGAN)
    if repo.pengguna_beremail(k.email) is not None:
        raise Conflict("Email ini sudah punya akun. Masuk dulu, lalu buka lagi undangannya")
    p = Pengguna(
        id=uuid.uuid4(),
        email=k.email,
        kata_sandi=hash_sandi(data.kata_sandi),
        nama=data.nama,
        peran="mahasiswa",
        versi_token=0,
        preferensi_notifikasi=preferensi_awal(),
    )
    repo.tambah(p)
    _jadikan_admin(repo, p, k)
    repo.simpan()
    return token_untuk(p, settings)


def terima_masuk(repo: InstansiRepo, pengguna: Pengguna, kode: str) -> None:
    k = _ambil_aktif(repo, kode, UNDANGAN)
    if pengguna.email.lower() != k.email.lower():
        raise Forbidden("Undangan ini untuk email lain. Masuk dengan akun yang emailnya diundang")
    if pengguna.peran in ("admin", "admin_instansi"):
        raise Conflict("Akun ini sudah memiliki peran admin")
    _jadikan_admin(repo, pengguna, k)
    repo.simpan()


def minta_atur_ulang(repo: InstansiRepo, email: str) -> KodeAkses | None:
    """Mencatat permintaan. Peminta tidak pernah diberi tahu apakah emailnya terdaftar."""
    email = email.lower()
    try:
        pembatas_lupa_sandi.periksa(email)
    except RateLimited as exc:
        raise RateLimited("Permintaan untuk email ini sudah tercatat. Coba lagi satu jam lagi") from exc
    pembatas_lupa_sandi.catat_gagal(email)
    p = repo.pengguna_beremail(email)
    if p is None or p.peran == "admin":
        return None
    if terbuka := repo.kode_terbuka(SANDI, email):
        return terbuka[0]
    k = KodeAkses(id=uuid.uuid4(), jenis=SANDI, email=email, pengguna_id=p.id)
    repo.tambah(k, _audit(None, "minta_atur_ulang_sandi", "kode_akses", k.id))
    repo.simpan()
    return k


def kirim_kode_sandi(repo: InstansiRepo, k: KodeAkses, settings: Settings) -> None:
    """Dikerjakan sesudah jawaban terkirim, supaya lamanya jawaban tidak menunjukkan apakah emailnya terdaftar.

    Kode baru berlaku hanya bila suratnya terkirim. Bila gagal, permintaannya tetap menunggu di halaman admin."""
    kode, pendek = _kode_baru(), f"{secrets.randbelow(10**6):06d}"
    if not surel.kode_sandi(settings, k.email, kode, pendek):
        return
    _pasang(k, kode)
    k.pendek_sidik, k.pendek_sampai, k.percobaan = _sidik_pendek(k, pendek), datetime.now(UTC) + MASA_PENDEK, 0
    repo.tambah(_audit(None, "kirim_kode_sandi", "kode_akses", k.id))
    repo.simpan()


def _ambil_pendek(repo: InstansiRepo, email: str, kode: str) -> KodeAkses:
    """Jawabannya sama untuk email yang tidak terdaftar, kode salah, dan kode kedaluwarsa."""
    kunci = email.lower()
    try:
        pembatas_kode_pendek.periksa(kunci)
    except RateLimited as exc:
        raise RateLimited("Terlalu banyak kode salah hari ini. Pakai tombol di email, atau coba lagi besok") from exc
    terbuka = repo.kode_terbuka(SANDI, kunci)
    k = repo.kode(terbuka[0].id) if terbuka else None  # dibaca ulang dengan kunci baris
    if k is not None and k.pendek_sidik and k.pendek_sampai > datetime.now(UTC) and k.percobaan < MAKS_SALAH:
        if status(k) == "aktif" and hmac.compare_digest(k.pendek_sidik, _sidik_pendek(k, kode)):
            return k
        k.percobaan += 1
        repo.simpan()
    pembatas_kode_pendek.catat_gagal(kunci)
    raise ValidationFailed(_PENDEK_SALAH)


def tukar_kode_pendek(repo: InstansiRepo, email: str, kode: str) -> str:
    """Kode 6 angka yang benar ditukar kode panjang yang hanya dipegang layar peminta, lalu formulir kata sandi terbuka.
    Kode 6 angka dan tautan di emailnya langsung tidak berlaku."""
    k = _ambil_pendek(repo, email, kode)
    baru = _kode_baru()
    _pasang(k, baru)
    k.kedaluwarsa_pada = datetime.now(UTC) + MASA_ISI
    repo.simpan()
    return baru


def atur_ulang(repo: InstansiRepo, data: AturUlangSandiIn, settings: Settings) -> tuple[str, TokenOut]:
    """Email akun (untuk kabar perubahan) dan token sesi barunya."""
    pendek = data.kode.strip()
    if len(pendek) == 6 and pendek.isdigit():
        if data.email is None:
            raise ValidationFailed("Tulis juga email akunnya")
        k = _ambil_pendek(repo, data.email, pendek)
    else:
        k = _ambil_aktif(repo, data.kode, SANDI)
    p = repo.pengguna(k.pengguna_id) if k.pengguna_id else None
    if p is None or p.peran == "admin":
        raise NotFound(_TIDAK_BERLAKU)
    if p.email.lower() != k.email.lower():  # emailnya diganti sesudah kode terbit
        raise ValidationFailed("Email akun ini sudah berubah. Minta kode baru")
    p.kata_sandi = hash_sandi(data.kata_sandi_baru)
    p.versi_token = (p.versi_token or 0) + 1
    k.dipakai_pada = datetime.now(UTC)
    p.email_terverifikasi_pada = p.email_terverifikasi_pada or k.dipakai_pada
    repo.tambah(_audit(p.id, "atur_ulang_sandi", "pengguna", p.id))
    repo.simpan()
    return p.email, token_untuk(p, settings)
