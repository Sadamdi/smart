"""Ringkasan publikasi dosen dari OpenAlex, katalog karya ilmiah terbuka (https://openalex.org).

Jalur ini dipilih karena datanya terbuka dan boleh dipakai ulang. Scopus hanya dapat dibaca dengan kunci API dan langganan
institusi, sedangkan Google Scholar dan SINTA tidak menyediakan API publik, jadi tautan ketiganya hanya disimpan.

Penulis dicari dengan ID OpenAlex atau ORCID yang diisi dosen sendiri. Ringkasan dipakai lapis kemiripan (topik, kata kunci,
judul karya, negara mitra) dan syarat deskriptif yang menyebut publikasi.
"""

from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from app.core.config import Settings, get_settings
from app.core.errors import NotFound, UpstreamUnavailable, ValidationFailed
from app.models import ProfilDosen

JEDA_SEGAR = timedelta(minutes=10)
MAKS_KARYA = 50
MAKS_TOPIK = 8
MAKS_TERBARU = 5

# Nama negara untuk kode ISO yang paling sering muncul pada kolaborasi dosen Indonesia. Kode lain ditampilkan apa adanya.
NAMA_NEGARA = {
    "ID": "Indonesia", "MY": "Malaysia", "SG": "Singapura", "TH": "Thailand", "PH": "Filipina", "VN": "Vietnam",
    "BN": "Brunei Darussalam", "JP": "Jepang", "KR": "Korea Selatan", "CN": "Tiongkok", "TW": "Taiwan",
    "HK": "Hong Kong", "IN": "India", "PK": "Pakistan", "BD": "Bangladesh", "SA": "Arab Saudi",
    "AE": "Uni Emirat Arab", "QA": "Qatar", "EG": "Mesir", "TR": "Turki", "IR": "Iran", "IQ": "Irak", "JO": "Yordania",
    "MA": "Maroko", "AU": "Australia", "NZ": "Selandia Baru", "GB": "Inggris", "NL": "Belanda", "DE": "Jerman",
    "FR": "Prancis", "IT": "Italia", "ES": "Spanyol", "SE": "Swedia", "NO": "Norwegia", "DK": "Denmark",
    "FI": "Finlandia", "BE": "Belgia", "CH": "Swiss", "AT": "Austria", "PL": "Polandia", "HU": "Hongaria",
    "CZ": "Ceko", "PT": "Portugal", "IE": "Irlandia", "RU": "Rusia", "US": "Amerika Serikat", "CA": "Kanada",
    "BR": "Brasil", "MX": "Meksiko", "ZA": "Afrika Selatan", "NG": "Nigeria",
}  # fmt: skip


def _klien_get(settings: Settings, jalur: str, params: dict[str, Any]) -> httpx.Response:
    p = dict(params)
    if settings.openalex_api_key:
        p["api_key"] = settings.openalex_api_key
    return httpx.get(
        f"{settings.openalex_base_url.rstrip('/')}{jalur}",
        params=p,
        timeout=15.0,
        headers={"User-Agent": "SMART-Beasiswa/1.0"},
    )


def _ambil_json(settings: Settings, jalur: str, params: dict[str, Any] | None = None) -> dict | None:
    """JSON dari OpenAlex, None bila 404. Galat jaringan dan 5xx menjadi UpstreamUnavailable."""
    try:
        r = _klien_get(settings, jalur, params or {})
    except httpx.HTTPError as exc:
        raise UpstreamUnavailable("OpenAlex sedang tidak dapat dihubungi. Coba lagi nanti.") from exc
    if r.status_code == 404:
        return None
    if r.status_code == 429:
        raise UpstreamUnavailable("Kuota harian OpenAlex habis. Coba lagi besok.")
    if r.status_code >= 400:
        raise UpstreamUnavailable("OpenAlex menolak permintaan. Coba lagi nanti.")
    try:
        return r.json()
    except ValueError as exc:
        raise UpstreamUnavailable("Jawaban OpenAlex tidak terbaca.") from exc


def _id_pendek(teks: str | None) -> str | None:
    if not teks:
        return None
    return teks.rstrip("/").rsplit("/", 1)[-1]


def _nama(obj: Any) -> str | None:
    return obj.get("display_name") if isinstance(obj, dict) else None


