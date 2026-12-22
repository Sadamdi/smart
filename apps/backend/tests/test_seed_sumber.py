"""Uji daftar sumber yang di-seed: tidak ada alamat ganda, negara baku, jenis dan jadwal sah, aturan keputusan masuk
(sumber aktif yang dipantau wajib terbuka dan diizinkan robots.txt), kelompok paling banyak 50, dan teks formal."""

import re
from collections import Counter
from itertools import combinations

from app.rekomendasi.ganda import sama_program
from app.rekomendasi.wilayah import NEGARA_UMUM
from app.services.perawatan import pemicu_cron
from scripts.seed_sumber import SUMBER_AWAL, SUMBER_DIGABUNG, baca_riset, semua_sumber, sumber_riset

JENIS = {"pantau_otomatis", "tautan_keluar", "input_manual", "rujukan"}
NEGARA_SAH = set(NEGARA_UMUM) | {"Internasional", "Uni Eropa"}
KOLOM = ["kelompok", "nama", "penyelenggara", "negara", "jenjang", "sasaran", "url", "cara_ambil", "robots",
         "halaman_terbuka", "tanggal_diperiksa", "jenis", "aktif", "jadwal", "keputusan", "catatan"]  # fmt: skip


def _kunci(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url.lower()).rstrip("/")


def test_tidak_ada_alamat_ganda():
    ganda = [u for u, n in Counter(_kunci(x[1]) for x in semua_sumber()).items() if n > 1]
    assert not ganda


def test_tidak_ada_program_ganda_beda_alamat():
    ganda = [
        (a[0], a[1], b[1])
        for a, b in combinations(semua_sumber(), 2)
        if sama_program(a[0], b[0], tautan_a=a[1], tautan_b=b[1])
    ]
    assert not ganda


def test_alamat_digabung_tidak_ikut_diseed():
    ada = {x[1] for x in semua_sumber()}
    assert not ada & set(SUMBER_DIGABUNG)
    assert set(SUMBER_DIGABUNG.values()) <= ada


def test_bentuk_setiap_sumber():
    for nama, url, jenis, negara, jadwal, aktif in semua_sumber():
        assert nama.strip() and url.startswith("https://"), nama
        assert jenis in JENIS and isinstance(aktif, bool), nama
        assert negara in NEGARA_SAH, nama
        if jadwal:
            pemicu_cron(jadwal)


def test_daftar_riset_lengkap_dan_konsisten():
    baris = baca_riset()
    for r in baris:
        assert list(r) == KOLOM
        assert r["negara"] in NEGARA_SAH, r["nama"]
        assert set(filter(None, r["jenjang"].split(","))) <= {"S1", "S2", "S3", "pascadoktoral"}, r["nama"]
        assert r["robots"] in {"diizinkan", "dilarang", "tidak_ada", "tidak_terbaca"}, r["nama"]
        assert r["aktif"] in {"ya", "tidak"} and r["halaman_terbuka"] in {"ya", "tidak"}
        assert re.fullmatch(r"2026-\d\d-\d\d", r["tanggal_diperiksa"])
        if r["jenis"] == "pantau_otomatis" and r["aktif"] == "ya":
            assert r["halaman_terbuka"] == "ya" and r["robots"] in {"diizinkan", "tidak_ada"}, r["nama"]
            assert r["jadwal"], r["nama"]
        if r["robots"] == "dilarang" or r["halaman_terbuka"] == "tidak":
            assert r["aktif"] == "tidak" or r["jenis"] != "pantau_otomatis", r["nama"]
        teks = " ".join(r.values())
        assert not re.search("[\u2012-\u2015\u2190-\u21ff\U0001f300-\U0001faff]", teks), r["nama"]
    assert all(n <= 50 for n in Counter(r["kelompok"] for r in baris).values())
    assert len(sumber_riset()) == len(baris)


def test_tidak_memakai_google_scholar_atau_sinta():
    for _n, url, *_ in SUMBER_AWAL + sumber_riset():
        assert "scholar.google" not in url and "sinta.kemdik" not in url
