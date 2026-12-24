"""Rincian lengkap beasiswa dari laman resminya: manfaat, syarat, berkas, cara mendaftar, jadwal, kuota, dan kontak.

Validasi (pemantau_ai) hanya mengambil data yang bisa diukur mesin kelayakan. Modul ini membaca sisanya agar halaman detail
SMART selengkap laman penyelenggara. Urutannya hemat AI:

1. Pengurai aturan (urai.py) membaca susunan laman. Bila hasilnya cukup, selesai tanpa AI.
2. Laman yang tidak bersusun masuk antrean AI, yang dikerjakan sedikit demi sedikit dengan jatah harian sendiri.
3. Setiap laman diperiksa ulang berkala tanpa AI. AI hanya dipanggil lagi bila kutipan lamanya sudah tidak ada di laman.

AI tidak dipercaya begitu saja: setiap butir wajib menyertakan kutipan yang benar ada di laman, dan setiap angka pada butir
harus ada di kutipannya. Butir yang tidak lolos dibuang, bukan diperbaiki."""

import logging
import re
import time
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from urllib.parse import urlparse

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import UpstreamUnavailable, ValidationFailed
from app.models import Beasiswa, BerkasWajib, Persyaratan
from app.rekomendasi.penyelenggara import portal
from app.rekomendasi.tautan import kata_pembeda
from app.services import laman, pemantau_ai, urai

logger = logging.getLogger(__name__)

DAFTAR = ("manfaat", "berkas", "cara_daftar", "kontak", "catatan")
BATAS_BUTIR = {"manfaat": 20, "syarat": 40, "berkas": 30, "cara_daftar": 20, "jadwal": 20, "kontak": 6, "catatan": 12}
ISI = (*BATAS_BUTIR, "lainnya", "kuota")
TURUNAN_MAKS = 3
TEKS_TURUNAN = 9000
PERIKSA_LAGI_HARI = 7  # laman diperiksa ulang tanpa AI sesudah sekian hari
PERIODE_BARU_HARI = 30  # beasiswa kedaluwarsa diperiksa apakah membuka periode baru
COBA_LAGI_HARI = 14  # laman yang gagal dibaca atau dijawab AI baru dicoba lagi sesudah sekian hari
INTERNAL = {
    "dicoba_pada",
    "gagal",
    "bukti",
    "cara",
    "antre_ai",
    "dicek_pada",
    "tenggat_laman",
}  # catatan kerja, tidak dikirim ke pengguna

_KATA_TURUNAN = re.compile(
    r"eligib|requirement|benefit|coverage|how to apply|application (process|procedure|guide)|key dates|timeline|guideline|"
    r"what.{0,12}cover|persyaratan|syarat|manfaat|cakupan|cara (men)?daftar|pendaftaran|jadwal|tahapan|berkas|dokumen|"
    r"panduan|pedoman|juknis|petunjuk|booklet|poster",
    re.IGNORECASE,
)
_BILANGAN = {
    k: str(i)
    for i, kata in enumerate(
        (
            "one satu once sekali first pertama", "two dua twice second kedua both", "three tiga third ketiga", "four empat",
            "five lima", "six enam", "seven tujuh", "eight delapan", "nine sembilan", "ten sepuluh", "eleven sebelas",
            "twelve dua belas",
        ),
        1,
    )
    for k in kata.split()
}  # fmt: skip
_BILANGAN["belas"] = "12"
_BULAN = {
    k: str(i)
    for i, kata in enumerate(
        ("jan", "feb", "mar", "apr", "may mei", "jun", "jul", "aug agu", "sep", "oct okt", "nov", "dec des"), 1
    )
    for k in kata.split()
}

