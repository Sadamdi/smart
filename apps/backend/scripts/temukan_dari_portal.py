"""Menemukan beasiswa baru lewat peta situs portal informasi, lalu membaca laman resminya tanpa AI (lihat temuan_portal).

Pakai: python -m scripts.temukan_dari_portal kumpulkan hasil.jsonl [--sejak 2026-09] [--batas 400] [--portal host ...] [--ulangi lama.jsonl] [--tanpa-tenggat]
       python -m scripts.temukan_dari_portal terapkan hasil.jsonl [--ya]
Tahap kumpulkan hanya membaca. Tahap terapkan tanpa --ya hanya menampilkan rencana. Aman diulang."""

import argparse
import json
import re
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from datetime import UTC, date, datetime
from types import SimpleNamespace
from urllib.parse import urlparse

from sqlalchemy import select

from app.core.config import get_settings
from app.db import sesi_baru
from app.models import Beasiswa, Sumber
from app.rekomendasi.penyelenggara import tebak_negara
from app.rekomendasi.tautan import alamat_umum
from app.services import laman, pemantau_ai, temuan_portal, validasi_aturan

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
)
URL_SUMBER = "temuan://portal"
_ARTIKEL = re.compile(r"scholar|fellow|beasiswa|bursar|stipend|studentship|awards?-(for|at|in)", re.IGNORECASE)
_BUKAN_ARTIKEL = re.compile(
    r"/(tag|category|kategori|author|organi[sz]ation|university|universities|courses?|blogs?|page|subject|regions?|countr(y|ies)|events?)/"
    r"|top-\d+|list-of|/best-|how-to|tips|\d+-(best|scholarships)|(19|20)(0\d|1\d|2[0-5])(?!\d)",
    re.IGNORECASE,
)

BUKAN_WNI = re.compile(
    r"\b(for|to) (us|u\.s\.|american|african|nigerian|ghanaian|kenyan|indian|pakistani|south african)s?\b[ -]?(citizens|nationals|students"
    r"|researchers|women|youth|leaders|scholars|graduates)?|\bin african\b|for africans\b|african (storytel|researchers|women|leaders)",
    re.IGNORECASE,
)


def _kunci(url: str) -> str:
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


def periksa(url: str, kenal, hari_ini: date, tanpa_tenggat: bool = False) -> dict:
    """Satu artikel: hasil 'terbit' (data dari laman resmi), 'antre', atau alasan dilewati."""
    t = temuan_portal.baca_artikel(laman.ambil_dokumen(url).html, url)
    if t is None:
        return {"hasil": "bukan artikel beasiswa atau tanpa tautan resmi"}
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
            antre = {**dasar, "hasil": "antre", "tautan": resmi}
    return antre or {**dasar, "hasil": "laman resmi tidak jelas", "tautan": t.tautan[0]}


def ulangan(berkas: str, hari_ini: date, tanpa_tenggat: bool = False) -> dict[str, list[str]]:
    """Artikel yang dulu belum jelas dan tenggatnya masih mendatang, per portal, untuk diperiksa lagi."""
    hasil: dict[str, list[str]] = {}
    with open(berkas, encoding="utf-8") as f:
        for r in map(json.loads, f):
            if r["hasil"] == "laman resmi tidak jelas" and (
                any(t > str(hari_ini) for t in r["petunjuk"]["tenggat"]) or (tanpa_tenggat and not r["petunjuk"]["tenggat"])
            ):
                hasil.setdefault(urlparse(r["artikel"]).netloc, []).append(r["artikel"])
    return hasil


