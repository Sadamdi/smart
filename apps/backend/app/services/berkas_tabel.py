"""Pembaca tabel sederhana untuk unggah massal: CSV dan XLSX lembar pertama, hanya dengan pustaka bawaan Python.

Setiap sel dikembalikan sebagai (teks, angka). Penanda angka dipakai untuk memberi petunjuk ketika Excel menyimpan nomor
identitas sebagai angka, sehingga nol di depan hilang atau digit ke-16 dibulatkan.
"""

import csv
import io
import posixpath
import re
import zipfile
from decimal import Decimal, InvalidOperation
from xml.etree import ElementTree as ET

from app.core.errors import ValidationFailed

Sel = tuple[str, bool]
Baris = list[Sel]

UKURAN_MAKS = 2 * 1024 * 1024
_ISI_ZIP_MAKS = 25 * 1024 * 1024
_ENTRI_ZIP_MAKS = 200
_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_RUJUKAN = re.compile(r"^([A-Z]+)(\d+)$")


def baca(nama_berkas: str, isi: bytes) -> list[Baris]:
    if len(isi) > UKURAN_MAKS:
        raise ValidationFailed("Berkas melebihi 2 MB. Pecah menjadi beberapa berkas")
    if not isi.strip():
        raise ValidationFailed("Berkas kosong")
    nama = nama_berkas.lower()
    if nama.endswith(".xlsx") or isi[:2] == b"PK":
        return _baca_xlsx(isi)
    if nama.endswith((".csv", ".txt", ".tsv")):
        return _baca_csv(isi)
    raise ValidationFailed("Format berkas belum didukung. Gunakan CSV atau XLSX")


def _teks(isi: bytes) -> str:
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return isi.decode(enc)
        except UnicodeDecodeError:
            continue
    return isi.decode("latin-1")


def _baca_csv(isi: bytes) -> list[Baris]:
    teks = _teks(isi)
    baris_pertama = teks.splitlines()[0] if teks else ""
    # Excel berbahasa Indonesia biasanya memakai titik koma sebagai pemisah.
    pemisah = max(",;\t", key=baris_pertama.count)
    pembaca = csv.reader(io.StringIO(teks, newline=""), delimiter=pemisah)
    try:
        return [[(sel.strip(), False) for sel in baris] for baris in pembaca]
    except csv.Error as exc:
        raise ValidationFailed(f"CSV tidak dapat dibaca: {exc}") from exc


def _xml(z: zipfile.ZipFile, nama: str) -> ET.Element:
    data = z.read(nama)
    if b"<!DOCTYPE" in data[:2048].upper() or b"<!ENTITY" in data.upper():
        raise ValidationFailed("Isi XLSX tidak dikenali")
    return ET.fromstring(data)  # noqa: S314 - DTD dan entitas ditolak di atas


def _lembar_pertama(z: zipfile.ZipFile, daftar: set[str]) -> str:
    try:
        buku = _xml(z, "xl/workbook.xml")
        lembar = buku.find("m:sheets/m:sheet", _NS)
        relasi = _xml(z, "xl/_rels/workbook.xml.rels")
        if lembar is not None:
            rid = lembar.get(_REL)
            for r in relasi:
                if r.get("Id") == rid:
                    target = r.get("Target", "").lstrip("/")
                    path = target if target.startswith("xl/") else posixpath.normpath("xl/" + target)
                    if path in daftar:
                        return path
    except KeyError:
        pass
    lembar_ada = sorted(n for n in daftar if n.startswith("xl/worksheets/") and n.endswith(".xml"))
    if not lembar_ada:
        raise ValidationFailed("XLSX tidak memiliki lembar kerja")
    return lembar_ada[0]


def _kolom(huruf: str) -> int:
    n = 0
    for c in huruf:
        n = n * 26 + (ord(c) - 64)
    return n - 1


def _angka(v: str) -> str:
    try:
        d = Decimal(v)
    except InvalidOperation:
        return v
    if d == d.to_integral_value():
        return str(int(d))
    return format(d.normalize(), "f")


def _baca_xlsx(isi: bytes) -> list[Baris]:
    try:
        z = zipfile.ZipFile(io.BytesIO(isi))
    except zipfile.BadZipFile as exc:
        raise ValidationFailed("XLSX rusak atau bukan XLSX") from exc
    with z:
        info = z.infolist()
        if len(info) > _ENTRI_ZIP_MAKS or sum(i.file_size for i in info) > _ISI_ZIP_MAKS:
            raise ValidationFailed("Isi XLSX terlalu besar")
        daftar = {i.filename for i in info}
        bersama: list[str] = []
        if "xl/sharedStrings.xml" in daftar:
            for si in _xml(z, "xl/sharedStrings.xml").findall("m:si", _NS):
                bersama.append("".join(t.text or "" for t in si.iter(f"{{{_NS['m']}}}t")))
        lembar = _xml(z, _lembar_pertama(z, daftar))

    hasil: list[Baris] = []
    for row in lembar.iterfind("m:sheetData/m:row", _NS):
        baris: dict[int, Sel] = {}
        for i, c in enumerate(row.findall("m:c", _NS)):
            m = _RUJUKAN.match(c.get("r", ""))
            idx = _kolom(m.group(1)) if m else i
            jenis = c.get("t")
            v = c.find("m:v", _NS)
            nilai = v.text if v is not None and v.text is not None else ""
            if jenis == "s":
                teks, angka = (bersama[int(nilai)] if nilai.isdigit() and int(nilai) < len(bersama) else ""), False
            elif jenis == "inlineStr":
                teks, angka = "".join(t.text or "" for t in c.iter(f"{{{_NS['m']}}}t")), False
            elif jenis in ("str", "b", "e"):
                teks, angka = nilai, False
            else:
                teks, angka = (_angka(nilai), True) if nilai else ("", False)
            baris[idx] = (teks.strip(), angka)
        if baris:
            nomor = int(row.get("r", len(hasil) + 1))
            while len(hasil) < nomor - 1:  # baris kosong yang tidak ditulis Excel
                hasil.append([])
            hasil.append([baris.get(k, ("", False)) for k in range(max(baris) + 1)])
    return hasil