PROMPT = """Beasiswa: {nama}
Laman: {url}

Rangkum isi laman untuk calon pendaftar, dalam bahasa Indonesia yang jelas. Ambil SEMUA informasi tentang beasiswa ini saja,
bukan tentang program lain, menu, atau berita. Nama program, kampus, sertifikat, dan alamat ditulis seperti aslinya.
Setiap butir wajib punya "kutipan": salinan persis kata per kata dari teks laman (cukup bagian yang membuktikan butir itu,
paling panjang 200 huruf). Angka, tanggal, dan nominal pada butir harus sama dengan kutipannya; jangan menghitung atau
mengubah satuan. Yang tidak tertulis dikosongkan, jangan menebak.

Keluarkan satu objek JSON:
{{
  "manfaat": [{{"teks": satu manfaat atau hal yang tidak ditanggung, "kutipan": ...}}],
  "syarat": [{{"judul": pokok syarat 1 sampai 3 kata (misalnya "Usia S2", "Bahasa"), "teks": isi syarat, "kutipan": ...}}],
  "berkas": [{{"teks": satu berkas beserta ketentuannya, "kutipan": ...}}],
  "cara_daftar": [{{"teks": satu langkah, berurutan, "kutipan": ...}}],
  "jadwal": [{{"waktu": tanggal atau rentang tanggal seperti tertulis, "teks": kegiatan, "kutipan": ...}}],
  "kuota": {{"teks": jumlah penerima, "kutipan": ...}} atau null,
  "kontak": [{{"teks": email, telepon, atau alamat kontak, "kutipan": ...}}],
  "catatan": [{{"teks": hal penting lain, misalnya larangan menerima beasiswa ganda, "kutipan": ...}}],
  "tenggat": "YYYY-MM-DD" atau null (batas akhir pendaftaran bagi pelamar), "kutipan_tenggat": kutipan persis atau null,
  "persyaratan": [{{"jenis": salah satu dari {jenis}, "nilai": nilai sesuai jenis, "kutipan": kutipan persis}}]
}}
Untuk "persyaratan": ipk_minimum angka 0 sampai 4; semester_minimum dan semester_maksimum bilangan bulat; usia_maksimum
bilangan bulat, hanya bila satu batas berlaku untuk semua jenjang; penghasilan_maksimum bilangan bulat rupiah per bulan;
domisili daftar nama daerah; jenis_kampus "negeri" atau "swasta"; sertifikat_bahasa objek {{"jenis":"toefl" atau "ielts",
"nilai":angka}}. Jenis lain tidak perlu.

TEKS LAMAN:
{teks}"""
JENIS_UKUR = (
    "ipk_minimum", "semester_minimum", "semester_maksimum", "usia_maksimum", "penghasilan_maksimum", "domisili",
    "jenis_kampus", "sertifikat_bahasa",
)  # fmt: skip


def _polos(teks: str) -> str:
    """Bentuk pembanding kutipan: tanpa alamat tautan, tanda baca, dan perbedaan spasi."""
    return " ".join(re.findall(r"\w+", re.sub(r"\[https?://[^\]]*\]", " ", teks.lower())))


def _angka(teks: str) -> set[str]:
    """Semua bilangan pada teks. Pemisah ribuan dibuang, kata bilangan dan nama bulan disamakan antarbahasa."""
    t = teks.lower()
    hasil = {
        re.sub(r"[.,](?=\d{3}\b)", "", a).replace(",", ".").lstrip("0") or "0" for a in re.findall(r"\d+(?:[.,]\d+)*", t)
    }
    kata = re.findall(r"[a-z]+", t)
    return hasil | {_BILANGAN[k] for k in kata if k in _BILANGAN} | {_BULAN[k[:3]] for k in kata if k[:3] in _BULAN}


def _angka_wajib(teks: str) -> set[str]:
    """Angka yang harus ada di kutipan. Sebutan jenjang seperti S1 atau D4 bukan angka data."""
    return {
        re.sub(r"[.,](?=\d{3}\b)", "", a).replace(",", ".").lstrip("0") or "0"
        for a in re.findall(r"\d+(?:[.,]\d+)*", re.sub(r"\b[SD][1-4]\b", " ", teks))
    }


def terbukti(isi: str, kutipan: object, laman_polos: str) -> bool:
    """Kutipan ada di laman dan semua angka pada butir ada di kutipannya."""
    if not isinstance(kutipan, str):
        return False
    k = _polos(kutipan)
    return len(k) >= 6 and f" {k} " in f" {laman_polos} " and _angka_wajib(isi) <= _angka(kutipan)


def _rapi(v: object, maks: int) -> str:
    return re.sub(r"\s+", " ", v).strip(" \t-•;")[:maks] if isinstance(v, str) else ""


