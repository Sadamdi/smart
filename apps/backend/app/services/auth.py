import time
import uuid
from datetime import UTC, datetime

from app.core.config import Settings
from app.core.errors import Conflict, Forbidden, NotFound, Unauthorized
from app.core.ratelimit import PembatasPercobaan
from app.core.security import AKSES, PENYEGAR, baca_klaim, buat_token, cek_sandi, hash_sandi
from app.models import Pengguna
from app.models.tables import preferensi_awal
from app.repositories.pengguna import PenggunaRepo
from app.repositories.verifikasi import VerifikasiRepo
from app.schemas.pengguna import PERAN_DAFTAR, DaftarIn, GantiEmailIn, GantiSandiIn, MasukIn, TokenOut
from app.schemas.verifikasi import BuktiVerifikasi
from app.services import foto, surel, verifikasi

# Lama sesi admin tetap dianggap lolos verifikasi dua langkah, termasuk lewat token penyegar.
MFA_JAM = 12


def mfa_sampai_baru() -> int:
    return int(time.time()) + MFA_JAM * 3600


def token_untuk(pengguna: Pengguna, settings: Settings, mfa_sampai: int | None = None) -> TokenOut:
    versi = pengguna.versi_token or 0
    return TokenOut(
        token_akses=buat_token(pengguna.id, versi, AKSES, settings, mfa_sampai=mfa_sampai),
        token_penyegar=buat_token(pengguna.id, versi, PENYEGAR, settings, mfa_sampai=mfa_sampai),
        kedaluwarsa_detik=settings.jwt_access_menit * 60,
    )


def daftar(repo: PenggunaRepo, data: DaftarIn, settings: Settings) -> tuple[Pengguna, TokenOut]:
    email = data.email.lower()
    if repo.by_email(email) is not None:
        raise Conflict("Email sudah terdaftar")
    # Hanya mahasiswa atau dosen yang dapat dipilih. Admin sistem dibuat lewat prosedur terpisah dan admin instansi
    # lewat pengajuan yang disetujui admin sistem, jadi keduanya tidak pernah berasal dari formulir pendaftaran.
    peran = data.peran if data.peran in PERAN_DAFTAR else "mahasiswa"
    pengguna = Pengguna(
        id=uuid.uuid4(),
        email=email,
        kata_sandi=hash_sandi(data.kata_sandi),
        nama=data.nama,
        peran=peran,
        versi_token=0,
        preferensi_notifikasi=preferensi_awal(),
    )
    pengguna = repo.tambah(pengguna)
    return pengguna, token_untuk(pengguna, settings)


def masuk(repo: PenggunaRepo, data: MasukIn, settings: Settings, pembatas: PembatasPercobaan) -> TokenOut:
    email = data.email.lower()
    pembatas.periksa(email)
    pengguna = repo.by_email(email)
    # cek_sandi selalu menghitung hash (juga bila email tidak ada) agar waktu respons tidak membocorkan akun.
    benar = cek_sandi(pengguna.kata_sandi if pengguna else None, data.kata_sandi)
    if pengguna is None or not benar:
        pembatas.catat_gagal(email)
        raise Unauthorized("Email atau kata sandi salah")
    pembatas.reset(email)
    return token_untuk(pengguna, settings)


def sesi_dari_token(repo: PenggunaRepo, token: str, jenis: str, settings: Settings) -> tuple[Pengguna, int | None]:
    """Pengguna pemilik token dan batas waktu verifikasi dua langkahnya (None bila belum atau sudah lewat)."""
    pengguna_id, versi, mfa_sampai = baca_klaim(token, jenis, settings)
    pengguna = repo.by_id(pengguna_id)
    if pengguna is None or (pengguna.versi_token or 0) != versi:
        raise Unauthorized("Token tidak berlaku lagi")
    if mfa_sampai is None or mfa_sampai <= time.time() or not pengguna.totp_aktif:
        mfa_sampai = None
    return pengguna, mfa_sampai


def pengguna_dari_token(repo: PenggunaRepo, token: str, jenis: str, settings: Settings) -> Pengguna:
    return sesi_dari_token(repo, token, jenis, settings)[0]


def segarkan(repo: PenggunaRepo, token_penyegar: str, settings: Settings) -> TokenOut:
    # Status verifikasi dua langkah ikut dibawa sampai batas waktunya, agar admin tidak memasukkan kode setiap token
    # akses diperbarui.
    pengguna, mfa_sampai = sesi_dari_token(repo, token_penyegar, PENYEGAR, settings)
    return token_untuk(pengguna, settings, mfa_sampai)


def keluar(repo: PenggunaRepo, pengguna: Pengguna) -> None:
    """Menaikkan versi token: semua token akses dan penyegar milik pengguna ini tidak berlaku lagi."""
    repo.naikkan_versi(pengguna)


def ganti_kata_sandi(
    repo: PenggunaRepo, bukti: VerifikasiRepo, pengguna: Pengguna, data: GantiSandiIn, settings: Settings
) -> TokenOut:
    if not cek_sandi(pengguna.kata_sandi, data.kata_sandi_lama):
        raise Forbidden("Kata sandi lama salah")
    verifikasi.pakai(bukti, pengguna, data, verifikasi.GANTI_SANDI, settings)
    pengguna.kata_sandi = hash_sandi(data.kata_sandi_baru)
    pengguna = repo.naikkan_versi(pengguna)
    return token_untuk(pengguna, settings)


def ganti_email(
    repo: PenggunaRepo, bukti: VerifikasiRepo, pengguna: Pengguna, data: GantiEmailIn, settings: Settings
) -> TokenOut:
    if not cek_sandi(pengguna.kata_sandi, data.kata_sandi):
        raise Forbidden("Kata sandi salah")
    email = data.email_baru.lower()
    pemilik = repo.by_email(email)
    if pemilik is not None and pemilik.id != pengguna.id:
        raise Conflict("Email sudah dipakai akun lain")
    verifikasi.pakai(bukti, pengguna, data, verifikasi.GANTI_EMAIL, settings, email)
    if surel.aktif(settings):  # kodenya dikirim ke alamat baru, jadi alamat itu sudah terbukti
        pengguna.email_terverifikasi_pada = datetime.now(UTC)
    elif email != pengguna.email.lower():
        pengguna.email_terverifikasi_pada = None
    pengguna.email = email
    pengguna = repo.naikkan_versi(pengguna)
    return token_untuk(pengguna, settings)


def hapus_akun(
    repo: PenggunaRepo, bukti: VerifikasiRepo, pengguna: Pengguna, data: BuktiVerifikasi, settings: Settings
) -> None:
    if repo.by_id(pengguna.id) is None:
        raise NotFound("Akun tidak ditemukan")
    verifikasi.pakai(bukti, pengguna, data, verifikasi.HAPUS_AKUN, settings)
    pengguna_id = pengguna.id
    repo.hapus(pengguna)
    foto.hapus_semua_berkas(settings, pengguna_id)
