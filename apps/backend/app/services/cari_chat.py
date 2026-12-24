"""Memilih beasiswa yang relevan dengan pertanyaan Asisten. Murni dan tanpa basis data.

Kata umum ("beasiswa", "sebutkan") tidak ikut mencari karena cocok dengan hampir semua nama program. Negara yang disebut
menjadi saringan: pertanyaan tentang Jepang hanya dijawab dari program di Jepang selama datanya ada.
"""

import re
from collections.abc import Iterable
from datetime import date
from typing import Protocol

from app.rekomendasi.wilayah import _KUNCI_NEGARA

_UMUM = frozenset(
    """beasiswa scholarship scholarships program kuliah studi belajar kampus universitas mahasiswa dosen data info
    informasi daftar tentang syarat tenggat deadline berkas dokumen saya aku kamu anda kita yang dan atau untuk dengan
    dari pada dalam oleh sebagai agar supaya jika kalau bila apa apakah siapa mana kapan berapa bagaimana kenapa mengapa
    ada adalah itu ini juga bisa dapat boleh mau ingin cari carikan sebut sebutkan beri berikan kasih tolong coba bantu
    jelaskan tampilkan lihat halo hai selamat pagi siang sore malam terima makasih satu dua tiga beberapa semua paling
    lebih sangat sesuai cocok terdekat terbaru dekat bagus baik negara negeri luar tahun jenjang sarjana magister doktor
    the and for with what which how""".split()
)
_JENJANG = {"sarjana": "S1", "magister": "S2", "doktor": "S3", "s1": "S1", "s2": "S2", "s3": "S3", "d3": "D3", "d4": "D4"}
_NEGARA = re.compile(
    r"\b(" + "|".join(re.escape(n) for n in sorted(_KUNCI_NEGARA, key=len, reverse=True) if n != "wni") + r")\b"
)


class Calon(Protocol):
    nama: str
    penyelenggara: str | None
    negara: str | None
    jenjang: list[str] | None
    tenggat: date | None


def _urai(pesan: str) -> tuple[set[str], set[str], set[str]]:
    """(negara, kata khusus, jenjang) yang disebut pesan."""
    teks = pesan.lower()
    kata = {k for k in re.findall(r"[a-z0-9]{3,}", _NEGARA.sub(" ", teks)) if k.removesuffix("nya") not in _UMUM}
    jenjang = {_JENJANG[k] for k in re.findall(r"[a-z0-9]+", teks) if k in _JENJANG}
    return {_KUNCI_NEGARA[n] for n in _NEGARA.findall(teks)}, kata, jenjang


def khusus(pesan: str) -> bool:
    """Pertanyaan menunjuk program tertentu dan tidak meminta rekomendasi untuk dirinya."""
    return any(_urai(pesan)) and not re.search(r"rekomendasi|cocok|sesuai|profil|untuk saya|buat saya", pesan.lower())


def urutkan[T: Calon](pesan: str, calon: Iterable[T], batas: int) -> list[T]:
    negara, kata, jenjang = _urai(pesan)
    pilihan = list(calon)
    if negara:
        # bila tidak ada satu pun program di negara itu, lebih baik kosong daripada menyodorkan negara lain
        pilihan = [c for c in pilihan if c.negara in negara]

    def nilai(c: T) -> int:
        cari = set(re.findall(r"[a-z0-9]{3,}", f"{c.nama} {c.penyelenggara or ''} {c.negara or ''}".lower()))
        return 2 * len(kata & cari) + bool(jenjang & set(c.jenjang or []))

    bernilai = [(nilai(c), c) for c in pilihan]
    if not negara and (kata or jenjang):
        bernilai = [x for x in bernilai if x[0]]
    bernilai.sort(key=lambda x: (-x[0], x[1].tenggat or date.max))
    return [c for _, c in bernilai[:batas]]
