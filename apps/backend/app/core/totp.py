"""Kata sandi sekali pakai berbasis waktu (TOTP, RFC 6238) untuk verifikasi dua langkah admin.

Ditulis dengan pustaka standar agar tidak menambah dependensi. Parameter mengikuti bawaan aplikasi autentikator
(SHA-1, 6 digit, periode 30 detik). Rahasia disimpan terenkripsi di tabel pengguna (lihat services/dua_langkah.py).
"""

import base64
import hashlib
import hmac
import os
import struct
import time
from urllib.parse import quote

PERIODE = 30
DIGIT = 6


def rahasia_baru() -> str:
    """Rahasia acak 160 bit dalam base32 tanpa tanda sama dengan (32 karakter)."""
    return base64.b32encode(os.urandom(20)).decode()


def _kunci(rahasia: str) -> bytes:
    bersih = rahasia.replace(" ", "").upper()
    return base64.b32decode(bersih + "=" * (-len(bersih) % 8))


def langkah_kini(sekarang: float | None = None) -> int:
    return int((time.time() if sekarang is None else sekarang) // PERIODE)


def kode_pada(rahasia: str, langkah: int) -> str:
    digest = hmac.new(_kunci(rahasia), struct.pack(">Q", langkah), hashlib.sha1).digest()
    awal = digest[-1] & 0x0F
    angka = struct.unpack(">I", digest[awal : awal + 4])[0] & 0x7FFFFFFF
    return str(angka % 10**DIGIT).zfill(DIGIT)


def cocokkan(rahasia: str, kode: str, sekarang: float | None = None, terakhir: int | None = None) -> int | None:
    """Mengembalikan langkah waktu yang cocok, atau None.

    Kode dari satu langkah sebelum dan sesudah tetap diterima untuk menoleransi selisih jam. Langkah yang sama dengan
    atau lebih lama dari `terakhir` ditolak, sehingga satu kode tidak dapat dipakai dua kali.
    """
    kode = kode.replace(" ", "")
    if len(kode) != DIGIT or not kode.isdigit():
        return None
    dasar = langkah_kini(sekarang)
    for selisih in (0, -1, 1):
        langkah = dasar + selisih
        if terakhir is not None and langkah <= terakhir:
            continue
        if hmac.compare_digest(kode_pada(rahasia, langkah), kode):
            return langkah
    return None


def uri_otpauth(rahasia: str, email: str, penerbit: str = "SMART") -> str:
    """URI yang dibaca aplikasi autentikator (Google Authenticator, Aegis, 1Password, dan sejenisnya)."""
    label = quote(f"{penerbit}:{email}")
    return f"otpauth://totp/{label}?secret={rahasia}&issuer={quote(penerbit)}&algorithm=SHA1&digits={DIGIT}&period={PERIODE}"
