"""Pengambilan laman publik secara aman untuk pemantau dan validasi AI.

Hanya http(s), menolak alamat internal (SSRF), mematuhi robots.txt, membatasi ukuran, dan mengubah HTML menjadi teks
dengan tautan tetap terbaca. Isi laman adalah data tidak tepercaya: tidak pernah dijalankan dan tidak dianggap perintah.
"""

import io
import ipaddress
import re
import socket
import threading
import time
from dataclasses import dataclass
from html import unescape
from urllib import robotparser
from urllib.parse import urljoin, urlparse

import httpx

from app.rekomendasi.tautan import beranda

USER_AGENT = "SMARTBot/1.0 (+proyek kuliah UIN Malang; pemantau beasiswa)"
UKURAN_MAKS = 1_500_000
UKURAN_PDF_MAKS = 8_000_000
HALAMAN_PDF_MAKS = 30
TEKS_MAKS = 14000
LONCAT_MAKS = 3
JEDA_MAKS_DETIK = 60.0  # Crawl-delay robots.txt dipatuhi sampai batas ini agar satu sumber tidak menahan putaran

_jeda_host: dict[str, float] = {}
_akses_host: dict[str, float] = {}
_kunci_jeda = threading.Lock()


def _tunggu_giliran(url: str) -> None:
    """Menunggu sampai Crawl-delay host (dari robots.txt) terlewati sejak pengambilan terakhir ke host yang sama."""
    host = urlparse(url).netloc.lower()
    with _kunci_jeda:
        jeda = _jeda_host.get(host, 0.0)
        tunggu = _akses_host.get(host, 0.0) + jeda - time.monotonic()
        _akses_host[host] = time.monotonic() + max(tunggu, 0.0)
    if tunggu > 0:
        time.sleep(tunggu)


class LamanGagal(Exception):
    """Laman tidak dapat diambil dengan aman; pesan aman ditampilkan ke admin.

    permanen=True bila laman menolak robot (401, 403, atau robots.txt melarang): tidak boleh dicoba lagi."""

    def __init__(self, pesan: str, permanen: bool = False) -> None:
        super().__init__(pesan)
        self.permanen = permanen


def periksa_alamat(url: str) -> None:
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise LamanGagal("Alamat harus berupa http atau https")
    try:
        info = socket.getaddrinfo(u.hostname, u.port or (443 if u.scheme == "https" else 80), proto=socket.IPPROTO_TCP)
    except OSError as exc:
        raise LamanGagal("Domain tidak ditemukan") from exc
    for entri in info:
        if not ipaddress.ip_address(entri[4][0]).is_global:
            raise LamanGagal("Alamat internal tidak diizinkan")


@dataclass
class Jawaban:
    status_code: int
    jenis: str
    text: str
    url: str = ""  # alamat akhir sesudah pengalihan
    isi: bytes = b""  # hanya diisi untuk PDF


def _unduh(klien: httpx.Client, url: str) -> Jawaban:
    for _ in range(LONCAT_MAKS + 1):
        periksa_alamat(url)
        try:
            with klien.stream("GET", url) as r:
                if r.is_redirect and r.headers.get("location"):
                    url = urljoin(url, r.headers["location"])
                    continue
                jenis = r.headers.get("content-type", "")
                pdf = "pdf" in jenis.lower()
                batas = UKURAN_PDF_MAKS if pdf else UKURAN_MAKS
                isi = bytearray()
                for bagian in r.iter_bytes():
                    isi.extend(bagian)
                    if len(isi) > batas:
                        break
                if pdf:
                    return Jawaban(r.status_code, jenis, "", url, bytes(isi) if len(isi) <= batas else b"")
                teks = bytes(isi[:UKURAN_MAKS]).decode(r.encoding or "utf-8", errors="replace")
                return Jawaban(r.status_code, jenis, teks, url)
        except httpx.HTTPError as exc:
            raise LamanGagal("Laman tidak dapat dibuka") from exc
    raise LamanGagal("Terlalu banyak pengalihan")


def boleh_diambil(klien: httpx.Client, url: str) -> bool:
    u = urlparse(url)
    robots_url = f"{u.scheme}://{u.netloc}/robots.txt"
    try:
        r = _unduh(klien, robots_url)
    except LamanGagal:
        return True  # robots.txt tidak dapat dibaca: perlakukan seperti tidak ada
    if r.status_code in (404, 410):
        return True
    if r.status_code >= 400:
        return False
    parser = robotparser.RobotFileParser()
    parser.parse(r.text.splitlines())
    try:
        jeda = float(parser.crawl_delay(USER_AGENT) or 0)
    except (TypeError, ValueError):
        jeda = 0.0
    with _kunci_jeda:
        _jeda_host[u.netloc.lower()] = min(max(jeda, 0.0), JEDA_MAKS_DETIK)
    return parser.can_fetch(USER_AGENT, url)


