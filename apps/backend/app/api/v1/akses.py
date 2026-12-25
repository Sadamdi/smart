"""Kode akses sekali pakai: undangan admin instansi dan lupa kata sandi, serta pengelolaan instansi oleh admin sistem."""

import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends

from app.api.deps import get_instansi_repo, pengguna_saat_ini, wajib_admin
from app.core.config import Settings, get_settings
from app.models import Pengguna
from app.repositories.instansi import InstansiRepo
from app.schemas.akses import (
    AturUlangSandiIn,
    CabutAdminIn,
    EmailIn,
    InstansiKelolaOut,
    KodeBaruOut,
    KodeIn,
    KodeOut,
    KodeSandiIn,
    KodeSandiOut,
    LupaSandiOut,
    PeriksaKodeOut,
    TerimaUndanganIn,
    UndanganIn,
)
from app.schemas.common import Amplop, Kosong
from app.schemas.pengguna import TokenOut
from app.services import akses as layanan
from app.services import surel

RepoDep = Annotated[InstansiRepo, Depends(get_instansi_repo)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
SaatIni = Annotated[Pengguna, Depends(pengguna_saat_ini)]
Admin = Annotated[Pengguna, Depends(wajib_admin)]

router = APIRouter(prefix="/auth", tags=["autentikasi"])
router_admin = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(wajib_admin)])


@router.post("/kode/periksa", summary="Isi kode akses: untuk siapa dan sampai kapan")
def periksa(data: KodeIn, repo: RepoDep) -> Amplop[PeriksaKodeOut]:
    return Amplop(data=layanan.periksa(repo, data.kode))


@router.post("/undangan/daftar", status_code=201, summary="Terima undangan admin instansi dengan akun baru")
def terima_baru(data: TerimaUndanganIn, repo: RepoDep, settings: SettingsDep) -> Amplop[TokenOut]:
    return Amplop(data=layanan.terima_baru(repo, data, settings))


@router.post("/undangan/terima", summary="Terima undangan admin instansi dengan akun yang sedang masuk")
def terima_masuk(data: KodeIn, pengguna: SaatIni, repo: RepoDep) -> Amplop[Kosong]:
    layanan.terima_masuk(repo, pengguna, data.kode)
    return Amplop(data=Kosong())


@router.post("/lupa-sandi", status_code=202, summary="Minta kode atur ulang kata sandi (jawaban selalu sama)")
def lupa_sandi(data: EmailIn, repo: RepoDep, settings: SettingsDep, latar: BackgroundTasks) -> Amplop[LupaSandiOut]:
    permintaan = layanan.minta_atur_ulang(repo, data.email)
    if permintaan is not None and surel.aktif(settings):
        latar.add_task(layanan.kirim_kode_sandi, repo, permintaan, settings)
    return Amplop(data=LupaSandiOut(otomatis=surel.aktif(settings)))


@router.post("/lupa-sandi/kode", summary="Kode 6 angka yang benar membuka formulir kata sandi baru")
def tukar_kode(data: KodeSandiIn, repo: RepoDep) -> Amplop[KodeSandiOut]:
    return Amplop(data=KodeSandiOut(kode=layanan.tukar_kode_pendek(repo, data.email, data.kode)))


@router.post("/atur-ulang-sandi", summary="Buat kata sandi baru dengan kode; semua sesi lama berakhir")
def atur_ulang(data: AturUlangSandiIn, repo: RepoDep, settings: SettingsDep, latar: BackgroundTasks) -> Amplop[TokenOut]:
    email, token = layanan.atur_ulang(repo, data, settings)
    latar.add_task(surel.sandi_berubah, settings, email)
    return Amplop(data=token)


@router_admin.get("/instansi", summary="Instansi beserta admin, jumlah dosen, dan undangannya")
def kelola_instansi(repo: RepoDep) -> Amplop[list[InstansiKelolaOut]]:
    return Amplop(data=layanan.kelola_instansi(repo))


@router_admin.post("/instansi/undangan", status_code=201, summary="Undang admin instansi; kode hanya tampil sekali")
def undang(data: UndanganIn, admin: Admin, repo: RepoDep, settings: SettingsDep) -> Amplop[KodeBaruOut]:
    return Amplop(data=layanan.undang(repo, admin, data, settings))


@router_admin.post("/instansi/admin/{pengguna_id}/cabut", summary="Cabut peran admin instansi")
def cabut_admin(pengguna_id: uuid.UUID, data: CabutAdminIn, admin: Admin, repo: RepoDep) -> Amplop[Kosong]:
    layanan.cabut_admin(repo, admin, pengguna_id, data)
    return Amplop(data=Kosong())


@router_admin.get("/lupa-sandi", summary="Permintaan atur ulang kata sandi yang belum selesai")
def daftar_lupa_sandi(repo: RepoDep) -> Amplop[list[KodeOut]]:
    return Amplop(data=layanan.daftar(repo, layanan.SANDI))


@router_admin.post("/lupa-sandi/{kode_id}/terbitkan", summary="Terbitkan kode untuk dikirim ke email pemilik akun")
def terbitkan(kode_id: uuid.UUID, admin: Admin, repo: RepoDep, settings: SettingsDep) -> Amplop[KodeBaruOut]:
    return Amplop(data=layanan.terbitkan_sandi(repo, admin, kode_id, settings))


@router_admin.delete("/kode-akses/{kode_id}", summary="Cabut undangan atau permintaan kata sandi")
def cabut(kode_id: uuid.UUID, admin: Admin, repo: RepoDep) -> Amplop[Kosong]:
    layanan.cabut(repo, admin, kode_id)
    return Amplop(data=Kosong())
