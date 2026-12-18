"""Skema profil dosen. Nomor identitas boleh NIDN (10 digit) atau NUPTK (16 digit)."""

import re
import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

PANJANG_IDENTITAS = {"nidn": 10, "nuptk": 16}
_ORCID = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")

TeksPendek = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Minat = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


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
        return self

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "jenis_identitas": "nidn",
                "nomor_identitas": "0012345678",
                "bidang_ilmu": "Informatika",
                "minat_riset": ["pemrosesan bahasa alami", "sistem rekomendasi"],
                "jenjang_target": "S3",
            }
        }
    )


class ProfilDosenOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    jenis_identitas: str
    nomor_identitas: str
    jabatan_fungsional: str | None = None
    pendidikan_terakhir: str | None = None
    bidang_ilmu: str | None = None
    minat_riset: list[str] | None = None
    jenjang_target: str | None = None
    orcid: str | None = None
    asal: str
