import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import Response

from app.api.deps import get_dosen_instansi_repo, get_instansi_repo, pengguna_saat_ini, wajib_admin, wajib_peran
from app.models import Pengguna
from app.repositories.dosen_instansi import DosenInstansiRepo
from app.repositories.instansi import InstansiRepo
from app.schemas.common import Amplop, Kosong
from app.schemas.instansi import (
    HalamanDosenOut,
    HasilUnggahOut,
    KeputusanIn,
    PengajuanIn,
    PengajuanOut,
    RingkasanInstansiOut,
)
from app.services import berkas_tabel
from app.services import dosen_instansi as data_dosen
from app.services import instansi as layanan

RepoDep = Annotated[InstansiRepo, Depends(get_instansi_repo)]
SaatIni = Annotated[Pengguna, Depends(pengguna_saat_ini)]
Admin = Annotated[Pengguna, Depends(wajib_admin)]
DosenRepoDep = Annotated[DosenInstansiRepo, Depends(get_dosen_instansi_repo)]
AdminInstansi = Annotated[Pengguna, Depends(wajib_peran("admin_instansi"))]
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


@router.get("/ringkasan", summary="Ringkasan data dosen instansi saya")
def ringkasan(admin: AdminInstansi, repo: DosenRepoDep) -> Amplop[RingkasanInstansiOut]:
    return Amplop(data=data_dosen.ringkasan(repo, admin))


@router.get("/dosen", summary="Daftar dosen instansi saya")
def daftar_dosen(
    admin: AdminInstansi,
    repo: DosenRepoDep,
    cari: Annotated[str | None, Query(max_length=100)] = None,
    halaman: Annotated[int, Query(ge=1, le=10000)] = 1,
    per_halaman: Annotated[int, Query(ge=1, le=100)] = 25,
) -> Amplop[HalamanDosenOut]:
    return Amplop(data=data_dosen.halaman(repo, admin, cari, halaman, per_halaman))


@router.get("/dosen/templat", summary="Templat CSV unggah massal data dosen")
def templat(_: AdminInstansi) -> Response:
    return Response(
        content=data_dosen.TEMPLAT_CSV.encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="templat-data-dosen.csv"'},
    )


@router.post("/dosen/unggah", summary="Pratinjau atau simpan unggahan massal CSV atau XLSX (maksimal 2 MB)")
async def unggah_dosen(
    admin: AdminInstansi,
    repo: DosenRepoDep,
    berkas: Annotated[UploadFile, File()],
    simpan: bool = False,
) -> Amplop[HasilUnggahOut]:
    isi = await berkas.read(berkas_tabel.UKURAN_MAKS + 1)
    return Amplop(data=data_dosen.unggah(repo, admin, berkas.filename or "unggahan", isi, simpan))


@router.delete("/dosen/{dosen_id}", summary="Hapus satu data dosen instansi saya")
def hapus_dosen(dosen_id: uuid.UUID, admin: AdminInstansi, repo: DosenRepoDep) -> Amplop[Kosong]:
    data_dosen.hapus(repo, admin, dosen_id)
    return Amplop(data=Kosong())
