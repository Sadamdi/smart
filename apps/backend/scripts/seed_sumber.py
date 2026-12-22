"""Mengisi tabel sumber dengan laman awal beasiswa. Aman diulang (upsert berdasarkan url, tidak menghapus apa pun).

Pemakaian (dari apps/backend, dengan DATABASE_URL di .env):
    uv run python -m scripts.seed_sumber              # tambah yang baru dan samakan yang sudah ada
    uv run python -m scripts.seed_sumber --tambah-saja  # hanya tambah yang baru, baris lama tidak disentuh
    uv run python -m scripts.seed_sumber --tambah-saja --kelompok 2  # hanya kelompok 2 dari daftar riset
    uv run python -m scripts.seed_sumber --gabungkan-ganda [--terapkan]  # menonaktifkan alamat lama program yang digabung

Pakai --tambah-saja di produksi agar perubahan admin (misalnya sumber yang dinonaktifkan) tidak tertimpa.

Sumber terbagi dua: SUMBER_AWAL di bawah (sumber lama) dan daftar riset scripts/data/sumber_beasiswa.tsv, satu baris per
sumber dengan penyelenggara, negara, jenjang, sasaran, cara ambil, status robots.txt, tanggal diperiksa, dan keputusan
masuknya. Daftar riset dimasukkan per kelompok paling banyak 50 sumber. Sumber yang belum terverifikasi atau robots.txt-nya belum
terbaca masuk nonaktif, dan baru diaktifkan setelah diperiksa dari server (scripts/periksa_robots.py).
"""

import csv
import sys
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Sumber

