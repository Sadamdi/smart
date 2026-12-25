"""Verifikasi lewat email untuk perubahan akun yang peka: ganti kata sandi, ganti email, hapus akun, dan email akun baru.

Pemilik akun membuktikan diri dulu, baru formulir perubahannya terbuka. Kata sandi lama tidak diminta. Satu surat memuat
dua jalan, dan pengguna memakai salah satu:
- kode 6 angka yang diketik di aplikasi, atau
- tautan sekali pakai yang membuka halaman persetujuan. Halamannya meminta satu tekan "Ya, ini saya", karena sebagian
  layanan email membuka tautan sendiri untuk memeriksanya dan itu tidak boleh dihitung sebagai persetujuan.

Ganti email dua langkah. Kode pertama selalu ke alamat lama, supaya sesi yang dicuri tidak cukup untuk memindahkan akun.
Kode kedua ke alamat baru, supaya salah ketik tidak mengunci pemiliknya. Alamat lama yang belum pernah terbukti mungkin
memang salah ketik saat mendaftar, jadi langkah pertamanya diganti kata sandi dan alamat lama tetap diberi tahu.

Persetujuan saja tidak mengubah apa pun: perubahannya dikirim perangkat yang memintanya dan sudah masuk. "Bukan saya"
membatalkan permintaan dan mengakhiri semua sesi. Yang disimpan hanya sidik berkunci dari kode dan tautan; alamat emailnya
terenkripsi. Berlaku 10 menit, ditambah 10 menit untuk mengisi formulir sesudah disetujui. Sekali pakai, lima kali salah
membatalkan kode. Bila pengiriman email dimatikan (SUREL_KUNCI kosong), buktinya kata sandi akun.
"""

import hmac
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from app.core.config import Settings
from app.core.errors import Conflict, Forbidden, NotFound, RateLimited, UpstreamUnavailable, ValidationFailed
from app.core.kolom import sidik
from app.core.ratelimit import PembatasPercobaan
from app.core.security import cek_sandi
from app.models import LogAudit, Pengguna, Verifikasi
from app.repositories.pengguna import PenggunaRepo
from app.repositories.verifikasi import VerifikasiRepo
from app.schemas.verifikasi import BuktiVerifikasi, MintaVerifikasiIn, TautanOut, VerifikasiOut
from app.services import surel

EMAIL_AKUN, GANTI_SANDI, GANTI_EMAIL, HAPUS_AKUN = "email_akun", "ganti_sandi", "ganti_email", "hapus_akun"
MASA = timedelta(minutes=10)
JEDA = timedelta(seconds=45)
MAKS_PER_JAM, MAKS_SALAH = 8, 5  # ganti email memakai dua kode
pembatas_sandi = PembatasPercobaan(maks=10, jendela_detik=900)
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


def _cek_sandi(pengguna: Pengguna, sandi: str | None) -> None:
    kunci = str(pengguna.id)
    pembatas_sandi.periksa(kunci)
    if not sandi or not cek_sandi(pengguna.kata_sandi, sandi):
        pembatas_sandi.catat_gagal(kunci)
        raise Forbidden("Kata sandi salah")


def _milik(v: Verifikasi | None, pengguna: Pengguna, tujuan: str, email: str) -> bool:
    return v is not None and v.pengguna_id == pengguna.id and v.tujuan == tujuan and v.email.lower() == email.lower()


def _alamat_tujuan(
    repo: VerifikasiRepo, para: PenggunaRepo, pengguna: Pengguna, data: MintaVerifikasiIn, settings: Settings
) -> str:
    """Alamat yang menerima kode, setelah dipastikan permintaannya boleh dibuat."""
    lama = pengguna.email.lower()
    if data.tujuan == EMAIL_AKUN and pengguna.email_terverifikasi_pada:
        raise Conflict("Email akun ini sudah diverifikasi")
    if data.tujuan != GANTI_EMAIL or data.email_baru is None or not surel.aktif(settings):
        return lama
    baru = data.email_baru.lower()
    if data.izin_id is not None:
        izin = repo.ambil(data.izin_id)
        if not _milik(izin, pengguna, GANTI_EMAIL, lama) or status(izin) != "disetujui":
            raise ValidationFailed("Konfirmasi dari email lama sudah tidak berlaku. Ulangi dari awal")
    elif pengguna.email_terverifikasi_pada:
        raise ValidationFailed("Kode dikirim dulu ke email lama. Perbarui aplikasi SMART untuk mengganti email")
    else:
        _cek_sandi(pengguna, data.kata_sandi)
    if baru == lama:
        raise ValidationFailed("Email baru sama dengan email saat ini")
    if para.by_email(baru) is not None:
        raise Conflict("Email sudah dipakai akun lain")
    return baru


