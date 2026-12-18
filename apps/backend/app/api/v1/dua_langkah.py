from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import SesiPengguna, get_pengguna_repo, sesi_saat_ini
from app.core.config import Settings, get_settings
from app.repositories.pengguna import PenggunaRepo
from app.schemas.common import Amplop
from app.schemas.dua_langkah import KodeIn, MulaiDuaLangkahOut, StatusDuaLangkahOut
from app.schemas.pengguna import TokenOut
from app.services import dua_langkah as layanan

router = APIRouter(prefix="/auth/dua-langkah", tags=["autentikasi"])

RepoDep = Annotated[PenggunaRepo, Depends(get_pengguna_repo)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
SesiDep = Annotated[SesiPengguna, Depends(sesi_saat_ini)]


@router.get("/status", summary="Status verifikasi dua langkah sesi ini", response_model=Amplop[StatusDuaLangkahOut])
def status(sesi: SesiDep) -> Amplop[StatusDuaLangkahOut]:
    return Amplop(data=layanan.status(sesi.pengguna, sesi.mfa_sampai))


@router.post("/mulai", summary="Buat rahasia TOTP baru (admin sistem)", response_model=Amplop[MulaiDuaLangkahOut])
def mulai(sesi: SesiDep, repo: RepoDep, settings: SettingsDep) -> Amplop[MulaiDuaLangkahOut]:
    return Amplop(data=layanan.mulai(repo, sesi.pengguna, settings))


@router.post("/aktifkan", summary="Aktifkan dengan kode pertama; token baru dikembalikan", response_model=Amplop[TokenOut])
def aktifkan(data: KodeIn, sesi: SesiDep, repo: RepoDep, settings: SettingsDep) -> Amplop[TokenOut]:
    return Amplop(data=layanan.aktifkan(repo, sesi.pengguna, data.kode, settings))


@router.post("/verifikasi", summary="Verifikasi sesi dengan kode; token baru dikembalikan", response_model=Amplop[TokenOut])
def verifikasi(data: KodeIn, sesi: SesiDep, repo: RepoDep, settings: SettingsDep) -> Amplop[TokenOut]:
    return Amplop(data=layanan.verifikasi(repo, sesi.pengguna, data.kode, settings))
