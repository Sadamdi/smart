"""Pintu pengelola portal studi lanjut: mengunggah laporan Excel yang mengisi Dashboard. Dibuka dengan kode, bukan akun."""

import hmac
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Header, UploadFile
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import Forbidden, Unauthorized
from app.db import get_session
from app.schemas.common import Amplop, Kosong
from app.schemas.portal import LaporanMasuk, PeriksaLaporan
from app.services import berkas_tabel, laporan_portal

PANJANG_KODE_MIN = 16


def wajib_kode(
    settings: Annotated[Settings, Depends(get_settings)],
    x_kode_pengelola: Annotated[str, Header(max_length=200)] = "",
) -> None:
    """Tanpa pembatas percobaan: kode acak sepanjang ini tidak dapat ditebak, sedangkan pembatas bersama bisa dipakai
    orang lain untuk mengunci pengelola."""
    kode = settings.kode_pengelola
    if len(kode) < PANJANG_KODE_MIN:
        raise Forbidden("Unggah laporan belum diaktifkan")
    if not hmac.compare_digest(x_kode_pengelola.encode(), kode.encode()):
        raise Unauthorized("Kode pengelola salah")


router = APIRouter(prefix="/pengelola", tags=["pengelola"], dependencies=[Depends(wajib_kode)])

SesiDep = Annotated[Session, Depends(get_session)]
Berkas = Annotated[UploadFile, File()]


def _isi(berkas: UploadFile) -> tuple[str, bytes]:
    return berkas.filename or "laporan", berkas.file.read(berkas_tabel.UKURAN_MAKS + 1)


@router.get("/laporan", summary="Laporan yang sudah masuk, terbaru dahulu")
def daftar(sesi: SesiDep) -> Amplop[list[LaporanMasuk]]:
    return Amplop(data=laporan_portal.daftar(sesi))


@router.post("/laporan/periksa", summary="Membaca kolom berkas tanpa menyimpan (XLSX atau CSV, maksimal 2 MB)")
def periksa(berkas: Berkas) -> Amplop[PeriksaLaporan]:
    return Amplop(data=laporan_portal.periksa(*_isi(berkas)))


@router.post("/laporan", status_code=201, summary="Menyimpan jumlah per kolom pilihan; laporan bernama sama diganti")
def simpan(
    sesi: SesiDep, berkas: Berkas, nama: Annotated[str, Form(max_length=200)], kolom: Annotated[list[str], Form()]
) -> Amplop[LaporanMasuk]:
    return Amplop(data=laporan_portal.simpan(sesi, *_isi(berkas), nama, kolom))


@router.delete("/laporan/{laporan_id}", summary="Menghapus satu laporan")
def hapus(laporan_id: uuid.UUID, sesi: SesiDep) -> Amplop[Kosong]:
    laporan_portal.hapus(sesi, laporan_id)
    return Amplop(data=Kosong())
