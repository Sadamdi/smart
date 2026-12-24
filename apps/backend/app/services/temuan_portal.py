"""Menemukan beasiswa baru lewat portal informasi, tetapi membaca datanya dari laman resmi penyelenggara.

Artikel portal hanya dipakai sebagai penunjuk jalan: nama program, tautan resmi, dan keterangan pendukung (penyelenggara,
jenjang, sasaran, tenggat). Beasiswa diterbitkan langsung hanya bila laman resminya sendiri memuat syarat dan manfaatnya dan
tenggatnya masih berlaku. Isi artikel portal tidak disalin."""

import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from html import unescape
from urllib.parse import parse_qs, urljoin, urlparse

from app.rekomendasi.penyelenggara import negara_di_nama, portal
from app.rekomendasi.sasaran import TERMASUK_WNI
from app.rekomendasi.tautan import beranda, isi_memuat_program, kata_pembeda
from app.services import laman, urai
from app.services.normalisasi import rapikan_nama, rapikan_penyelenggara
from app.services.pemantau_ai import _media_sosial
from app.services.perawatan import jenjang_dari_nama
from app.services.validasi_aturan import Petunjuk

_NAMA_TAMBAHAN = re.compile(
    r"\s*[\[(]((fully|partially)?[- ]?(funded|paid)|full tuition)[^\])]*[\])]|\s*[|–—-]\s*((fully|partially)[- ])?funded.*$"
    r"|\s*\((beasiswa penuh|apply now)[^)]*\)"
    r"|^(call for applications?|apply( now)?( for)?( the)?|applications? open( for)?|now open)\s*[:\-–]?\s*",
    re.IGNORECASE,
)
# ekor judul artikel yang bukan bagian nama program: ": Apply for ...", " | Receive ...", " in the USA"
_EKOR = re.compile(
    r"\s*[:|]\s*(?=[^:|]*\b(apply|applications?|call|funded|funding|paid|stipend|receive"
    r"|tuition|win|earn|get|up to|open|\d+ [\w ]*places)\b)"
    r"[^|]*(\|.*)?$|\s+(in|at) (the )?(uk|usa|us|united (states|kingdom)|global|worldwide|abroad)$|\s+(worldwide|global)$"
    r"|\s+for (all )?international (students|applicants)$|\s*\((stipend|exclusive|paid)[^)]*\)$",
    re.IGNORECASE,
)
_DAFTAR_ARTIKEL = re.compile(r"^(top|best|list of|\d+)\b", re.IGNORECASE)
_KUNCI = {
    "penyelenggara": re.compile(
        r"^(provider|offered by|provided by|sponsor(ed by)?|(host )?(organi[sz]ation|institution|university)|awarding body"
        r"|institution\(s\)|penyelenggara|scholarship provider)$",
        re.IGNORECASE,
    ),
    "jenjang": re.compile(
        r"^(degree( level| program)?s?|level(/field)?( of study)?|study level|jenjang|course level|programs? offered)$",
        re.IGNORECASE,
    ),
    "sasaran": re.compile(
        r"^(eligible (countries|nationalit(y|ies)|applicants|students)|nationality|target group|who can apply"
        r"|open to|eligibility)$",
        re.IGNORECASE,
    ),
    "tenggat": re.compile(r"^(application )?(deadline|closing date|last date).*$|^batas (akhir|waktu).*$", re.IGNORECASE),
}
_TEKS_RESMI = re.compile(
    r"official|apply|website|web ?page|visit|click here|here|link|resmi|daftar|laman|more (info|details)|scholarship",
    re.IGNORECASE,
)
_BUKAN_RESMI = re.compile(
    r"(google|bit\.ly|tinyurl|amazon|whatsapp|telegram|pinterest|reddit|mailto|play\.|apps\.apple|wa\.me|addtoany|gravatar|wordpress|feedburner"
    r"|doubleclick|canva\.|zoom\.us|forms\.gle|docs\.google|wikipedia|threads\.net|bsky\.|discord)",
    re.IGNORECASE,
)


@dataclass
class Temuan:
    nama: str
    tautan: list[str]  # calon laman resmi, yang paling meyakinkan lebih dulu
    judul: str = ""  # judul artikel apa adanya, sering menyebut negara tujuannya
    petunjuk: Petunjuk = field(default_factory=Petunjuk)


def nama_program(judul: str) -> str:
    nama = judul
    for _ in range(3):
        nama = _EKOR.sub("", _NAMA_TAMBAHAN.sub("", nama)).strip(" -–|:,")
    if (m := re.search(r"\s+(in|at) (the )?[A-Z][\w ]{2,20}$", nama)) and negara_di_nama(m.group(0)):
        nama = nama[: m.start()]
    return rapikan_nama(nama) or judul


