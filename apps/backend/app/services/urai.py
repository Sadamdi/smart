"""Pengurai laman beasiswa berbasis aturan, tanpa AI.

Laman resmi umumnya memberi judul pada tiap bagian ("Persyaratan", "Benefits", "How to apply"). Pengurai ini memecah HTML
menjadi blok (judul, butir daftar, paragraf, baris tabel), mencari bagian yang dikenal, lalu mengambil isinya apa adanya.
Karena teksnya disalin langsung dari laman, tidak ada yang perlu dibuktikan ulang. Yang tidak dikenali dibiarkan kosong."""

import re
from dataclasses import dataclass
from datetime import date, timedelta
from html import unescape
from html.parser import HTMLParser
from itertools import groupby

LEWATI = set("script style noscript svg head nav footer aside select iframe template".split())
BLOK = {
    "p",
    "div",
    "section",
    "article",
    "main",
    "ul",
    "ol",
    "table",
    "tbody",
    "thead",
    "header",
    "blockquote",
    "dd",
    "figure",
}
JUDUL = {"h1", "h2", "h3", "h4", "h5", "h6", "dt", "summary", "caption", "legend"}
TEBAL = {"strong", "b"}
KOSONG = {"br", "img", "hr", "input", "meta", "link", "source", "wbr", "col", "area", "base", "embed", "track", "param"}


@dataclass
class Blok:
    jenis: str  # "judul", "butir", "paragraf", "baris"
    teks: str
    tingkat: int = 9  # judul: 1 sampai 6, judul semu 7
    dalam: int = 0  # kedalaman daftar: 0 di luar daftar, 1 butir utama, 2 anak butir


