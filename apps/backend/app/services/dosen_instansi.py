"""Data dosen milik admin instansi: unggah massal CSV atau XLSX, daftar, hapus, dan ringkasan.

Admin juga dapat menambah atau mengubah satu dosen, dan mengunduh datanya dalam bentuk yang bisa diunggah kembali.
Unggahan selalu dipratinjau dulu. Penyimpanan bersifat semua atau tidak sama sekali: bila ada satu baris bermasalah,
tidak ada baris yang disimpan, sehingga data instansi tidak pernah tersimpan setengah. Baris dengan NIDN atau NUPTK yang
sudah ada di instansi diperbarui, bukan digandakan; sel yang dikosongkan tidak menghapus isian lama.
"""

import re
import uuid
from collections import Counter
from collections.abc import Iterable

from email_validator import EmailNotValidError, validate_email

from app.core.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.models import DosenInstansi, LogAudit, Pengguna
from app.repositories.dosen_instansi import DosenInstansiRepo
from app.schemas.dosen import PANJANG_IDENTITAS
from app.schemas.instansi import (
    DosenInstansiIn,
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

LABEL = {
    "nama": "Nama",
    "email": "Email",
    "nidn_atau_nuptk": "NIDN atau NUPTK",
    "program_studi": "Program studi",
    "jabatan_fungsional": "Jabatan fungsional",
    "pendidikan_terakhir": "Pendidikan terakhir",
    "bidang_ilmu": "Bidang ilmu",
    "minat_riset": "Minat riset",
    "jenjang_target": "Jenjang target",
}
# Baris contoh pada templat. Bila lupa dihapus, baris ini dilewati supaya tidak tersimpan sebagai dosen sungguhan.
CONTOH = {
    "nama": "Dr. Siti Contoh",
    "email": "siti@kampus.ac.id",
    "nidn_atau_nuptk": "0012345678",
    "program_studi": "Teknik Informatika",
    "jabatan_fungsional": "Lektor",
    "pendidikan_terakhir": "S2",
    "bidang_ilmu": "Informatika",
    "minat_riset": "sistem rekomendasi, pemrosesan bahasa alami",
    "jenjang_target": "S3",
}
_PETUNJUK = {
    "nama": "Wajib. Nama lengkap beserta gelar.",
    "email": "Boleh kosong. Email kampus lebih baik.",
    "nidn_atau_nuptk": "Wajib. NIDN 10 digit atau NUPTK 16 digit, termasuk angka nol di depan.",
    "program_studi": "Boleh kosong.",
    "jabatan_fungsional": "Boleh kosong. Contoh: Asisten Ahli, Lektor, Lektor Kepala, Guru Besar.",
    "pendidikan_terakhir": "Boleh kosong. Contoh: S2 atau S3.",
    "bidang_ilmu": "Boleh kosong.",
    "minat_riset": f"Boleh kosong. Pisahkan dengan koma, paling banyak {MINAT_MAKS}.",
    "jenjang_target": "Boleh kosong. Pilih S2, S3, atau pascadoktoral.",
}
_LEBAR = [30, 28, 20, 24, 20, 20, 22, 40, 16]

TEMPLAT_CSV = ";".join(LABEL.values()) + "\n" + ";".join(CONTOH.values()) + "\n"


def _buku(baris: list[list[str]]) -> bytes:
    petunjuk = [["Kolom", "Cara mengisi", "Contoh"]] + [[LABEL[k], _PETUNJUK[k], CONTOH[k]] for k in KOLOM]
    petunjuk.append(["Setelah diisi", "Simpan, lalu unggah di menu Unggah Massal. Lembar ini tidak ikut dibaca.", ""])
    pilihan = {KOLOM.index("jenjang_target"): ["S2", "S3", "pascadoktoral"]}
    return berkas_tabel.tulis_xlsx(
        [
            ("Data dosen", [list(LABEL.values()), *baris], _LEBAR, 2, pilihan),
            ("Petunjuk", petunjuk, [24, 70, 44], 3, {}),
        ]
    )


def templat_xlsx() -> bytes:
    """Templat kosong. Kolomnya berformat teks sehingga Excel tidak membuang angka nol di depan NIDN."""
    return _buku([])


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
    nomor = re.sub(r"[\s.\-']", "", teks)
    if re.fullmatch(r"\d[.,]?\d*E\+?\d+", teks.strip(), re.IGNORECASE):
        return "Excel mengubah nomor ini menjadi bentuk 1,23E+15. Pakai templat Excel dari SMART lalu ketik ulang nomornya"
    if not nomor:
        return "NIDN atau NUPTK wajib diisi"
    if not nomor.isdigit():
        return "NIDN atau NUPTK hanya boleh berisi angka"
    if angka and len(nomor) > 15:
        return "Excel membulatkan angka 16 digit. Ubah format kolom NIDN atau NUPTK menjadi Teks lalu ketik ulang"
    if len(nomor) in (8, 9):
        return "Angka nol di depan NIDN hilang. Pakai templat Excel dari SMART atau ubah format kolomnya menjadi Teks"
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
    awal = 1
    while baris and not any(t for t, _ in baris[0]):
        baris = baris[1:]
        awal += 1
    if not baris:
        raise ValidationFailed("Berkas tidak memiliki baris judul")
    judul = [_kunci_kolom(t) for t, _ in baris[0]]
    posisi = {k: i for i, k in reversed(list(enumerate(judul))) if k in KOLOM}
    letak_nomor = [i for i, k in enumerate(judul) if k == "nidn_atau_nuptk"]  # NIDN dan NUPTK boleh dua kolom
    hilang = [k for k in WAJIB if k not in posisi]
    if hilang:
        raise ValidationFailed(
            f"Kolom wajib tidak ditemukan: {', '.join(LABEL[k] for k in hilang)}. Unduh templat untuk contoh judul kolom"
        )
    asing = sorted({t for t, _ in baris[0] if t and _kunci_kolom(t) not in KOLOM})
    if asing:
        peringatan.append(f"Kolom diabaikan: {', '.join(asing)}")

    isi = [(no, b) for no, b in enumerate(baris[1:], start=awal + 1) if any(t for t, _ in b)]
    if len(isi) > BARIS_MAKS:
        raise ValidationFailed(f"Paling banyak {BARIS_MAKS} baris dosen per berkas")

    hasil: list[DosenInstansi] = []
    galat: list[GalatBaris] = []
    terlihat: dict[tuple[str, str], int] = {}
    dilewati = 0
    for no, b in isi:

        def sel(kolom: str, b: berkas_tabel.Baris = b) -> tuple[str, bool]:
            i = posisi.get(kolom)
            return b[i] if i is not None and i < len(b) else ("", False)

        if (sel("nama")[0], sel("nidn_atau_nuptk")[0]) == (CONTOH["nama"], CONTOH["nidn_atau_nuptk"]):
            peringatan.append(f"Baris {no} dilewati karena masih berisi contoh dari templat")
            dilewati += 1
            continue

        def salah(kolom: str | None, pesan: str, no: int = no) -> None:
            galat.append(GalatBaris(baris=no, kolom=kolom, pesan=pesan))

        jumlah_awal = len(galat)
        nama = _teks_pendek(sel("nama")[0])
        if not nama or len(nama) < 2:
            salah("nama", "Nama wajib diisi")
        ident = _identitas(*next((b[i] for i in letak_nomor if i < len(b) and b[i][0]), ("", False)))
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
    if len(isi) == dilewati:
        raise ValidationFailed("Berkas belum berisi data dosen. Isi satu baris untuk satu dosen di bawah judul kolom")
    return hasil, galat, peringatan, len(isi) - dilewati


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
                if (nilai := getattr(d, kolom)) is not None:  # sel kosong tidak menghapus isian lama
                    setattr(target, kolom, nilai)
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
        pratinjau=[
            DosenInstansiOut.model_validate(d).model_copy(
                update={"sudah_ada": (d.jenis_identitas, d.nomor_identitas) in ada}
            )
            for d in data[:PRATINJAU]
        ],
    )