def saring(data: dict, teks: str) -> dict:
    """Menyisakan butir yang terbukti, dalam bentuk yang disimpan dan ditampilkan."""
    lp = _polos(teks)
    hasil: dict = {}
    bukti: list[str] = []
    for kunci, batas in BATAS_BUTIR.items():
        butir, sudah = [], set()
        for x in data.get(kunci) if isinstance(data.get(kunci), list) else []:
            if not isinstance(x, dict):
                continue
            isi = _rapi(x.get("teks"), 400)
            kepala = _rapi(x.get({"syarat": "judul", "jadwal": "waktu"}.get(kunci, "")), 80)
            if len(isi) < 3 or isi.lower() in sudah or not terbukti(f"{kepala} {isi}", x.get("kutipan"), lp):
                continue
            sudah.add(isi.lower())
            bukti.append(_polos(x["kutipan"])[:200])
            if kunci == "syarat":
                butir.append({"judul": kepala, "teks": isi})
            elif kunci == "jadwal":
                if kepala:
                    butir.append({"waktu": kepala, "teks": isi})
            else:
                butir.append(isi)
        if butir:
            hasil[kunci] = butir[:batas]
    k = data.get("kuota")
    if isinstance(k, dict) and (isi := _rapi(k.get("teks"), 160)) and terbukti(isi, k.get("kutipan"), lp):
        hasil["kuota"] = isi
    if hasil:
        hasil["bukti"] = bukti
    return hasil


def tautan_turunan(teks: str, url: str, nama: str) -> list[str]:
    """Laman pendukung di situs yang sama: di bawah alamat laman ini, atau dokumen panduan yang menyebut programnya."""
    dasar = urlparse(url)
    induk = dasar.path.rsplit("/", 1)[0] if "." in dasar.path.rsplit("/", 1)[-1] else dasar.path.rstrip("/")
    kata = kata_pembeda(nama)
    hasil: list[str] = []
    for m in re.finditer(r"([^\n\[\]]{3,200}?)\s*\[(https?://[^\]\s]+)\]", teks):
        jangkar, t = m.group(1), m.group(2).split("#")[0]
        u = urlparse(t)
        if u.netloc.removeprefix("www.") != dasar.netloc.removeprefix("www.") or t.rstrip("/") == url.split("#")[0].rstrip(
            "/"
        ):
            continue
        pdf = u.path.lower().endswith(".pdf")
        sebut = bool(kata & set(re.findall(r"[a-z0-9]{3,}", f"{jangkar} {u.path}".lower())))
        dekat = len(induk) > 1 and u.path.startswith(induk + "/")
        if _KATA_TURUNAN.search(f"{jangkar} {u.path.replace('-', ' ')}") and (dekat or (pdf and sebut)) and t not in hasil:
            hasil.append(t)
    return hasil[:TURUNAN_MAKS]


TEKS_MINIMUM_AI = 600  # laman yang lebih pendek dari ini tidak memuat rincian apa pun untuk dibaca AI
_PERLU_MASUK = re.compile(
    r"masuk untuk melihat|silakan (masuk|login)|(log ?in|sign in) to (view|see|continue)|harus login", re.IGNORECASE
)


_KALIMAT = re.compile(
    r"\b(applicants?|candidates?|you|please|must|should|will|reminder|note|pelamar|pendaftar|peserta|wajib|harap|catatan)\b",
    re.IGNORECASE,
)


def _kini() -> str:
    return datetime.now(UTC).isoformat()


@dataclass
class Bacaan:
    """Laman resmi beserta laman pendukungnya, dan hasil pengurai aturan."""

    teks: str
    alamat: list[str]
    hasil: dict
    cukup: bool
    khusus: bool = True  # laman program ini sendiri, bukan daftar atau halaman umum


def _blok(d: laman.Dokumen) -> tuple[str, list[urai.Blok]]:
    return urai.pecah(d.html) if d.html else ("", urai.pecah_teks(d.teks))


def _membahas(nama: str, url: str, judul: str, blok: list[urai.Blok]) -> bool:
    """Laman khusus program ini, bukan daftar atau halaman umum yang kebetulan punya bagian syarat."""
    kata = kata_pembeda(nama)
    kepala = " ".join([judul, url, *(b.teks for b in blok if b.jenis == "judul" and b.tingkat <= 2)]).lower()
    return not kata or any(k in kepala for k in kata)


