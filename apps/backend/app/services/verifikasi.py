"""Verifikasi lewat email untuk perubahan akun yang peka: ganti kata sandi, ganti email, hapus akun, dan email akun baru.

Satu surat memuat dua jalan, dan pengguna memakai salah satu:
- kode 6 angka yang diketik di aplikasi, atau
- tautan sekali pakai yang membuka halaman persetujuan. Halamannya meminta satu tekan "Ya, ini saya", karena sebagian
  layanan email membuka tautan sendiri untuk memeriksanya dan itu tidak boleh dihitung sebagai persetujuan.

Persetujuan saja tidak mengubah apa pun. Perubahannya tetap dikirim perangkat yang memintanya, yang sudah masuk dan sudah
memasukkan kata sandi. Tautan "Bukan saya" membatalkan permintaan dan mengakhiri semua sesi, sebab kata sandinya
kemungkinan sudah diketahui orang lain.

Yang disimpan hanya sidik berkunci dari kode dan tautan; alamat emailnya terenkripsi. Berlaku 10 menit, sekali pakai, lima
kali salah membatalkan kode. Ganti email dikirim ke alamat baru, sebagai bukti alamat itu milik pengguna. Bila pengiriman
email dimatikan (SUREL_KUNCI kosong), verifikasi tidak diminta agar akun tidak terkunci dari perubahan.
"""

import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from app.core.config import Settings
from app.core.errors import Conflict, Forbidden, NotFound, RateLimited, UpstreamUnavailable, ValidationFailed
from app.core.kolom import sidik
from app.core.security import cek_sandi
from app.models import LogAudit, Pengguna, Verifikasi
from app.repositories.pengguna import PenggunaRepo
from app.repositories.verifikasi import VerifikasiRepo
from app.schemas.verifikasi import BuktiVerifikasi, MintaVerifikasiIn, TautanOut, VerifikasiOut
from app.services import surel

EMAIL_AKUN, GANTI_SANDI, GANTI_EMAIL, HAPUS_AKUN = "email_akun", "ganti_sandi", "ganti_email", "hapus_akun"
MASA = timedelta(minutes=10)
JEDA = timedelta(seconds=45)
MAKS_PER_JAM, MAKS_SALAH = 5, 5
_TIDAK_BERLAKU = "Tautan ini tidak berlaku lagi. Minta kode baru dari SMART"


def _kini() -> datetime:
    return datetime.now(UTC)


def samarkan(email: str) -> str:
    """'rina.dewi@example.org' menjadi 'ri***@example.org'."""
    nama, _, domain = email.partition("@")
    return f"{nama[: 2 if len(nama) > 3 else 1]}***@{domain}"


def _sidik_kode(v_id: uuid.UUID, kode: str) -> str:
    # id ikut dihitung, jadi dua permintaan dengan kode yang sama punya sidik berbeda
    return sidik(f"{v_id}|{kode}", "verifikasi.kode")


def _sidik_tautan(rahasia: str) -> str:
    # sidik() mengecilkan huruf, jadi rahasianya dibuat heksadesimal
    return sidik(rahasia, "verifikasi.tautan")


def status(v: Verifikasi) -> str:
    if v.dipakai_pada:
        return "dipakai"
    if v.ditolak_pada:
        return "ditolak"
    if v.kedaluwarsa_pada <= _kini() or v.percobaan >= MAKS_SALAH:
        return "kedaluwarsa"
    return "disetujui" if v.disetujui_pada else "menunggu"