def ringkas(penulis: dict, karya: list[dict]) -> dict:
    """Ringkasan yang disimpan di profil_dosen.publikasi. Murni, tanpa jaringan, agar mudah diuji."""
    id_penulis = penulis.get("id")
    stat = penulis.get("summary_stats") or {}
    topik = []
    for t in (penulis.get("topics") or [])[:MAKS_TOPIK]:
        if _nama(t):
            topik.append({"nama": _nama(t), "bidang": _nama(t.get("field")), "subbidang": _nama(t.get("subfield"))})
    afiliasi = [
        {"nama": _nama(i), "negara": NAMA_NEGARA.get(i.get("country_code") or "", i.get("country_code"))}
        for i in (penulis.get("last_known_institutions") or [])
        if _nama(i)
    ]
    negara: Counter[str] = Counter()
    bahasa: Counter[str] = Counter()
    kata_kunci: Counter[str] = Counter()
    internasional = 0
    terbaru = []
    # karya terbaru lebih dulu, apa pun urutan dari sumber
    for w in sorted(karya, key=lambda w: w.get("publication_year") or 0, reverse=True):
        if w.get("language"):
            bahasa[str(w["language"])] += 1
        for k in w.get("keywords") or []:
            if _nama(k):
                kata_kunci[_nama(k)] += 1
        kode_karya: set[str] = set()
        for a in w.get("authorships") or []:
            if _id_pendek((a.get("author") or {}).get("id")) == _id_pendek(id_penulis):
                continue
            kode = set(a.get("countries") or [])
            kode |= {i.get("country_code") for i in a.get("institutions") or [] if i.get("country_code")}
            kode_karya |= {c for c in kode if c}
        luar = {c for c in kode_karya if c != "ID"}
        if luar:
            internasional += 1
        negara.update(luar)
        if len(terbaru) < MAKS_TERBARU and (w.get("display_name") or w.get("title")):
            terbaru.append(
                {
                    "judul": w.get("display_name") or w.get("title"),
                    "tahun": w.get("publication_year"),
                    "sitasi": w.get("cited_by_count") or 0,
                }
            )
    return {
        "sumber": "OpenAlex",
        "openalex_id": _id_pendek(id_penulis),
        "nama": penulis.get("display_name"),
        "jumlah_karya": penulis.get("works_count") or 0,
        "jumlah_sitasi": penulis.get("cited_by_count") or 0,
        "h_index": stat.get("h_index"),
        "i10_index": stat.get("i10_index"),
        "topik": topik,
        "kata_kunci": [k for k, _ in kata_kunci.most_common(10)],
        "afiliasi_terakhir": afiliasi,
        "negara_mitra": [NAMA_NEGARA.get(k, k) for k, _ in negara.most_common(8)],
        "karya_kolaborasi_internasional": internasional,
        "karya_dibaca": len(karya),
        "bahasa": dict(bahasa.most_common(5)),
        "karya_terbaru": terbaru,
    }


def ambil_ringkasan(profil: ProfilDosen, settings: Settings | None = None) -> dict:
    """Mencari penulis di OpenAlex (ID OpenAlex lebih dulu, lalu ORCID) dan meringkas karya terbarunya."""
    settings = settings or get_settings()
    if profil.openalex_id:
        penulis = _ambil_json(settings, f"/authors/{profil.openalex_id}")
    elif profil.orcid:
        penulis = _ambil_json(settings, f"/authors/orcid:{profil.orcid}")
    else:
        raise ValidationFailed("Isi ORCID atau ID OpenAlex di profil akademik lebih dulu.")
    if not penulis or not penulis.get("id"):
        raise NotFound("Profil penulis tidak ditemukan di OpenAlex. Periksa ORCID atau ID OpenAlex Anda.")
    params = {
        "filter": f"author.id:{_id_pendek(penulis['id'])}",
        "per_page": MAKS_KARYA,
        "sort": "publication_year:desc",
    }
    try:
        data = _ambil_json(settings, "/works", params)
    except UpstreamUnavailable:
        # urutan tahun hanya pelengkap; bila ditolak, ambil tanpa urutan karena ringkas() mengurutkan sendiri
        params.pop("sort")
        data = _ambil_json(settings, "/works", params)
    return ringkas(penulis, (data or {}).get("results") or [])


def perlu_segar(profil: ProfilDosen, sekarang: datetime | None = None) -> bool:
    """Pengambilan ulang dibatasi sekali per 10 menit per dosen agar kuota OpenAlex tidak habis."""
    if profil.publikasi is None or profil.publikasi_diperbarui is None:
        return True
    return (sekarang or datetime.now(UTC)) - profil.publikasi_diperbarui >= JEDA_SEGAR


def teks_publikasi(publikasi: dict | None) -> str:
    """Kata kunci publikasi untuk lapis kemiripan rekomendasi."""
    if not publikasi:
        return ""
    bagian: list[str] = []
    for t in publikasi.get("topik") or []:
        bagian += [str(t.get("nama") or ""), str(t.get("subbidang") or ""), str(t.get("bidang") or "")]
    bagian += [str(k) for k in publikasi.get("kata_kunci") or []]
    bagian += [str(k.get("judul") or "") for k in publikasi.get("karya_terbaru") or []]
    bagian += [str(n) for n in publikasi.get("negara_mitra") or []]
    return " ".join(x for x in bagian if x).strip()