def baca(url: str, nama: str, hari_ini: date) -> Bacaan:
    """Mengambil laman lalu menguraikannya dengan aturan. Laman pendukung hanya dibuka bila laman utama belum cukup."""
    utama = laman.ambil_dokumen(url, maks=pemantau_ai.POTONGAN * pemantau_ai.POTONGAN_MAKS)
    judul, blok = _blok(utama)
    hasil = urai.urai(blok, hari_ini)
    bagian, alamat = [pemantau_ai._cuplikan(utama.teks, nama, 9000)], [url]
    khusus = not portal(url) and _membahas(nama, url, judul, blok)
    if not (khusus and urai.cukup(hasil)) and not portal(url):
        for t in tautan_turunan(utama.teks, url, nama):
            try:
                d = laman.ambil_dokumen(t, maks=TEKS_TURUNAN)
            except laman.LamanGagal:
                continue
            if len(d.teks) < 200:
                continue
            bagian.append(f"[Laman pendukung: {t}]\n{d.teks}")
            alamat.append(t)
            for k, v in urai.urai(_blok(d)[1], hari_ini).items():
                if not k.startswith("_") and k not in (
                    "lainnya",
                    "bahasa",
                ):  # tenggat dan batas angka hanya dipercaya dari laman program itu sendiri
                    hasil.setdefault(k, v)
    elif portal(url) and _membahas(nama, url, judul, blok):
        khusus = True  # portal informasi dengan satu laman per beasiswa
    return Bacaan("\n\n".join(bagian), alamat, hasil, khusus and urai.cukup(hasil), khusus)


def ada_isi(rincian: dict | None) -> bool:
    return any((rincian or {}).get(k) for k in ISI)


def publik(rincian: dict | None) -> dict | None:
    """Rincian untuk pengguna: tanpa catatan kerja, atau None bila belum ada isinya."""
    return {k: v for k, v in rincian.items() if k not in INTERNAL} if rincian and ada_isi(rincian) else None


def _gagal(b: Beasiswa, pesan: str) -> str:
    """Mencatat kegagalan. Rincian yang sudah ada tidak dihapus oleh satu kegagalan."""
    lama = {k: v for k, v in (b.rincian or {}).items() if k != "antre_ai"}
    b.rincian = {**lama, "gagal": pesan[:200], "dicek_pada": _kini()}
    return "gagal"


def _simpan(sesi: Session, b: Beasiswa, hasil: dict, cara: str, alamat: list[str], antre: bool = False) -> None:
    """Menyimpan rincian. dibaca_pada hanya berubah bila isinya berubah."""
    lama = b.rincian or {}
    isi = {k: v for k, v in hasil.items() if not k.startswith("_")}
    sama = ada_isi(lama) and all(lama.get(k) == isi.get(k) for k in ISI)
    b.rincian = {
        **isi,
        "sumber": alamat,
        "cara": cara,
        "dicek_pada": _kini(),
        "dibaca_pada": lama["dibaca_pada"] if sama else _kini(),
        **{k: lama[k] for k in ("tenggat_laman",) if k in lama},
        **({"antre_ai": True} if antre else {}),
    }
    if hasil.get("manfaat") and len(b.manfaat or "") < 80:
        b.manfaat = ". ".join(x.rstrip(".") for x in hasil["manfaat"][:4])[:2000] + "."


