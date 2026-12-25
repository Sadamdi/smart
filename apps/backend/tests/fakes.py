"""Repositori palsu di memori untuk menguji layanan dan rute tanpa basis data."""

import uuid
from collections import Counter
from datetime import UTC, date, datetime

from app.core.errors import Conflict
from app.models import (
    Beasiswa,
    BerkasWajib,
    DosenInstansi,
    Instansi,
    KodeAkses,
    LogAudit,
    PengajuanPeran,
    Pengguna,
    Persyaratan,
    ProfilDosen,
    Verifikasi,
)
from app.rekomendasi.lokasi import provinsi_penyelenggara
from app.repositories.beasiswa import (
    DetailBeasiswa,
    FilterBeasiswa,
    HalamanBeasiswa,
    baca_kursor,
    kodekan_kursor,
)
from app.services.kartu import sesuai_wilayah


class PenggunaRepoPalsu:
    def __init__(self) -> None:
        self.data: dict[uuid.UUID, Pengguna] = {}

    def by_email(self, email: str):
        return next((p for p in self.data.values() if p.email.lower() == email.lower()), None)

    def by_id(self, pengguna_id: uuid.UUID):
        return self.data.get(pengguna_id)

    def tambah(self, pengguna: Pengguna):
        if self.by_email(pengguna.email):
            raise Conflict("Email sudah terdaftar")
        self.data[pengguna.id] = pengguna
        return pengguna

    def simpan(self, pengguna: Pengguna):
        self.data[pengguna.id] = pengguna
        return pengguna

    def naikkan_versi(self, pengguna: Pengguna):
        pengguna.versi_token = (pengguna.versi_token or 0) + 1
        return self.simpan(pengguna)

    def hapus(self, pengguna: Pengguna) -> None:
        self.data.pop(pengguna.id, None)


class VerifikasiRepoPalsu:
    def __init__(self) -> None:
        self.data: dict[uuid.UUID, Verifikasi] = {}
        self.audit: list[LogAudit] = []

    def ambil(self, verifikasi_id: uuid.UUID):
        return self.data.get(verifikasi_id)

    def bertautan(self, tautan_sidik: str):
        return next((v for v in self.data.values() if v.tautan_sidik == tautan_sidik), None)

    def sejak(self, pengguna_id: uuid.UUID, waktu: datetime):
        milik = [v for v in self.data.values() if v.pengguna_id == pengguna_id and v.dibuat_pada > waktu]
        return sorted(milik, key=lambda v: v.dibuat_pada, reverse=True)

    def tambah(self, *objek: object) -> None:
        for o in objek:
            if isinstance(o, Verifikasi):
                self.data[o.id] = o
            else:
                self.audit.append(o)

    def simpan(self) -> None: ...


class ProfilDosenRepoPalsu:
    def __init__(self) -> None:
        self.data: dict[uuid.UUID, ProfilDosen] = {}

    def milik(self, pengguna_id: uuid.UUID):
        return self.data.get(pengguna_id)

    def simpan(self, profil: ProfilDosen):
        for lain in self.data.values():
            if lain.pengguna_id != profil.pengguna_id and (lain.jenis_identitas, lain.nomor_identitas) == (
                profil.jenis_identitas,
                profil.nomor_identitas,
            ):
                raise Conflict("Nomor identitas ini sudah terdaftar pada akun lain")
        self.data[profil.pengguna_id] = profil
        return profil