def status_robots(url: str, klien: httpx.Client | None = None) -> str:
    """Status robots.txt yang ketat untuk pemeriksaan sebelum sumber diaktifkan: 'diizinkan', 'dilarang', 'tidak_ada'
    (404 atau 410, artinya boleh), atau 'tidak_terbaca'. Berbeda dengan boleh_diambil, gagal membaca tidak dianggap boleh."""
    punya = klien is None
    klien = klien or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=False)
    u = urlparse(url)
    try:
        r = _unduh(klien, f"{u.scheme}://{u.netloc}/robots.txt")
    except LamanGagal:
        return "tidak_terbaca"
    finally:
        if punya:
            klien.close()
    if r.status_code in (404, 410):
        return "tidak_ada"
    if r.status_code >= 400:
        return "tidak_terbaca" if r.status_code >= 500 else "dilarang"
    parser = robotparser.RobotFileParser()
    parser.parse(r.text.splitlines())
    return "diizinkan" if parser.can_fetch(USER_AGENT, url) else "dilarang"


def html_ke_teks(html: str, dasar: str, maks: int = TEKS_MAKS) -> str:
    h = re.sub(r"(?is)<(script|style|noscript|svg|head)\b.*?</\1>", " ", html)
    h = re.sub(
        r'(?is)<a\b[^>]*?href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',
        lambda m: f" {re.sub(r'<[^>]+>', ' ', m.group(2))} [{urljoin(dasar, unescape(m.group(1)))}] ",
        h,
    )
    h = re.sub(r"(?i)<br\s*/?>|</(p|div|li|tr|h\d)>", "\n", h)
    h = unescape(re.sub(r"<[^>]+>", " ", h))
    h = re.sub(r"[ \t\r\f\v\xa0]+", " ", h)
    h = re.sub(r"\s*\n\s*", "\n", h).strip()
    return h[:maks]


def pdf_ke_teks(isi: bytes, maks: int = TEKS_MAKS) -> str:
    """Teks PDF panduan. PDF hasil pindaian atau rusak menghasilkan LamanGagal agar tidak dianggap laman kosong."""
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        halaman = PdfReader(io.BytesIO(isi)).pages[:HALAMAN_PDF_MAKS]
        teks = "\n".join(h.extract_text() or "" for h in halaman)
    except (PyPdfError, ValueError, KeyError, TypeError, OSError) as exc:
        raise LamanGagal("PDF tidak dapat dibaca") from exc
    teks = re.sub(r"\s*\n\s*", "\n", re.sub(r"[ \t\r\f\v\xa0]+", " ", teks)).strip()
    if len(teks) < 80:
        raise LamanGagal("PDF tidak memuat teks yang dapat dibaca")
    return teks[:maks]


def dialihkan_ke_beranda(diminta: str, akhir: str) -> bool:
    """Benar bila laman dalam dialihkan ke beranda situs yang sama: cara umum situs menyembunyikan laman yang dihapus."""
    if not akhir or urlparse(diminta).netloc.removeprefix("www.") != urlparse(akhir).netloc.removeprefix("www."):
        return False
    return beranda(akhir) and not beranda(diminta)


def ambil_mentah(url: str, klien: httpx.Client | None = None) -> str:
    """Mengambil isi mentah (misalnya sitemap XML) dengan penjaga yang sama seperti ambil_teks."""
    punya = klien is None
    klien = klien or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=30, follow_redirects=False)
    try:
        if not boleh_diambil(klien, url):
            raise LamanGagal("robots.txt melarang pengambilan laman ini", permanen=True)
        _tunggu_giliran(url)
        r = _unduh(klien, url)
        if r.status_code >= 400:
            raise LamanGagal(f"Laman mengembalikan status {r.status_code}", permanen=r.status_code in (401, 403))
        return r.text
    finally:
        if punya:
            klien.close()


@dataclass
class Dokumen:
    """Isi laman yang sudah diperiksa. html kosong bila lamannya PDF."""

    teks: str
    html: str = ""


def ambil_dokumen(url: str, klien: httpx.Client | None = None, maks: int = TEKS_MAKS) -> Dokumen:
    """Mengambil laman, memeriksa robots.txt, dan mengembalikan teks beserta HTML aslinya."""
    punya = klien is None
    klien = klien or httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=False)
    try:
        if not boleh_diambil(klien, url):
            raise LamanGagal("robots.txt melarang pengambilan laman ini", permanen=True)
        _tunggu_giliran(url)
        r = _unduh(klien, url)
        if r.status_code >= 400:
            raise LamanGagal(f"Laman mengembalikan status {r.status_code}", permanen=r.status_code in (401, 403))
        if r.isi:
            return Dokumen(pdf_ke_teks(r.isi, maks))
        if "html" not in r.jenis and "text" not in r.jenis:
            raise LamanGagal("Isi laman bukan teks atau HTML")
        if dialihkan_ke_beranda(url, r.url):
            raise LamanGagal("Laman sudah tidak ada, dialihkan ke beranda")
        return Dokumen(html_ke_teks(r.text, url, maks), r.text)
    finally:
        if punya:
            klien.close()


def ambil_teks(url: str, klien: httpx.Client | None = None, maks: int = TEKS_MAKS) -> str:
    """Teks laman saja, untuk pemanggil yang tidak memerlukan susunan HTML-nya."""
    return ambil_dokumen(url, klien, maks).teks
