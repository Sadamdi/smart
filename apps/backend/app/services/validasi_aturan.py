"""Memvalidasi laman beasiswa tanpa AI, untuk kasus yang tidak meragukan.

Hasilnya berbentuk sama dengan jawaban AI sehingga pemeriksaan sesudahnya (tautan, kewarganegaraan, program ganda, tenggat)
tetap satu jalur. Bila satu saja syarat di bawah tidak terpenuhi, hasilnya None dan laman itu dibaca AI. Salah menerbitkan
lebih merugikan daripada satu panggilan AI, jadi aturannya sengaja ketat."""

import re
from dataclasses import dataclass, field
from datetime import date
from html import unescape

from app.models import Beasiswa
from app.rekomendasi.penyelenggara import portal, tebak_negara
from app.rekomendasi.sasaran import TERMASUK_WNI, nama_generik
from app.rekomendasi.tautan import kata_pembeda
from app.services import laman, urai
from app.services.perawatan import jenjang_dari_nama

_BEASISWA = re.compile(r"beasiswa|scholarship|fellowship|bursary|studentship|stipend|bourse", re.IGNORECASE)
_DAFTAR = re.compile(
    r"^\W*\d+ ?%|\btop \d+|\bbest\b|\blist of\b|\bdaftar beasiswa\b|\d+\+? (scholarships|beasiswa)|\blinks?\b"
    r"|\bscholarships and\b|\bnews\b|\bfaq\b|scholarships$|\bkumpulan\b|\bopportunities\b",
    re.IGNORECASE,
)
_LEMBAGA = re.compile(
    r"(?i:universi|universitas|institut|college|school|foundation|yayasan|stiftung|ministry|kementerian|embassy|kedutaan|council"
    r"|academy|akademi|politeknik|polytechnic|cent(er|re)|society|association)|\b[A-Z]{2,6}\b"
)
_INDONESIA = re.compile(r"\bindonesia", re.IGNORECASE)
_SEMUA = re.compile(r"\ball ([\w/-]+ )?(countries|nationalities)|semua negara", re.IGNORECASE)
_WARGA = re.compile(
    r"\bcitizen|\bnational(s|ity|ities)?\b|warga negara|\bresidents? (of|in)\b"
    r"|passport holder|\bdomicil|\bdomisili|\bpenduduk\b|\bputra daerah\b",
    re.IGNORECASE,
)


@dataclass
class Petunjuk:
    """Keterangan dari sumber kedua (portal informasi) tentang program yang sama. Hanya menguatkan, tidak menggantikan laman
    resmi: tenggatnya dipakai bila tanggal itu juga tertulis di laman resmi."""

    penyelenggara: str | None = None
    jenjang: list[str] | None = None
    terbuka_wni: bool = False
    tenggat: set[date] = field(default_factory=set)


def nama_situs(html: str, judul: str) -> str | None:
    """Nama lembaga pemilik situs: og:site_name, atau bagian akhir judul laman ("... | University of Bath")."""
    m = re.search(
        r"""<meta[^>]+property=["']og:site_name["'][^>]*?content=["']([^"']{3,80})["']""", html, re.IGNORECASE
    ) or re.search(r"""<meta[^>]+content=["']([^"']{3,80})["'][^>]*?property=["']og:site_name["']""", html, re.IGNORECASE)
    calon = [unescape(m.group(1))] if m else []
    ruas = re.split(r"\s+[|–—-]\s+", judul)
    if len(ruas) > 1:
        calon.append(ruas[-1])
    for c in map(urai.rapi, calon):
        if 3 <= len(c) <= 70 and _LEMBAGA.search(c) and not _BEASISWA.search(c):
            return c
    return None


# program untuk kelompok khusus atau negara dalam daftar terpisah: perlu dibaca AI
_KHUSUS = re.compile(
    r"asylum|refugee|forced migrant|displaced|pengungsi|indigenous"
    r"|(selected|following|listed|eligible|specified) [\w /-]{0,30}countr"
    r"|countr(y|ies) list|list of [\w ]{0,20}countries|see (the )?(country )?list|immigration status",
    re.IGNORECASE,
)


