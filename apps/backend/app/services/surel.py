"""Email dari SMART: undangan, kode kata sandi, hasil pengajuan, kabar perubahan akun, dan pengingat tenggat.

Server aplikasi tidak dapat membuka port SMTP, jadi surat disusun di sini lalu diantar rute /api/surel di situs web.
Setiap permintaan ditandatangani dengan SUREL_KUNCI yang sama di kedua sisi. Kunci kosong berarti email mati dan
kode kembali dikirim admin. Isi surat dan alamat penerima tidak pernah dicatat di log.
"""

import hashlib
import hmac
import json
import logging
import time
from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx

from app.core.config import Settings

log = logging.getLogger(__name__)


def aktif(settings: Settings) -> bool:
    return bool(settings.surel_kunci)


def tanda(kunci: str, waktu: str, badan: bytes) -> str:
    return hmac.new(kunci.encode(), waktu.encode() + b"." + badan, hashlib.sha256).hexdigest()


def kirim(
    settings: Settings,
    ke: str,
    judul: str,
    isi: list[str],
    *,
    kode: str | None = None,
    jenis_kode: str | None = None,
    tautan: str | None = None,
    label: str | None = None,
    pratinjau: str | None = None,
    rincian: list[tuple[str, str]] | None = None,
    tenggat: list[dict[str, str]] | None = None,
    catatan: tuple[str, str] | None = None,
    alasan: str | None = None,
) -> bool:
    """True bila Gmail sudah menerima suratnya. `catatan` berisi nada (info, awas, bahaya) dan teksnya."""
    if not aktif(settings):
        return False
    surat = {
        "ke": ke,
        "judul": judul,
        "isi": isi,
        "kode": kode,
        "jenis_kode": jenis_kode,
        "tautan": tautan,
        "label": label,
        "pratinjau": pratinjau,
        "rincian": rincian,
        "tenggat": tenggat,
        "catatan": {"nada": catatan[0], "teks": catatan[1]} if catatan else None,
        "alasan": alasan,
    }
    badan = json.dumps(surat, ensure_ascii=False).encode()
    waktu = str(int(time.time()))
    kepala = {
        "Content-Type": "application/json",
        "X-Waktu": waktu,
        "X-Tanda": tanda(settings.surel_kunci, waktu, badan),
    }
    try:
        r = httpx.post(f"{settings.web_url.rstrip('/')}/api/surel", content=badan, headers=kepala, timeout=20)
        r.raise_for_status()
    except httpx.HTTPStatusError as exc:
        log.warning("email tidak terkirim: status %s", exc.response.status_code)
        return False
    except httpx.HTTPError as exc:
        log.warning("email tidak terkirim: %s", type(exc).__name__)
        return False
    return True


def _tautan_kode(settings: Settings, kode: str) -> str:
    # kode setelah tanda pagar tidak ikut terkirim ke server mana pun saat tautannya dibuka
    return f"{settings.web_url.rstrip('/')}/kode#{kode}"


_BULAN = "Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember".split()


def _tanggal(t: date) -> str:
    return f"{t.day} {_BULAN[t.month - 1]} {t.year}"


def _sekarang() -> str:
    kini = datetime.now(ZoneInfo("Asia/Jakarta"))
    return f"{_tanggal(kini)} pukul {kini:%H.%M} WIB"


def undangan(settings: Settings, ke: str, kode: str, nama_instansi: str) -> bool:
    return kirim(
        settings,
        ke,
        f"Undangan admin {nama_instansi} di SMART",
        [
            f"Anda diundang menjadi admin {nama_instansi} di SMART untuk mengelola data dosen instansi.",
            "Tekan tombol di bawah untuk menerimanya.",
        ],
        kode=kode,
        tautan=_tautan_kode(settings, kode),
        label="Terima undangan",
        pratinjau="Terima undangannya dalam 7 hari.",
        rincian=[("Instansi", nama_instansi), ("Email", ke), ("Berlaku", "7 hari, hanya bisa dipakai sekali")],
        catatan=("info", "Tidak merasa terkait dengan instansi ini? Abaikan saja email ini."),
        alasan="Anda menerima email ini karena admin SMART mengundang alamat ini.",
    )