class _Pemecah(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blok: list[Blok] = []
        self.judul_laman = ""
        self._lewati: list[str] = []
        self._isi: list[str] = []
        self._tebal_huruf = 0
        self._huruf = 0
        self._tebal = 0
        self._tautan_huruf = 0
        self._tautan = 0
        self._tag: list[str] = []
        self._sel: list[str] | None = None
        self._dalam_title = False

    def _tutup(self, jenis: str = "paragraf", tingkat: int = 9) -> None:
        teks = rapi("".join(self._isi))
        tebal, huruf, tautan = self._tebal_huruf, self._huruf, self._tautan_huruf
        self._isi, self._tebal_huruf, self._huruf, self._tautan_huruf = [], 0, 0, 0
        if not teks:
            return
        if self._sel is not None:
            self._sel.append(teks)
            return
        if jenis != "judul" and huruf and tautan >= huruf * 0.95:
            return  # seluruhnya tautan: menu, tombol, atau daftar artikel lain
        # judul bagian yang ditulis sebagai teks biasa, umum pada laman buatan penyusun halaman
        if jenis == "paragraf" and len(teks.split()) <= 5 and not teks.endswith(".") and golongan(teks):
            jenis, tingkat = "judul", 7
        if jenis == "paragraf" and "li" in self._tag:
            jenis = "butir"
        # paragraf pendek yang seluruhnya tebal berperan sebagai judul
        if jenis == "paragraf" and huruf and tebal >= huruf * 0.95 and len(teks) <= 90 and not teks.endswith((".", ",")):
            jenis, tingkat = "judul", 7
        self.blok.append(Blok(jenis, teks, tingkat, self._tag.count("li")))

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "title":
            self._dalam_title = True
        if self._lewati:
            if tag == self._lewati[-1]:
                self._lewati.append(tag)
            return
        if tag in LEWATI:
            self._tutup()
            self._lewati.append(tag)
            return
        if tag == "br":
            self._tutup() if self._sel is None else self._isi.append(" ")
        elif tag in TEBAL:
            self._tebal += 1
        elif tag == "a":
            self._tautan += 1
        elif tag == "button" and not JUDUL.intersection(self._tag):
            self._tutup()
        elif tag in JUDUL or tag in BLOK or tag == "li":
            self._tutup()
            if tag == "li" and self._tag and self._tag[-1] == "li":
                self._tag.pop()  # <li> tanpa penutup
            self._tag.append(tag)
        elif tag == "tr":
            self._tutup()
            self._sel = []
        elif tag in ("td", "th") and self._sel is not None:
            self._tutup()

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._dalam_title = False
        if self._lewati:
            if tag == self._lewati[-1]:
                self._lewati.pop()
            return
        if tag in TEBAL:
            self._tebal = max(0, self._tebal - 1)
        elif tag == "a":
            self._tautan = max(0, self._tautan - 1)
        elif tag == "button" and not JUDUL.intersection(self._tag):
            # tombol lipat ("Persyaratan") berperan sebagai judul; tombol lain dibuang
            teks = rapi("".join(self._isi))
            if golongan(teks):
                self._tutup("judul", 7)
            else:
                self._isi, self._tebal_huruf, self._huruf, self._tautan_huruf = [], 0, 0, 0
        elif tag in JUDUL:
            self._tutup("judul", int(tag[1]) if tag[0] == "h" and tag[1:].isdigit() else 7)
            self._buang(tag)
        elif tag == "li":
            self._tutup("butir")
            self._buang(tag)
        elif tag in BLOK:
            self._tutup()
            self._buang(tag)
        elif tag in ("td", "th") and self._sel is not None:
            self._tutup()
        elif tag == "tr" and self._sel is not None:
            self._tutup()
            sel, self._sel = self._sel, None
            if len(sel) > 1 and re.fullmatch(r"\d{1,2}[.)]?", sel[0]):
                sel = sel[1:]  # kolom nomor urut
            if sel:
                self.blok.append(
                    Blok("baris", rapi(f"{sel[0].rstrip(' :')}: {' '.join(sel[1:])}") if len(sel) > 1 else sel[0])
                )

    def _buang(self, tag: str) -> None:
        if tag in self._tag:
            while self._tag.pop() != tag:
                pass

    def handle_data(self, data: str) -> None:
        if self._dalam_title:
            self.judul_laman += data
            return
        if self._lewati:
            return
        self._isi.append(data)
        n = len(data.strip())
        self._huruf += n
        if self._tebal:
            self._tebal_huruf += n
        if self._tautan:
            self._tautan_huruf += n


def rapi(teks: str) -> str:
    return re.sub(r"\s+", " ", unescape(teks).replace("\u200b", "")).strip(" \t-•·*▪●◦–;")


def pecah(html: str) -> tuple[str, list[Blok]]:
    """Judul laman dan bloknya. HTML rusak tetap menghasilkan blok sebanyak yang terbaca."""
    p = _Pemecah()
    p.feed(html)
    p.close()
    p._tutup()
    return rapi(p.judul_laman), p.blok


def pecah_teks(teks: str) -> list[Blok]:
    """Blok dari teks polos (PDF): baris pendek tanpa titik dianggap judul bila cocok dengan bagian yang dikenal."""
    hasil: list[Blok] = []
    for baris in teks.splitlines():
        polos = rapi(re.sub(r"^\s*(\(?[a-zA-Z0-9]{1,3}[.)]|[•●▪-])\s+", "", baris))
        if not polos:
            continue
        if len(polos) <= 60 and not polos.endswith(".") and golongan(polos):
            hasil.append(Blok("judul", polos, 2))
        elif re.match(r"^\s*(\(?[a-zA-Z0-9]{1,3}[.)]|[•●▪-])\s+", baris):
            hasil.append(Blok("butir", polos))
        elif hasil and hasil[-1].jenis != "judul" and not hasil[-1].teks.endswith((".", ";", ":")):
            hasil[-1].teks += " " + polos  # lanjutan baris yang terpotong lebar halaman
        else:
            hasil.append(Blok("paragraf", polos))
    return hasil


# ---------- mengenali bagian ----------


def _atau(*pola: str) -> re.Pattern[str]:
    return re.compile("|".join(pola), re.IGNORECASE)


# urutan penting: "dokumen persyaratan" adalah berkas, bukan syarat
_GOLONGAN = (
    (
        "berkas",
        _atau(
            r"\b(dokumen|berkas|kelengkapan|lampiran)\b",
            r"\bdocuments?\b",
            r"supporting (materials|papers)",
            r"application materials",
        ),
    ),
    (
        "jadwal",
        _atau(
            r"\b(jadwal|tahapan|tanggal penting|linimasa|timeline|waktu pelaksanaan)\b",
            r"\b(periode pendaftaran|batas waktu|tenggat)\b",
            r"\b(key|important) dates\b",
            r"\btime ?frames?\b|\btime ?line\b",
            r"\bdeadlines?\b",
            r"\bschedule\b",
            r"application period",
            r"selection calendar",
        ),
    ),
    (
        "cara_daftar",
        _atau(
            r"\b(cara|tata cara|prosedur|alur|mekanisme|langkah).{0,20}(daftar|pendaftaran|melamar|pengajuan|seleksi)",
            r"\bpendaftaran$",
            r"how (to|do i|can i) apply",
            r"application (process|procedure|instructions?|steps?)",
            r"^apply$",
            r"^applying\b",
            r"steps to apply",
        ),
    ),
    (
        "manfaat",
        _atau(
            r"\b(manfaat|fasilitas|cakupan|komponen|yang (akan )?(di)?dapat|pembiayaan|besaran|bantuan yang)\b",
            r"\bbenefits?\b",
            r"what.{0,25}(cover|offer|provide|receive|get)",
            r"\bcoverage\b",
            r"scholarship (value|amount|package|covers)",
            r"\bvalue\b",
            r"\bstipend\b",
            r"\b(award|funding|financial) (value|amount|details?|support|package|coverage)\b",
        ),
    ),
    (
        "syarat",
        _atau(
            r"\b(syarat|persyaratan|kriteria|kualifikasi|sasaran|siapa yang)\b",
            r"\bketentuan (umum|khusus|pendaftar|peserta)\b",
            r"\beligib",
            r"\brequirements?\b",
            r"\bcriteria\b",
            r"who (can|is|may|should)",
            r"qualifications?\b",
            r"conditions of",
        ),
    ),
    (
        "kontak",
        _atau(
            r"\b(kontak|narahubung|hubungi|informasi lebih lanjut)\b",
            r"\bcontacts?\b",
            r"further information",
            r"enquir|inquir",
        ),
    ),
)
_BUKAN_BAGIAN = re.compile(
    r"cookie|privacy|privasi|syarat dan ketentuan$|terms (and|&) conditions|kebijakan|related|terkait|terbaru|baca juga"
    r"|komentar|newsletter|share|bagikan|faq|frequently|testimoni|berita|news|visa require|tag|kategori"
    r"|menu|navigasi|contact us$|notification|not available|subscribe|testimonial|alumni stor|warning",
    re.IGNORECASE,
)


def golongan(judul: str) -> str | None:
    """Bagian yang dimaksud sebuah judul, atau None bila bukan bagian yang dikenal."""
    if len(judul) > 110 or _BUKAN_BAGIAN.search(judul):
        return None
    return next((k for k, pola in _GOLONGAN if pola.search(judul)), None)


# ---------- tanggal ----------

_BULAN = {
    k: i
    for i, kata in enumerate(
        (
            "january januari jan", "february februari feb", "march maret mar",
            "april apr", "may mei", "june juni jun",
            "july juli jul", "august agustus aug agu agt", "september sept sep", "october oktober oct okt",
            "november nopember nov", "december desember dec des",
        ),
        1,
    )
    for k in kata.split()
}  # fmt: skip
_NB = "|".join(sorted(_BULAN, key=len, reverse=True))
_TGL = re.compile(
    rf"(?P<h>\d{{1,2}})(?:st|nd|rd|th)?(?:\s+of)?[\s./-]+(?P<b>{_NB})\.?,?[\s./-]+(?P<t>20\d\d)"
    rf"|(?P<b2>{_NB})\.?\s+(?P<h2>\d{{1,2}})(?:st|nd|rd|th)?,?\s+(?P<t2>20\d\d)"
    r"|(?P<t3>20\d\d)-(?P<b3>\d{2})-(?P<h3>\d{2})",
    re.IGNORECASE,
)
_KATA_TENGGAT = re.compile(
    r"deadline|closing date|closes? (on|at|by)|apply (by|before)|no later than|submitted (by|before)|batas (akhir|waktu)"
    r"|tenggat|ditutup|penutupan|paling lambat|terakhir pendaftaran|applications? (is|are)? ?due",
    re.IGNORECASE,
)


def tanggal_pada(teks: str) -> list[tuple[date, str]]:
    hasil = []
    for m in _TGL.finditer(teks):
        g = m.groupdict()
        try:
            if g["t3"]:
                d = date(int(g["t3"]), int(g["b3"]), int(g["h3"]))
            else:
                bulan = _BULAN[(g["b"] or g["b2"]).lower()]
                d = date(int(g["t"] or g["t2"]), bulan, int(g["h"] or g["h2"]))
        except (ValueError, KeyError):
            continue
        hasil.append((d, m.group(0)))
    return hasil


_BUKAN_TENGGAT = re.compile(
    r"\b(opens?|opening|starts?|dibuka|mulai|results?|hasil|pengumuman|accept|interview|wawancara)\b", re.IGNORECASE
)

# pengumuman kantor atau kampus tutup saat libur, bukan penutupan pendaftaran
_LIBUR = re.compile(
    r"(winter|christmas|holiday|year-end|spring) (break|closure|recess|shutdown)|\bholidays?\b|business hours"
    r"|campus clos|closed (through|for)"
    r"|\boffices? (is|are|will be|will) clos|reopen|hours resume|libur (natal|akhir|nasional|bersama)|cuti bersama",
    re.IGNORECASE,
)


def cari_tenggat(blok: list[Blok], hari_ini: date) -> date | None:
    """Batas pendaftaran, hanya bila tidak meragukan: semua kalimat batas menunjuk satu tanggal, dan laman tidak menyebut
    tanggal mendatang lain yang lebih awal (bisa jadi itulah batas yang sebenarnya)."""
    calon: set[date] = set()
    semua: set[date] = set()
    blok = [b for b in blok if not _LIBUR.search(b.teks)]
    for i, b in enumerate(blok):
        semua |= {d for d, _ in tanggal_pada(b.teks)}
        teks = b.teks
        if b.jenis == "judul" and i + 1 < len(blok) and len(blok[i + 1].teks) <= 160:
            teks = f"{teks} {blok[i + 1].teks}"
        if len(teks) <= 400 and _KATA_TENGGAT.search(teks) and not _BUKAN_TENGGAT.search(teks):
            calon |= {d for d, _ in tanggal_pada(teks)}
    calon = {d for d in calon if d >= hari_ini}
    if len(calon) != 1:
        return None
    d = calon.pop()
    if any(hari_ini <= x < d for x in semua):
        return None
    return d if hari_ini + timedelta(days=3) <= d <= hari_ini + timedelta(days=550) else None


def tenggat_lewat(blok: list[Blok], hari_ini: date) -> date | None:
    """Tanggal batas terakhir bila semua batas di laman sudah lewat dan laman tidak menyebut satu pun tanggal mendatang,
    tahun mendatang, atau pendaftaran sepanjang tahun."""
    batas: set[date] = set()
    for b in blok:
        if _LIBUR.search(b.teks):
            continue
        if any(d >= hari_ini for d, _ in tanggal_pada(b.teks)):
            return None
        if re.search(
            rf"\b({hari_ini.year + 1}|{hari_ini.year + 2})\b|rolling|year-round|sepanjang tahun|setiap saat", b.teks, re.I
        ):
            return None
        if len(b.teks) <= 400 and _KATA_TENGGAT.search(b.teks) and not _BUKAN_TENGGAT.search(b.teks):
            batas |= {d for d, _ in tanggal_pada(b.teks)}
    return max(batas) if batas else None


# ---------- isi bagian ----------

BATAS = {"manfaat": 20, "syarat": 40, "berkas": 30, "cara_daftar": 20, "jadwal": 20, "kontak": 4}
PANJANG_BUTIR = 420
_BUANG = re.compile(
    r"^(home|beranda|menu|search|cari|read more|selengkapnya|klik di sini|click here|download|unduh|apply now|"
    r"daftar sekarang|share|"
    r"print|back|next|previous|skip to|login|sign in|copyright|©|baca juga|see also|learn more|view all"
    r"|contact us)\b.{0,40}$"
    r"|cookie|javascript|all rights reserved|\bpdf ?\d|\d ?[km]b\b",
    re.IGNORECASE,
)
_SUREL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_TELEPON = re.compile(r"(?<![\w/])(?:\+\d{1,3}[\s().-]*|\(?0\d{1,4}\)?[\s.-]*)(?:\d[\s().-]*){6,11}\d(?!\w)")


# daftar yang justru menyebut siapa atau apa yang TIDAK termasuk; pengantarnya wajib ikut agar maknanya tidak terbalik
_NEGATIF = re.compile(
    r"\bnot\b|\bineligible\b|\bcannot\b|\bexclu|\bunless\b|\bexcept|\btidak\b|\bbukan\b|\bkecuali\b|\bdilarang\b|\btanpa\b",
    re.IGNORECASE,
)
_NOMOR = re.compile(r"^(\(?(\d{1,2}|[a-z]|[ivx]{1,4})(\)\s*|\.\s+)|[→➢✓✔►»>-]+\s*)", re.IGNORECASE)


def _potong(teks: str) -> list[str]:
    """Teks panjang dipecah pada batas kalimat, tidak pernah dibuang."""
    if len(teks) <= PANJANG_BUTIR:
        return [teks]
    hasil = [""]
    for kalimat in re.split(r"(?<=[.;!?])\s+", teks):
        if hasil[-1] and len(hasil[-1]) + len(kalimat) + 1 > PANJANG_BUTIR:
            hasil.append("")
        hasil[-1] = f"{hasil[-1]} {kalimat}".strip()
    return hasil


def _pengantar(teks: str) -> str:
    """Kalimat terakhir sebelum sebuah daftar, misalnya "Pelamar tidak dapat mendaftar bila:"."""
    akhir = re.split(r"(?<=[.!?])\s+", teks)[-1]
    return akhir.rstrip(" :：") if len(akhir) <= 200 else ""


def _ringkas_daftar(butir: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Daftar panjang berisi nama saja (negara, bidang studi) disatukan menjadi satu butir agar terbaca dan utuh."""
    hasil: list[tuple[str, str]] = []
    for pengantar, kelompok in groupby(butir, key=lambda x: x[0]):
        teks = [t for _, t in kelompok]
        pendek = [t for t in teks if len(t) <= 40 and not re.search(r"[.!?;:]$|\d", t)]
        if len(pendek) >= 12 and len(pendek) >= 0.9 * len(teks):
            hasil.append((pengantar, ", ".join(teks)))
        else:
            hasil += [(pengantar, t) for t in teks]
    return hasil


def _butir(isi: list[Blok]) -> list[tuple[str, str]]:
    """(pengantar, teks) tiap butir. Pengantar berasal dari kalimat yang membuka sebuah daftar atau dari butir induknya, dan
    hanya berlaku untuk daftar itu."""
    berdaftar = sum(b.jenis == "butir" for b in isi) >= 2
    hasil: list[tuple[str, str]] = []
    sudah: set[tuple[str, str]] = set()
    tumpuk: list[tuple[int, str]] = []  # (kedalaman, pengantar)
    tanya = 0
    for n, b in enumerate(isi):
        teks = rapi(_NOMOR.sub("", b.teks))
        if re.match(r"[“\"„]\s*[A-Z]", teks) and len(teks) > 40:
            break  # testimoni: sisa bagian ini bukan keterangan beasiswa
        if teks.endswith("?"):
            tanya += 1
            continue
        while tumpuk and tumpuk[-1][0] >= b.dalam and (b.dalam or berdaftar or teks.endswith(":")):
            tumpuk.pop()
        pengantar = tumpuk[-1][1] if tumpuk else ""
        berikut = isi[n + 1].dalam if n + 1 < len(isi) else 0
        if teks.endswith((":", "：")) or (berikut > b.dalam and _pengantar(teks)):
            tumpuk.append((b.dalam, _pengantar(teks)))
            if len(teks) <= 200 and (teks.endswith((":", "：")) or len(teks) <= 40):
                continue  # judul kecil: sudah menjadi pengantar anak-anaknya
        for t in _potong(teks):
            kunci = (pengantar.lower(), t.lower())
            if len(t) >= 3 and not t.isdigit() and not _BUANG.search(t) and kunci not in sudah:
                sudah.add(kunci)
                hasil.append((pengantar, t))
    return [] if tanya >= 3 else _ringkas_daftar(hasil)  # tanya jawab: jawabannya tidak bermakna tanpa pertanyaannya


def _satu_baris(pengantar: str, teks: str) -> str:
    return f"{pengantar}: {teks}" if pengantar and _NEGATIF.search(pengantar) else teks


# judul bagian yang hanya memakai kata-kata ini tidak perlu diulang pada butirnya; judul lain ("Eligible fields of study")
# menjelaskan isinya sehingga ikut ditampilkan
_JUDUL_UMUM = set(
    "and applicant applicants application apply applying are award beasiswa calon can candidate "
    "candidates conditions criteria dan eligibility eligible entry fellowship for general ketentuan "
    "kriteria kualifikasi must pendaftar pendaftaran penerima persyaratan peserta program programme "
    "qualifications requirement requirements scholarship scholarships syarat the this umum what who you "
    "your".split()
)


def _isi_bagian(blok: list[Blok], i: int) -> tuple[int, list[tuple[str, list[Blok]]]]:
    """Akhir bagian yang berjudul blok[i] dan isinya per subjudul."""
    b = blok[i]
    khas = _NEGATIF.search(b.teks) or set(re.findall(r"[^\W\d_]{3,}", b.teks.lower())) - _JUDUL_UMUM
    j, isi, sub = i + 1, [], b.teks if khas else ""
    kelompok: list[tuple[str, list[Blok]]] = []
    while j < len(blok) and j - i <= 120:
        c = blok[j]
        if c.jenis == "judul":
            if c.tingkat <= b.tingkat or golongan(c.teks) or _BUKAN_BAGIAN.search(c.teks):
                break
            if isi:
                kelompok.append((sub, isi))
            isi, sub = [], c.teks
        else:
            isi.append(c)
        j += 1
    if isi:
        kelompok.append((sub, isi))
    return j, kelompok


def bagian(blok: list[Blok]) -> dict[str, list[tuple[str, str]]]:
    """Isi tiap bagian yang dikenal sebagai (judul, teks). Subjudul yang lebih dalam ikut bagian induknya."""
    hasil: dict[str, list[tuple[str, str]]] = {}
    i = 0
    while i < len(blok):
        kunci = golongan(blok[i].teks) if blok[i].jenis == "judul" else None
        if kunci is None:
            i += 1
            continue
        i, kelompok = _isi_bagian(blok, i)
        for nama, k in kelompok:
            hasil.setdefault(kunci, []).extend((p or nama, t) for p, t in _butir(k))
    return {k: v for k, v in hasil.items() if v}


def bagian_lain(blok: list[Blok], maks: int = 8) -> list[dict]:
    """Bagian berjudul yang tidak dikenal tetapi berada di antara bagian yang dikenal, misalnya "Scholarship Introduction"
    atau "Reminder", agar tidak ada keterangan penyelenggara yang hilang."""
    judul = [i for i, b in enumerate(blok) if b.jenis == "judul"]
    kenal = [n for n, i in enumerate(judul) if golongan(blok[i].teks)]
    if not kenal:
        return []
    hasil: list[dict] = []
    akhir = -1
    for n in range(max(kenal[0] - 2, 0), min(kenal[-1] + 2, len(judul))):
        i = judul[n]
        if i < akhir or golongan(blok[i].teks):
            akhir = max(akhir, _isi_bagian(blok, i)[0]) if golongan(blok[i].teks) else akhir
            continue
        # judul laman sendiri (h1) memuat seluruh isi; cukup paragraf pembukanya
        if _BUKAN_BAGIAN.search(blok[i].teks) or len(blok[i].teks) > 110:
            continue
        ujung = judul[n + 1] if n + 1 < len(judul) else min(i + 30, len(blok))
        butir = [_satu_baris(p, t) for p, t in _butir(blok[i + 1 : ujung])]
        butir = [t for t in butir if not _hanya_waktu(t) and len(re.findall(r"[^\W\d_]", t)) >= 6]
        if butir and sum(map(len, butir)) >= 40:
            hasil.append({"judul": blok[i].teks, "butir": butir[:12]})
    return hasil[:maks]


_KATA_ID = set("dan yang untuk dengan di dari atau pada tidak adalah bagi per minimal maksimal mahasiswa beasiswa".split())
_KATA_EN = set("the and of to for in or with is are be will students scholarship".split())


def bahasa(teks: str) -> str:
    """'id', 'en', atau 'lain', dari kata yang paling sering."""
    kata = re.findall(r"[a-z]+", teks.lower())
    n = max(len(kata), 1)
    ind, ing = (sum(k in daftar for k in kata) / n for daftar in (_KATA_ID, _KATA_EN))
    if max(ind, ing) < 0.04:
        return "lain"
    return "id" if ind >= ing else "en"


_IPK = re.compile(r"\bIPK\b[^.;\n]{0,60}?(?<![\d.,])([23][.,]\d{1,2})(?!\d)", re.IGNORECASE)
# GPA asing hanya dipakai bila skalanya jelas 4; skala lain (ECTS, 4.3, 5, 7) tidak bisa dibandingkan dengan IPK
_GPA4 = re.compile(
    r"\bC?GPA\b[^;\n]{0,60}?(?<![\d.,])([23][.,]\d{1,2})(?!\d)[^;\n]{0,25}?"
    r"(?:/ ?4(?:[.,]00?)?|out of (?:a )?4(?:[.,]00?)?|4[.,]00?[ -](?:point )?scale)(?![.,]?\d)",
    re.IGNORECASE,
)
_USIA = re.compile(
    r"(?:usia|umur|berusia|berumur|age)[^.;\n]{0,45}?(?:maksimal|maksimum|paling tinggi"
    r"|tidak (?:lebih|melebihi)[^.;\n]{0,12}?|under|below"
    r"|not (?:older|exceed)[^.;\n]{0,12}?|maximum)[^.;\n\d]{0,20}(\d{2})\b",
    re.IGNORECASE,
)


def terukur(syarat: list[str]) -> list[tuple[str, dict]]:
    """Syarat yang bisa dihitung mesin, hanya bila seluruh laman menyebut satu angka yang sama."""
    teks = "\n".join(syarat)
    hasil: list[tuple[str, dict]] = []
    ipk = {float(x.replace(",", ".")) for x in _IPK.findall(teks) + _GPA4.findall(teks)}
    if len(ipk) == 1 and 2 <= (x := ipk.pop()) <= 4 and not re.search(r"4[.,]3|skala 5|skala 100|out of 5|/ ?5", teks):
        hasil.append(("ipk_minimum", {"nilai": x}))
    usia = {int(x) for x in _USIA.findall(teks)}
    if len(usia) == 1 and 18 <= (u := usia.pop()) <= 65:
        hasil.append(("usia_maksimum", {"nilai": u}))
    return hasil


_WAKTU = re.compile(rf"\b({_NB})\b.{{0,12}}\b20\d\d\b|\b20\d\d-\d\d-\d\d\b", re.IGNORECASE)


_KATA_WAKTU = set(
    "from now on to until till by the of and between end early mid late "
    "sampai hingga dari s d sd tanggal pukul wib st nd rd th".split()
)
_SAMBUNG = {"-", "–", "—", "to", "until", "s/d", "sd", "sampai", "hingga"}


def _hanya_waktu(teks: str) -> bool:
    """Baris yang isinya benar-benar waktu saja, misalnya "February 15 to March 1, 2027" atau "July to August, 2027"."""
    kata = {k for k in re.findall(r"[^\W\d_]+", teks.lower()) if k not in _BULAN}
    return bool(_WAKTU.search(teks)) and len(teks) <= 80 and kata <= _KATA_WAKTU


_BUKAN_JADWAL = re.compile(r"published on|last updated|diperbarui|dipublikasikan|^q ?:", re.IGNORECASE)


def _rentang(teks: str) -> str:
    """Tanggal pada kalimat. Dua tanggal hanya disebut rentang bila di laman memang ditulis sebagai rentang."""
    m = list(_TGL.finditer(teks))[:2]
    if len(m) < 2:
        return m[0].group(0) if m else ""
    antara = teks[m[0].end() : m[1].start()].strip().lower()
    return f"{m[0].group(0)} {'sampai' if antara in _SAMBUNG else 'dan'} {m[1].group(0)}"


def _jadwal(blok: list[Blok], calon: list[str]) -> list[dict[str, str]]:
    """Baris bertanggal. Baris yang hanya berisi waktu dipasangkan dengan keterangannya: blok sesudahnya bila berupa kalimat,
    atau judul dan label sebelumnya. Tanpa keterangan, baris itu dilewati."""
    urut = [rapi(_NOMOR.sub("", b.teks)) for b in blok]
    letak = {t: n for n, t in reversed(list(enumerate(urut)))}
    hasil, sudah = [], set()
    for t in calon + [x for x in urut if _KATA_TENGGAT.search(x)]:
        if not _WAKTU.search(t) and not tanggal_pada(t) or len(t) > 420:
            continue
        if _BUKAN_JADWAL.search(t):
            continue
        waktu = _rentang(t)
        if _hanya_waktu(t):
            n = letak.get(t, 0)
            sesudah = urut[n + 1] if n + 1 < len(urut) and blok[n + 1].jenis != "judul" else ""
            sebelum = urut[n - 1].rstrip(" :") if n else ""
            if len(sesudah.split()) >= 4 and not _WAKTU.search(sesudah) and not tanggal_pada(sesudah):
                waktu, t = t, _potong(sesudah)[0]
            elif 3 <= len(sebelum) <= 90 and not _WAKTU.search(sebelum) and not tanggal_pada(sebelum):
                waktu, t = t, sebelum
            elif not _KATA_TENGGAT.search(t):
                continue
        kunci = re.sub(r"\W+", "", f"{waktu}{t}".lower())
        if kunci not in sudah:
            sudah.add(kunci)
            hasil.append({"waktu": waktu, "teks": t})
    return hasil


def urai(blok: list[Blok], hari_ini: date) -> dict:
    """Rincian dari blok laman. Kunci yang tidak ditemukan tidak disertakan."""
    b = bagian(blok)
    hasil: dict = {}
    for kunci in ("manfaat", "berkas", "cara_daftar"):
        if butir := list(dict.fromkeys(_satu_baris(p, t) for p, t in b.get(kunci, []))):
            hasil[kunci] = butir[: BATAS[kunci]]
    if syarat := [{"judul": p[:200], "teks": t} for p, t in b.get("syarat", [])]:
        hasil["syarat"] = syarat[: BATAS["syarat"]]
    if jadwal := _jadwal(blok, [t for _, t in b.get("jadwal", [])]):
        hasil["jadwal"] = jadwal[: BATAS["jadwal"]]
    if lain := bagian_lain(blok):
        hasil["lainnya"] = lain
    isi_kontak = "\n".join(t for _, t in b.get("kontak", [])) or "\n".join(x.teks for x in blok)
    kontak = list(dict.fromkeys(_SUREL.findall(isi_kontak)))
    if b.get("kontak"):
        kontak += [rapi(x) for x in _TELEPON.findall(isi_kontak)]
    if kontak:
        hasil["kontak"] = kontak[: BATAS["kontak"]]
    if d := cari_tenggat(blok, hari_ini):
        hasil["_tenggat"] = d
    elif d := tenggat_lewat(blok, hari_ini):
        hasil["_lewat"] = d
    if s := terukur([t for p, t in b.get("syarat", []) if not _NEGATIF.search(p)]):
        hasil["_terukur"] = s
    hasil["bahasa"] = bahasa(" ".join(x.teks for x in blok))
    return hasil


def cukup(r: dict) -> bool:
    """Rincian dari aturan dianggap cukup bila syarat atau manfaat ada dan isinya tidak tipis: dua bagian dengan empat butir,
    atau satu bagian yang panjang."""
    inti = {k: len(r[k]) for k in ("manfaat", "syarat", "berkas", "cara_daftar", "jadwal") if r.get(k)}
    if not (r.get("manfaat") or r.get("syarat")):
        return False
    return (len(inti) >= 2 and sum(inti.values()) >= 4) or max(inti.values()) >= 6
