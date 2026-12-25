"""Informasi beasiswa untuk pengunjung tanpa akun. Hanya membaca data terbit; tidak ada data pengguna di sini."""

import json
import uuid
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_beasiswa_repo
from app.db import get_session
from app.repositories.beasiswa import BeasiswaRepo, FilterBeasiswa
from app.schemas.beasiswa import (
    BeasiswaPublik,
    BeasiswaRingkas,
    BerkasWajibOut,
    NegaraOut,
    PersyaratanPublik,
    RincianBeasiswa,
    RingkasanPublik,
)
from app.schemas.common import Amplop, Meta
from app.schemas.portal import KontenPortal, LaporanPortal
from app.services import beasiswa as layanan
from app.services import laporan_portal
from app.services.kartu import luar_negeri
from app.services.rincian import publik as rincian_publik

router = APIRouter(prefix="/publik", tags=["publik"])

RepoDep = Annotated[BeasiswaRepo, Depends(get_beasiswa_repo)]
Jenjang = Annotated[str | None, Query(pattern="^(D3|D4|S1|S2|S3|pascadoktoral)$")]


def tembolok(respons: Response) -> None:
    """Isinya sama untuk semua pengunjung dan berubah paling cepat beberapa kali sehari."""
    respons.headers["Cache-Control"] = "public, max-age=60, s-maxage=300, stale-while-revalidate=600"


@router.get(
    "/beasiswa",
    summary="Daftar beasiswa terbit untuk pengunjung",
    response_model=Amplop[list[BeasiswaRingkas]],
    dependencies=[Depends(tembolok)],
)
def daftar(
    repo: RepoDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
    jenjang: Jenjang = None,
    negara: Annotated[str | None, Query(max_length=80)] = None,
    wilayah: Annotated[Literal["dalam", "luar"] | None, Query()] = None,
    kursor: Annotated[str | None, Query(max_length=200)] = None,
    batas: Annotated[int, Query(ge=1, le=50)] = 20,
) -> Amplop[list[BeasiswaRingkas]]:
    saring = FilterBeasiswa(q=q, jenjang=jenjang, negara=negara, wilayah=wilayah)
    halaman = layanan.daftar(repo, saring, kursor, batas, date.today())
    return Amplop(
        data=[BeasiswaRingkas.model_validate(b) for b in halaman.item], meta=Meta(kursor_berikut=halaman.kursor_berikut)
    )


@router.get(
    "/ringkasan",
    summary="Jumlah beasiswa terbit menurut negara",
    response_model=Amplop[RingkasanPublik],
    dependencies=[Depends(tembolok)],
)
def ringkasan(repo: RepoDep, jenjang: Jenjang = None) -> Amplop[RingkasanPublik]:
    hari_ini = date.today()
    negara = [NegaraOut(negara=n, jumlah=j, luar_negeri=luar_negeri(n)) for n, j in repo.per_negara(hari_ini, jenjang)]
    return Amplop(
        data=RingkasanPublik(
            jumlah=repo.jumlah(hari_ini, jenjang),
            segera_tutup=repo.jumlah(hari_ini, jenjang, hari_ini + timedelta(days=30)),
            negara=negara,
        )
    )


@router.get(
    "/beasiswa/{beasiswa_id}",
    summary="Detail beasiswa untuk pengunjung",
    response_model=Amplop[BeasiswaPublik],
    dependencies=[Depends(tembolok)],
)
def detail(beasiswa_id: uuid.UUID, repo: RepoDep) -> Amplop[BeasiswaPublik]:
    hasil = layanan.detail(repo, beasiswa_id, date.today())
    b = hasil.beasiswa
    rinci = rincian_publik(b.rincian)
    return Amplop(
        data=BeasiswaPublik(
            **BeasiswaRingkas.model_validate(b).model_dump(),
            manfaat=b.manfaat,
            rincian=RincianBeasiswa(**rinci) if rinci else None,
            tanggal_diperiksa=b.tanggal_diperiksa,
            persyaratan=[PersyaratanPublik.model_validate(s) for s in hasil.persyaratan],
            berkas_wajib=[BerkasWajibOut.model_validate(x) for x in hasil.berkas_wajib],
        )
    )


@lru_cache
def _konten() -> dict:
    return json.loads((Path(__file__).parents[2] / "konten" / "portal.json").read_text(encoding="utf-8"))


@router.get(
    "/konten",
    summary="Isi portal studi lanjut: agenda, panduan, tanya jawab, dan kemitraan",
    response_model=Amplop[KontenPortal],
    dependencies=[Depends(tembolok)],
)
def konten() -> Amplop[KontenPortal]:
    return Amplop(data=KontenPortal(**_konten()))


@router.get(
    "/laporan",
    summary="Jumlah studi doktoral dosen dari laporan yang diunggah pengelola",
    response_model=Amplop[LaporanPortal],
)
def laporan(respons: Response, sesi: Annotated[Session, Depends(get_session)]) -> Amplop[LaporanPortal]:
    # Lebih singkat daripada data lain supaya Dashboard segera mengikuti laporan yang baru masuk.
    respons.headers["Cache-Control"] = "public, max-age=0, s-maxage=20"
    return Amplop(data=laporan_portal.tampil(sesi))