def _dari_isian(isian: DosenInstansiIn) -> DosenInstansi:
    """Satu isian formulir diperiksa dengan aturan yang sama seperti satu baris berkas."""
    nilai = isian.model_dump()
    nilai["minat_riset"] = ", ".join(isian.minat_riset or [])
    baris = [[(LABEL[k], False) for k in KOLOM], [(str(nilai[k] or ""), False) for k in KOLOM]]
    data, galat, _, _ = periksa(baris)
    if galat:
        raise ValidationFailed(". ".join(f"{LABEL.get(g.kolom or '', 'Data')}: {g.pesan}" for g in galat))
    return data[0]


def _audit(admin: Pengguna, aksi: str, dosen: DosenInstansi) -> LogAudit:
    return LogAudit(
        id=uuid.uuid4(),
        pelaku_id=admin.id,
        aksi=aksi,
        sasaran="dosen_instansi",
        sasaran_id=dosen.id,
        instansi_id=dosen.instansi_id,
        rincian={"jenis_identitas": dosen.jenis_identitas},
    )


def tambah_satu(repo: DosenInstansiRepo, admin: Pengguna, isian: DosenInstansiIn) -> DosenInstansiOut:
    instansi_id = instansi_milik(admin)
    dosen = _dari_isian(isian)
    if (dosen.jenis_identitas, dosen.nomor_identitas) in repo.per_identitas(instansi_id):
        raise Conflict("Dosen dengan NIDN atau NUPTK ini sudah ada di instansi Anda")
    dosen.id, dosen.instansi_id, dosen.diunggah_oleh = uuid.uuid4(), instansi_id, admin.id
    repo.tambah(dosen)
    repo.tambah(_audit(admin, "tambah_dosen_instansi", dosen))
    repo.simpan()
    return DosenInstansiOut.model_validate(dosen)


