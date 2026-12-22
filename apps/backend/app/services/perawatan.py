"""Perawatan data beasiswa dan sumber yang dijalankan penjadwal atau skrip: menandai beasiswa lewat tenggat sebagai
kedaluwarsa, mencatat kegagalan beruntun sumber, dan menebak jenjang dari nama program bila kolom jenjang kosong."""

import re
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models import Beasiswa, Sumber
from app.rekomendasi.kelayakan import program_pascadoktoral


def lewat_tenggat(sesi: Session, hari_ini: date) -> list[Beasiswa]:
    """Beasiswa terbit yang tenggatnya sudah lewat. Hari tenggat sendiri masih dianggap terbuka."""
    return list(
        sesi.scalars(
            select(Beasiswa)
            .where(Beasiswa.status == "terbit", Beasiswa.tenggat.is_not(None), Beasiswa.tenggat < hari_ini)
            .order_by(Beasiswa.tenggat)
        )
    )


def tandai_kedaluwarsa(sesi: Session, hari_ini: date) -> int:
    """Mengubah beasiswa terbit yang tenggatnya lewat menjadi kedaluwarsa. Aman diulang; mengembalikan jumlah yang diubah."""
    baris = lewat_tenggat(sesi, hari_ini)
    for b in baris:
        b.status = "kedaluwarsa"
    sesi.flush()
    return len(baris)


def catat_hasil_sumber(sumber: Sumber, berhasil: bool) -> None:
    """Status perayapan terakhir dan jumlah gagal beruntun; berhasil sekali mengembalikan hitungan ke nol."""
    sumber.status_terakhir = "berhasil" if berhasil else "gagal"
    sumber.gagal_beruntun = 0 if berhasil else (sumber.gagal_beruntun or 0) + 1


# Jenjang yang tertulis jelas pada nama program. Hanya dipakai untuk mengisi kolom jenjang yang kosong.
_POLA_JENJANG = (
    ("S1", re.compile(r"\b(s-?1|sarjana|undergraduate|under graduate|bachelor|lisans)\b")),
    ("S2", re.compile(r"\b(s-?2|magister|master|masters|yuksek lisans|graduate)\b")),
    ("S3", re.compile(r"\b(s-?3|doktor|doktoral|doctoral|doctorate|phd|ph\.d)\b")),
    ("D3", re.compile(r"\b(d-?3|diploma 3|diploma iii)\b")),
    ("D4", re.compile(r"\b(d-?4|diploma 4|diploma iv|sarjana terapan)\b")),
)


def jenjang_dari_nama(nama: str) -> list[str] | None:
    """Jenjang yang disebut nama program, misalnya Beasiswa Unggulan Keagamaan Magister dan Doktor menjadi S2 dan S3."""
    if program_pascadoktoral(nama):
        return ["pascadoktoral"]
    teks = nama.lower()
    if "undergraduate" in teks or "under graduate" in teks:
        teks = teks.replace("undergraduate", " sarjana ").replace("under graduate", " sarjana ")
    if "yuksek lisans" in teks or "yüksek lisans" in teks:
        teks = teks.replace("yüksek lisans", " magister ").replace("yuksek lisans", " magister ")
    hasil = [j for j, pola in _POLA_JENJANG if pola.search(teks)]
    return hasil or None


def _kosong(sesi: Session) -> list[Beasiswa]:
    return list(
        sesi.scalars(
            select(Beasiswa)
            .where(Beasiswa.status == "terbit", (Beasiswa.jenjang.is_(None)) | (Beasiswa.tenggat.is_(None)))
            .order_by(Beasiswa.dibuat_pada)
        )
    )


def lengkapi_dengan_aturan(sesi: Session) -> list[tuple[Beasiswa, dict]]:
    """Tahap tanpa AI: jenjang kosong diisi dari nama program. Mengubah objek di sesi; pemanggil yang menyimpan."""
    rencana: list[tuple[Beasiswa, dict]] = []
    for b in _kosong(sesi):
        if b.jenjang:
            continue
        jenjang = jenjang_dari_nama(b.nama)
        if jenjang:
            b.jenjang = jenjang
            rencana.append((b, {"jenjang": jenjang}))
    sesi.flush()
    return rencana


def lengkapi_dengan_ai(sesi: Session, settings: Settings, hari_ini: date, batas: int = 20) -> list[tuple[Beasiswa, dict]]:
    """Tahap AI: membaca ulang laman resmi untuk beasiswa yang jenjang atau tenggatnya kosong, paling banyak `batas`.
    Hanya kolom kosong yang diisi; tenggat wajib disertai kutipan persis dari laman. Beasiswa yang lamannya gagal dibaca
    atau tidak lagi menjelaskan program itu dilewati."""
    from app.core.errors import UpstreamUnavailable, ValidationFailed
    from app.models import Persyaratan
    from app.services import laman, llm
    from app.services import pemantau_ai as p

    rencana: list[tuple[Beasiswa, dict]] = []
    for b in _kosong(sesi)[:batas]:
        try:
            penuh = laman.ambil_teks(b.tautan_resmi, maks=p.POTONGAN * p.POTONGAN_MAKS)
        except laman.LamanGagal:
            continue
        teks = p._cuplikan(penuh, b.nama)
        if len(teks) < 80:
            continue
        try:
            data = p._json_dari(
                llm.tanya(
                    settings,
                    p.SISTEM,
                    p.PROMPT_DETAIL.format(nama=b.nama, url=b.tautan_resmi, jenis=sorted(p._JENIS_SYARAT), teks=teks),
                    timeout=90,
                )
            )
        except ValidationFailed:
            continue
        except UpstreamUnavailable:
            break  # layanan AI mati: hentikan, sisanya dicoba pada jalan berikutnya
        if data.get("ini_beasiswa") is not True:
            continue
        ubah: dict = {}
        if not b.jenjang:
            jenjang = p._jenjang_sah(data.get("jenjang"))
            if jenjang:
                b.jenjang = jenjang
                ubah["jenjang"] = jenjang
        if b.tenggat is None:
            tenggat = p.tenggat_terverifikasi(data.get("tenggat"), data.get("kutipan_tenggat"), teks)
            if tenggat is not None:
                b.tenggat = tenggat
                ubah["tenggat"] = tenggat.isoformat()
                if tenggat < hari_ini:
                    b.status = "kedaluwarsa"
                    ubah["status"] = "kedaluwarsa"
        ada_syarat = sesi.scalar(select(Persyaratan.id).where(Persyaratan.beasiswa_id == b.id).limit(1))
        if ada_syarat is None:
            syarat = [s for s in (p.syarat_valid(x, teks) for x in (data.get("persyaratan") or [])[:30]) if s]
            if syarat:
                p._simpan_syarat(sesi, b, syarat, (data.get("berkas") or [])[:15])
                ubah["syarat"] = len(syarat)
        if ubah:
            rencana.append((b, ubah))
        sesi.flush()
    return rencana
