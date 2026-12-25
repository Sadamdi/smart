import uuid
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends

from app.api.deps import get_pengguna_repo, get_verifikasi_repo, pengguna_saat_ini
from app.core.config import Settings, get_settings
from app.core.ratelimit import pembatas_login
from app.models import Pengguna
from app.repositories.pengguna import PenggunaRepo
from app.repositories.verifikasi import VerifikasiRepo
from app.schemas.common import Amplop, Kosong
from app.schemas.pengguna import DaftarIn, GantiEmailIn, GantiSandiIn, MasukIn, PenggunaOut, SegarkanIn, TokenOut
from app.schemas.verifikasi import (
    BuktiVerifikasi,
    KeadaanOut,
    KodeVerifikasiIn,
    MintaVerifikasiIn,
    PutusanIn,
    TautanIn,
    TautanOut,
    VerifikasiOut,
)
from app.services import auth as layanan
from app.services import surel, verifikasi

router = APIRouter(prefix="/auth", tags=["autentikasi"])

RepoDep = Annotated[PenggunaRepo, Depends(get_pengguna_repo)]
BuktiDep = Annotated[VerifikasiRepo, Depends(get_verifikasi_repo)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
SaatIni = Annotated[Pengguna, Depends(pengguna_saat_ini)]


class HasilDaftar(TokenOut):
    pengguna: PenggunaOut


@router.post("/register", status_code=201, summary="Daftar akun mahasiswa", response_model=Amplop[HasilDaftar])
def daftar(data: DaftarIn, repo: RepoDep, settings: SettingsDep) -> Amplop[HasilDaftar]:
    pengguna, token = layanan.daftar(repo, data, settings)
    return Amplop(data=HasilDaftar(**token.model_dump(), pengguna=PenggunaOut.model_validate(pengguna)))


@router.post("/login", summary="Masuk dan menerima token", response_model=Amplop[TokenOut])
def masuk(data: MasukIn, repo: RepoDep, settings: SettingsDep) -> Amplop[TokenOut]:
    return Amplop(data=layanan.masuk(repo, data, settings, pembatas_login))


@router.post("/refresh", summary="Tukar token penyegar dengan token baru", response_model=Amplop[TokenOut])
def segarkan(data: SegarkanIn, repo: RepoDep, settings: SettingsDep) -> Amplop[TokenOut]:
    return Amplop(data=layanan.segarkan(repo, data.token_penyegar, settings))


@router.post("/logout", summary="Keluar: semua token pengguna ini dicabut", response_model=Amplop[Kosong])
def keluar(pengguna: SaatIni, repo: RepoDep) -> Amplop[Kosong]:
    layanan.keluar(repo, pengguna)
    return Amplop(data=Kosong())


@router.post(
    "/ganti-kata-sandi",
    summary="Ganti kata sandi; token lama dicabut dan token baru dikembalikan",
    response_model=Amplop[TokenOut],
)
def ganti_kata_sandi(
    data: GantiSandiIn,
    pengguna: SaatIni,
    repo: RepoDep,
    bukti: BuktiDep,
    settings: SettingsDep,
    latar: BackgroundTasks,
) -> Amplop[TokenOut]:
    token = layanan.ganti_kata_sandi(repo, bukti, pengguna, data, settings)
    latar.add_task(surel.sandi_berubah, settings, pengguna.email)
    return Amplop(data=token)


@router.post(
    "/ganti-email",
    summary="Ganti email akun sesudah alamat lama dan alamat baru terbukti; token lama dicabut dan token baru dikembalikan",
    response_model=Amplop[TokenOut],
)
def ganti_email(
    data: GantiEmailIn,
    pengguna: SaatIni,
    repo: RepoDep,
    bukti: BuktiDep,
    settings: SettingsDep,
    latar: BackgroundTasks,
) -> Amplop[TokenOut]:
    lama = pengguna.email
    token = layanan.ganti_email(repo, bukti, pengguna, data, settings)
    if lama.lower() != data.email_baru.lower():
        latar.add_task(surel.email_berubah, settings, lama)
    return Amplop(data=token)


# ---------- verifikasi lewat email: kode 6 angka atau tautan ----------


@router.post(
    "/verifikasi", summary="Kirim kode dan tautan verifikasi untuk satu perubahan akun", response_model=Amplop[VerifikasiOut]
)
def minta_verifikasi(
    data: MintaVerifikasiIn,
    pengguna: SaatIni,
    repo: RepoDep,
    bukti: BuktiDep,
    settings: SettingsDep,
    latar: BackgroundTasks,
) -> Amplop[VerifikasiOut]:
    hasil = verifikasi.minta(bukti, repo, pengguna, data, settings)
    if hasil.perlu and data.tujuan == verifikasi.GANTI_EMAIL and data.email_baru and not data.izin_id:
        # alamat lama belum pernah terbukti, jadi izinnya kata sandi; pemilik alamat itu tetap diberi tahu
        latar.add_task(surel.email_akan_diganti, settings, pengguna.email)
    return Amplop(data=hasil)


@router.get(
    "/verifikasi/{verifikasi_id}",
    summary="Keadaan permintaan, dipantau layar yang menunggu persetujuan lewat tautan",
    response_model=Amplop[KeadaanOut],
)
def keadaan_verifikasi(verifikasi_id: uuid.UUID, pengguna: SaatIni, bukti: BuktiDep) -> Amplop[KeadaanOut]:
    return Amplop(data=KeadaanOut(status=verifikasi.keadaan(bukti, pengguna, verifikasi_id)))


@router.post(
    "/verifikasi/{verifikasi_id}/kode",
    summary="Kode benar membuka formulir perubahannya selama 10 menit",
    response_model=Amplop[KeadaanOut],
)
def konfirmasi_kode(
    verifikasi_id: uuid.UUID, data: KodeVerifikasiIn, pengguna: SaatIni, bukti: BuktiDep
) -> Amplop[KeadaanOut]:
    return Amplop(data=KeadaanOut(status=verifikasi.konfirmasi(bukti, pengguna, verifikasi_id, data.kode)))


@router.post("/verifikasi-email", summary="Selesaikan verifikasi email akun dengan kode", response_model=Amplop[PenggunaOut])
def verifikasi_email(
    data: BuktiVerifikasi, pengguna: SaatIni, repo: RepoDep, bukti: BuktiDep, settings: SettingsDep
) -> Amplop[PenggunaOut]:
    return Amplop(data=PenggunaOut.model_validate(verifikasi.verifikasi_email(bukti, repo, pengguna, data, settings)))


@router.post("/tautan/periksa", summary="Isi permintaan di balik tautan email, tanpa sesi", response_model=Amplop[TautanOut])
def periksa_tautan(data: TautanIn, repo: RepoDep, bukti: BuktiDep) -> Amplop[TautanOut]:
    return Amplop(data=verifikasi.periksa_tautan(bukti, repo, data.rahasia))


@router.post("/tautan/putuskan", summary="Setujui atau tolak permintaan dari tautan email", response_model=Amplop[TautanOut])
def putuskan_tautan(data: PutusanIn, repo: RepoDep, bukti: BuktiDep) -> Amplop[TautanOut]:
    return Amplop(data=verifikasi.putuskan(bukti, repo, data.rahasia, data.setuju))