class InstansiRepoPalsu:
    """Berbagi data pengguna dengan PenggunaRepoPalsu agar perubahan peran terlihat oleh rute lain."""

    def __init__(self, pengguna_repo: PenggunaRepoPalsu) -> None:
        self.pengguna_repo = pengguna_repo
        self.instansi_data: dict[uuid.UUID, Instansi] = {}
        self.pengajuan_data: list[PengajuanPeran] = []
        self.kode_data: dict[uuid.UUID, KodeAkses] = {}
        self.audit: list[LogAudit] = []

    def instansi_bernama(self, nama: str):
        return next((i for i in self.instansi_data.values() if i.nama.lower() == nama.lower()), None)

    def instansi(self, instansi_id: uuid.UUID):
        return self.instansi_data.get(instansi_id)

    def pengguna(self, pengguna_id: uuid.UUID):
        return self.pengguna_repo.by_id(pengguna_id)

    def pengajuan(self, pengajuan_id: uuid.UUID):
        return next((p for p in self.pengajuan_data if p.id == pengajuan_id), None)

    def pengajuan_terakhir(self, pengguna_id: uuid.UUID):
        milik = [p for p in self.pengajuan_data if p.pengguna_id == pengguna_id]
        return milik[-1] if milik else None

    def daftar_pengajuan(self, status: str | None):
        return [p for p in self.pengajuan_data if status is None or p.status == status]

    def pengguna_beremail(self, email: str):
        return self.pengguna_repo.by_email(email)

    def semua_instansi(self):
        return sorted(self.instansi_data.values(), key=lambda i: i.nama.lower())

    def para_admin_instansi(self):
        return [p for p in self.pengguna_repo.data.values() if p.peran == "admin_instansi"]

    def jumlah_dosen(self):
        return {}

    def kode(self, kode_id: uuid.UUID):
        return self.kode_data.get(kode_id)

    def kode_bersidik(self, kode_sidik: str):
        return next((k for k in self.kode_data.values() if k.kode_sidik == kode_sidik), None)

    def daftar_kode(self, jenis: str):
        return [k for k in self.kode_data.values() if k.jenis == jenis and not (k.dipakai_pada or k.dicabut_pada)]

    def kode_terbuka(self, jenis: str, email: str):
        kini = datetime.now(UTC)
        return [
            k
            for k in self.daftar_kode(jenis)
            if k.email == email and (k.kedaluwarsa_pada is None or k.kedaluwarsa_pada > kini)
        ]

    def tambah(self, *objek: object) -> None:
        for o in objek:
            if isinstance(o, Instansi):
                self.instansi_data[o.id] = o
            elif isinstance(o, PengajuanPeran):
                self.pengajuan_data.append(o)
            elif isinstance(o, KodeAkses):
                self.kode_data[o.id] = o
            elif isinstance(o, Pengguna):
                self.pengguna_repo.data[o.id] = o
            elif isinstance(o, LogAudit):
                self.audit.append(o)

    def simpan(self) -> None:
        return None


class DosenInstansiRepoPalsu:
    def __init__(self, instansi_repo: InstansiRepoPalsu) -> None:
        self.instansi_repo = instansi_repo
        self.data: dict[uuid.UUID, DosenInstansi] = {}
        self.audit: list[LogAudit] = []
        self.jumlah_simpan = 0

    def instansi(self, instansi_id: uuid.UUID):
        return self.instansi_repo.instansi(instansi_id)

    def per_identitas(self, instansi_id: uuid.UUID):
        return {(d.jenis_identitas, d.nomor_identitas): d for d in self.semua(instansi_id)}

    def semua(self, instansi_id: uuid.UUID):
        return [d for d in self.data.values() if d.instansi_id == instansi_id]

    def halaman(self, instansi_id: uuid.UUID, cari: str | None, offset: int, batas: int):
        butir = sorted(self.semua(instansi_id), key=lambda d: d.nama)
        if cari:
            c = cari.lower()
            butir = [d for d in butir if c in d.nama.lower() or c in d.nomor_identitas or c in (d.email or "")]
        return butir[offset : offset + batas], len(butir)

    def satu(self, instansi_id: uuid.UUID, dosen_id: uuid.UUID):
        d = self.data.get(dosen_id)
        return d if d is not None and d.instansi_id == instansi_id else None

    def hapus(self, dosen: DosenInstansi) -> None:
        self.data.pop(dosen.id, None)

    def tambah(self, *objek: object) -> None:
        for o in objek:
            if isinstance(o, DosenInstansi):
                self.data[o.id] = o
            elif isinstance(o, LogAudit):
                self.audit.append(o)

    def simpan(self) -> None:
        self.jumlah_simpan += 1