def periksa(sesi: Session, b: Beasiswa, hari_ini: date) -> str:
    """Membaca atau memeriksa ulang laman satu beasiswa tanpa AI.

    Hasil: 'aturan' (terbaca), 'tetap' (tidak berubah), 'antre' (perlu AI), atau 'gagal'."""
    try:
        r = baca(b.tautan_resmi, b.nama, hari_ini)
    except laman.LamanGagal as exc:
        return _gagal(b, str(exc))
    lama = b.rincian or {}
    if r.khusus:
        _pembaruan_tenggat(b, r.hasil.get("_tenggat"), r.hasil.get("_lewat"))
        lama = b.rincian or {}
    if b.status != "terbit" and not ada_isi(lama):  # hanya diperiksa apakah membuka periode baru
        b.rincian = {**lama, "dicek_pada": _kini()}
        return "tetap"
    if lama.get("cara") == "ai" and lama.get("bukti"):
        polos = _polos(r.teks)
        if all(k in polos for k in lama["bukti"]):
            b.rincian = {k: v for k, v in lama.items() if k != "gagal"} | {"dicek_pada": _kini()}
            return "tetap"
    if r.cukup:
        sebelum = lama.get("dibaca_pada")
        _simpan(sesi, b, r.hasil, "aturan", r.alamat)
        _isi_kosong(sesi, b, r.hasil.get("_tenggat"), r.hasil.get("_terukur", []), r.hasil.get("berkas", []))
        return "tetap" if b.rincian["dibaca_pada"] == sebelum else "aturan"
    if len(r.teks) < 2000 and _PERLU_MASUK.search(r.teks):
        return _gagal(b, "Rincian di laman ini hanya terlihat setelah masuk akun")
    if len(r.teks) < TEKS_MINIMUM_AI:
        return _gagal(b, "Isi laman terlalu sedikit untuk dibaca")
    if ada_isi(lama):  # yang lama tetap tampil sampai pembacaan barunya selesai
        b.rincian = {k: v for k, v in lama.items() if k != "gagal"} | {"antre_ai": True, "dicek_pada": _kini()}
    else:
        _simpan(sesi, b, r.hasil, "aturan", r.alamat, antre=True)
    return "antre"


def isi_rincian(sesi: Session, settings: Settings, b: Beasiswa, hari_ini: date, teks: str | None = None) -> str:
    """Membaca laman satu beasiswa dengan AI dan menyimpan rinciannya. Hasil 'lengkap' atau 'gagal'.

    Data terukur (tenggat, syarat, manfaat, berkas) hanya diisi bila masih kosong, tidak pernah ditimpa."""
    alamat, dasar = [b.tautan_resmi], {}
    if teks is None:
        try:
            r = baca(b.tautan_resmi, b.nama, hari_ini)
        except laman.LamanGagal as exc:
            return _gagal(b, str(exc))
        teks, alamat, dasar = r.teks, r.alamat, r.hasil
    if len(teks) < 200:
        return _gagal(b, "Isi laman terlalu sedikit untuk dibaca")
    pesan = PROMPT.format(nama=b.nama, url=b.tautan_resmi, jenis=list(JENIS_UKUR), teks=teks)
    try:
        data = pemantau_ai._json_dari(pemantau_ai.tanya_ai(sesi, settings, pemantau_ai.SISTEM, pesan, timeout=180))
    except ValidationFailed as exc:
        return _gagal(b, exc.message)
    hasil = saring(data, teks)
    if not hasil:
        return _gagal(b, "Tidak ada butir yang terbukti di laman")
    if dasar.get("kontak"):
        hasil.setdefault("kontak", dasar["kontak"])
    _simpan(sesi, b, {**hasil, "bahasa": "id"}, "ai", alamat)
    tenggat = pemantau_ai.tenggat_terverifikasi(data.get("tenggat"), data.get("kutipan_tenggat"), teks)
    _isi_kosong(sesi, b, tenggat if tenggat and tenggat >= hari_ini + timedelta(days=3) else None, _syarat_ai(data, teks),
                hasil.get("berkas", []))  # fmt: skip
    return "lengkap"


def _syarat_ai(data: dict, teks: str) -> list[tuple[str, dict]]:
    syarat = []
    calon = [x for x in data.get("persyaratan") or [] if isinstance(x, dict) and x.get("jenis") in JENIS_UKUR]
    for jenis in JENIS_UKUR:
        sah = [s for s in (pemantau_ai.syarat_valid(x, teks) for x in calon if x["jenis"] == jenis) if s]
        if len(sah) == 1:  # beberapa batas berarti berbeda menurut jenjang: tampil di rincian, tidak diukur
            syarat += sah
    return syarat