def kumpulkan(
    berkas: str, portal: list[str], sejak: str, batas: int, ulangi: str | None = None, tanpa_tenggat: bool = False
) -> None:
    hari_ini, kunci, hitung = date.today(), threading.Lock(), Counter()
    with sesi_baru() as sesi:
        semua = ("menunggu_validasi", "terbit", "kedaluwarsa", "ditolak")
        indeks = pemantau_ai.indeks_ganda(sesi, semua)
        alamat = {_kunci(u) for u in sesi.scalars(select(Beasiswa.tautan_resmi))}

    def kenal(nama: str, penyelenggara: str | None, tautan: list[str]) -> bool:
        with kunci:
            if _kunci(tautan[0]) in alamat or indeks.cari(nama, penyelenggara, tautan[0]):
                return True
            indeks.tambah(nama, nama, penyelenggara, tautan[0])
            return False

    lama = ulangan(ulangi, hari_ini, tanpa_tenggat) if ulangi else {}
    portal = list(lama) if ulangi else portal

    def satu_portal(host: str) -> None:
        daftar = lama[host] if ulangi else peta_situs(host, sejak)[:batas]
        print(host, len(daftar), "artikel", flush=True)
        for u in daftar:
            try:
                r = periksa(u, kenal, hari_ini, tanpa_tenggat)
            except laman.LamanGagal as exc:
                r = {"hasil": "artikel gagal dibuka", "artikel": u, "sebab": str(exc)}
            except Exception as exc:
                r = {"hasil": "galat", "artikel": u, "sebab": repr(exc)[:200]}
            with kunci:
                hitung[r["hasil"]] += 1
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
                f.flush()
                if sum(hitung.values()) % 100 == 0:
                    print(dict(hitung), flush=True)
            time.sleep(1)

    with open(berkas, "a", encoding="utf-8") as f, ThreadPoolExecutor(len(portal)) as kolam:
        list(kolam.map(satu_portal, portal))
    print("SELESAI", dict(hitung), flush=True)


def terapkan(berkas: str, ya: bool) -> None:
    hari_ini, hitung = date.today(), Counter()
    with open(berkas, encoding="utf-8") as f, sesi_baru() as sesi:
        baris = [r for r in map(json.loads, f) if r["hasil"] in ("terbit", "antre")]
        sumber = sesi.scalar(select(Sumber).where(Sumber.url == URL_SUMBER))
        if sumber is None:
            sumber = Sumber(
                nama="Temuan lewat portal informasi", url=URL_SUMBER, jenis="tautan_keluar", negara=None, aktif=False
            )
            sesi.add(sumber)
            sesi.flush()
        semua = pemantau_ai.indeks_ganda(sesi, ("menunggu_validasi", "terbit", "kedaluwarsa", "ditolak"))
        terbit = pemantau_ai.indeks_ganda(sesi, ("terbit",))
        for r in baris:
            p, judul = r["petunjuk"], r.get("judul") or r["nama"]
            r["nama"] = temuan_portal.nama_program(r["nama"])
            p["penyelenggara"] = temuan_portal.penyelenggara_dari(r["nama"], p["penyelenggara"])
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
            print(
                hasil, "|", b.nama[:80], "|", b.penyelenggara, "|", b.negara, b.jenjang, b.tenggat, "|", b.tautan_resmi[:110]
            )
        sesi.commit() if ya else sesi.rollback()
    print("DITERAPKAN" if ya else "RENCANA SAJA", dict(hitung))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tahap", choices=("kumpulkan", "terapkan"))
    p.add_argument("berkas")
    p.add_argument("--sejak", default="2026-09-01")
    p.add_argument("--batas", type=int, default=400, help="artikel per portal")
    p.add_argument("--portal", nargs="*", default=list(PORTAL))
    p.add_argument("--ulangi", help="hasil lama: periksa lagi hanya yang belum jelas dan belum lewat")
    p.add_argument("--tanpa-tenggat", action="store_true", help="antrekan juga program tahunan yang tidak menyebut tenggat")
    p.add_argument("--ya", action="store_true")
    a = p.parse_args()
    if a.tahap == "kumpulkan":
        kumpulkan(a.berkas, a.portal, a.sejak, a.batas, a.ulangi, a.tanpa_tenggat)
    else:
        terapkan(a.berkas, a.ya)


if __name__ == "__main__":
    main()
