"""Penelusuran portal informasi beasiswa: harian oleh penjadwal atau lewat scripts/temukan_dari_portal.py.

Portal hanya penunjuk jalan ke laman resmi (lihat temuan_portal). Setiap temuan divalidasi di laman resminya."""

import logging
import re
import threading
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from urllib.parse import urlparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, Pengaturan, Sumber
from app.rekomendasi.penyelenggara import tebak_negara
from app.rekomendasi.tautan import alamat_umum
from app.services import laman, pemantau_ai, temuan_portal, validasi_aturan

logger = logging.getLogger(__name__)

PORTAL = (
    "www.scholarshipsads.com",
    "www.scholars4dev.com",
    "opportunitydesk.org",
    "opportunitiescorners.com",
    "scholarshipscorner.website",
    "scholarshipunion.com",
    "www.opportunitiescircle.com",
    "greatyop.com",
    "scholarshiproar.com",
    "opportunitiesforyouth.org",
    "infobeasiswa.id",
    "indbeasiswa.com",
    "globalscholarships.com",
    "luarkampus.id",
    "www.wemakescholars.com",
)
# keterangan sasaran di portal ini kerap keliru, jadi keterbukaan bagi WNI hanya dinilai dari laman resminya
SASARAN_KELIRU = {"www.wemakescholars.com"}
URL_SUMBER = pemantau_ai.URL_TEMUAN_PORTAL
# sistem beasiswa internal kampus: kebanyakan bagi mahasiswa yang sudah terdaftar di sana, jadi hanya diantrekan bila
# lamannya menyatakan terbuka bagi pelamar internasional
KATALOG_INTERNAL = re.compile(
    r"(^|\.)(academicworks\.(com|ca|co\.uk)|awardspring\.com|scholarshipuniverse\.com)$"
    r"|^(awards\.mohawkcollege\.ca|financialaid\.wsu\.edu|www\.upei\.ca)$",
    re.IGNORECASE,
)
KUNCI_HARIAN = "temuan_portal_harian"
SEMUA_STATUS = ("menunggu_validasi", "terbit", "kedaluwarsa", "ditolak")
_ARTIKEL = re.compile(r"scholar|fellow|beasiswa|bursar|stipend|studentship|awards?-(for|at|in)", re.IGNORECASE)
_BUKAN_ARTIKEL = re.compile(
    r"/(tag|category|kategori|author|organi[sz]ation|university|universities|courses?|blogs?|page|subject"
    r"|regions?|countr(y|ies)|events?)/"
    r"|top-\d+|list-of|/best-|how-to|tips"
    r"|\d+-(best|scholarships)|(19|20)(0\d|1\d|2[0-5])(?!\d)",
    re.IGNORECASE,
)

BUKAN_WNI = re.compile(
    r"\b(for|to) (us|u\.s\.|american|african|nigerian|ghanaian|kenyan|indian|pakistani|south african)s?\b[ -]?"
    r"(citizens|nationals|students|researchers|women|youth|leaders|scholars|graduates)?|\bin african\b|for africans\b"
    r"|african (storytel|researchers|women|leaders)",
    re.IGNORECASE,
)


def kunci_alamat(url: str) -> str:
    p = urlparse(url)
    return f"{p.netloc.lower().removeprefix('www.')}{p.path.rstrip('/').lower()}?{p.query}"


def peta_situs(host: str, sejak: str) -> list[str]:
    """Alamat artikel beasiswa di peta situs, yang terbaru lebih dulu."""
    try:
        robots = laman.ambil_mentah(f"https://{host}/robots.txt")
    except laman.LamanGagal:
        robots = ""
    antre = re.findall(r"(?im)^sitemap:\s*(\S+)", robots)[:6] or [f"https://{host}/sitemap.xml"]
    hasil: dict[str, str] = {}
    for _ in range(40):
        if not antre:
            break
        try:
            xml = laman.ambil_mentah(antre.pop(0))
        except laman.LamanGagal:
            continue
        for blok in re.findall(r"(?s)<(?:url|sitemap)>(.*?)</(?:url|sitemap)>", xml):
            u = re.search(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)", blok)
            t = re.search(r"<lastmod>\s*(?:<!\[CDATA\[)?\s*(\d{4}-\d\d-\d\d)", blok)
            if not u:
                continue
            alamat, tanggal = u.group(1), t.group(1) if t else ""
            if alamat.endswith(".xml") or "sitemap" in alamat:
                if not re.search(r"category|tag|author|page-|image|event|course|organi", alamat):
                    antre.append(alamat)
            elif tanggal >= sejak and _ARTIKEL.search(alamat) and not _BUKAN_ARTIKEL.search(alamat):
                hasil[alamat] = tanggal
    return [u for u, _ in sorted(hasil.items(), key=lambda x: ("2027" in x[0], x[1]), reverse=True)]