def _pembaruan_tenggat(b: Beasiswa, tenggat: date | None, lewat: date | None = None) -> None:
    """Mengikuti tenggat di laman resmi: mengisi yang kosong, mengikuti yang digeser, dan membuka lagi periode baru.

    Tenggat yang berbeda hanya ditimpa bila tenggat tersimpan memang berasal dari laman yang sama pada pemeriksaan
    sebelumnya, sehingga hasil validasi atau isian admin aman. lewat adalah batas terakhir di laman yang sudah tutup;
    dengan mengisinya, tugas harian menandai beasiswa itu kedaluwarsa."""
    baru = tenggat or lewat
    if baru is None:
        return
    lama = b.rincian or {}
    dari_laman = b.tenggat is None or lama.get("tenggat_laman") == b.tenggat.isoformat()
    if b.status == "kedaluwarsa":
        if tenggat is None or (b.tenggat and tenggat <= b.tenggat):
            return
        # pernah terbaca lengkap: langsung terbit lagi; selain itu lewat validasi dulu
        b.status = "terbit" if ada_isi(lama) else "menunggu_validasi"
        dari_laman = True
        logger.info("Beasiswa %s membuka periode baru sampai %s", b.id, tenggat)
    if dari_laman:
        b.tenggat = baru
    if b.tenggat == baru:
        b.rincian = {**lama, "tenggat_laman": baru.isoformat()}


def _isi_kosong(sesi: Session, b: Beasiswa, tenggat: date | None, syarat: list, berkas: list[str]) -> None:
    """Melengkapi data terukur yang masih kosong. Yang sudah ada tidak ditimpa."""
    if b.tenggat is None and tenggat:
        b.tenggat = tenggat
    _isi_syarat_berkas(sesi, b, syarat, berkas)


def nama_berkas(berkas: list[str]) -> list[str]:
    """Nama pendek untuk checklist, misalnya "Passport Home Page" dari "Passport Home Page: Applicants are required ...".
    Kalimat keterangan yang bukan nama berkas tidak dijadikan butir checklist; teks lengkapnya tetap ada di rincian."""
    hasil = []
    for x in berkas:
        nama = x.strip(" .;") if len(x) <= 80 else re.split(r"[:(]|\.\s", x)[0].strip(" .;")
        if 3 <= len(nama) <= 80 and not _KALIMAT.search(nama):
            hasil.append(nama)
    return list(dict.fromkeys(hasil))


def _isi_syarat_berkas(sesi: Session, b: Beasiswa, syarat: list, berkas: list[str]) -> None:
    ada_syarat = sesi.scalar(select(func.count()).where(Persyaratan.beasiswa_id == b.id, Persyaratan.jenis != "jenjang"))
    ada_berkas = sesi.scalar(select(func.count()).where(BerkasWajib.beasiswa_id == b.id))
    pemantau_ai._simpan_syarat(sesi, b, [] if ada_syarat else syarat, [] if ada_berkas else nama_berkas(berkas)[:20])


def ringkas(rincian: dict | None, maks: int = 1800) -> str:
    """Rincian sebagai satu baris teks untuk konteks asisten, atau kosong bila belum terbaca."""
    if not rincian or not ada_isi(rincian):
        return ""
    bagian = []
    for kunci, label in (("syarat", "syarat"), ("jadwal", "jadwal"), ("berkas", "berkas"), ("cara_daftar", "cara mendaftar"),
                         ("catatan", "catatan"), ("kontak", "kontak")):  # fmt: skip
        butir = rincian.get(kunci) or []
        isi = [x if isinstance(x, str) else f"{x.get('judul') or x.get('waktu')}: {x['teks']}" for x in butir]
        if isi:
            bagian.append(f"{label}: " + "; ".join(isi))
    for x in rincian.get("lainnya") or []:
        bagian.append(f"{x['judul']}: " + "; ".join(x["butir"]))
    if rincian.get("kuota"):
        bagian.insert(0, f"kuota: {rincian['kuota']}")
    return ". ".join(bagian)[:maks]


def _dicek_sebelum(hari_ini: date, hari: int):
    batas = datetime.combine(hari_ini - timedelta(days=hari), datetime.min.time(), UTC).isoformat()
    return func.coalesce(Beasiswa.rincian["dicek_pada"].astext, "") < batas


