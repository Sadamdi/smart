"""Menggabungkan kelayakan dan kemiripan menjadi daftar rekomendasi terurut. Murni, tanpa basis data."""

import uuid
from dataclasses import dataclass
from datetime import date

from app.rekomendasi.embedding import (
    Pengemas,
    PengemasHash,
    kemas_jarang,
    kemiripan,
    kemiripan_jarang,
    teks_beasiswa,
    teks_profil,
)
from app.rekomendasi.ganda import ciri, sama_program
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
    tautan: str | None = None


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


# Program ganda dicari secara longgar hanya di bagian atas daftar agar biaya tetap kecil; sisanya per kelompok kata.
BATAS_GANDA_LONGGAR = 200


def kunci_nama(nama: str) -> tuple[str, ...]:
    """Kata penting nama program (setelah padanan lintas bahasa), tanpa tahun, untuk mengelompokkan calon program ganda."""
    c = ciri(nama)
    return tuple(sorted(c.kata | {f"#{x}" for x in c.angka} | {f"~{x}" for x in c.romawi}))


def buang_ganda(hasil: list["HasilRekomendasi"], beasiswa: dict[uuid.UUID, "MasukanBeasiswa"]) -> list["HasilRekomendasi"]:
    """Mempertahankan satu baris per program, yaitu yang urutannya paling atas, untuk daftar yang sudah terurut.
    Aturan program sama ada di app/rekomendasi/ganda.py (pembeda angka, angkatan, jalur, tahun, dan nama generik)."""
    tersimpan: list[HasilRekomendasi] = []
    per_kunci: dict[tuple[str, ...], list[MasukanBeasiswa]] = {}
    atas: list[MasukanBeasiswa] = []

    def sama(x: MasukanBeasiswa, y: MasukanBeasiswa) -> bool:
        return sama_program(x.nama, y.nama, x.penyelenggara, y.penyelenggara, x.tautan, y.tautan)

    for r in hasil:
        b = beasiswa.get(r.beasiswa_id)
        if b is None:
            tersimpan.append(r)
            continue
        k = kunci_nama(b.nama)
        if any(sama(b, x) for x in per_kunci.get(k, [])):
            continue
        if len(atas) < BATAS_GANDA_LONGGAR and any(sama(b, x) for x in atas):
            continue
        per_kunci.setdefault(k, []).append(b)
        if len(atas) < BATAS_GANDA_LONGGAR:
            atas.append(b)
        tersimpan.append(r)
    return tersimpan


def _jenjang_program(syarat: list[tuple[str, dict | None]]) -> set[str]:
    hasil: set[str] = set()
    for j, b in syarat:
        if j == "jenjang":
            nilai = (b or {}).get("nilai")
            hasil |= {str(x) for x in (nilai if isinstance(nilai, list) else [nilai] if nilai else [])}
    return hasil


def _catatan_target(profil: ProfilKelayakan, syarat: list[tuple[str, dict | None]]) -> str | None:
    """Dosen boleh mengambil program sejenjang pendidikan terakhirnya, tetapi program yang sesuai target didahulukan."""
    if profil.peran != "dosen" or not profil.jenjang_tuju:
        return None
    jenjang = _jenjang_program(syarat)
    if not jenjang or jenjang & set(profil.jenjang_tuju):
        return None
    return f"Program jenjang {', '.join(sorted(jenjang))}, sedangkan target Anda {', '.join(profil.jenjang_tuju)}"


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
    hash_saja = type(pengemas) is PengemasHash  # jalur cepat: vektor jarang dari cache, hasil sama dengan kemas()
    vek_profil = pengemas.kemas(teks_profil(minat, program_studi, profil.jenjang, kondisi_khusus, catatan))
    hasil: list[HasilRekomendasi] = []
    for b in beasiswa:
        if b.tenggat is not None and b.tenggat < hari_ini:
            continue
        kel: HasilKelayakan = nilai_kelayakan(b.syarat, profil, hari_ini)
        teks_b = teks_beasiswa(b.nama, b.penyelenggara, b.manfaat)
        mirip = (
            kemiripan_jarang(vek_profil, kemas_jarang(teks_b))
            if hash_saja
            else kemiripan(vek_profil, pengemas.kemas(teks_b))
        )
        alasan = list(kel.alasan)
        if mirip >= 0.15:
            alasan.append("Minat dan program studi mirip dengan fokus beasiswa")
        skor = BOBOT.kelayakan * kel.skor * kepercayaan(kel.jumlah_terukur) + BOBOT.kemiripan * mirip
        kurang = list(kel.catatan_kekurangan)
        beda_tujuan = _catatan_tujuan(profil, b.negara)
        if beda_tujuan:
            skor *= PENGALI_BEDA_TUJUAN
            kurang.append(beda_tujuan)
        beda_target = _catatan_target(profil, b.syarat)
        if beda_target:
            skor *= PENGALI_BEDA_TUJUAN
            kurang.append(beda_target)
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
    return buang_ganda(hasil, {b.id: b for b in beasiswa})