def ubah_satu(repo: DosenInstansiRepo, admin: Pengguna, dosen_id: uuid.UUID, isian: DosenInstansiIn) -> DosenInstansiOut:
    instansi_id = instansi_milik(admin)
    dosen = repo.satu(instansi_id, dosen_id)
    if dosen is None:
        raise NotFound("Data dosen tidak ditemukan")
    baru = _dari_isian(isian)
    kembar = repo.per_identitas(instansi_id).get((baru.jenis_identitas, baru.nomor_identitas))
    if kembar is not None and kembar.id != dosen.id:
        raise Conflict("NIDN atau NUPTK ini sudah dipakai dosen lain di instansi Anda")
    for kolom in ("jenis_identitas", "nomor_identitas", *_KOLOM_DATA):
        setattr(dosen, kolom, getattr(baru, kolom))
    repo.tambah(_audit(admin, "ubah_dosen_instansi", dosen))
    repo.simpan()
    return DosenInstansiOut.model_validate(dosen)


def ekspor(repo: DosenInstansiRepo, admin: Pengguna) -> bytes:
    """Semua dosen instansi dalam bentuk templat, sehingga bisa diperbaiki di Excel lalu diunggah kembali."""
    semua = sorted(repo.semua(instansi_milik(admin)), key=lambda d: d.nama.lower())
    baris = [
        [
            d.nama,
            d.email or "",
            d.nomor_identitas,
            *(getattr(d, k) or "" for k in KOLOM[3:7]),
            ", ".join(d.minat_riset or []),
            d.jenjang_target or "",
        ]
        for d in semua
    ]
    return _buku(baris)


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
    repo.tambah(_audit(admin, "hapus_dosen_instansi", dosen))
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
