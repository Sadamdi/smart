"""Menilai apakah sebuah alamat mengarah langsung ke satu beasiswa, bukan ke beranda, laman daftar, atau portal.

Murni (tanpa jaringan dan tanpa basis data) agar dipakai bersama oleh validasi AI, admin, skema API, dan skrip perawatan.
"""

import re
from urllib.parse import parse_qsl, urlparse

from app.rekomendasi.penyelenggara import portal

KHUSUS = "beasiswa"  # laman satu beasiswa (atau laman program) di situs penyelenggara
INFORMASI = "informasi"  # artikel satu beasiswa di portal informasi, bukan situs penyelenggara
UMUM = "situs"  # beranda atau laman daftar: pengguna masih harus mencari beasiswanya sendiri

_BAHASA = re.compile(r"^(?:[a-z]{2}(?:[-_][a-z]{2})?|language|web|home|index(?:\.\w+)?|default(?:\.\w+)?|main(?:\.\w+)?)$")
_DAFTAR = re.compile(
    r"^(?:(?:info|informasi|daftar|jenis|program|category|kategori|tag|all|international|graduate|undergraduate)[-_])*"
    r"(?:beasiswa|scholarships?|scholarship-list|grants?|funding|fellowships?|pengumuman|announcements?|berita|news|"
    r"artikel|blog|events?|agenda|informasi|layanan|kemahasiswaan|jobs|search|vacancies|opportunities)"
    r"(?:[-_](?:list|terbaru|s1|s2|s3|d3|luar-negeri|dalam-negeri|20\d\d|\d+))*(?:\.\w+)?$"
)
_KATA_UMUM = {
    "beasiswa", "program", "programme", "programmes", "programs", "bantuan", "untuk", "dan", "yang", "tahun", "akademik",
    "mahasiswa", "scholarship", "scholarships", "the", "for", "and", "of", "in", "at", "to", "university", "universitas",
    "students", "student", "international", "grant", "grants", "award", "awards", "fellowship", "fellowships", "foundation",
    "yayasan", "master", "masters", "phd", "degree", "sarjana", "magister", "doktor", "pendidikan", "indonesia",
}  # fmt: skip


def kata_pembeda(nama: str) -> set[str]:
    """Kata pada nama yang membedakan satu program dari program lain (tanpa kata umum dan angka tahun)."""
    kata = re.findall(r"[a-z0-9]{3,}", (nama or "").lower())
    return {k for k in kata if k not in _KATA_UMUM and not re.fullmatch(r"20\d\d", k)}


def _ruas(url: str | None) -> list[str] | None:
    """Ruas jalur tanpa penanda bahasa dan index di ujung; None bila alamat berkunci (?p=123, ?id=...) ke satu isi."""
    p = urlparse(url or "")
    if any(len(v) > 1 or v.isdigit() for k, v in parse_qsl(p.query) if k.lower() not in ("lang", "locale", "page")):
        return None
    ruas = [r.lower() for r in p.path.split("/") if r]
    while ruas and _BAHASA.fullmatch(ruas[-1]):
        ruas.pop()
    return ruas


def beranda(url: str | None) -> bool:
    return _ruas(url) == []


def alamat_umum(url: str | None) -> bool:
    """Benar bila alamat hanya beranda atau laman daftar menurut bentuk alamatnya."""
    ruas = _ruas(url)
    return ruas is not None and (not ruas or bool(_DAFTAR.fullmatch(ruas[-1])))


def situs_program(url: str | None, nama: str) -> bool:
    """Benar bila domainnya sendiri menyebut programnya, misalnya chevening.org atau turkiyeburslari.gov.tr. Beranda
    situs seperti itu memang laman beasiswanya."""
    host = urlparse(url or "").netloc.lower().removeprefix("www.")
    if not host or portal(url):
        return False
    label = re.sub(r"[^a-z0-9]", "", host.rsplit(".", 1)[0])
    kata = kata_pembeda(nama)
    if kata and sum(len(k) >= 4 and k in label for k in kata) / len(kata) > 0.5:
        return True  # sebagian besar namanya, supaya "LPDP Co-Funding" tidak dianggap punya beranda sendiri
    return bool(re.match(r"(?:beasiswa|scholarships?|stipend|burs)", host)) and not alamat_umum_portal(url)


def alamat_umum_portal(url: str | None) -> bool:
    """Beranda atau laman daftar milik portal informasi: tidak pernah boleh menjadi tautan sebuah beasiswa."""
    return portal(url) and alamat_umum(url)


def jenis_tautan(url: str | None, nama: str = "") -> str:
    """Jenis tautan untuk label tombol yang jujur di aplikasi."""
    if alamat_umum(url) and not situs_program(url, nama):
        return UMUM
    return INFORMASI if portal(url) else KHUSUS


def isi_memuat_program(nama: str, teks: str, ambang: float = 0.6) -> bool:
    """Benar bila judul atau bagian awal laman menyebut sebagian besar kata pembeda nama beasiswanya."""
    kata = kata_pembeda(nama)
    if not kata:
        return False
    awal = set(re.findall(r"[a-z0-9]{3,}", (teks or "")[:1500].lower()))
    return len(kata & awal) / len(kata) >= ambang
