"""Skema profil dosen. Nomor identitas boleh NIDN (10 digit) atau NUPTK (16 digit)."""

import re
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from urllib.parse import urlparse

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints, model_validator

from app.rekomendasi.wilayah import negara_kanonik

PANJANG_IDENTITAS = {"nidn": 10, "nuptk": 16}
_ORCID = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")

TeksPendek = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Minat = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
StatusKepegawaian = Literal["tetap_pns", "tetap_non_pns", "pppk", "tidak_tetap"]
TujuanStudi = Literal["dalam_negeri", "luar_negeri", "keduanya"]
MAKS_NEGARA_TUJUAN = 5
_OPENALEX = re.compile(r"^(?:https?://(?:api\.)?openalex\.org/(?:authors/)?)?(A\d{4,12})/?$", re.IGNORECASE)
# Host yang sah untuk setiap tautan profil riset. Tautan lain ditolak agar tidak dipakai menyimpan alamat sembarang.
HOST_TAUTAN = {
    "tautan_scopus": ("scopus.com",),
    "tautan_scholar": ("scholar.google.com", "scholar.google.co.id"),
    "tautan_sinta": ("sinta.kemdiktisaintek.go.id", "sinta.kemdikbud.go.id"),
}
LABEL_TAUTAN = {"tautan_scopus": "Scopus", "tautan_scholar": "Google Scholar", "tautan_sinta": "SINTA"}


_PENDIDIKAN = (
    ("S3", r"s-?3|strata (?:3|tiga)|doktor|doctor(?:al|ate)?|ph\.?d"),
    ("S2", r"s-?2|strata (?:2|dua)|magister|master|pascasarjana"),
    ("S1", r"s-?1|strata (?:1|satu)|sarjana|bachelor"),
)
_JABATAN = (
    ("Profesor", r"profesor|professor|guru besar"),
    ("Lektor Kepala", r"lektor kepala"),
    ("Lektor", r"lektor"),
    ("Asisten Ahli", r"asisten ahli"),
    ("Tenaga Pengajar", r"tenaga pengajar"),
)


def _baku(teks: object, daftar: tuple[tuple[str, str], ...]) -> str | None:
    rapi = " ".join(teks.lower().split()) if isinstance(teks, str) else ""
    return next((nilai for nilai, pola in daftar if re.search(rf"\b(?:{pola})\b", rapi)), None)


def pendidikan_baku(teks: object) -> str | None:
    """S1, S2, atau S3 dari tulisan bebas di dokumen, misalnya "S2 Informatika" atau "Magister Komputer"."""
    return _baku(teks, _PENDIDIKAN)


def jabatan_baku(teks: object) -> str | None:
    """Jabatan fungsional sesuai pilihan di formulir, misalnya "Lektor Kepala (IV/a)" menjadi "Lektor Kepala"."""
    return _baku(teks, _JABATAN)


def openalex_baku(teks: str | None) -> str | None:
    """ID penulis OpenAlex dalam bentuk A123 dari ID atau tautan openalex.org, None bila tidak sah."""
    m = _OPENALEX.match((teks or "").strip())
    return m.group(1).upper() if m else None


def tautan_sah(kolom: str, url: str) -> bool:
    u = urlparse(url.strip())
    host = (u.hostname or "").lower()
    return u.scheme == "https" and any(host == h or host.endswith("." + h) for h in HOST_TAUTAN[kolom])


def orcid_sah(orcid: str) -> bool:
    """Format 0000-0000-0000-000X dengan digit pemeriksa ISO 7064 MOD 11-2."""
    if not _ORCID.match(orcid):
        return False
    angka = orcid.replace("-", "")
    total = 0
    for c in angka[:-1]:
        total = (total + int(c)) * 2
    sisa = (12 - total % 11) % 11
    pemeriksa = "X" if sisa == 10 else str(sisa)
    return angka[-1] == pemeriksa


