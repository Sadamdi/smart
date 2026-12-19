from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_dosen_repo, wajib_peran
from app.models import Pengguna
from app.repositories.dosen import ProfilDosenRepo
from app.schemas.common import Amplop
from app.schemas.dosen import ProfilDosenIn, ProfilDosenOut
from app.services import dosen as layanan

router = APIRouter(prefix="/me/dosen", tags=["dosen"])

RepoDep = Annotated[ProfilDosenRepo, Depends(get_dosen_repo)]
Dosen = Annotated[Pengguna, Depends(wajib_peran("dosen"))]


@router.get("", summary="Profil akademik dosen (null bila belum diisi)", response_model=Amplop[ProfilDosenOut | None])
def ambil(pengguna: Dosen, repo: RepoDep) -> Amplop[ProfilDosenOut | None]:
    profil = layanan.ambil(repo, pengguna)
    return Amplop(data=None if profil is None else ProfilDosenOut.model_validate(profil))


@router.put("", summary="Isi atau ubah profil akademik dosen", response_model=Amplop[ProfilDosenOut])
def simpan(data: ProfilDosenIn, pengguna: Dosen, repo: RepoDep) -> Amplop[ProfilDosenOut]:
    return Amplop(data=ProfilDosenOut.model_validate(layanan.simpan(repo, pengguna, data)))


@router.post(
    "/publikasi",
    summary="Ambil ringkasan publikasi dari OpenAlex memakai ORCID atau ID OpenAlex",
    response_model=Amplop[ProfilDosenOut],
)
def segarkan_publikasi(pengguna: Dosen, repo: RepoDep) -> Amplop[ProfilDosenOut]:
    return Amplop(data=ProfilDosenOut.model_validate(layanan.segarkan_publikasi(repo, pengguna)))
