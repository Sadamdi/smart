"""Menggabungkan kelayakan dan kemiripan menjadi daftar rekomendasi terurut. Murni, tanpa basis data."""

import re
import uuid
from dataclasses import dataclass
from datetime import date

from app.rekomendasi.embedding import Pengemas, PengemasHash, kemiripan, teks_beasiswa, teks_profil
from app.rekomendasi.kelayakan import (
    BELUM,
    HAMPIR,
    MEMENUHI,
    HasilKelayakan,
    ProfilKelayakan,
    nilai_kelayakan,
)
from app.rekomendasi.konfigurasi import BOBOT

URUTAN_KATEGORI = {MEMENUHI: 0, HAMPIR: 1, BELUM: 2}


@dataclass
class MasukanBeasiswa:
    id: uuid.UUID
    nama: str
    penyelenggara: str | None
    manfaat: str | None
    tenggat: date | None
    syarat: list[tuple[str, dict | None]]
    negara: str | None = None


# Pengurang skor bila wilayah beasiswa berbeda dari tujuan studi yang dipilih dosen. Tidak mengubah kategori kelayakan,
# hanya urutan, karena dosen tetap boleh mendaftar beasiswa di luar tujuan awalnya.
PENGALI_BEDA_TUJUAN = 0.85


def _luar_negeri(negara: str | None) -> bool:
    n = (negara or "").strip().lower()
    return bool(n) and "indonesia" not in n


def _catatan_tujuan(profil: ProfilKelayakan, negara: str | None) -> str | None:
    if profil.tujuan_studi == "dalam_negeri" and _luar_negeri(negara):
        return "Beasiswa luar negeri, sedangkan tujuan studi Anda di dalam negeri"
    if profil.tujuan_studi == "luar_negeri" and not _luar_negeri(negara):
        return "Beasiswa dalam negeri, sedangkan tujuan studi Anda di luar negeri"
    return None


# Kepercayaan pada skor kelayakan menurut jumlah syarat terukur: 0 syarat 0,5, satu 0,67, dua 0,83, tiga atau lebih 1.
# Beasiswa yang baru satu syaratnya terbaca tidak lagi mengungguli beasiswa yang syaratnya lengkap. Kategori tidak berubah.
TERUKUR_PENUH = 3


def kepercayaan(jumlah_terukur: int) -> float:
    return 0.5 + 0.5 * min(max(jumlah_terukur, 0), TERUKUR_PENUH) / TERUKUR_PENUH


_KATA_UMUM = {"beasiswa", "scholarship", "scholarships", "program", "programme", "the", "of", "for", "dan", "and"}
_TAHUN = re.compile(r"\b(19|20)\d{2}(/\d{2,4})?\b")


def kunci_nama(nama: str) -> tuple[str, ...]:
    """Kata penting nama program tanpa tahun, tanda baca, dan kata umum, untuk mengenali program yang tercatat ganda."""
    teks = _TAHUN.sub(" ", nama.lower())
    kata = re.findall(r"[a-z0-9]+", teks)
    return tuple(sorted({k for k in kata if k not in _KATA_UMUM}))


# Kata yang membedakan jalur atau jenjang: dua nama yang hanya berbeda pada kata ini adalah program yang berbeda.
_PEMBEDA = {
    "graduate", "under", "undergraduate", "master", "masters", "magister", "sarjana", "doctoral", "doktor", "doktoral",
    "phd", "postdoctoral", "postdoc", "research", "short", "course", "courses", "diploma", "s1", "s2", "s3", "d3", "d4",
}  # fmt: skip


def _mirip_nama(a: tuple[str, ...], b: tuple[str, ...]) -> bool:
    if not a or not b:
        return False
    sa, sb = set(a), set(b)
    if (sa ^ sb) & _PEMBEDA:
        return False
    kecil = min(len(sa), len(sb))
    # nama pendek harus persis; nama panjang boleh berbeda satu atau dua kata (mis. nama gelombang atau singkatan)
    if kecil < 3:
        return sa == sb
    return len(sa & sb) / len(sa | sb) >= 0.8


# Program ganda dicari secara longgar hanya di bagian atas daftar agar biaya tetap kecil; sisanya cukup kunci persis.
BATAS_GANDA_LONGGAR = 200


def buang_ganda(hasil: list["HasilRekomendasi"], nama: dict[uuid.UUID, str]) -> list["HasilRekomendasi"]:
    """Mempertahankan satu baris per program, yaitu yang urutannya paling atas, untuk daftar yang sudah terurut."""
    tersimpan: list[HasilRekomendasi] = []
    kunci_ada: set[tuple[str, ...]] = set()
    atas: list[tuple[str, ...]] = []
    for r in hasil:
        k = kunci_nama(nama.get(r.beasiswa_id, ""))
        if k and k in kunci_ada:
            continue
        if k and len(atas) < BATAS_GANDA_LONGGAR and any(_mirip_nama(k, x) for x in atas):
            continue
        if k:
            kunci_ada.add(k)
            if len(atas) < BATAS_GANDA_LONGGAR:
                atas.append(k)
        tersimpan.append(r)
    return tersimpan


@dataclass
class HasilRekomendasi:
    beasiswa_id: uuid.UUID
    kategori: str
    skor: float
    skor_kelayakan: float
    skor_kemiripan: float
    alasan: list[str]
    catatan_kekurangan: list[str]
    tenggat: date | None


def susun(
    profil: ProfilKelayakan,
    minat: list[str] | None,
    program_studi: str | None,
    beasiswa: list[MasukanBeasiswa],
    hari_ini: date,
    pengemas: Pengemas | None = None,
    kondisi_khusus: list[str] | None = None,
    catatan: str | None = None,
) -> list[HasilRekomendasi]:
    pengemas = pengemas or PengemasHash()
    vek_profil = pengemas.kemas(teks_profil(minat, program_studi, profil.jenjang, kondisi_khusus, catatan))
    hasil: list[HasilRekomendasi] = []
    for b in beasiswa:
        if b.tenggat is not None and b.tenggat < hari_ini:
            continue
        kel: HasilKelayakan = nilai_kelayakan(b.syarat, profil, hari_ini)
        mirip = kemiripan(vek_profil, pengemas.kemas(teks_beasiswa(b.nama, b.penyelenggara, b.manfaat)))
        alasan = list(kel.alasan)
        if mirip >= 0.15:
            alasan.append("Minat dan program studi mirip dengan fokus beasiswa")
        skor = BOBOT.kelayakan * kel.skor * kepercayaan(kel.jumlah_terukur) + BOBOT.kemiripan * mirip
        kurang = list(kel.catatan_kekurangan)
        beda_tujuan = _catatan_tujuan(profil, b.negara)
        if beda_tujuan:
            skor *= PENGALI_BEDA_TUJUAN
            kurang.append(beda_tujuan)
        hasil.append(
            HasilRekomendasi(
                b.id,
                kel.kategori,
                round(skor, 4),
                round(kel.skor, 4),
                round(mirip, 4),
                alasan,
                kurang,
                b.tenggat,
            )
        )
    hasil.sort(key=lambda r: (URUTAN_KATEGORI[r.kategori], -r.skor, r.tenggat or date.max))
    return buang_ganda(hasil, {b.id: b.nama for b in beasiswa})
