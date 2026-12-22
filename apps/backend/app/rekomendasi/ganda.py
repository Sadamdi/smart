"""Aturan mengenali program beasiswa yang tercatat lebih dari sekali. Murni, tanpa basis data.

Dua nama dianggap program yang sama hanya bila tidak ada pembeda di antara keduanya:
- angka selain tahun (persentase, nominal, nomor) harus sama, misalnya Reguler 75 dan Reguler 25% berbeda;
- nomor angkatan romawi harus sama, misalnya Batch III dan Batch IV berbeda;
- kata jalur, jenjang, atau bidang (master, doctoral, research, art, short course, dan sejenisnya) harus sama;
- bila keduanya menyebut tahun, tahunnya harus sama. Nama bertahun dan nama tanpa tahun boleh dianggap satu program;
- nama generik pendek (satu kata penting, atau dua kata dengan kata deskriptif umum seperti prestasi) hanya dianggap sama
  bila penyelenggara atau domain tautan resminya sama, karena banyak kampus memakai nama seperti Beasiswa Prestasi;
- penulisan lintas bahasa disamakan lebih dulu (Bursları dan Scholarships, Doktora dan Doctoral, Lisans dan Undergraduate).
"""

import re
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlparse

KATA_UMUM = {
    "beasiswa", "scholarship", "scholarships", "program", "programme", "programs", "the", "of", "for", "dan", "and",
    "di", "in", "untuk", "bagi", "a",
}  # fmt: skip
PEMBEDA = {
    "graduate", "under", "undergraduate", "master", "masters", "magister", "sarjana", "doctoral", "doktor",
    "doktoral", "phd", "postdoctoral", "postdoc", "pascadoktoral", "research", "riset", "penelitian", "art", "arts",
    "seni", "short", "course", "courses", "diploma", "s1", "s2", "s3", "d3", "d4", "sma", "smk",
}  # fmt: skip
ROMAWI = {
    "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi", "xvii",
    "xviii", "xix", "xx",
}  # fmt: skip
_TAHUN = re.compile(r"^(19|20)\d{2}$")
# Padanan lintas bahasa dan ejaan: None berarti kata umum yang dibuang (beasiswa dalam bahasa lain), selain itu kata baku.
SINONIM: dict[str, str | None] = {
    "burslari": None, "bursu": None, "burs": None, "beca": None, "becas": None, "bourse": None, "bourses": None,
    "stipendium": None, "stipendien": None, "stipendi": None,
    "doktora": "doctoral", "doktoral": "doctoral", "doktor": "doctoral", "phd": "doctoral",
    "arastirma": "research", "riset": "research", "penelitian": "research",
    "magister": "master", "masters": "master", "lisans": "undergraduate", "sarjana": "undergraduate",
    "seni": "art", "arts": "art", "courses": "course",
}  # fmt: skip
# Kata deskriptif yang dipakai banyak kampus dan lembaga. Nama yang hanya satu kata penting, atau dua kata dengan salah
# satunya kata ini (Beasiswa Prestasi, Beasiswa Prestasi Akademik), dianggap generik.
GENERIK_UMUM = {
    "prestasi", "berprestasi", "akademik", "nonakademik", "unggulan", "reguler", "mahasiswa", "kuliah", "pendidikan",
    "bantuan", "kurang", "mampu", "yatim", "piatu", "daerah", "kampus", "internal", "eksternal", "khusus", "umum",
    "mandiri", "penuh", "parsial", "tahfidz", "hafidz", "santri", "atlet", "afirmasi", "biaya", "studi",
}  # fmt: skip
AMBANG_MIRIP = 0.8


@dataclass(frozen=True)
class Ciri:
    kata: frozenset[str]
    angka: frozenset[str]
    romawi: frozenset[str]
    tahun: frozenset[str]

    @property
    def generik(self) -> bool:
        return len(self.kata) < 2 or (len(self.kata) == 2 and bool(self.kata & GENERIK_UMUM))


def _ascii(teks: str) -> str:
    """Huruf beraksen menjadi huruf dasar (Türkiye menjadi turkiye) agar penulisan berbeda tetap terbaca sama."""
    teks = teks.replace("ı", "i").replace("ş", "s").replace("ğ", "g")  # huruf Turki tanpa bentuk terurai
    return "".join(c for c in unicodedata.normalize("NFKD", teks) if not unicodedata.combining(c))


def ciri(nama: str) -> Ciri:
    teks = _ascii(nama.lower()).replace("%", " persen ")
    kata: set[str] = set()
    angka: set[str] = set()
    romawi: set[str] = set()
    tahun: set[str] = set()
    token = re.findall(r"[a-z0-9]+", teks)
    baku: list[str] = []
    i = 0
    while i < len(token):
        t, lanjut = token[i], token[i + 1] if i + 1 < len(token) else ""
        if (t, lanjut) in (("under", "graduate"), ("yuksek", "lisans")):
            baku.append("undergraduate" if t == "under" else "master")
            i += 2
            continue
        if t in SINONIM:
            if SINONIM[t] is not None:
                baku.append(SINONIM[t])
        else:
            baku.append(t)
        i += 1
    for t in baku:
        if _TAHUN.match(t):
            tahun.add(t)
        elif t.isdigit():
            angka.add(str(int(t)))
        elif t in ROMAWI:
            romawi.add(t)
        elif t not in KATA_UMUM and t != "persen":
            kata.add(t)
    return Ciri(frozenset(kata), frozenset(angka), frozenset(romawi), frozenset(tahun))


def domain(tautan: str | None) -> str:
    host = urlparse(tautan or "").netloc.lower()
    return host.removeprefix("www.")


def _sama_teks(a: str | None, b: str | None) -> bool:
    x = re.sub(r"[^a-z0-9]", "", (a or "").lower())
    return bool(x) and x == re.sub(r"[^a-z0-9]", "", (b or "").lower())


def sama_program(
    nama_a: str,
    nama_b: str,
    penyelenggara_a: str | None = None,
    penyelenggara_b: str | None = None,
    tautan_a: str | None = None,
    tautan_b: str | None = None,
) -> bool:
    a, b = ciri(nama_a), ciri(nama_b)
    if not a.kata or not b.kata:
        return False
    if a.angka != b.angka or a.romawi != b.romawi:
        return False
    if a.tahun and b.tahun and a.tahun != b.tahun:
        return False
    if (a.kata ^ b.kata) & PEMBEDA:
        return False
    if a.generik or b.generik:
        if a.kata != b.kata:
            return False
        sama_domain = bool(domain(tautan_a)) and domain(tautan_a) == domain(tautan_b)
        return _sama_teks(penyelenggara_a, penyelenggara_b) or sama_domain
    if a.kata == b.kata:
        return True
    return len(a.kata & b.kata) / len(a.kata | b.kata) >= AMBANG_MIRIP


def tahun_terbaru(nama: str) -> int:
    """Tahun terbesar pada nama (rentang 2027-2028 dihitung 2028), 0 bila tidak ada."""
    return max((int(t) for t in ciri(nama).tahun), default=0)