def kode_sandi(settings: Settings, ke: str, kode: str, pendek: str | None = None) -> bool:
    """`pendek` adalah kode 6 angka untuk diketik; tautannya selalu memuat kode panjang."""
    berlaku = "Kode 30 menit, tombol 24 jam" if pendek else "24 jam"
    return kirim(
        settings,
        ke,
        "Buat kata sandi SMART yang baru",
        [
            "Kami menerima permintaan mengatur ulang kata sandi akun SMART Anda.",
            "Ketik kode ini di halaman Lupa kata sandi, atau tekan tombol di bawah untuk langsung membuat kata sandi baru."
            if pendek
            else "Tekan tombol di bawah untuk membuat kata sandi baru.",
        ],
        kode=pendek or kode,
        jenis_kode="otp" if pendek else None,
        tautan=_tautan_kode(settings, kode),
        label="Buat kata sandi baru",
        pratinjau=f"{berlaku}, hanya bisa dipakai sekali.",
        rincian=[("Akun", ke), ("Diminta", _sekarang()), ("Berlaku", f"{berlaku}, sekali pakai")],
        catatan=(
            "awas",
            "Bukan Anda yang meminta? Abaikan email ini dan jangan berikan kodenya kepada siapa pun. "
            "Kata sandi lama tetap berlaku.",
        ),
        alasan="Anda menerima email ini karena ada permintaan lupa kata sandi untuk alamat ini.",
    )


_KEPERLUAN = {
    "email_akun": ("Verifikasi email", "memastikan alamat ini milik Anda"),
    "ganti_sandi": ("Ganti kata sandi", "membuka formulir kata sandi baru"),
    "ganti_email": ("Ganti email", "mengizinkan email akun ini diganti"),
    "email_baru": ("Konfirmasi email baru", "memakai alamat ini sebagai email akun"),
    "hapus_akun": ("Hapus akun", "menghapus akun beserta seluruh datanya"),
}


def verifikasi(
    settings: Settings, ke: str, kode: str, rahasia: str, tujuan: str, menit: int, alamat_baru: bool = False
) -> bool:
    nama, perlu = _KEPERLUAN["email_baru" if alamat_baru else tujuan]
    bahaya = "Tekan tombol di atas lalu pilih Bukan saya. Jangan berikan kode ini kepada siapa pun."
    return kirim(
        settings,
        ke,
        f"{nama} di SMART",
        [f"Masukkan kode ini di SMART untuk {perlu}, atau setujui langsung lewat tombol di bawah."],
        kode=kode,
        jenis_kode="otp",
        # rahasia setelah tanda pagar tidak ikut terkirim ke server mana pun saat tautannya dibuka
        tautan=f"{settings.web_url.rstrip('/')}/verifikasi#{rahasia}",
        label="Periksa dan setujui",
        pratinjau=f"Berlaku {menit} menit. Kodenya ada di dalam email ini.",
        rincian=[("Permintaan", nama), ("Diminta", _sekarang()), ("Berlaku", f"{menit} menit, sekali pakai")],
        catatan=(
            "bahaya" if tujuan == "hapus_akun" else "awas",
            "Tidak merasa mendaftar di SMART? Abaikan saja email ini."
            if tujuan == "email_akun" or alamat_baru
            else f"Bukan Anda yang meminta? {bahaya}",
        ),
        alasan="Anda menerima email ini karena ada permintaan dari akun SMART yang memakai alamat ini.",
    )


def email_akan_diganti(settings: Settings, ke_lama: str) -> bool:
    """Kode ganti email dikirim ke alamat baru, jadi pemilik alamat lama diberi tahu sebelum perubahannya terjadi."""
    return kirim(
        settings,
        ke_lama,
        "Ada permintaan mengganti email akun SMART",
        ["Seseorang yang sudah masuk ke akun Anda meminta email akun ini diganti dengan alamat lain."],
        tautan=f"{settings.web_url.rstrip('/')}/lupa-sandi",
        label="Bukan saya, amankan akun",
        pratinjau="Bila ini bukan Anda, segera ganti kata sandi.",
        rincian=[("Akun", ke_lama), ("Diminta", _sekarang())],
        catatan=(
            "bahaya",
            "Bukan Anda yang meminta? Buat kata sandi baru lewat tombol di atas. Semua sesi langsung berakhir dan "
            "permintaan ini batal. Bila ini memang Anda, abaikan saja.",
        ),
        alasan=_ALASAN_AKUN,
    )


