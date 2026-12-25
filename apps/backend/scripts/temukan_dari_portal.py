"""Menemukan beasiswa baru lewat peta situs portal informasi, lalu membaca laman resminya tanpa AI (lihat temuan_portal).

Pakai: python -m scripts.temukan_dari_portal kumpulkan hasil.jsonl [--sejak 2026-09] [--batas 400] [--portal host ...] [--ulangi lama.jsonl] [--tanpa-tenggat] [--pekerja 4]
       python -m scripts.temukan_dari_portal terapkan hasil.jsonl [--ya]
Tahap kumpulkan hanya membaca. Tahap terapkan tanpa --ya hanya menampilkan rencana. Aman diulang."""

import argparse
import json
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.parse import urlparse

from app.db import sesi_baru
from app.models import Beasiswa
from app.services import laman
from app.services.telusur_portal import PORTAL, pengenal, periksa, peta_situs, simpan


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
    berkas: str,
    portal: list[str],
    sejak: str,
    batas: int,
    ulangi: str | None = None,
    tanpa_tenggat: bool = False,
    pekerja: int = 1,
) -> None:
    hari_ini, kunci, hitung = date.today(), threading.Lock(), Counter()
    with sesi_baru() as sesi:
        kenal = pengenal(sesi)
    lama = ulangan(ulangi, hari_ini, tanpa_tenggat) if ulangi else {}
    portal = list(lama) if ulangi else portal
    try:
        with open(berkas, encoding="utf-8") as f:
            selesai = {json.loads(b)["artikel"] for b in f}  # melanjutkan yang terputus
    except FileNotFoundError:
        selesai = set()

    def satu(u: str) -> None:
        try:
            r = periksa(u, kenal, hari_ini, tanpa_tenggat)
        except laman.LamanGagal as exc:
            r = {"hasil": "artikel gagal dibuka", "sebab": str(exc)}
        except Exception as exc:
            r = {"hasil": "galat", "sebab": repr(exc)[:200]}
        with kunci:
            hitung[r["hasil"]] += 1
            f.write(json.dumps({**r, "artikel": u}, ensure_ascii=False, default=str) + "\n")
            f.flush()
            if sum(hitung.values()) % 100 == 0:
                print(dict(hitung), flush=True)
        time.sleep(1)

    def satu_portal(host: str) -> None:
        daftar = [u for u in (lama[host] if ulangi else peta_situs(host, sejak)[:batas]) if u not in selesai]
        print(host, len(daftar), "artikel", flush=True)
        with ThreadPoolExecutor(pekerja) as kolam:
            list(kolam.map(satu, daftar))

    with open(berkas, "a", encoding="utf-8") as f, ThreadPoolExecutor(len(portal)) as kolam:
        list(kolam.map(satu_portal, portal))
    print("SELESAI", dict(hitung), flush=True)


def _cetak(hasil: str, b: Beasiswa) -> None:
    print(hasil, "|", b.nama[:80], "|", b.penyelenggara, "|", b.negara, b.jenjang, b.tenggat, "|", b.tautan_resmi[:110])


def terapkan(berkas: str, ya: bool) -> None:
    with open(berkas, encoding="utf-8") as f, sesi_baru() as sesi:
        hitung = simpan(sesi, [json.loads(b) for b in f], date.today(), _cetak)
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
    p.add_argument("--pekerja", type=int, default=1, help="artikel yang diperiksa bersamaan per portal")
    p.add_argument("--ya", action="store_true")
    a = p.parse_args()
    if a.tahap == "kumpulkan":
        kumpulkan(a.berkas, a.portal, a.sejak, a.batas, a.ulangi, a.tanpa_tenggat, a.pekerja)
    else:
        terapkan(a.berkas, a.ya)


if __name__ == "__main__":
    main()