def katalog_internal(url: str) -> bool:
    return bool(KATALOG_INTERNAL.search(urlparse(url).hostname or ""))


def periksa(url: str, kenal, hari_ini: date, tanpa_tenggat: bool = False) -> dict:
    """Satu artikel: hasil 'terbit' (data dari laman resmi), 'antre', atau alasan dilewati."""
    t = temuan_portal.baca_artikel(laman.ambil_dokumen(url).html, url)
    if t is None:
        return {"hasil": "bukan artikel beasiswa atau tanpa tautan resmi"}
    if urlparse(url).netloc in SASARAN_KELIRU:
        t.petunjuk.terbuka_wni = False
    dasar = {
        "nama": t.nama,
        "judul": t.judul,
        "artikel": url,
        "petunjuk": {**asdict(t.petunjuk), "tenggat": sorted(map(str, t.petunjuk.tenggat))},
    }
    if not temuan_portal.masih_buka(t, hari_ini):
        return {**dasar, "hasil": "tenggat lewat"}
    if kenal(t.nama, t.petunjuk.penyelenggara, t.tautan):
        return {**dasar, "hasil": "sudah ada"}
    antre = None
    for resmi in t.tautan:
        try:
            d = laman.ambil_dokumen(resmi, maks=pemantau_ai.POTONGAN * pemantau_ai.POTONGAN_MAKS)
        except laman.LamanGagal:
            continue
        internal = katalog_internal(resmi)
        if internal and not pemantau_ai.kalimat_terbuka(d.teks):
            continue
        b = SimpleNamespace(
            nama=t.nama, penyelenggara=t.petunjuk.penyelenggara, negara=None, jenjang=None, tautan_resmi=resmi
        )
        data = validasi_aturan.baca(b, d, hari_ini, t.petunjuk)
        tenggat = data and data["_tenggat"]
        if data and tenggat and tenggat > hari_ini and not alamat_umum(resmi):
            return {**dasar, "hasil": "terbit", "tautan": resmi, "data": data, "teks": pemantau_ai._cuplikan(d.teks, t.nama)}
        if (
            antre is None
            and (t.petunjuk.tenggat or tanpa_tenggat)
            and not alamat_umum(resmi)
            and temuan_portal.laman_program(t.nama, d)
        ):
            antre = {**dasar, "hasil": "antre", "tautan": resmi, "terbukti": internal}
    return antre or {**dasar, "hasil": "laman resmi tidak jelas", "tautan": t.tautan[0]}


def _sumber(sesi: Session) -> Sumber:
    sumber = sesi.scalar(select(Sumber).where(Sumber.url == URL_SUMBER))
    if sumber is None:
        sumber = Sumber(
            nama="Temuan lewat portal informasi", url=URL_SUMBER, jenis="tautan_keluar", negara=None, aktif=False
        )
        sesi.add(sumber)
        sesi.flush()
    return sumber


