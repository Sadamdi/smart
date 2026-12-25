from typing import Annotated

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import Response

from app.api.deps import get_dosen_repo, get_pengguna_repo, get_verifikasi_repo, pengguna_saat_ini
from app.core.config import Settings, get_settings
from app.models import Pengguna
from app.repositories.dosen import ProfilDosenRepo
from app.repositories.pengguna import PenggunaRepo
from app.repositories.verifikasi import VerifikasiRepo
from app.schemas.common import Amplop, Kosong
from app.schemas.pengguna import PenggunaOut, PreferensiNotifikasiIn, ProfilIn
from app.schemas.verifikasi import BuktiVerifikasi
from app.services import auth as layanan_auth
from app.services import foto as layanan_foto
from app.services import profil as layanan

router = APIRouter(prefix="/me", tags=["akun dan profil"])

RepoDep = Annotated[PenggunaRepo, Depends(get_pengguna_repo)]
BuktiDep = Annotated[VerifikasiRepo, Depends(get_verifikasi_repo)]
RepoDosenDep = Annotated[ProfilDosenRepo, Depends(get_dosen_repo)]
SaatIni = Annotated[Pengguna, Depends(pengguna_saat_ini)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.get("", summary="Akun dan profil pengguna yang masuk", response_model=Amplop[PenggunaOut])
def akun(pengguna: SaatIni) -> Amplop[PenggunaOut]:
    return Amplop(data=PenggunaOut.model_validate(pengguna))


@router.put("/profil", summary="Ubah profil (hanya kolom yang dikirim)", response_model=Amplop[PenggunaOut])
def ubah_profil(data: ProfilIn, pengguna: SaatIni, repo: RepoDep) -> Amplop[PenggunaOut]:
    return Amplop(data=PenggunaOut.model_validate(layanan.ubah_profil(repo, pengguna, data)))


@router.put("/preferensi-notifikasi", summary="Ubah preferensi surel dan push", response_model=Amplop[PenggunaOut])
def ubah_preferensi(
    data: PreferensiNotifikasiIn, pengguna: SaatIni, repo: RepoDep, settings: SettingsDep
) -> Amplop[PenggunaOut]:
    return Amplop(data=PenggunaOut.model_validate(layanan.ubah_preferensi(repo, pengguna, data, settings)))


@router.post("/foto", summary="Pasang foto profil (JPG, PNG, atau WebP, maksimal 5 MB)", response_model=Amplop[PenggunaOut])
def pasang_foto(
    pengguna: SaatIni, repo: RepoDep, settings: SettingsDep, berkas: Annotated[UploadFile, File()]
) -> Amplop[PenggunaOut]:
    isi = berkas.file.read(layanan_foto.BYTE_MAKS + 1)
    return Amplop(data=PenggunaOut.model_validate(layanan_foto.simpan(repo, pengguna, isi, settings)))


@router.get("/foto", summary="Foto profil milik sendiri", response_class=Response)
def ambil_foto(pengguna: SaatIni, settings: SettingsDep) -> Response:
    return Response(
        layanan_foto.ambil(pengguna, settings), media_type="image/jpeg", headers={"Cache-Control": "private, no-store"}
    )


@router.delete("/foto", summary="Hapus foto profil", response_model=Amplop[PenggunaOut])
def hapus_foto(pengguna: SaatIni, repo: RepoDep, settings: SettingsDep) -> Amplop[PenggunaOut]:
    return Amplop(data=PenggunaOut.model_validate(layanan_foto.hapus(repo, pengguna, settings)))


@router.get("/ekspor", summary="Ekspor data milik pengguna", response_model=Amplop[dict])
def ekspor(pengguna: SaatIni, repo_dosen: RepoDosenDep) -> Amplop[dict]:
    return Amplop(data=layanan.ekspor(pengguna, repo_dosen))


@router.delete("", summary="Hapus akun beserta datanya", response_model=Amplop[Kosong])
def hapus(pengguna: SaatIni, repo: RepoDep, bukti: BuktiDep, settings: SettingsDep) -> Amplop[Kosong]:
    # Tanpa verifikasi, jadi hanya berhasil bila pengiriman email dimatikan. Aplikasi memakai POST /me/hapus.
    layanan_auth.hapus_akun(repo, bukti, pengguna, BuktiVerifikasi(), settings)
    return Amplop(data=Kosong())


@router.post("/hapus", summary="Hapus akun beserta datanya dengan verifikasi email", response_model=Amplop[Kosong])
def hapus_terverifikasi(
    data: BuktiVerifikasi, pengguna: SaatIni, repo: RepoDep, bukti: BuktiDep, settings: SettingsDep
) -> Amplop[Kosong]:
    layanan_auth.hapus_akun(repo, bukti, pengguna, data, settings)
    return Amplop(data=Kosong())
