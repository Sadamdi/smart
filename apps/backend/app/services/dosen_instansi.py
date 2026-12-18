"""Data dosen milik admin instansi: unggah massal CSV atau XLSX, daftar, hapus, dan ringkasan.

Unggahan selalu dipratinjau dulu. Penyimpanan bersifat semua atau tidak sama sekali: bila ada satu baris bermasalah,
tidak ada baris yang disimpan, sehingga data instansi tidak pernah tersimpan setengah. Baris dengan NIDN atau NUPTK yang
sudah ada di instansi diperbarui, bukan digandakan.
"""

import re
import uuid
from collections import Counter
from collections.abc import Iterable

from email_validator import EmailNotValidError, validate_email

from app.core.errors import Forbidden, NotFound, ValidationFailed
from app.models import DosenInstansi, LogAudit, Pengguna
from app.repositories.dosen_instansi import DosenInstansiRepo
from app.schemas.dosen import PANJANG_IDENTITAS
from app.schemas.instansi import (
    DosenInstansiOut,
    GalatBaris,
    HalamanDosenOut,
    HasilUnggahOut,
    InstansiRingkas,
    JumlahPerNilai,
    RingkasanInstansiOut,
)
from app.services import berkas_tabel

BARIS_MAKS = 5000
PRATINJAU = 20
GALAT_MAKS = 200
MINAT_MAKS = 10

KOLOM = (
    "nama",
    "email",
    "nidn_atau_nuptk",
    "program_studi",
    "jabatan_fungsional",
    "pendidikan_terakhir",
    "bidang_ilmu",
    "minat_riset",
    "jenjang_target",
)
WAJIB = ("nama", "nidn_atau_nuptk")
_ALIAS = {
    "nama_lengkap": "nama",
    "nama_dosen": "nama",
    "surel": "email",
    "e_mail": "email",
    "alamat_email": "email",
    "nidn": "nidn_atau_nuptk",
    "nuptk": "nidn_atau_nuptk",
    "nidn_nuptk": "nidn_atau_nuptk",
    "nidn_atau_nuptk": "nidn_atau_nuptk",
    "nomor_identitas": "nidn_atau_nuptk",
    "prodi": "program_studi",
    "jabatan": "jabatan_fungsional",
    "jafung": "jabatan_fungsional",
    "pendidikan": "pendidikan_terakhir",
    "bidang": "bidang_ilmu",
    "minat": "minat_riset",
    "target_studi": "jenjang_target",
    "jenjang": "jenjang_target",
}
_JENJANG = {
    "s2": "S2",
    "magister": "S2",
    "master": "S2",
    "s3": "S3",
    "doktor": "S3",
    "doktoral": "S3",
    "phd": "S3",
    "pascadoktoral": "pascadoktoral",
    "postdoc": "pascadoktoral",
    "postdoktoral": "pascadoktoral",
}

TEMPLAT_CSV = (
    ";".join(KOLOM)
    + "\n"
    + "Dr. Siti Contoh;siti@kampus.ac.id;0012345678;Teknik Informatika;Lektor;S2;Informatika;"
    + "sistem rekomendasi, pemrosesan bahasa alami;S3\n"
)


def instansi_milik(pengguna: Pengguna) -> uuid.UUID:
    if pengguna.instansi_id is None:
        raise Forbidden("Akun ini belum tertaut ke instansi. Hubungi admin sistem")
    return pengguna.instansi_id


def _kunci_kolom(judul: str) -> str:
    k = re.sub(r"[^a-z0-9]+", "_", judul.strip().lower()).strip("_")
    return _ALIAS.get(k, k)


def _pecah_minat(teks: str) -> list[str]:
    butir = [b.strip() for b in re.split(r"[;,|\n]", teks) if b.strip()]
    return list(dict.fromkeys(b[:80] for b in butir))


def _jenjang(teks: str) -> str | None:
    k = re.sub(r"[^a-z0-9]", "", teks.lower())
    return _JENJANG.get(k)


def _identitas(teks: str, angka: bool) -> tuple[str, str] | str:
    nomor = re.sub(r"[\s.\-]", "", teks)
    if not nomor.isdigit():
        return "NIDN atau NUPTK hanya boleh berisi angka"
    if angka and len(nomor) > 15:
        return "Excel membulatkan angka 16 digit. Ubah format kolom NIDN atau NUPTK menjadi Teks lalu ketik ulang"
    if angka and len(nomor) in (8, 9):
        return "Angka nol di depan hilang. Ubah format kolom NIDN atau NUPTK menjadi Teks lalu ketik ulang"
    for jenis, panjang in PANJANG_IDENTITAS.items():
        if len(nomor) == panjang:
            return jenis, nomor
    return "NIDN harus 10 digit dan NUPTK harus 16 digit"


