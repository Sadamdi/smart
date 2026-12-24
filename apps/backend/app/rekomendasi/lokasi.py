"""Provinsi kantor penyelenggara beasiswa dalam negeri, untuk titik pada bola dunia di Jelajah.

Dihitung dari data yang sudah ada (nama, penyelenggara, tautan), bukan disimpan, jadi ikut berubah saat admin memperbaiki
penyelenggaranya. Provinsi ini letak kantor, bukan syarat domisili. Bila tidak ada bukti yang jelas hasilnya None dan
beasiswanya tetap tampil di daftar tanpa titik."""

import re
from functools import lru_cache
from urllib.parse import urlparse

from app.rekomendasi.penyelenggara import portal
from app.rekomendasi.wilayah import _KOTA_PROVINSI, _KUNCI_PROVINSI

JAKARTA = "DKI Jakarta"

# Kampus, yayasan, dan perusahaan yang kantornya tidak terbaca dari namanya.
_LEMBAGA: tuple[tuple[str, str], ...] = (
    (
        r"\bITB\b|institut teknologi bandung|\bUPI\b|telkom university|universitas telkom|padjadjaran|\bunpad\b|\bITSB\b",
        "Jawa Barat",
    ),
    (r"\bIPB\b|institut pertanian bogor", "Jawa Barat"),
    (r"\bUGM\b|gadjah mada|\bUNY\b|sunan kalijaga|islam indonesia\b|hoshizora", "DI Yogyakarta"),
    (
        r"\bITS\b|sepuluh nopember|airlangga|\bunair\b|brawijaya|\bUB\b|uin malang|maulana malik ibrahim|gudang garam",
        "Jawa Timur",
    ),
    (r"diponegoro|\bundip\b|\bunnes\b|sebelas maret|\bUNS\b|djarum", "Jawa Tengah"),
    (r"udayana|\bunud\b|runata", "Bali"),
    (r"hasanuddin|\bunhas\b", "Sulawesi Selatan"),
    (r"pohuwato", "Gorontalo"),
    (r"jembrana|gianyar|badung", "Bali"),
    (r"kota batu\b|bojonegoro", "Jawa Timur"),
    (r"gratispol|kaltim", "Kalimantan Timur"),
    (r"tanjung puting", "Kalimantan Tengah"),
    (r"syarif hidayatullah|uin jakarta", "Banten"),
    (r"universitas indonesia|\bUI\b", "Jawa Barat"),
    (
        r"kementerian|kemen(ag|kes|dik|dag|ko|pora|terian)|\bkominfo\b|\bLPDP\b|pemerintah r(epublik|i)\b|bank indonesia"
        r"|\bgenbi\b|bank mandiri"
        r"|bank mega|bank syariah indonesia|\bBSI\b|\bBRI\b|brilian|\bBAZNAS\b|\bBPDP(KS)?\b|\bastra\b|\btanoto\b|pertamina"
        r"|\bPLN\b|telkomsel|\bgrab\b|adaro|erlangga|sinar mas|lautan luas|sampoerna|star energy|khouw kalbe|benihbaik"
        r"|kip kuliah"
        r"|\bISRSF\b|karya salemba empat|\bKSE\b|baktinusa|medcom|dicoding|\bIAKI\b|nahdlatul ulama|satu beasiswa indonesia",
        JAKARTA,
    ),
)
_POLA = tuple((re.compile(p, re.IGNORECASE), v) for p, v in _LEMBAGA)
_DOMAIN = (
    ("itb.ac.id", "Jawa Barat"), ("ipb.ac.id", "Jawa Barat"), ("telkomuniversity.ac.id", "Jawa Barat"),
    ("ui.ac.id", "Jawa Barat"),
    ("ugm.ac.id", "DI Yogyakarta"), ("ub.ac.id", "Jawa Timur"), ("uin-malang.ac.id", "Jawa Timur"),
    ("its.ac.id", "Jawa Timur"),
    ("unhas.ac.id", "Sulawesi Selatan"), ("uinjkt.ac.id", "Banten"), ("kaltimprov.go.id", "Kalimantan Timur"),
    ("batukota.go.id", "Jawa Timur"), ("hoshizora.org", "DI Yogyakarta"), ("nuscholarship.or.id", JAKARTA),
)  # fmt: skip
# nama yang juga kata umum atau bagian nama lain tidak dipakai mencari di kalimat
_AMBIGU = {
    "metro",
    "batu",
    "bima",
    "solo",
    "tegal",
    "papua",
    "kalimantan",
    "sulawesi",
    "sumatera",
    "jawa",
    "id",
    "ntt",
    "ntb",
}
_TEMPAT = {k: v for k, v in {**_KOTA_PROVINSI, **_KUNCI_PROVINSI}.items() if len(k) > 3 and k not in _AMBIGU}
_CARI_TEMPAT = re.compile(r"\b(" + "|".join(re.escape(k) for k in sorted(_TEMPAT, key=len, reverse=True)) + r")\b")


def _tempat(teks: str) -> str | None:
    m = _CARI_TEMPAT.search(teks.lower())
    return _TEMPAT[m.group(1)] if m else None


def _lembaga(teks: str) -> str | None:
    return next((v for pola, v in _POLA if pola.search(teks)), None)


@lru_cache(maxsize=4096)
def provinsi_penyelenggara(nama: str, penyelenggara: str | None, tautan: str | None) -> str | None:
    """Urutan bukti: penyelenggara tertulis (nama daerah, lalu lembaga yang dikenal), domain resmi, lalu nama program."""
    p = penyelenggara or ""
    if p and (hasil := _tempat(p) or _lembaga(p)):
        return hasil
    host = (urlparse(tautan or "").hostname or "").lower()
    if host and not portal(tautan):
        for domain, provinsi in _DOMAIN:
            if host == domain or host.endswith("." + domain):
                return provinsi
        if host.endswith(".go.id"):
            depan = re.sub(r"(kota|kab|prov)$", "", host.split(".")[-3])
            if depan in _TEMPAT:
                return _TEMPAT[depan]
    return _lembaga(nama) or _tempat(nama)
