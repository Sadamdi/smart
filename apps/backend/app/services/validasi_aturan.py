"""Memvalidasi laman beasiswa tanpa AI, untuk kasus yang tidak meragukan.

Hasilnya berbentuk sama dengan jawaban AI sehingga pemeriksaan sesudahnya (tautan, kewarganegaraan, program ganda, tenggat)
tetap satu jalur. Bila satu saja syarat di bawah tidak terpenuhi, hasilnya None dan laman itu dibaca AI. Salah menerbitkan
lebih merugikan daripada satu panggilan AI, jadi aturannya sengaja ketat."""

import re
from datetime import date

from app.models import Beasiswa
from app.rekomendasi.penyelenggara import tebak_negara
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
_WARGA = re.compile(
    r"\bcitizen|\bnational(s|ity|ities)?\b|warga negara|\bresidents? (of|in)\b"
    r"|passport holder|\bdomicil|\bdomisili|\bpenduduk\b|\bputra daerah\b",
    re.IGNORECASE,
)


def _terbuka_wni(b: Beasiswa, hasil: dict) -> bool:
    """Laman menyatakan terbuka untuk WNI, atau penyelenggaranya Indonesia, dan tidak ada pembatasan lain."""
    syarat = [f"{x['judul']} {x['teks']}" for x in hasil.get("syarat", [])]
    if any(_WARGA.search(t) and not TERMASUK_WNI.search(t) for t in syarat):
        return False
    if tebak_negara(b.nama, b.penyelenggara, b.tautan_resmi, b.negara) == "Indonesia":
        return True
    return any(TERMASUK_WNI.search(t) for t in [b.nama, *syarat])


def baca(b: Beasiswa, dokumen: laman.Dokumen, hari_ini: date) -> dict | None:
    """Data beasiswa bila lamannya jelas, atau None bila perlu dibaca AI."""
    if not dokumen.html or not b.penyelenggara or nama_generik(b.nama) or _DAFTAR.search(b.nama):
        return None
    judul, blok = urai.pecah(dokumen.html)
    hasil = urai.urai(blok, hari_ini)
    h1 = [x.teks for x in blok if x.jenis == "judul" and x.tingkat == 1]
    kepala = " ".join([judul, *h1[:2]]).lower()
    kata = kata_pembeda(b.nama)
    if not urai.cukup(hasil) or not hasil.get("syarat") or not _BEASISWA.search(kepala):
        return None
    if not kata or sum(k in kepala for k in kata) < min(2, len(kata)):
        return None
    jenjang = b.jenjang or jenjang_dari_nama(b.nama) or jenjang_dari_nama(kepala)
    if not jenjang or not _terbuka_wni(b, hasil):
        return None
    tenggat = hasil.get("_tenggat") or hasil.get("_lewat")
    if tenggat is None and any(d >= hari_ini for x in hasil.get("jadwal", []) for d, _ in urai.tanggal_pada(x["teks"])):
        return None  # ada tanggal mendatang tetapi batasnya meragukan
    return {
        "ini_beasiswa": True,
        "manfaat": ". ".join(x.rstrip(".") for x in hasil.get("manfaat", [])[:4]) or None,
        "jenjang": jenjang,
        "berkas": [x for x in hasil.get("berkas", []) if len(x) <= 120],
        "terbuka_untuk_wni": True,
        "_syarat": hasil.get("_terukur", []),
        "_tenggat": tenggat,
    }