# Sumber yang dapat dibaca AI (halaman publik): SatuBeasiswa, Beasiswa Unggulan, Djarum, BSI. Luarkampus (login) dan LPDP
# (captcha) tidak dilewati; Komdigi dan Scholarpedia hanya rujukan.
# (nama, url, jenis, negara, jadwal cron atau None, aktif). Metode per sumber: Dokument/01-Arsitektur/04-PEMANTAUAN-SUMBER.md
SUMBER_AWAL = [
    (
        "SatuBeasiswa Kemdiktisaintek",
        "https://satubeasiswa.kemdiktisaintek.go.id/beasiswa",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    ("Luarkampus.id", "https://luarkampus.id/beasiswa", "tautan_keluar", "Indonesia", None, True),
    (
        "Beasiswa Unggulan Kemendikdasmen",
        "https://beasiswaunggulan.kemendikdasmen.go.id",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    (
        "Informasi beasiswa Kemahasiswaan UIN Malang",
        "https://kemahasiswaan.uin-malang.ac.id/informasi-beasiswa",
        "pantau_otomatis",
        "Indonesia",
        "0 6 * * *",
        True,
    ),
    ("Djarum Beasiswa Plus", "https://djarumbeasiswaplus.org/home", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    (
        "Beasiswa LPDP Terintegrasi",
        "https://beasiswalpdp-terintegrasi.kemenkeu.go.id",
        "tautan_keluar",
        "Indonesia",
        None,
        True,
    ),
    ("BSI Scholarship", "https://bsischolarship.id", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Beasiswa Komdigi", "https://beasiswa.komdigi.go.id", "rujukan", "Indonesia", None, True),
    (
        "Scholarpedia (Kobi Education)",
        "https://scholarpedia.kobieducation.com/scholarship",
        "rujukan",
        "Indonesia",
        None,
        True,
    ),
    # Tambahan 4 November 2026 (sumber tambahan hasil riset bagian 12 dan 13, dan kalender beasiswa):
    (
        "KIP Kuliah Kemdiktisaintek",
        "https://kip-kuliah.kemdiktisaintek.go.id/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    ("Tanoto Foundation", "https://www.tanotofoundation.org/id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    (
        "Australia Awards Indonesia",
        "https://australiaawardsindonesia.org/",
        "pantau_otomatis",
        "Australia",
        "30 5 * * *",
        True,
    ),
    ("Turkiye Burslari", "https://turkiyeburslari.gov.tr/", "pantau_otomatis", "Turki", "30 5 * * *", True),
    (
        "INDBeasiswa: kalender beasiswa 2027 (agregator)",
        "https://indbeasiswa.com/daftar-beasiswa-2027/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    (
        "INDBeasiswa: beasiswa S1 (agregator)",
        "https://indbeasiswa.com/daftar-beasiswa-s1/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    (
        "SatuBeasiswa: peta situs (laman detail)",
        "https://satubeasiswa.kemdiktisaintek.go.id/sitemap.xml",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    # Tambahan 9 November 2026 (laman publik tanpa login yang dapat dibaca robot):
    ("LPDP Kemenkeu", "https://lpdp.kemenkeu.go.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Pertamina Foundation", "https://pertaminafoundation.org/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    (
        "Generasi Baru Indonesia (Bank Indonesia)",
        "https://www.bi.go.id/id/sdm/genbi/default.aspx",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    ("Beasiswa Kemenag", "https://beasiswa.kemenag.go.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Yayasan Tunas Muda", "https://www.ytm.or.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Beasiswa.id", "https://www.beasiswa.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Info Beasiswa", "https://www.infobeasiswa.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("INDBeasiswa beranda", "https://indbeasiswa.com/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    # Tambahan 16 November 2026 (penyelenggara resmi, robots.txt mengizinkan):
    (
        "AMINEF Fulbright untuk WNI",
        "https://www.aminef.or.id/grants-for-indonesians/fulbright-programs/",
        "pantau_otomatis",
        "Amerika Serikat",
        "30 5 * * *",
        True,
    ),
    ("Beasiswa UGM", "https://beasiswa.ugm.ac.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Bantuan Biaya Pendidikan ITB", "https://finaid.itb.ac.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Kemahasiswaan ITB", "https://kemahasiswaan.itb.ac.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Kemahasiswaan IPB", "https://kemahasiswaan.ipb.ac.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Sampoerna Foundation", "https://www.sampoernafoundation.org/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    # Tambahan 23 November 2026: sumber luar negeri dan daerah (semua laman publik, diuji dapat diakses):
    (
        "DAAD Jerman",
        "https://www.daad.de/en/study-and-research-in-germany/scholarships/",
        "pantau_otomatis",
        "Jerman",
        "30 5 * * *",
        True,
    ),
    ("AMINEF Fulbright Indonesia", "https://www.aminef.or.id/", "pantau_otomatis", "Amerika Serikat", "30 5 * * *", True),
    (
        "Study in Japan (MEXT dan JASSO)",
        "https://www.studyinjapan.go.jp/en/planning/scholarships/",
        "pantau_otomatis",
        "Jepang",
        "30 5 * * *",
        True,
    ),
    (
        "Erasmus+ untuk mahasiswa",
        "https://erasmus-plus.ec.europa.eu/opportunities/opportunities-for-individuals/students",
        "pantau_otomatis",
        "Uni Eropa",
        "30 5 * * *",
        True,
    ),
    ("Stipendium Hungaricum", "https://stipendiumhungaricum.hu/", "pantau_otomatis", "Hungaria", "30 5 * * *", True),
    ("Gates Cambridge", "https://gatescambridge.org/", "pantau_otomatis", "Inggris", "30 5 * * *", True),
    (
        "Commonwealth Scholarships UK",
        "https://cscuk.fcdo.gov.uk/scholarships/",
        "pantau_otomatis",
        "Inggris",
        "30 5 * * *",
        True,
    ),
    (
        "Swedish Institute Scholarships",
        "https://si.se/en/apply/scholarships/",
        "pantau_otomatis",
        "Swedia",
        "30 5 * * *",
        False,  # robots.txt melarang pengambilan; dipatuhi
    ),
    (
        "Beasiswa Pemprov Kalimantan Timur",
        "https://beasiswa.kaltimprov.go.id/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        False,  # rantai sertifikat SSL situs tidak valid; sertifikat tidak boleh dilewati
    ),
    (
        "Chevening (Inggris)",
        "https://www.chevening.org/scholarships/",
        "pantau_otomatis",
        "Inggris",
        "30 5 * * *",
        True,
    ),
    (
        "Fulbright AMINEF",
        "https://www.aminef.or.id/grants-for-indonesians/",
        "pantau_otomatis",
        "Amerika Serikat",
        "30 5 * * *",
        True,
    ),
    (
        "New Zealand Scholarships",
        "https://www.nzscholarships.govt.nz/",
        "pantau_otomatis",
        "Selandia Baru",
        "30 5 * * *",
        True,
    ),
    (
        "Taiwan Scholarship (MOE)",
        "https://taiwanscholarship.moe.gov.tw/",
        "pantau_otomatis",
        "Taiwan",
        "30 5 * * *",
        True,
    ),
    (
        "Eiffel Excellence (Campus France)",
        "https://www.campusfrance.org/en/eiffel-scholarship-program-of-excellence",
        "pantau_otomatis",
        "Prancis",
        "30 5 * * *",
        True,
    ),
    (
        "Mastercard Foundation Scholars",
        "https://mastercardfdn.org/all/scholars/",
        "pantau_otomatis",
        "Internasional",
        "30 5 * * *",
        True,
    ),
    (
        "Study in Holland: beasiswa",
        "https://www.studyinholland.nl/finances/scholarships",
        "pantau_otomatis",
        "Belanda",
        "30 5 * * *",
        True,
    ),
    (
        "Study in Flanders: beasiswa",
        "https://www.studyinflanders.be/scholarships",
        "pantau_otomatis",
        "Belgia",
        "30 5 * * *",
        True,
    ),
    (
        "Nuffic: beasiswa",
        "https://www.nuffic.nl/en/subjects/scholarships",
        "pantau_otomatis",
        "Belanda",
        "30 5 * * *",
        True,
    ),
    # Tambahan 2026-12-18: robots.txt dan ketentuan layanan diperiksa lebih dulu. WeMakeScholars (ketentuan
    # melarang penambangan data) dan ProFellow (ketentuan melarang penyalinan dan tampilan publik) tidak dimasukkan.
    (
        "Scholarship Portal (Studyportals)",
        "https://www.mastersportal.com/scholarships/",
        "pantau_otomatis",
        "Internasional",
        "0 5 * * *",
        True,
    ),
    ("Scholars4Dev", "https://www.scholars4dev.com/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    ("Opportunity Desk", "https://opportunitydesk.org/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    (
        "Opportunities Corners",
        "https://opportunitiescorners.com/",
        "pantau_otomatis",
        "Internasional",
        "0 5 * * *",
        True,
    ),
    ("ScholarshipDb", "https://scholarshipdb.net/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    ("FindAPhD", "https://www.findaphd.com/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    ("FindAMasters", "https://www.findamasters.com/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    ("EURAXESS", "https://euraxess.ec.europa.eu/", "pantau_otomatis", "Uni Eropa", "0 5 * * *", True),
    (
        "DAAD Scholarship Database",
        "https://www2.daad.de/deutschland/stipendium/datenbank/en/21148-scholarship-database/",
        "pantau_otomatis",
        "Jerman",
        "0 5 * * *",
        True,
    ),
    (
        "Erasmus Mundus Catalogue",
        "https://www.eacea.ec.europa.eu/scholarships/erasmus-mundus-catalogue_en",
        "pantau_otomatis",
        "Uni Eropa",
        "0 5 * * *",
        True,
    ),
    ("Scholarships Ads", "https://www.scholarshipsads.com/", "pantau_otomatis", "Internasional", "0 5 * * *", True),
    ("Academic Positions", "https://academicpositions.com/", "tautan_keluar", "Internasional", None, True),
    (
        "EU Funding and Tenders Portal",
        "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home",
        "tautan_keluar",
        "Uni Eropa",
        None,
        True,
    ),
    ("Schoters Beasiswa", "https://www.schoters.com/id/beasiswa", "tautan_keluar", "Indonesia", None, True),
    (
        "Beasiswa Kemdiktisaintek (BPDDI, penyelesaian studi)",
        "https://beasiswa.kemdiktisaintek.go.id/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    (
        "Kualifikasi Dikti (pra-doktoral)",
        "https://kualifikasidikti.kemdiktisaintek.go.id/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    (
        "Kemdiktisaintek (PMDSU, vokasi)",
        "https://kemdiktisaintek.go.id/",
        "pantau_otomatis",
        "Indonesia",
        "30 5 * * *",
        True,
    ),
    ("Karya Salemba Empat", "https://kse.or.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("BAZNAS", "https://baznas.go.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Dompet Dhuafa", "https://www.dompetdhuafa.org/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Rumah Kepemimpinan", "https://rumahkepemimpinan.org/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    ("Van Deventer-Maas", "https://vandeventer-maas.or.id/", "pantau_otomatis", "Indonesia", "30 5 * * *", True),
    (
        "GREAT Scholarships",
        "https://study-uk.britishcouncil.org/scholarships-funding/great-scholarships",
        "pantau_otomatis",
        "Inggris",
        "30 5 * * *",
        True,
    ),
    ("Rhodes Scholarship", "https://www.rhodeshouse.ox.ac.uk/", "pantau_otomatis", "Inggris", "30 5 * * *", True),
    ("JASSO", "https://www.jasso.go.jp/en/", "pantau_otomatis", "Jepang", "30 5 * * *", True),
    (
        "Global Korea Scholarship",
        "https://www.studyinkorea.go.kr/",
        "pantau_otomatis",
        "Korea Selatan",
        "30 5 * * *",
        True,
    ),
    (
        "Chinese Government Scholarship",
        "https://www.campuschina.org/",
        "pantau_otomatis",
        "Tiongkok",
        "30 5 * * *",
        True,
    ),
    ("VLIR-UOS", "https://www.vliruos.be/", "pantau_otomatis", "Belgia", "30 5 * * *", True),
    ("OeAD", "https://oead.at/en/", "pantau_otomatis", "Austria", "30 5 * * *", True),
    ("NAWA Poland", "https://nawa.gov.pl/en/", "pantau_otomatis", "Polandia", "30 5 * * *", True),
    (
        "Swiss Government Excellence Scholarships",
        "https://www.sbfi.admin.ch/sbfi/en/home/education/scholarships-and-grants/swiss-government-excellence-scholarships.html",
        "pantau_otomatis",
        "Swiss",
        "30 5 * * *",
        True,
    ),
    (
        "Study in Italy (beasiswa pemerintah Italia)",
        "https://studyinitaly.esteri.it/",
        "pantau_otomatis",
        "Italia",
        "30 5 * * *",
        True,
    ),
    ("Government of Ireland Scholarship", "https://hea.ie/", "pantau_otomatis", "Irlandia", "30 5 * * *", True),
    ("Study in Saudi", "https://studyinsaudi.moe.gov.sa/", "pantau_otomatis", "Arab Saudi", "30 5 * * *", True),
    (
        "A*STAR SINGA",
        "https://www.a-star.edu.sg/Scholarships/for-graduate-studies/singapore-international-graduate-award-singa",
        "pantau_otomatis",
        "Singapura",
        "30 5 * * *",
        True,
    ),
    ("IsDB Scholarship", "https://www.isdb.org/scholarships", "pantau_otomatis", "Internasional", "30 5 * * *", True),
    (
        "ADB-Japan Scholarship",
        "https://www.adb.org/work-with-us/careers/japan-scholarship-program",
        "pantau_otomatis",
        "Internasional",
        "30 5 * * *",
        True,
    ),
    (
        "World Bank JJ/WBGSP",
        "https://www.worldbank.org/en/programs/scholarships",
        "pantau_otomatis",
        "Internasional",
        "30 5 * * *",
        True,
    ),
    (
        "Knight-Hennessy Scholars",
        "https://knight-hennessy.stanford.edu/",
        "pantau_otomatis",
        "Amerika Serikat",
        "30 5 * * *",
        True,
    ),
    ("Yenching Academy", "https://yenching.pku.edu.cn/", "pantau_otomatis", "Tiongkok", "30 5 * * *", True),
    ("Schwarzman Scholars", "https://www.schwarzmanscholars.org/", "pantau_otomatis", "Tiongkok", "30 5 * * *", True),
    (
        "MSCA Doctoral Networks",
        "https://marie-sklodowska-curie-actions.ec.europa.eu/actions/doctoral-networks",
        "pantau_otomatis",
        "Uni Eropa",
        "30 5 * * *",
        True,
    ),
    (
        "Fulbright Foreign Student Program",
        "https://foreign.fulbrightonline.org/",
        "pantau_otomatis",
        "Amerika Serikat",
        "30 5 * * *",
        True,
    ),
    (
        "Malaysia International Scholarship",
        "https://mohe.gov.my/en/services/international-scholarship",
        "pantau_otomatis",
        "Malaysia",
        "30 5 * * *",
        True,
    ),
    ("Crossref Funder Registry API", "https://api.crossref.org/funders", "rujukan", "Internasional", None, True),
    ("OpenAlex Funders API", "https://api.openalex.org/funders", "rujukan", "Internasional", None, True),
    ("Simpler Grants.gov", "https://simpler.grants.gov/", "rujukan", "Amerika Serikat", None, True),
    # Tambahan 22 Desember 2026, program dosen PTKI/UIN. Beasiswa Unggulan Keagamaan Magister dan Doktor (BIB Kemenag)
    # didaftarkan lewat Beasiswa LPDP Terintegrasi dan Beasiswa Kemenag, keduanya sudah ada di atas. Portal beasiswa
    # luar negeri Kemenag belum dapat diperiksa dari lingkungan pengembang, jadi dimasukkan nonaktif sebagai tautan keluar
    # dan baru diaktifkan admin setelah alamat dan robots.txt-nya diperiksa.
    (
        "Beasiswa Kemenag Luar Negeri (MORA Scholarship)",
        "https://scholarship.kemenag.go.id/",
        "tautan_keluar",
        "Indonesia",
        None,
        False,
    ),
]


# Program yang pernah tercatat dua kali dengan alamat berbeda: alamat lama ke alamat yang dipertahankan (alamat kanonis
# menurut lamannya). Barisnya di basis data dinonaktifkan lewat --gabungkan-ganda, bukan dihapus, karena beasiswa yang sudah
# ditemukan masih merujuk ke sumber itu.
SUMBER_DIGABUNG = {
    "https://www.aauw.org/resources/programs/international-fellowships/": (
        "https://www.aauw.org/resources/programs/fellowships-grants/aauw-international-fellowships/"
    ),
    "https://www.rotary.org/en/our-programs/peace-fellowships-masters-degree-program": (
        "https://www.rotary.org/en/get-involved/our-programs/peace-fellowships/peace-fellowships-masters-degree-programs"
    ),
}


BERKAS_RISET = Path(__file__).parent / "data" / "sumber_beasiswa.tsv"


def baca_riset(berkas: Path = BERKAS_RISET) -> list[dict]:
    """Baris daftar riset sumber sebagai kamus per kolom (kosong bila berkas belum ada)."""
    if not berkas.exists():
        return []
    with berkas.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sumber_riset(kelompok: int | None = None) -> list[tuple]:
    """Daftar riset dalam bentuk tuple SUMBER_AWAL, bisa dibatasi satu kelompok."""
    return [
        (r["nama"], r["url"], r["jenis"], r["negara"], r["jadwal"] or None, r["aktif"] == "ya")
        for r in baca_riset()
        if kelompok is None or r["kelompok"] == str(kelompok)
    ]


def semua_sumber(kelompok: int | None = None) -> list[tuple]:
    """Sumber yang di-seed: SUMBER_AWAL dan daftar riset, atau hanya satu kelompok daftar riset."""
    return sumber_riset(kelompok) if kelompok is not None else SUMBER_AWAL + sumber_riset()


def main(tambah_saja: bool = False, kelompok: int | None = None) -> None:
    url = get_settings().database_url
    if not url:
        raise SystemExit("DATABASE_URL belum diisi.")
    engine = create_engine(url)
    daftar = semua_sumber(kelompok)
    if not daftar:
        raise SystemExit("Tidak ada sumber untuk kelompok itu.")
    nilai = [{"nama": n, "url": u, "jenis": j, "negara": ng, "jadwal": jd, "aktif": a} for n, u, j, ng, jd, a in daftar]
    stmt = insert(Sumber).values(nilai)
    if tambah_saja:
        stmt = stmt.on_conflict_do_nothing(index_elements=[Sumber.url]).returning(Sumber.url)
    else:
        stmt = stmt.on_conflict_do_update(
            index_elements=[Sumber.url],
            set_={
                "nama": stmt.excluded.nama,
                "jenis": stmt.excluded.jenis,
                "negara": stmt.excluded.negara,
                "jadwal": stmt.excluded.jadwal,
                "aktif": stmt.excluded.aktif,
            },
        )
    with engine.begin() as koneksi:
        hasil = koneksi.execute(stmt)
        if tambah_saja:
            baru = len(hasil.fetchall())
            print(f"{baru} sumber baru ditambahkan, {len(nilai) - baru} sudah ada dan tidak diubah.")
            return
    print(f"{len(nilai)} sumber diperiksa atau diisi.")


def gabungkan_ganda(sesi: Session) -> list[str]:
    """Menonaktifkan sumber beralamat lama bila sumber penggantinya aktif. Mengembalikan alamat yang dinonaktifkan."""
    hasil = []
    for lama, baru in SUMBER_DIGABUNG.items():
        s = sesi.scalar(select(Sumber).where(Sumber.url == lama, Sumber.aktif.is_(True)))
        if s is not None and sesi.scalar(select(Sumber.id).where(Sumber.url == baru, Sumber.aktif.is_(True))):
            s.aktif = False
            hasil.append(lama)
    sesi.flush()
    return hasil


def main_gabungkan(terapkan: bool) -> None:
    url = get_settings().database_url
    if not url:
        raise SystemExit("DATABASE_URL belum diisi.")
    with Session(create_engine(url)) as sesi:
        hasil = gabungkan_ganda(sesi)
        for u in hasil:
            print(u)
        if terapkan:
            sesi.commit()
        else:
            sesi.rollback()
    print(
        f"{len(hasil)} sumber ganda {'dinonaktifkan' if terapkan else 'akan dinonaktifkan (uji kering, tambahkan --terapkan)'}."
    )


def _kelompok(argumen: list[str]) -> int | None:
    if "--kelompok" not in argumen:
        return None
    try:
        return int(argumen[argumen.index("--kelompok") + 1])
    except (IndexError, ValueError):
        raise SystemExit("Pakai --kelompok N, misalnya --kelompok 1.") from None


if __name__ == "__main__":
    if "--gabungkan-ganda" in sys.argv[1:]:
        main_gabungkan("--terapkan" in sys.argv[1:])
        raise SystemExit
    main(tambah_saja="--tambah-saja" in sys.argv[1:], kelompok=_kelompok(sys.argv[1:]))