_ALASAN_AKUN = "Anda menerima email ini karena ada perubahan keamanan pada akun SMART Anda."


def sandi_berubah(settings: Settings, ke: str) -> bool:
    return kirim(
        settings,
        ke,
        "Kata sandi SMART Anda diganti",
        ["Kata sandi akun SMART Anda baru saja diganti. Sesi di perangkat lain sudah berakhir."],
        tautan=f"{settings.web_url.rstrip('/')}/lupa-sandi",
        label="Atur ulang kata sandi",
        pratinjau="Bila ini bukan Anda, segera atur ulang kata sandi.",
        rincian=[("Akun", ke), ("Waktu", _sekarang())],
        catatan=(
            "bahaya",
            "Bukan Anda yang menggantinya? Segera atur ulang kata sandi lewat tombol di atas. "
            "Bila ini memang Anda, tidak ada yang perlu dilakukan.",
        ),
        alasan=_ALASAN_AKUN,
    )


def email_berubah(settings: Settings, ke_lama: str) -> bool:
    return kirim(
        settings,
        ke_lama,
        "Email akun SMART Anda diganti",
        ["Email akun SMART Anda baru saja diganti, jadi alamat ini tidak bisa dipakai masuk lagi."],
        pratinjau="Alamat ini tidak bisa dipakai masuk lagi.",
        rincian=[("Email lama", ke_lama), ("Waktu", _sekarang())],
        catatan=("bahaya", "Bukan Anda yang menggantinya? Balas email ini agar admin SMART membantu memulihkan akun."),
        alasan=_ALASAN_AKUN,
    )


def hasil_pengajuan(settings: Settings, ke: str, nama_instansi: str, disetujui: bool, catatan: str | None) -> bool:
    if disetujui:
        judul = f"Anda kini admin {nama_instansi}"
        isi = ["Pengajuan Anda disetujui. Buka SMART untuk mulai mengisi data dosen."]
    else:
        judul = f"Pengajuan admin {nama_instansi} belum disetujui"
        isi = ["Pengajuan Anda belum dapat disetujui. Perbaiki datanya, lalu ajukan lagi dari Pengaturan."]
    rincian = [("Instansi", nama_instansi), ("Diputuskan", _sekarang())]
    if catatan:
        rincian.append(("Catatan admin", catatan))
    return kirim(
        settings,
        ke,
        judul,
        isi,
        tautan=settings.web_url,
        label="Buka SMART",
        rincian=rincian,
        alasan="Anda menerima email ini karena mengajukan diri sebagai admin instansi di SMART.",
    )


_MAKS_BUTIR = 8


def _sisa(hari: int) -> str:
    return {0: "Hari ini", 1: "Besok"}.get(hari, f"{hari} hari lagi")


def pengingat_tenggat(settings: Settings, ke: str, beasiswa: list[tuple[str, date]], hari_ini: date) -> bool:
    urut = sorted(beasiswa, key=lambda b: b[1])
    isi = ["Beasiswa yang Anda simpan segera ditutup. Periksa lagi berkasnya sebelum mendaftar di laman resminya."]
    if len(urut) > _MAKS_BUTIR:
        isi.append(f"Masih ada {len(urut) - _MAKS_BUTIR} beasiswa lain di Kalender.")
    judul = f"Tenggat dekat: {urut[0][0]}" if len(urut) == 1 else f"{len(urut)} beasiswa segera ditutup"
    return kirim(
        settings,
        ke,
        judul[:300],
        isi,
        tautan=f"{settings.web_url.rstrip('/')}/kalender",
        label="Buka Kalender",
        pratinjau=f"{urut[0][0][:120]}: {_sisa((urut[0][1] - hari_ini).days).lower()}",
        tenggat=[
            {"nama": nama[:400], "tanggal": _tanggal(t), "sisa": _sisa((t - hari_ini).days)}
            for nama, t in urut[:_MAKS_BUTIR]
        ],
        alasan="Anda menerima email ini karena pengingat email menyala. Matikan kapan saja di Pengaturan.",
    )
