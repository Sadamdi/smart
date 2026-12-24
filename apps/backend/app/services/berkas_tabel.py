"""Pembaca dan penulis tabel sederhana: CSV dan XLSX lembar pertama, hanya dengan pustaka bawaan Python.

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
from xml.sax.saxutils import escape

from app.core.errors import ValidationFailed

Sel = tuple[str, bool]
Baris = list[Sel]

UKURAN_MAKS = 2 * 1024 * 1024
_ISI_ZIP_MAKS = 25 * 1024 * 1024
_ENTRI_ZIP_MAKS = 200
_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_BARIS_XLSX_MAKS = 20_000
_KOLOM_XLSX_MAKS = 200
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
    if isi[:2] in (b"\xff\xfe", b"\xfe\xff"):  # "Unicode Text" dari Excel
        return isi.decode("utf-16", "ignore")
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return isi.decode(enc)
        except UnicodeDecodeError:
            continue
    return isi.decode("latin-1")


def _sel_csv(sel: str) -> str:
    """Membuang bungkus ="..." yang dipakai sebagian aplikasi agar nol di depan tidak hilang."""
    sel = sel.strip()
    return sel[2:-1].strip() if sel.startswith('="') and sel.endswith('"') else sel


def _baca_csv(isi: bytes) -> list[Baris]:
    teks = _teks(isi)
    baris_pertama = next((b for b in teks.splitlines() if b.strip()), "")
    # Excel berbahasa Indonesia biasanya memakai titik koma sebagai pemisah.
    pemisah = max(",;\t", key=baris_pertama.count)
    pembaca = csv.reader(io.StringIO(teks, newline=""), delimiter=pemisah)
    try:
        return [[(_sel_csv(sel), False) for sel in baris] for baris in pembaca]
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
    if not d.is_finite() or abs(d.adjusted()) > 30:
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
            if idx >= _KOLOM_XLSX_MAKS:
                continue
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
            nomor = int(r) if (r := row.get("r", "")).isdigit() else len(hasil) + 1
            if nomor > _BARIS_XLSX_MAKS:  # nomor baris buatan tidak boleh menghabiskan memori
                raise ValidationFailed("Data di XLSX terlalu jauh ke bawah. Pindahkan ke baris paling atas")
            while len(hasil) < nomor - 1:  # baris kosong yang tidak ditulis Excel
                hasil.append([])
            hasil.append([baris.get(k, ("", False)) for k in range(max(baris) + 1)])
    return hasil


# ---------- penulis XLSX ----------

_TIPE = "application/vnd.openxmlformats-officedocument.spreadsheetml"
_DOK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PAKET = "http://schemas.openxmlformats.org/package/2006"
_KEPALA_XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
# gaya 0 biasa, 1 kepala kolom, 2 teks (nol di depan aman), 3 teks panjang yang dilipat
_GAYA = (
    f'<styleSheet xmlns="{_NS["m"]}">'
    '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
    '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts>'
    '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
    '<fill><patternFill patternType="solid"><fgColor rgb="FF1F5FD6"/></patternFill></fill></fills>'
    '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
    '<cellXfs count="4"><xf xfId="0"/>'
    '<xf fontId="1" fillId="2" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center"/></xf>'
    '<xf numFmtId="49" xfId="0" applyNumberFormat="1"/>'
    '<xf xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>'
)


def _huruf(i: int) -> str:
    h = ""
    i += 1
    while i:
        i, sisa = divmod(i - 1, 26)
        h = chr(65 + sisa) + h
    return h


def tulis_xlsx(lembar: list[tuple[str, list[list[str]], list[int], int, dict[int, list[str]]]]) -> bytes:
    """Buku kerja berisi teks. Tiap lembar: (nama, baris dengan baris pertama sebagai judul, lebar kolom, gaya isi,
    pilihan tarik-turun per kolom). Semua sel ditulis sebagai teks, jadi isinya tidak pernah dijalankan sebagai rumus."""

    def satu(baris: list[list[str]], lebar: list[int], gaya: int, pilihan: dict[int, list[str]]) -> str:
        kolom = "".join(
            f'<col min="{i}" max="{i}" width="{w}" style="{gaya}" customWidth="1"/>' for i, w in enumerate(lebar, 1)
        )
        isi = "".join(
            f'<row r="{r}">'
            + "".join(
                f'<c r="{_huruf(c)}{r}" s="{1 if r == 1 else gaya}" t="inlineStr"><is>'
                f'<t xml:space="preserve">{escape(_layak(v))}</t></is></c>'
                for c, v in enumerate(b)
                if v
            )
            + "</row>"
            for r, b in enumerate(baris, 1)
        )
        validasi = "".join(
            f'<dataValidation type="list" allowBlank="1" showErrorMessage="1" sqref="{_huruf(c)}2:{_huruf(c)}5001">'
            f'<formula1>"{escape(",".join(p))}"</formula1></dataValidation>'
            for c, p in pilihan.items()
        )
        return (
            f'{_KEPALA_XML}<worksheet xmlns="{_NS["m"]}"><sheetViews><sheetView workbookViewId="0">'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
            f"<cols>{kolom}</cols><sheetData>{isi}</sheetData>"
            + (f'<dataValidations count="{len(pilihan)}">{validasi}</dataValidations>' if pilihan else "")
            + "</worksheet>"
        )

    nomor = range(1, len(lembar) + 1)
    berkas = {
        "[Content_Types].xml": f'<Types xmlns="{_PAKET}/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        f'<Override PartName="/xl/workbook.xml" ContentType="{_TIPE}.sheet.main+xml"/>'
        f'<Override PartName="/xl/styles.xml" ContentType="{_TIPE}.styles+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{n}.xml" ContentType="{_TIPE}.worksheet+xml"/>' for n in nomor)
        + "</Types>",
        "_rels/.rels": f'<Relationships xmlns="{_PAKET}/relationships">'
        f'<Relationship Id="rId1" Type="{_DOK}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="{_NS["m"]}" xmlns:r="{_DOK}"><sheets>'
        + "".join(f'<sheet name="{escape(x[0])}" sheetId="{n}" r:id="rId{n}"/>' for n, x in zip(nomor, lembar, strict=True))
        + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{_PAKET}/relationships">'
        + "".join(f'<Relationship Id="rId{n}" Type="{_DOK}/worksheet" Target="worksheets/sheet{n}.xml"/>' for n in nomor)
        + f'<Relationship Id="rId{len(lembar) + 1}" Type="{_DOK}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": _GAYA,
    }
    keluar = io.BytesIO()
    with zipfile.ZipFile(keluar, "w", zipfile.ZIP_DEFLATED) as z:
        for nama, isi in berkas.items():
            z.writestr(nama, isi if isi.startswith("<?xml") else _KEPALA_XML + isi)
        for n, (_, baris, lebar, gaya, pilihan) in zip(nomor, lembar, strict=True):
            z.writestr(f"xl/worksheets/sheet{n}.xml", satu(baris, lebar, gaya, pilihan))
    return keluar.getvalue()


def _layak(v: str) -> str:
    """Karakter kendali tidak sah di XML dan membuat Excel menolak berkasnya."""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", v)