class ProfilDosenIn(BaseModel):
    jenis_identitas: Literal["nidn", "nuptk"]
    nomor_identitas: Annotated[str, StringConstraints(strip_whitespace=True)]
    jabatan_fungsional: TeksPendek | None = None
    pendidikan_terakhir: TeksPendek | None = None
    bidang_ilmu: TeksPendek | None = None
    minat_riset: list[Minat] | None = None
    jenjang_target: Literal["S2", "S3", "pascadoktoral"] | None = None
    orcid: Annotated[str, StringConstraints(strip_whitespace=True, to_upper=True)] | None = None
    tanggal_lahir: date | None = None
    status_kepegawaian: StatusKepegawaian | None = None
    jenis_kampus: Literal["negeri", "swasta"] | None = None
    ipk_terakhir: Annotated[Decimal, Field(ge=0, le=4, max_digits=3, decimal_places=2)] | None = None
    skor_bahasa: dict[str, str | int | float] | None = None
    tujuan_studi: TujuanStudi | None = None
    negara_tujuan: list[TeksPendek] | None = None
    tahun_mulai_mengabdi: Annotated[int, Field(ge=1950, le=2100)] | None = None
    openalex_id: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None = None
    tautan_scopus: Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)] | None = None
    tautan_scholar: Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)] | None = None
    tautan_sinta: Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)] | None = None

    @model_validator(mode="after")
    def _periksa(self) -> "ProfilDosenIn":
        nomor = self.nomor_identitas.replace(" ", "")
        panjang = PANJANG_IDENTITAS[self.jenis_identitas]
        if not nomor.isdigit() or len(nomor) != panjang:
            raise ValueError(f"{self.jenis_identitas.upper()} harus terdiri dari {panjang} digit angka")
        self.nomor_identitas = nomor
        if self.minat_riset is not None:
            if len(self.minat_riset) > 10:
                raise ValueError("Minat riset paling banyak 10 butir")
            # buang butir ganda tanpa mengubah urutan
            self.minat_riset = list(dict.fromkeys(self.minat_riset))
        if self.orcid:
            if not orcid_sah(self.orcid):
                raise ValueError("ORCID tidak sah. Gunakan format 0000-0000-0000-000X")
        else:
            self.orcid = None
        hari_ini = date.today()
        if self.tanggal_lahir is not None and not (date(1930, 1, 1) <= self.tanggal_lahir <= hari_ini):
            raise ValueError("Tanggal lahir tidak masuk akal")
        if self.tahun_mulai_mengabdi is not None and self.tahun_mulai_mengabdi > hari_ini.year:
            raise ValueError("Tahun mulai mengabdi tidak boleh melewati tahun ini")
        if self.negara_tujuan is not None:
            if len(self.negara_tujuan) > MAKS_NEGARA_TUJUAN:
                raise ValueError(f"Negara tujuan paling banyak {MAKS_NEGARA_TUJUAN}")
            baku: list[str] = []
            for n in self.negara_tujuan:
                k = negara_kanonik(n)
                if k is None:
                    raise ValueError(f"Negara tujuan {n} tidak dikenal, pilih dari daftar negara")
                if k not in baku:
                    baku.append(k)
            self.negara_tujuan = baku or None
        if self.openalex_id:
            baku = openalex_baku(self.openalex_id)
            if baku is None:
                raise ValueError("ID OpenAlex tidak sah. Gunakan bentuk A1234567890 atau tautan openalex.org/authors/...")
            self.openalex_id = baku
        else:
            self.openalex_id = None
        for kolom in HOST_TAUTAN:
            nilai = getattr(self, kolom)
            if not nilai:
                setattr(self, kolom, None)
            elif not tautan_sah(kolom, nilai):
                raise ValueError(f"Tautan {LABEL_TAUTAN[kolom]} harus alamat https di situs {LABEL_TAUTAN[kolom]}")
        if self.skor_bahasa is not None:
            self.skor_bahasa = {str(k).strip().lower(): v for k, v in self.skor_bahasa.items() if str(k).strip()} or None
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "jenis_identitas": "nidn",
                "nomor_identitas": "0012345678",
                "bidang_ilmu": "Informatika",
                "minat_riset": ["pemrosesan bahasa alami", "sistem rekomendasi"],
                "jenjang_target": "S3",
                "tanggal_lahir": "1990-05-17",
                "status_kepegawaian": "tetap_non_pns",
                "jenis_kampus": "negeri",
                "ipk_terakhir": "3.70",
                "skor_bahasa": {"toefl": 550},
                "tujuan_studi": "luar_negeri",
                "negara_tujuan": ["Jepang"],
                "tahun_mulai_mengabdi": 2018,
            }
        }
    )


class ProfilDosenOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    jenis_identitas: str
    nomor_identitas: str
    # data lama bisa memuat tulisan bebas dari dokumen; formulir hanya mengenal nilai baku
    jabatan_fungsional: Annotated[str | None, BeforeValidator(jabatan_baku)] = None
    pendidikan_terakhir: Annotated[str | None, BeforeValidator(pendidikan_baku)] = None
    bidang_ilmu: str | None = None
    minat_riset: list[str] | None = None
    jenjang_target: str | None = None
    orcid: str | None = None
    asal: str
    tanggal_lahir: date | None = None
    status_kepegawaian: str | None = None
    jenis_kampus: str | None = None
    ipk_terakhir: Decimal | None = None
    skor_bahasa: dict | None = None
    tujuan_studi: str | None = None
    negara_tujuan: list[str] | None = None
    tahun_mulai_mengabdi: int | None = None
    openalex_id: str | None = None
    tautan_scopus: str | None = None
    tautan_scholar: str | None = None
    tautan_sinta: str | None = None
    publikasi: dict | None = None
    publikasi_diperbarui: datetime | None = None