def simpan(
    sesi: Session, baris: list[dict], hari_ini: date, catat: Callable[[str, Beasiswa], None] | None = None
) -> Counter:
    """Menyimpan temuan: yang lengkap divalidasi sekarang, sisanya diantrekan. Pemanggil yang commit."""
    hitung: Counter[str] = Counter()
    baris = [r for r in baris if r["hasil"] in ("terbit", "antre")]
    if not baris:
        return hitung
    sumber = _sumber(sesi)
    semua = pemantau_ai.indeks_ganda(sesi, SEMUA_STATUS)
    terbit = pemantau_ai.indeks_ganda(sesi, ("terbit",))
    for r in baris:
        p, judul = r["petunjuk"], r.get("judul") or r["nama"]
        r["nama"] = temuan_portal.nama_program(r["nama"])
        p["penyelenggara"] = temuan_portal.penyelenggara_dari(r["nama"], p["penyelenggara"])
        if katalog_internal(r["tautan"]) and r["hasil"] == "antre" and not r.get("terbukti"):
            hitung["katalog internal kampus"] += 1
            continue
        if BUKAN_WNI.search(r["nama"]):
            hitung["bukan untuk WNI"] += 1
            continue
        if semua.cari(r["nama"], p["penyelenggara"], r["tautan"]):
            hitung["sudah ada"] += 1
            continue
        b = Beasiswa(
            sumber_id=sumber.id,
            nama=r["nama"][:300],
            penyelenggara=p["penyelenggara"],
            negara=tebak_negara(judul, p["penyelenggara"], r["tautan"], None),
            jenjang=p["jenjang"],
            tautan_resmi=r["tautan"],
            status="menunggu_validasi",
            alasan_ditandai="Ditemukan lewat portal, menunggu validasi",
            tanggal_diperiksa=datetime.now(UTC),
            sidik_isi=pemantau_ai._sidik(r["nama"], r["tautan"]),
        )
        sesi.add(b)
        sesi.flush()
        hasil = "antre"
        if r["hasil"] == "terbit":
            data = {**r["data"], "_tenggat": date.fromisoformat(r["data"]["_tenggat"])}
            data["_syarat"] = [tuple(x) for x in data["_syarat"]]
            hasil = pemantau_ai.validasi_beasiswa(sesi, get_settings(), b, hari_ini, r["teks"], terbit, data=data)
        semua.tambah(b.id, b.nama, b.penyelenggara, b.tautan_resmi)
        hitung[hasil] += 1
        if catat:
            catat(hasil, b)
    return hitung


def pengenal(sesi: Session) -> Callable[[str, str | None, list[str]], bool]:
    """Fungsi "sudah pernah ada?" menurut alamat, nama, dan penyelenggara; yang baru langsung diingat."""
    indeks = pemantau_ai.indeks_ganda(sesi, SEMUA_STATUS)
    alamat = {kunci_alamat(u) for u in sesi.scalars(select(Beasiswa.tautan_resmi))}
    kunci = threading.Lock()

    def kenal(nama: str, penyelenggara: str | None, tautan: list[str]) -> bool:
        with kunci:
            if kunci_alamat(tautan[0]) in alamat or indeks.cari(nama, penyelenggara, tautan[0]):
                return True
            indeks.tambah(nama, nama, penyelenggara, tautan[0])
            return False

    return kenal


def telusuri_harian(
    sesi: Session, hari_ini: date, portal: tuple[str, ...] = PORTAL, sekali: int = 3, batas: int = 60
) -> Counter:
    """Artikel baru sejak penelusuran terakhir pada beberapa portal yang belum ditelusuri hari ini."""
    catatan = sesi.get(Pengaturan, KUNCI_HARIAN)
    terakhir: dict[str, str] = dict(catatan.nilai) if catatan else {}
    giliran = sorted((h for h in portal if terakhir.get(h, "") < str(hari_ini)), key=lambda h: terakhir.get(h, ""))[:sekali]
    hitung: Counter[str] = Counter()
    kenal = pengenal(sesi) if giliran else None
    sesi.commit()  # tidak menahan transaksi selama membaca laman
    for host in giliran:
        sejak = terakhir.get(host) or str(hari_ini - timedelta(days=3))
        hasil = []
        for u in peta_situs(host, sejak)[:batas]:
            try:
                hasil.append(periksa(u, kenal, hari_ini, tanpa_tenggat=True))
            except laman.LamanGagal:
                hitung["gagal dibuka"] += 1
            except Exception:
                logger.exception("Artikel portal gagal diperiksa")
                hitung["galat"] += 1
            time.sleep(1)
        hitung.update(simpan(sesi, hasil, hari_ini))
        terakhir[host] = str(hari_ini)
        if catatan is None:
            catatan = Pengaturan(kunci=KUNCI_HARIAN, nilai={})
            sesi.add(catatan)
        catatan.nilai = dict(terakhir)
        sesi.commit()
    if giliran:
        logger.info("Penelusuran portal %s: %s", giliran, dict(hitung))
    return hitung