def minta(
    repo: VerifikasiRepo, para: PenggunaRepo, pengguna: Pengguna, data: MintaVerifikasiIn, settings: Settings
) -> VerifikasiOut:
    email = pengguna.email.lower()
    if data.tujuan == EMAIL_AKUN:
        if pengguna.email_terverifikasi_pada:
            raise Conflict("Email akun ini sudah diverifikasi")
    elif not data.kata_sandi or not cek_sandi(pengguna.kata_sandi, data.kata_sandi):
        raise Forbidden("Kata sandi salah")
    if data.tujuan == GANTI_EMAIL:
        if data.email_baru is None:
            raise ValidationFailed("Email baru wajib diisi")
        email = data.email_baru.lower()
        pemilik = para.by_email(email)
        if pemilik is not None and pemilik.id != pengguna.id:
            raise Conflict("Email sudah dipakai akun lain")
    if not surel.aktif(settings):
        return VerifikasiOut(perlu=False)
    kini = _kini()
    lama = repo.sejak(pengguna.id, kini - timedelta(hours=1))
    if len(lama) >= MAKS_PER_JAM:
        raise RateLimited("Kode sudah dikirim lima kali. Coba lagi satu jam lagi")
    # Jeda hanya untuk permintaan yang sama dan belum selesai; memperbaiki alamat yang salah ketik tidak perlu menunggu.
    sama = [v for v in lama if v.tujuan == data.tujuan and v.email.lower() == email and not v.dipakai_pada]
    if sama and sama[0].dibuat_pada > kini - JEDA:
        raise RateLimited("Kode baru saja dikirim. Tunggu sebentar sebelum meminta lagi")
    kode, rahasia, v_id = f"{secrets.randbelow(10**6):06d}", secrets.token_hex(32), uuid.uuid4()
    for v in lama:  # kode baru membatalkan yang belum dipakai
        if v.tujuan == data.tujuan and status(v) in ("menunggu", "disetujui"):
            v.kedaluwarsa_pada = kini
    v = Verifikasi(
        id=v_id,
        pengguna_id=pengguna.id,
        tujuan=data.tujuan,
        email=email,
        kode_sidik=_sidik_kode(v_id, kode),
        tautan_sidik=_sidik_tautan(rahasia),
        percobaan=0,
        kedaluwarsa_pada=kini + MASA,
        dibuat_pada=kini,
    )
    repo.tambah(v)
    repo.simpan()
    if not surel.verifikasi(settings, email, kode, rahasia, data.tujuan, int(MASA.total_seconds() // 60)):
        v.kedaluwarsa_pada = kini
        repo.simpan()
        raise UpstreamUnavailable("Email belum bisa dikirim. Coba lagi beberapa saat lagi")
    return VerifikasiOut(
        perlu=True,
        id=v_id,
        dikirim_ke=samarkan(email),
        berlaku_detik=int(MASA.total_seconds()),
        jeda_detik=int(JEDA.total_seconds()),
    )


def keadaan(repo: VerifikasiRepo, pengguna: Pengguna, verifikasi_id: uuid.UUID) -> str:
    """Untuk layar yang menunggu persetujuan lewat tautan di perangkat lain."""
    v = repo.ambil(verifikasi_id)
    if v is None or v.pengguna_id != pengguna.id:
        raise NotFound("Permintaan verifikasi tidak ditemukan")
    return status(v)


def pakai(
    repo: VerifikasiRepo,
    pengguna: Pengguna,
    bukti: BuktiVerifikasi,
    tujuan: str,
    settings: Settings,
    email: str | None = None,
) -> None:
    """Menandai verifikasi terpakai, atau melempar galat. Pemanggil menyimpan perubahannya dalam transaksi yang sama."""
    if not surel.aktif(settings):
        return
    if bukti.verifikasi_id is None:
        raise ValidationFailed("Masukkan kode dari email. Bila kolom kodenya belum ada, perbarui aplikasi SMART dulu")
    v = repo.ambil(bukti.verifikasi_id)
    cocok = (
        v is not None
        and v.pengguna_id == pengguna.id
        and v.tujuan == tujuan
        and v.email.lower() == (email or pengguna.email).lower()
    )
    if not cocok:
        raise ValidationFailed("Kode ini untuk perubahan lain. Minta kode baru")
    keadaannya = status(v)
    if keadaannya in ("dipakai", "ditolak", "kedaluwarsa"):
        raise ValidationFailed(
            "Terlalu banyak kode salah. Minta kode baru"
            if v.percobaan >= MAKS_SALAH
            else "Kode sudah tidak berlaku. Minta kode baru"
        )
    if keadaannya != "disetujui":
        if not bukti.kode:
            raise ValidationFailed("Masukkan kode dari email, atau tekan tautannya")
        if not hmac.compare_digest(v.kode_sidik, _sidik_kode(v.id, bukti.kode)):
            v.percobaan += 1
            repo.simpan()
            raise ValidationFailed("Kode salah. Periksa lagi email terakhir dari SMART")
    v.dipakai_pada = _kini()


def verifikasi_email(
    repo: VerifikasiRepo, para: PenggunaRepo, pengguna: Pengguna, bukti: BuktiVerifikasi, settings: Settings
) -> Pengguna:
    if not surel.aktif(settings):
        raise Conflict("Pengiriman email sedang dimatikan, jadi email belum bisa diverifikasi")
    pakai(repo, pengguna, bukti, EMAIL_AKUN, settings)
    pengguna.email_terverifikasi_pada = _kini()
    return para.simpan(pengguna)


def wajib_email_terverifikasi(pengguna: Pengguna, settings: Settings, untuk: str) -> None:
    if surel.aktif(settings) and not pengguna.email_terverifikasi_pada:
        raise ValidationFailed(f"Verifikasi dulu emailmu di Pengaturan, Keamanan akun, {untuk}")


# ---------- halaman tautan, tanpa sesi ----------


def _dari_tautan(repo: VerifikasiRepo, rahasia: str) -> Verifikasi:
    v = repo.bertautan(_sidik_tautan(rahasia))
    if v is None:
        raise NotFound(_TIDAK_BERLAKU)
    return v


def periksa_tautan(repo: VerifikasiRepo, rahasia: str) -> TautanOut:
    v = _dari_tautan(repo, rahasia)
    return TautanOut(tujuan=v.tujuan, email=samarkan(v.email), status=status(v), diminta_pada=v.dibuat_pada)


def putuskan(repo: VerifikasiRepo, para: PenggunaRepo, rahasia: str, setuju: bool) -> TautanOut:
    v = _dari_tautan(repo, rahasia)
    kini, keadaannya = _kini(), status(v)
    pengguna = para.by_id(v.pengguna_id)
    if pengguna is None or keadaannya not in ("menunggu", "disetujui"):
        raise NotFound(_TIDAK_BERLAKU)
    if setuju:
        v.disetujui_pada = v.disetujui_pada or kini
        if v.tujuan == EMAIL_AKUN and v.email.lower() == pengguna.email.lower():  # tidak ada langkah lain yang ditunggu
            v.dipakai_pada = pengguna.email_terverifikasi_pada = kini
        repo.simpan()
    else:
        v.ditolak_pada = kini
        repo.tambah(
            LogAudit(
                id=uuid.uuid4(),
                pelaku_id=pengguna.id,
                aksi="tolak_verifikasi",
                sasaran="pengguna",
                sasaran_id=pengguna.id,
                rincian={"tujuan": v.tujuan},
            )
        )
        if v.tujuan == EMAIL_AKUN:  # pendaftar salah menulis alamat; sesinya tidak perlu diakhiri
            repo.simpan()
        else:
            para.naikkan_versi(pengguna)
    return TautanOut(tujuan=v.tujuan, email=samarkan(v.email), status=status(v), diminta_pada=v.dibuat_pada)