def _teks_pendek(nilai: str) -> str | None:
    nilai = " ".join(nilai.split())
    return nilai[:120] or None


def periksa(baris: list[berkas_tabel.Baris]) -> tuple[list[DosenInstansi], list[GalatBaris], list[str], int]:
    """Mengubah baris mentah menjadi data dosen. Nomor baris mengikuti nomor baris di spreadsheet (judul = baris 1)."""
    peringatan: list[str] = []
    while baris and not any(t for t, _ in baris[0]):
        baris = baris[1:]
    if not baris:
        raise ValidationFailed("Berkas tidak memiliki baris judul")
    judul = [_kunci_kolom(t) for t, _ in baris[0]]
    posisi = {k: i for i, k in reversed(list(enumerate(judul))) if k in KOLOM}
    hilang = [k for k in WAJIB if k not in posisi]
    if hilang:
        raise ValidationFailed(f"Kolom wajib tidak ditemukan: {', '.join(hilang)}. Unduh templat untuk contoh judul kolom")
    asing = sorted({t for t, _ in baris[0] if t and _kunci_kolom(t) not in KOLOM})
    if asing:
        peringatan.append(f"Kolom diabaikan: {', '.join(asing)}")

    isi = [(no, b) for no, b in enumerate(baris[1:], start=2) if any(t for t, _ in b)]
    if len(isi) > BARIS_MAKS:
        raise ValidationFailed(f"Paling banyak {BARIS_MAKS} baris dosen per berkas")

    hasil: list[DosenInstansi] = []
    galat: list[GalatBaris] = []
    terlihat: dict[tuple[str, str], int] = {}
    for no, b in isi:

        def sel(kolom: str, b: berkas_tabel.Baris = b) -> tuple[str, bool]:
            i = posisi.get(kolom)
            return b[i] if i is not None and i < len(b) else ("", False)

        def salah(kolom: str | None, pesan: str, no: int = no) -> None:
            galat.append(GalatBaris(baris=no, kolom=kolom, pesan=pesan))

        jumlah_awal = len(galat)
        nama = _teks_pendek(sel("nama")[0])
        if not nama or len(nama) < 2:
            salah("nama", "Nama wajib diisi")
        ident = _identitas(*sel("nidn_atau_nuptk"))
        if isinstance(ident, str):
            salah("nidn_atau_nuptk", ident)
        elif ident in terlihat:
            salah("nidn_atau_nuptk", f"Nomor ini sudah muncul di baris {terlihat[ident]}")
        else:
            terlihat[ident] = no
        email = sel("email")[0].strip() or None
        if email:
            try:
                email = validate_email(email, check_deliverability=False).normalized.lower()
            except EmailNotValidError:
                salah("email", "Email tidak valid")
        jenjang_mentah = sel("jenjang_target")[0]
        jenjang = _jenjang(jenjang_mentah) if jenjang_mentah else None
        if jenjang_mentah and jenjang is None:
            salah("jenjang_target", "Jenjang target harus S2, S3, atau pascadoktoral")
        minat = _pecah_minat(sel("minat_riset")[0])
        if len(minat) > MINAT_MAKS:
            salah("minat_riset", f"Minat riset paling banyak {MINAT_MAKS} butir")

        if len(galat) == jumlah_awal and not isinstance(ident, str):
            hasil.append(
                DosenInstansi(
                    nama=nama,
                    email=email,
                    jenis_identitas=ident[0],
                    nomor_identitas=ident[1],
                    program_studi=_teks_pendek(sel("program_studi")[0]),
                    jabatan_fungsional=_teks_pendek(sel("jabatan_fungsional")[0]),
                    pendidikan_terakhir=_teks_pendek(sel("pendidikan_terakhir")[0]),
                    bidang_ilmu=_teks_pendek(sel("bidang_ilmu")[0]),
                    minat_riset=minat or None,
                    jenjang_target=jenjang,
                )
            )
    if not isi:
        raise ValidationFailed("Berkas tidak memiliki baris data dosen")
    return hasil, galat, peringatan, len(isi)


_KOLOM_DATA = (
    "nama",
    "email",
    "program_studi",
    "jabatan_fungsional",
    "pendidikan_terakhir",
    "bidang_ilmu",
    "minat_riset",
    "jenjang_target",
)