def perlu_diperiksa(hari_ini: date):
    """Yang terbit dan belum pernah dibaca atau sudah waktunya diperiksa ulang, serta yang kedaluwarsa sebulan sekali untuk
    mengetahui periode barunya."""
    gagal = Beasiswa.rincian.has_key("gagal")
    return or_(
        and_(
            Beasiswa.status == "terbit",
            or_(
                Beasiswa.rincian.is_(None),
                ~Beasiswa.rincian.has_key("cara") & ~gagal,
                and_(~gagal, _dicek_sebelum(hari_ini, PERIKSA_LAGI_HARI)),
                and_(gagal, _dicek_sebelum(hari_ini, COBA_LAGI_HARI)),
            ),
        ),
        and_(Beasiswa.status == "kedaluwarsa", _dicek_sebelum(hari_ini, PERIODE_BARU_HARI)),
    )


def _periksa_aman(sesi: Session, b: Beasiswa, hari_ini: date) -> str:
    """periksa() yang langsung disimpan. Satu laman yang aneh tidak menghentikan antrean."""
    try:
        hasil = periksa(sesi, b, hari_ini)
        sesi.commit()
        return hasil
    except Exception:
        sesi.rollback()
        logger.exception("Laman beasiswa gagal diperiksa")
        _gagal(b, "Laman tidak dapat diuraikan")
        sesi.commit()
        return "gagal"


def _antrean(hari_ini: date, batas: int):
    """Yang terbit sebelum yang kedaluwarsa; yang belum pernah dibaca, lalu yang paling lama tidak diperiksa."""
    dicek = func.coalesce(Beasiswa.rincian["dicek_pada"].astext, "")
    return (
        select(Beasiswa)
        .where(perlu_diperiksa(hari_ini))
        .order_by(Beasiswa.status != "terbit", dicek, Beasiswa.tenggat.asc().nulls_last(), Beasiswa.id)
        .limit(batas)
    )


def periksa_laman(sesi: Session, hari_ini: date, batas: int = 25) -> Counter[str]:
    """Satu putaran tanpa AI."""
    return Counter(_periksa_aman(sesi, b, hari_ini) for b in sesi.scalars(_antrean(hari_ini, batas)).all())


def periksa_paralel(buka_sesi: Callable[[], Session], hari_ini: date, batas: int, pekerja: int) -> Counter[str]:
    """Pengisian besar: situs yang berbeda dikerjakan bersamaan, situs yang sama tetap berurutan dengan jedanya."""
    per_situs: dict[str, list] = {}
    with buka_sesi() as sesi:
        for b in sesi.scalars(_antrean(hari_ini, batas)):
            per_situs.setdefault(urlparse(b.tautan_resmi).netloc, []).append(b.id)

    def kerjakan(daftar: list) -> Counter[str]:
        hitung: Counter[str] = Counter()
        with buka_sesi() as sesi:
            for i in daftar:
                hitung[_periksa_aman(sesi, sesi.get(Beasiswa, i), hari_ini)] += 1
        return hitung

    with ThreadPoolExecutor(pekerja) as kolam:
        return sum(kolam.map(kerjakan, sorted(per_situs.values(), key=len, reverse=True)), Counter())


def lengkapi_ai(sesi: Session, settings: Settings, hari_ini: date, batas: int = 5) -> dict[str, int]:
    """Mengerjakan antrean AI, yang tenggatnya paling dekat lebih dulu. Berhenti bila jatah rincian hari ini habis."""
    hitung = {"lengkap": 0, "gagal": 0, "berhenti": 0}
    antre = sesi.scalars(
        select(Beasiswa)
        .where(Beasiswa.status == "terbit", Beasiswa.rincian.has_key("antre_ai"))
        .order_by(Beasiswa.tenggat.asc().nulls_last(), Beasiswa.id)
        .limit(batas)
    ).all()
    for i, b in enumerate(antre):
        if pemantau_ai.pemakaian_ai(sesi, hari_ini) >= settings.ai_batas_harian_rincian > 0:
            hitung["berhenti"] = 1
            break
        if i:
            time.sleep(pemantau_ai.JEDA_DETIK)
        try:
            hitung[isi_rincian(sesi, settings, b, hari_ini)] += 1
        except UpstreamUnavailable:  # kuota harian habis atau layanan AI mati: dilanjutkan putaran berikutnya
            sesi.rollback()
            hitung["berhenti"] = 1
            break
        sesi.commit()
    return hitung