def penyelenggara_dari(nama: str, mentah: str | None) -> str | None:
    """Penyelenggara dari baris keterangan artikel; bila isinya tanggal atau kosong, dari "... at Nama Universitas"."""
    calon = re.split(r" \| |;", mentah or "")[0][:150].strip(" .")
    if not calon or urai.tanggal_pada(calon) or re.search(r"accepted|year-round|deadline", calon, re.IGNORECASE):
        m = re.search(r"\bat (?:the )?([A-Z].{4,100})$", nama)
        calon = re.split(r"\s+(?:20\d\d|[–—-])", m.group(1))[0] if m else ""
    return rapikan_penyelenggara(calon) or None


def _keterangan(blok: list[urai.Blok]) -> dict[str, str]:
    """Baris "Kunci: nilai" pada artikel, atau judul pendek diikuti nilainya."""
    hasil: dict[str, str] = {}
    for i, b in enumerate(blok):
        kunci, _, nilai = b.teks.partition(":")
        if not nilai.strip() and b.jenis == "judul" and i + 1 < len(blok):
            nilai = blok[i + 1].teks
        if len(kunci) > 45 or not nilai.strip():
            continue
        for nama, pola in _KUNCI.items():
            if pola.match(kunci.strip()):
                hasil[nama] = f"{hasil[nama]} | {nilai.strip()}" if nama in hasil else nilai.strip()
    return hasil


def tautan_resmi(html: str, dasar: str, nama: str) -> list[str]:
    """Tautan keluar yang paling mungkin laman programnya: teksnya mengajak ke laman resmi dan alamatnya menyebut program."""
    kata = kata_pembeda(nama)
    sendiri = urlparse(dasar).netloc.removeprefix("www.")
    nilai: dict[str, int] = {}
    for m in re.finditer(r"""(?is)<a\b[^>]*?href=["']([^"'#]+)[^"']*["'][^>]*>(.*?)</a>""", html):
        url = urljoin(dasar, unescape(m.group(1)).strip())
        p = urlparse(url)
        if tujuan := parse_qs(p.query).get("url") or parse_qs(p.query).get("u"):  # tautan lewat laman perantara portal
            url = tujuan[0]
            p = urlparse(url)
        host = p.netloc.removeprefix("www.")
        if (
            p.scheme not in ("http", "https")
            or host == sendiri
            or portal(url)
            or _media_sosial(url)
            or _BUKAN_RESMI.search(host)
        ):
            continue
        teks = urai.rapi(re.sub(r"<[^>]+>", " ", m.group(2)))
        skor = (
            2 * bool(_TEKS_RESMI.search(teks))
            + 2 * bool(re.search(r"official|resmi", teks, re.IGNORECASE))
            + 2 * (not beranda(url))
        )
        skor += 2 * sum(k in url.lower() for k in kata) + bool(
            re.search(r"scholar|fellow|beasiswa|grant|award|bursar|stipend", url, re.IGNORECASE)
        )
        bersih = re.sub(r"([?&])utm_[^&]+", r"\1", url).rstrip("?&")
        nilai[bersih] = max(nilai.get(bersih, 0), skor)
    return [u for u, s in sorted(nilai.items(), key=lambda x: -x[1]) if s >= 3][:3]


def baca_artikel(html: str, url: str) -> Temuan | None:
    """Petunjuk dari satu artikel portal, atau None bila bukan artikel satu beasiswa atau tanpa tautan resmi."""
    judul_laman, blok = urai.pecah(html)
    h1 = next((b.teks for b in blok if b.jenis == "judul" and b.tingkat == 1), judul_laman.split(" | ")[0])
    if _DAFTAR_ARTIKEL.search(h1):
        return None
    nama = nama_program(h1)
    if not re.search(r"beasiswa|scholar|fellow|bursar|stipend|grant|award", nama, re.IGNORECASE) or len(nama) > 200:
        return None
    if not (tautan := tautan_resmi(html, url, nama)):
        return None
    k = _keterangan(blok)
    penyelenggara = penyelenggara_dari(nama, k.get("penyelenggara"))
    return Temuan(
        nama,
        tautan,
        h1,
        Petunjuk(
            penyelenggara=penyelenggara,
            jenjang=jenjang_dari_nama(k.get("jenjang", "")),
            terbuka_wni=bool(TERMASUK_WNI.search(k.get("sasaran", ""))),
            tenggat={d for d, _ in urai.tanggal_pada(k.get("tenggat", ""))},
        ),
    )


def laman_program(nama: str, dokumen: laman.Dokumen) -> bool:
    """Laman resmi memang membahas program ini: sebagian besar kata pembeda namanya ada di judul atau awal isinya. Menu situs
    tidak ikut dihitung karena sering mendahului isi."""
    if not dokumen.html:
        return isi_memuat_program(nama, dokumen.teks)
    judul, blok = urai.pecah(dokumen.html)
    kepala = [judul, *(b.teks for b in blok if b.jenis == "judul" and b.tingkat <= 2)][:6]
    return isi_memuat_program(nama, " ".join(kepala)) or isi_memuat_program(nama, " ".join(b.teks for b in blok))


def masih_buka(t: Temuan, hari_ini: date) -> bool:
    """Tenggat yang disebut portal belum lewat, atau tidak disebut sama sekali."""
    return not t.petunjuk.tenggat or max(t.petunjuk.tenggat) >= hari_ini + timedelta(days=3)