def minta(
    repo: VerifikasiRepo, para: PenggunaRepo, pengguna: Pengguna, data: MintaVerifikasiIn, settings: Settings
) -> VerifikasiOut:
    email = _alamat_tujuan(repo, para, pengguna, data, settings)
    alamat_baru = email != pengguna.email.lower()
    if not surel.aktif(settings):
        return VerifikasiOut(perlu=False)
    kini = _kini()
    lama = repo.sejak(pengguna.id, kini - timedelta(hours=1))
    if len(lama) >= MAKS_PER_JAM:
        raise RateLimited("Kode sudah terlalu sering diminta. Coba lagi satu jam lagi")
    # Jeda hanya untuk permintaan yang sama dan belum selesai; memperbaiki alamat yang salah ketik tidak perlu menunggu.
    sama = [v for v in lama if v.tujuan == data.tujuan and v.email.lower() == email and not v.dipakai_pada]
    if sama and sama[0].dibuat_pada > kini - JEDA:
        raise RateLimited("Kode baru saja dikirim. Tunggu sebentar sebelum meminta lagi")
    kode, rahasia, v_id = f"{secrets.randbelow(10**6):06d}", secrets.token_hex(32), uuid.uuid4()
    for v in lama:  # kode baru membatalkan yang belum dipakai, kecuali izin dari alamat lama yang sedang dipakai
        if v.tujuan == data.tujuan and v.id != data.izin_id and status(v) in ("menunggu", "disetujui"):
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
    if not surel.verifikasi(settings, email, kode, rahasia, data.tujuan, int(MASA.total_seconds() // 60), alamat_baru):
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


def _periksa_kode(repo: VerifikasiRepo, v: Verifikasi, kode: str | None) -> None:
    """Lolos bila sudah disetujui atau kodenya benar. Kode salah dihitung walau permintaannya digagalkan."""
    keadaannya = status(v)
    if keadaannya in ("dipakai", "ditolak", "kedaluwarsa"):
        raise ValidationFailed(
            "Terlalu banyak kode salah. Minta kode baru"
            if v.percobaan >= MAKS_SALAH
            else "Kode sudah tidak berlaku. Minta kode baru"
        )
    if keadaannya == "disetujui":
        return
    if not kode:
        raise ValidationFailed("Masukkan kode dari email, atau tekan tautannya")
    if not hmac.compare_digest(v.kode_sidik, _sidik_kode(v.id, kode)):
        v.percobaan += 1
        repo.simpan()
        raise ValidationFailed("Kode salah. Periksa lagi email terakhir dari SMART")


def _setujui(v: Verifikasi) -> None:
    v.disetujui_pada = _kini()
    v.kedaluwarsa_pada = v.disetujui_pada + MASA  # waktu untuk mengisi formulirnya


def konfirmasi(repo: VerifikasiRepo, pengguna: Pengguna, verifikasi_id: uuid.UUID, kode: str) -> str:
    """Kode benar membuka formulir perubahannya. Sesudah ini kode dan tautannya tidak bisa dipakai lagi."""
    v = repo.ambil(verifikasi_id)
    if v is None or v.pengguna_id != pengguna.id:
        raise NotFound("Permintaan verifikasi tidak ditemukan")
    _periksa_kode(repo, v, kode)
    if not v.disetujui_pada:
        _setujui(v)
        repo.simpan()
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
        _cek_sandi(pengguna, bukti.kata_sandi)
        return
    if bukti.verifikasi_id is None:
        raise ValidationFailed("Masukkan kode dari email. Bila kolom kodenya belum ada, perbarui aplikasi SMART dulu")
    v = repo.ambil(bukti.verifikasi_id)
    if not _milik(v, pengguna, tujuan, email or pengguna.email):
        raise ValidationFailed("Kode ini untuk perubahan lain. Minta kode baru")
    _periksa_kode(repo, v, bukti.kode)
    v.dipakai_pada = _kini()
    if tujuan != EMAIL_AKUN:  # sesudah akunnya berubah, kode dan izin lain yang masih terbuka ikut mati
        for lain in repo.sejak(pengguna.id, v.dipakai_pada - timedelta(hours=1)):
            if status(lain) in ("menunggu", "disetujui"):
                lain.kedaluwarsa_pada = v.dipakai_pada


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


def _isi_tautan(v: Verifikasi, pengguna: Pengguna | None) -> TautanOut:
    baru = v.tujuan == GANTI_EMAIL and pengguna is not None and v.email.lower() != pengguna.email.lower()
    return TautanOut(
        tujuan=v.tujuan, email=samarkan(v.email), status=status(v), diminta_pada=v.dibuat_pada, alamat_baru=baru
    )


def periksa_tautan(repo: VerifikasiRepo, para: PenggunaRepo, rahasia: str) -> TautanOut:
    v = _dari_tautan(repo, rahasia)
    return _isi_tautan(v, para.by_id(v.pengguna_id))


def putuskan(repo: VerifikasiRepo, para: PenggunaRepo, rahasia: str, setuju: bool) -> TautanOut:
    v = _dari_tautan(repo, rahasia)
    keadaannya, pengguna = status(v), para.by_id(v.pengguna_id)
    # yang sudah disetujui masih bisa ditolak: pemilik akun mungkin baru sadar sesudah menekan setuju
    if pengguna is None or keadaannya not in (("menunggu",) if setuju else ("menunggu", "disetujui")):
        raise NotFound(_TIDAK_BERLAKU)
    ke_akun = v.email.lower() == pengguna.email.lower()
    if setuju:
        _setujui(v)
        if v.tujuan == EMAIL_AKUN and ke_akun:  # tidak ada langkah lain yang ditunggu
            v.dipakai_pada = pengguna.email_terverifikasi_pada = v.disetujui_pada
        repo.simpan()
    else:
        v.ditolak_pada = _kini()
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
        # Alamat salah ketik bisa milik orang lain; penolakannya tidak boleh mengeluarkan pemilik akun.
        if v.tujuan == EMAIL_AKUN or not ke_akun:
            repo.simpan()
        else:
            para.naikkan_versi(pengguna)
    return _isi_tautan(v, pengguna)
