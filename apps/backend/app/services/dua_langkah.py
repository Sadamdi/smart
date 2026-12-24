"""Verifikasi dua langkah (TOTP) untuk admin sistem.

Alur: admin memanggil `mulai` untuk menerima rahasia, menambahkannya ke aplikasi autentikator, lalu `aktifkan` dengan kode
pertama. Setelah aktif, setiap sesi admin perlu `verifikasi` sebelum membuka endpoint admin. Rahasia disimpan terenkripsi
AES-GCM dengan konteks id pengguna, jadi salinan basis data saja tidak cukup untuk membuat kode. Bila ponsel hilang,
admin lain atau pengelola server mengosongkan `totp_aktif` dan `totp_rahasia` lewat prosedur terpisah.
"""

from app.core import totp
from app.core.config import Settings
from app.core.enkripsi import dekripsi, enkripsi
from app.core.errors import Conflict, Forbidden, ValidationFailed
from app.core.ratelimit import PembatasPercobaan
from app.models import Pengguna
from app.repositories.pengguna import PenggunaRepo
from app.schemas.dua_langkah import MulaiDuaLangkahOut, StatusDuaLangkahOut
from app.schemas.pengguna import TokenOut
from app.services.auth import mfa_sampai_baru, token_untuk

# Peran yang wajib memakai verifikasi dua langkah.
PERAN_WAJIB = frozenset({"admin"})

pembatas_dua_langkah = PembatasPercobaan(maks=5, jendela_detik=900)


def _konteks(pengguna: Pengguna) -> bytes:
    return b"totp:" + pengguna.id.bytes


def status(pengguna: Pengguna, mfa_sampai: int | None) -> StatusDuaLangkahOut:
    return StatusDuaLangkahOut(
        wajib=pengguna.peran in PERAN_WAJIB,
        aktif=bool(pengguna.totp_aktif),
        terverifikasi=mfa_sampai is not None,
    )


def _wajib_peran(pengguna: Pengguna) -> None:
    if pengguna.peran not in PERAN_WAJIB:
        raise Forbidden("Verifikasi dua langkah saat ini khusus admin sistem")


def mulai(repo: PenggunaRepo, pengguna: Pengguna, settings: Settings) -> MulaiDuaLangkahOut:
    _wajib_peran(pengguna)
    if pengguna.totp_aktif:
        raise Conflict("Verifikasi dua langkah sudah aktif")
    rahasia = totp.rahasia_baru()
    pengguna.totp_rahasia = enkripsi(settings, rahasia.encode(), _konteks(pengguna))
    pengguna.totp_langkah_terakhir = None
    repo.simpan(pengguna)
    return MulaiDuaLangkahOut(rahasia=rahasia, uri=totp.uri_otpauth(rahasia, pengguna.email))


def _periksa_kode(pengguna: Pengguna, kode: str, settings: Settings) -> None:
    kunci = f"dua-langkah:{pengguna.id}"
    pembatas_dua_langkah.periksa(kunci)
    if not pengguna.totp_rahasia:
        raise Conflict("Mulai pengaturan verifikasi dua langkah terlebih dahulu")
    rahasia = dekripsi(settings, pengguna.totp_rahasia, _konteks(pengguna)).decode()
    langkah = totp.cocokkan(rahasia, kode, terakhir=pengguna.totp_langkah_terakhir)
    if langkah is None:
        pembatas_dua_langkah.catat_gagal(kunci)
        # 422, bukan 401: kode salah tidak berarti sesi berakhir.
        raise ValidationFailed("Kode verifikasi salah atau sudah dipakai")
    pembatas_dua_langkah.reset(kunci)
    pengguna.totp_langkah_terakhir = langkah


def aktifkan(repo: PenggunaRepo, pengguna: Pengguna, kode: str, settings: Settings) -> TokenOut:
    _wajib_peran(pengguna)
    if pengguna.totp_aktif:
        raise Conflict("Verifikasi dua langkah sudah aktif")
    _periksa_kode(pengguna, kode, settings)
    pengguna.totp_aktif = True
    # Sesi lain yang masuk sebelum pengamanan ini dicabut.
    pengguna = repo.naikkan_versi(pengguna)
    return token_untuk(pengguna, settings, mfa_sampai_baru())


def verifikasi(repo: PenggunaRepo, pengguna: Pengguna, kode: str, settings: Settings) -> TokenOut:
    if not pengguna.totp_aktif:
        raise Conflict("Verifikasi dua langkah belum aktif")
    _periksa_kode(pengguna, kode, settings)
    pengguna = repo.simpan(pengguna)
    return token_untuk(pengguna, settings, mfa_sampai_baru())