def unggah(repo: DosenInstansiRepo, admin: Pengguna, nama_berkas: str, isi: bytes, simpan: bool) -> HasilUnggahOut:
    instansi_id = instansi_milik(admin)
    data, galat, peringatan, total = periksa(berkas_tabel.baca(nama_berkas, isi))
    ada = repo.per_identitas(instansi_id)
    baru = [d for d in data if (d.jenis_identitas, d.nomor_identitas) not in ada]
    lama = [d for d in data if (d.jenis_identitas, d.nomor_identitas) in ada]
    disimpan = simpan and not galat
    if disimpan:
        for d in baru:
            d.id = uuid.uuid4()
            d.instansi_id = instansi_id
            d.diunggah_oleh = admin.id
        for d in lama:
            target = ada[(d.jenis_identitas, d.nomor_identitas)]
            for kolom in _KOLOM_DATA:
                setattr(target, kolom, getattr(d, kolom))
            target.diunggah_oleh = admin.id
        repo.tambah(*baru)
        repo.tambah(
            LogAudit(
                id=uuid.uuid4(),
                pelaku_id=admin.id,
                aksi="unggah_dosen_instansi",
                sasaran="dosen_instansi",
                instansi_id=instansi_id,
                rincian={"nama_berkas": nama_berkas[:200], "baru": len(baru), "diperbarui": len(lama)},
            )
        )
        repo.simpan()
    return HasilUnggahOut(
        nama_berkas=nama_berkas,
        total_baris=total,
        baris_sah=len(data),
        baru=len(baru),
        diperbarui=len(lama),
        disimpan=disimpan,
        galat=galat[:GALAT_MAKS],
        peringatan=peringatan
        + ([f"Ditampilkan {GALAT_MAKS} galat pertama dari {len(galat)}"] if len(galat) > GALAT_MAKS else []),
        pratinjau=[DosenInstansiOut.model_validate(d) for d in data[:PRATINJAU]],
    )


def halaman(repo: DosenInstansiRepo, admin: Pengguna, cari: str | None, nomor: int, per: int) -> HalamanDosenOut:
    instansi_id = instansi_milik(admin)
    butir, total = repo.halaman(instansi_id, (cari or "").strip() or None, (nomor - 1) * per, per)
    return HalamanDosenOut(
        butir=[DosenInstansiOut.model_validate(d) for d in butir], total=total, halaman=nomor, per_halaman=per
    )


def hapus(repo: DosenInstansiRepo, admin: Pengguna, dosen_id: uuid.UUID) -> None:
    instansi_id = instansi_milik(admin)
    dosen = repo.satu(instansi_id, dosen_id)
    if dosen is None:
        raise NotFound("Data dosen tidak ditemukan")
    repo.hapus(dosen)
    repo.tambah(
        LogAudit(
            id=uuid.uuid4(),
            pelaku_id=admin.id,
            aksi="hapus_dosen_instansi",
            sasaran="dosen_instansi",
            sasaran_id=dosen.id,
            instansi_id=instansi_id,
            rincian={"jenis_identitas": dosen.jenis_identitas},
        )
    )
    repo.simpan()


def _hitung(nilai: Iterable[str | None], batas: int = 10) -> list[JumlahPerNilai]:
    c = Counter(v if v else "Belum diisi" for v in nilai)
    return [JumlahPerNilai(nilai=k, jumlah=n) for k, n in c.most_common(batas)]


def lengkap(d: DosenInstansi) -> bool:
    return bool(d.bidang_ilmu and d.minat_riset and d.jenjang_target and d.pendidikan_terakhir)


def ringkasan(repo: DosenInstansiRepo, admin: Pengguna) -> RingkasanInstansiOut:
    instansi_id = instansi_milik(admin)
    instansi = repo.instansi(instansi_id)
    if instansi is None:
        raise NotFound("Instansi tidak ditemukan")
    semua = repo.semua(instansi_id)
    minat = Counter(m.lower() for d in semua for m in (d.minat_riset or []))
    waktu = [d.diubah_pada for d in semua if d.diubah_pada is not None]
    return RingkasanInstansiOut(
        instansi=InstansiRingkas.model_validate(instansi),
        total_dosen=len(semua),
        profil_lengkap=sum(lengkap(d) for d in semua),
        per_jenjang_target=_hitung(d.jenjang_target for d in semua),
        per_jabatan_fungsional=_hitung(d.jabatan_fungsional for d in semua),
        per_pendidikan_terakhir=_hitung(d.pendidikan_terakhir for d in semua),
        per_program_studi=_hitung(d.program_studi for d in semua),
        minat_teratas=[JumlahPerNilai(nilai=k, jumlah=n) for k, n in minat.most_common(10)],
        diperbarui_terakhir=max(waktu) if waktu else None,
    )