# syarat satu negara yang kerap berdampingan dengan kata "international" pada kalimat yang sama
_SATU_NEGARA = re.compile(
    r"\bbe an? (?!international|overseas|non)[\w ]{3,25} (national|citizen)\b"
    r"|\bclass(ed|ified) as an? (uk|home|domestic|eu)\b"
    r"|permanently resid|\b(uk|home|domestic) students? (only|for tuition)|\buk (\(home\) )?student",
    re.IGNORECASE,
)


def _terbuka_wni(b: Beasiswa, hasil: dict, petunjuk: Petunjuk | None = None) -> bool:
    """Laman menyatakan terbuka untuk WNI, atau penyelenggaranya Indonesia, dan tidak ada pembatasan lain."""
    syarat = [f"{x['judul']} {x['teks']}" for x in hasil.get("syarat", [])]
    if any(_WARGA.search(t) and not TERMASUK_WNI.search(t) for t in syarat):
        return False
    if any(_SATU_NEGARA.search(t) and not _INDONESIA.search(t) for t in syarat):
        return False
    if any(_KHUSUS.search(t) and not _INDONESIA.search(t) and not _SEMUA.search(t) for t in syarat):
        return False
    if tebak_negara(b.nama, b.penyelenggara, b.tautan_resmi, b.negara) == "Indonesia":
        return True
    return bool(petunjuk and petunjuk.terbuka_wni) or any(TERMASUK_WNI.search(t) for t in [b.nama, *syarat])


def baca(b: Beasiswa, dokumen: laman.Dokumen, hari_ini: date, petunjuk: Petunjuk | None = None) -> dict | None:
    """Data beasiswa bila lamannya jelas, atau None bila perlu dibaca AI."""
    if not dokumen.html or nama_generik(b.nama) or _DAFTAR.search(b.nama):
        return None
    judul, blok = urai.pecah(dokumen.html)
    penyelenggara = b.penyelenggara or (petunjuk and petunjuk.penyelenggara)
    if not penyelenggara and not portal(b.tautan_resmi):
        penyelenggara = nama_situs(dokumen.html, judul)
    if not penyelenggara:
        return None
    hasil = urai.urai(blok, hari_ini)
    h1 = [x.teks for x in blok if x.jenis == "judul" and x.tingkat == 1]
    kepala = " ".join([judul, *h1[:2]]).lower()
    kata = kata_pembeda(b.nama)
    if not urai.cukup(hasil) or not hasil.get("syarat") or not _BEASISWA.search(kepala):
        return None
    if not kata or sum(k in kepala for k in kata) < min(2, len(kata)):
        return None
    jenjang = b.jenjang or jenjang_dari_nama(b.nama) or jenjang_dari_nama(kepala) or (petunjuk and petunjuk.jenjang)
    if not jenjang or not _terbuka_wni(b, hasil, petunjuk):
        return None
    tenggat = hasil.get("_tenggat") or hasil.get("_lewat")
    mendatang = {d for x in blok for d, _ in urai.tanggal_pada(x.teks) if d >= hari_ini}
    if petunjuk and tenggat is None and len(sama := petunjuk.tenggat & mendatang) == 1:
        tenggat = sama.pop()  # dua sumber menyebut tanggal yang sama
    if tenggat is None and any(d >= hari_ini for x in hasil.get("jadwal", []) for d, _ in urai.tanggal_pada(x["teks"])):
        return None  # ada tanggal mendatang tetapi batasnya meragukan
    return {
        "ini_beasiswa": True,
        "penyelenggara": penyelenggara,
        "manfaat": ". ".join(x.rstrip(".") for x in hasil.get("manfaat", [])[:4]) or None,
        "jenjang": jenjang,
        "berkas": [x for x in hasil.get("berkas", []) if len(x) <= 120],
        "terbuka_untuk_wni": True,
        "_syarat": hasil.get("_terukur", []),
        "_tenggat": tenggat,
    }
