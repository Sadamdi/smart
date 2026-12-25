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
from functools import lru_cache
from urllib.parse import urlparse

KATA_UMUM = {
    "beasiswa", "scholarship", "scholarships", "program", "programme", "programs", "the", "of", "for", "dan", "and",
    "di", "in", "untuk", "bagi", "a",
    "de", "del", "des", "du", "la", "le", "der", "die", "das", "und", "et", "y", "fur", "para", "pour",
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
    # Penulisan beasiswa dan jenjang dalam bahasa lain, agar program yang sama dari laman berbahasa berbeda tetap dikenali.
    "bolsa": None, "bolsas": None, "borsa": None, "borse": None, "beurs": None, "beurzen": None, "stypendium": None,
    "stypendia": None, "stipendie": None, "stipendier": None, "apurahat": None, "apuraha": None, "minhah": None,
    "doctorado": "doctoral", "doutorado": "doctoral", "dottorato": "doctoral", "doctorat": "doctoral",
    "maestria": "master", "mestrado": "master", "magistrale": "master", "magisterium": "master",
    "licenciatura": "undergraduate", "graduacao": "undergraduate", "licence": "undergraduate",
    "postdoc": "postdoctoral", "postdoctorate": "postdoctoral", "pascadoktoral": "postdoctoral",
    "posdoktoral": "postdoctoral", "posdoc": "postdoctoral", "postdoctorado": "postdoctoral",
    "investigacion": "research", "recherche": "research", "ricerca": "research", "forschung": "research",
    "fellowships": "fellowship",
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


def _bukan_latin(c: str) -> bool:
    """Huruf di luar aksara Latin (Tionghoa, Jepang, Korea, Arab, Sirilik, Yunani, dan lainnya). Huruf Latin beraksen
    (Türkiye, Universität) dan huruf Latin lebar penuh tetap dihitung Latin. Batasnya titik kode agar sama dengan Dart."""
    o = ord(c)
    if o < 0x0370 or 0x1E00 <= o <= 0x1EFF or 0x2C60 <= o <= 0x2C7F or 0xA720 <= o <= 0xA7FF or 0xFF21 <= o <= 0xFF5A:
        return False
    return unicodedata.category(c)[0] in "LM"


def ada_huruf_non_latin(teks: str | None) -> bool:
    return any(_bukan_latin(c) for c in teks or "")


def _kata_non_latin(teks: str) -> list[str]:
    """Kata (deret huruf, tanda, dan angka) yang memuat huruf non-Latin, misalnya 燕京奖学金 atau стипендия."""
    hasil: list[str] = []
    kini: list[str] = []
    for c in teks + " ":
        if unicodedata.category(c)[0] in "LMN":
            kini.append(c)
            continue
        if kini and any(_bukan_latin(x) for x in kini):
            hasil.append("".join(kini))
        kini = []
    return hasil


@lru_cache(maxsize=25_000)
def ciri(nama: str) -> Ciri:
    """Ciri pembanding nama program (murni, jadi hasilnya disimpan di cache untuk nama yang sering dibandingkan)."""
    teks = re.sub(r"['\u2019]s\b", "s", _ascii(nama.lower())).replace("%", " persen ")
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
    if not kata:
        # Nama tanpa kata Latin sama sekali (燕京奖学金): kata beraksara asli menjadi ciri, supaya nama yang sama tetap
        # dikenali sama. Nama campuran tetap memakai kata Latinnya saja agar perbandingan lama tidak berubah.
        kata.update(_kata_non_latin(nama.lower()))
    return Ciri(frozenset(kata), frozenset(angka), frozenset(romawi), frozenset(tahun))


def domain(tautan: str | None) -> str:
    host = urlparse(tautan or "").netloc.lower()
    return host.removeprefix("www.")


def _ringkas(teks: str | None) -> str:
    """Huruf dan angka Latin saja; bila tidak ada (nama penyelenggara beraksara non-Latin), kata non-Latinnya."""
    t = (teks or "").lower()
    return re.sub(r"[^a-z0-9]", "", t) or "".join(_kata_non_latin(t))


def _sama_teks(a: str | None, b: str | None) -> bool:
    x = _ringkas(a)
    return bool(x) and x == _ringkas(b)


def sama_ciri(
    a: Ciri,
    b: Ciri,
    penyelenggara_a: str | None = None,
    penyelenggara_b: str | None = None,
    tautan_a: str | None = None,
    tautan_b: str | None = None,
) -> bool:
    """Sama dengan sama_program, tetapi menerima ciri yang sudah dihitung (untuk membandingkan ribuan nama)."""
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


def sama_program(
    nama_a: str,
    nama_b: str,
    penyelenggara_a: str | None = None,
    penyelenggara_b: str | None = None,
    tautan_a: str | None = None,
    tautan_b: str | None = None,
) -> bool:
    return sama_ciri(ciri(nama_a), ciri(nama_b), penyelenggara_a, penyelenggara_b, tautan_a, tautan_b)


def tahun_terbaru(nama: str) -> int:
    """Tahun terbesar pada nama (rentang 2027-2028 dihitung 2028), 0 bila tidak ada."""
    return max((int(t) for t in ciri(nama).tahun), default=0)


def _alamat(tautan: str | None) -> str:
    p = urlparse(tautan or "")
    jalur = p.path.rstrip("/")
    return f"{domain(tautan)}{jalur}?{p.query}" if jalur else ""


def satu_laman(nama_a: str, nama_b: str, tautan_a: str | None, tautan_b: str | None) -> bool:
    """Nama yang sama di laman yang sama adalah satu program walau tahunnya ditulis berbeda, karena satu laman hanya memuat
    periode yang berlaku. Singkatan dalam kurung dan kata depan tidak dihitung pembeda."""
    if not _alamat(tautan_a) or _alamat(tautan_a) != _alamat(tautan_b):
        return False
    a, b = (ciri(re.sub(r"\([^)]*\)", " ", n)) for n in (nama_a, nama_b))
    return bool(a.kata) and a.kata - {"at"} == b.kata - {"at"} and (a.angka, a.romawi) == (b.angka, b.romawi)


@dataclass
class _Entri:
    kunci: object
    nama: str
    ciri: Ciri
    penyelenggara: str | None
    tautan: str | None


class IndeksGanda:
    """Indeks nama program untuk mencegah beasiswa ganda saat data masuk, lintas sumber dan lintas bahasa.

    Calon pembanding hanya nama yang berbagi paling sedikit satu kata penting, sehingga pemeriksaan tetap cepat walau
    indeks berisi puluhan ribu nama. Aturan program sama tetap sama_ciri (pembeda angka, angkatan, jalur, tahun)."""

    def __init__(self) -> None:
        self._per_kata: dict[str, list[_Entri]] = {}

    def tambah(self, kunci: object, nama: str, penyelenggara: str | None = None, tautan: str | None = None) -> None:
        e = _Entri(kunci, nama, ciri(nama), penyelenggara, tautan)
        for k in e.ciri.kata:
            self._per_kata.setdefault(k, []).append(e)

    def cari(self, nama: str, penyelenggara: str | None = None, tautan: str | None = None) -> object | None:
        """Kunci entri yang dianggap program sama, atau None bila nama ini program baru."""
        c = ciri(nama)
        dilihat: set[int] = set()
        for k in c.kata:
            for e in self._per_kata.get(k, ()):
                if id(e) in dilihat:
                    continue
                dilihat.add(id(e))
                if sama_ciri(c, e.ciri, penyelenggara, e.penyelenggara, tautan, e.tautan) or satu_laman(
                    nama, e.nama, tautan, e.tautan
                ):
                    return e.kunci
        return None
