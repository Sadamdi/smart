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
from datetime import date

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
    tautan: str | None = None,
    label: str | None = None,
) -> bool:
    """True bila Gmail sudah menerima suratnya."""
    if not aktif(settings):
        return False
    surat = {"ke": ke, "judul": judul, "isi": isi, "kode": kode, "tautan": tautan, "label": label}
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


def undangan(settings: Settings, ke: str, kode: str, nama_instansi: str) -> bool:
    return kirim(
        settings,
        ke,
        f"Undangan admin {nama_instansi} di SMART",
        [
            f"Anda diundang menjadi admin {nama_instansi} di SMART untuk mengelola data dosen instansi.",
            "Tekan tombol di bawah untuk menerimanya. Undangan berlaku 7 hari dan hanya bisa dipakai sekali.",
            "Abaikan email ini bila Anda tidak merasa terkait.",
        ],
        kode=kode,
        tautan=_tautan_kode(settings, kode),
        label="Terima undangan",
    )


def kode_sandi(settings: Settings, ke: str, kode: str) -> bool:
    return kirim(
        settings,
        ke,
        "Buat kata sandi SMART yang baru",
        [
            "Kami menerima permintaan mengatur ulang kata sandi akun SMART Anda.",
            "Tekan tombol di bawah untuk membuat kata sandi baru. Kode berlaku 24 jam dan hanya bisa dipakai sekali.",
            "Bila Anda tidak memintanya, abaikan email ini. Kata sandi lama tetap berlaku.",
        ],
        kode=kode,
        tautan=_tautan_kode(settings, kode),
        label="Buat kata sandi baru",
    )


_BUKAN_ANDA = "Bila ini bukan Anda, segera atur ulang kata sandi lewat halaman Lupa kata sandi."


def sandi_berubah(settings: Settings, ke: str) -> bool:
    isi = ["Kata sandi akun SMART Anda baru saja diganti. Sesi di perangkat lain sudah berakhir.", _BUKAN_ANDA]
    tautan = f"{settings.web_url.rstrip('/')}/lupa-sandi"
    return kirim(settings, ke, "Kata sandi SMART Anda diganti", isi, tautan=tautan, label="Atur ulang kata sandi")


def email_berubah(settings: Settings, ke_lama: str) -> bool:
    isi = [
        "Email akun SMART Anda baru saja diganti, jadi alamat ini tidak bisa dipakai masuk lagi.",
        "Bila ini bukan Anda, balas email ini agar admin SMART membantu memulihkan akun.",
    ]
    return kirim(settings, ke_lama, "Email akun SMART Anda diganti", isi)


def hasil_pengajuan(settings: Settings, ke: str, nama_instansi: str, disetujui: bool, catatan: str | None) -> bool:
    if disetujui:
        judul = f"Anda kini admin {nama_instansi}"
        isi = [f"Pengajuan Anda sebagai admin {nama_instansi} disetujui. Buka SMART untuk mulai mengisi data dosen."]
    else:
        judul = f"Pengajuan admin {nama_instansi} belum disetujui"
        isi = [f"Pengajuan Anda sebagai admin {nama_instansi} belum dapat disetujui. Anda bisa mengajukan lagi."]
    if catatan:
        isi.append(f"Catatan admin: {catatan}")
    return kirim(settings, ke, judul, isi, tautan=settings.web_url, label="Buka SMART")


_MAKS_BUTIR = 8


def pengingat_tenggat(settings: Settings, ke: str, beasiswa: list[tuple[str, date]], hari_ini: date) -> bool:
    urut = sorted(beasiswa, key=lambda b: b[1])
    isi = ["Beasiswa yang Anda simpan segera ditutup:"]
    for nama, tenggat in urut[:_MAKS_BUTIR]:
        sisa = (tenggat - hari_ini).days
        isi.append(f"{nama}: {tenggat:%d-%m-%Y} ({'hari ini' if sisa == 0 else f'{sisa} hari lagi'})")
    if len(urut) > _MAKS_BUTIR:
        isi.append(f"Dan {len(urut) - _MAKS_BUTIR} beasiswa lain di Kalender.")
    isi.append("Pengingat ini bisa dimatikan di Pengaturan.")
    judul = f"Tenggat dekat: {urut[0][0]}" if len(urut) == 1 else f"{len(urut)} beasiswa segera ditutup"
    tautan = f"{settings.web_url.rstrip('/')}/kalender"
    return kirim(settings, ke, judul[:300], isi, tautan=tautan, label="Buka Kalender")