def buat_beasiswa(
    nama: str,
    tenggat: date | None,
    status: str = "terbit",
    jenjang=None,
    negara="Indonesia",
    penyelenggara="Penyelenggara",
) -> Beasiswa:
    return Beasiswa(
        id=uuid.uuid4(),
        sumber_id=uuid.uuid4(),
        nama=nama,
        penyelenggara=penyelenggara,
        negara=negara,
        jenjang=jenjang or ["S1"],
        tenggat=tenggat,
        tautan_resmi="https://contoh.example/" + nama.replace(" ", "-"),
        status=status,
    )


class BeasiswaRepoPalsu:
    def __init__(self, daftar: list[Beasiswa]) -> None:
        self.semua = daftar
        self.syarat: dict[uuid.UUID, list[Persyaratan]] = {}
        self.berkas: dict[uuid.UUID, list[BerkasWajib]] = {}

    def _terlihat(self, hari_ini: date):
        return sorted(
            (b for b in self.semua if b.status == "terbit" and b.tenggat and b.tenggat >= hari_ini),
            key=lambda b: (b.tenggat, str(b.id)),
        )

    def daftar(self, filter_: FilterBeasiswa, kursor, batas: int, hari_ini: date) -> HalamanBeasiswa:
        baris = self._terlihat(hari_ini)
        if filter_.q:
            baris = [
                b
                for b in baris
                if filter_.q.lower() in b.nama.lower() or filter_.q.lower() in (b.penyelenggara or "").lower()
            ]
        if filter_.jenjang:
            baris = [b for b in baris if filter_.jenjang in (b.jenjang or [])]
        if filter_.negara:
            baris = [b for b in baris if b.negara == filter_.negara]
        baris = [b for b in baris if sesuai_wilayah(b.negara, filter_.wilayah)]
        if filter_.provinsi:
            baris = [b for b in baris if self._provinsi(b) == filter_.provinsi]
        if kursor:
            tgl, ident = baca_kursor(kursor)
            baris = [b for b in baris if (b.tenggat, str(b.id)) > (tgl, str(ident))]
        berikut = None
        if len(baris) > batas:
            baris = baris[:batas]
            berikut = kodekan_kursor(baris[-1].tenggat, baris[-1].id)
        return HalamanBeasiswa(item=baris, kursor_berikut=berikut)

    @staticmethod
    def _provinsi(b: Beasiswa) -> str | None:
        return provinsi_penyelenggara(b.nama, b.penyelenggara, b.tautan_resmi) if sesuai_wilayah(b.negara, "dalam") else None

    def per_provinsi(self, hari_ini: date) -> list[tuple[str, int]]:
        hitung = Counter(p for b in self._terlihat(hari_ini) if (p := self._provinsi(b)))
        return sorted(hitung.items(), key=lambda x: (-x[1], x[0]))

    def jumlah(self, hari_ini: date, jenjang=None, sampai=None) -> int:
        baris = [b for b in self._terlihat(hari_ini) if not jenjang or jenjang in b.jenjang]
        return sum(1 for b in baris if sampai is None or b.tenggat <= sampai)

    def per_negara(self, hari_ini: date, jenjang=None) -> list[tuple[str, int]]:
        baris = [b for b in self._terlihat(hari_ini) if not jenjang or jenjang in b.jenjang]
        return Counter(b.negara for b in baris if b.negara).most_common()

    def detail(self, beasiswa_id: uuid.UUID, hari_ini: date):
        b = next((x for x in self._terlihat(hari_ini) if x.id == beasiswa_id), None)
        if b is None:
            return None
        return DetailBeasiswa(beasiswa=b, persyaratan=self.syarat.get(b.id, []), berkas_wajib=self.berkas.get(b.id, []))
