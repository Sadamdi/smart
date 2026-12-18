import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends

from app.api.deps import get_instansi_repo, pengguna_saat_ini, wajib_admin
from app.models import Pengguna
from app.repositories.instansi import InstansiRepo
from app.schemas.common import Amplop
from app.schemas.instansi import KeputusanIn, PengajuanIn, PengajuanOut
from app.services import instansi as layanan

RepoDep = Annotated[InstansiRepo, Depends(get_instansi_repo)]
SaatIni = Annotated[Pengguna, Depends(pengguna_saat_ini)]
Admin = Annotated[Pengguna, Depends(wajib_admin)]
Status = Literal["menunggu", "disetujui", "ditolak", "semua"]

router = APIRouter(prefix="/instansi", tags=["instansi"])
router_admin = APIRouter(prefix="/admin/pengajuan-peran", tags=["admin"], dependencies=[Depends(wajib_admin)])


@router.post("/pengajuan", status_code=201, summary="Ajukan diri sebagai admin instansi")
def ajukan(data: PengajuanIn, pengguna: SaatIni, repo: RepoDep) -> Amplop[PengajuanOut]:
    return Amplop(data=layanan.ajukan(repo, pengguna, data))


@router.get("/pengajuan/saya", summary="Pengajuan admin instansi terakhir milik saya")
def milik_saya(pengguna: SaatIni, repo: RepoDep) -> Amplop[PengajuanOut | None]:
    return Amplop(data=layanan.milik_saya(repo, pengguna))


@router_admin.get("", summary="Daftar pengajuan peran")
def daftar(repo: RepoDep, status: Status = "menunggu") -> Amplop[list[PengajuanOut]]:
    return Amplop(data=layanan.daftar(repo, None if status == "semua" else status))


@router_admin.post("/{pengajuan_id}/putuskan", summary="Setujui atau tolak pengajuan")
def putuskan(pengajuan_id: uuid.UUID, data: KeputusanIn, admin: Admin, repo: RepoDep) -> Amplop[PengajuanOut]:
    return Amplop(data=layanan.putuskan(repo, admin, pengajuan_id, data))
