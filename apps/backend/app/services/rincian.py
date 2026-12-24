"""Rincian lengkap beasiswa dari laman resminya: manfaat, syarat, berkas, cara mendaftar, jadwal, kuota, dan kontak.

Validasi (pemantau_ai) hanya mengambil data yang bisa diukur mesin kelayakan. Modul ini membaca sisanya agar halaman detail
SMART selengkap laman penyelenggara. Laman turunan (cara mendaftar, syarat, panduan PDF) di situs yang sama ikut dibaca.
AI tidak dipercaya begitu saja: setiap butir wajib menyertakan kutipan yang benar ada di laman, dan setiap angka pada butir
harus ada di kutipannya. Butir yang tidak lolos dibuang, bukan diperbaiki."""

import logging
import re
import time
from datetime import UTC, date, datetime, timedelta
from urllib.parse import urlparse

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import UpstreamUnavailable, ValidationFailed
from app.models import Beasiswa, BerkasWajib, Persyaratan
from app.rekomendasi.penyelenggara import portal
from app.rekomendasi.tautan import kata_pembeda
from app.services import laman, pemantau_ai

logger = logging.getLogger(__name__)

DAFTAR = ("manfaat", "berkas", "cara_daftar", "kontak", "catatan")
BATAS_BUTIR = {"manfaat": 12, "syarat": 20, "berkas": 25, "cara_daftar": 12, "jadwal": 12, "kontak": 6, "catatan": 8}
TURUNAN_MAKS = 3
TEKS_TURUNAN = 9000
COBA_LAGI_HARI = 14  # laman yang gagal dibaca baru dicoba lagi sesudah sekian hari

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


def ambil_lengkap(url: str, nama: str) -> tuple[str, list[str]]:
    """Teks laman beserta laman pendukungnya, dan daftar alamat yang benar-benar terbaca."""
    penuh = laman.ambil_teks(url, maks=pemantau_ai.POTONGAN * pemantau_ai.POTONGAN_MAKS)
    bagian, alamat = [pemantau_ai._cuplikan(penuh, nama, 9000)], [url]
    if not portal(url):
        for t in tautan_turunan(penuh, url, nama):
            try:
                isi = laman.ambil_teks(t, maks=TEKS_TURUNAN)
            except laman.LamanGagal:
                continue
            if len(isi) > 200:
                bagian.append(f"[Laman pendukung: {t}]\n{isi}")
                alamat.append(t)
    return "\n\n".join(bagian), alamat


def _gagal(b: Beasiswa, pesan: str) -> str:
    lama = b.rincian or {}
    if not any(lama.get(k) for k in BATAS_BUTIR):  # rincian yang sudah ada tidak dihapus oleh satu kegagalan
        b.rincian = {"gagal": pesan[:200], "dibaca_pada": datetime.now(UTC).isoformat()}
    return "gagal"


def isi_rincian(sesi: Session, settings: Settings, b: Beasiswa, hari_ini: date, teks: str | None = None) -> str:
    """Membaca laman satu beasiswa dan menyimpan rinciannya. Hasil 'lengkap', 'kosong', atau 'gagal'.

    Data terukur (tenggat, syarat, manfaat, berkas) hanya diisi bila masih kosong, tidak pernah ditimpa."""
    alamat = [b.tautan_resmi]
    if teks is None:
        try:
            teks, alamat = ambil_lengkap(b.tautan_resmi, b.nama)
        except laman.LamanGagal as exc:
            return _gagal(b, str(exc))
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
    b.rincian = {**hasil, "sumber": alamat, "dibaca_pada": datetime.now(UTC).isoformat()}
    if hasil.get("manfaat") and len(b.manfaat or "") < 80:
        b.manfaat = ". ".join(x.rstrip(".") for x in hasil["manfaat"][:4])[:2000] + "."
    tenggat = pemantau_ai.tenggat_terverifikasi(data.get("tenggat"), data.get("kutipan_tenggat"), teks)
    if b.tenggat is None and tenggat and tenggat >= hari_ini + timedelta(days=3):
        b.tenggat = tenggat
    _lengkapi_syarat(sesi, b, data, hasil, teks)
    return "lengkap"


def _lengkapi_syarat(sesi: Session, b: Beasiswa, data: dict, hasil: dict, teks: str) -> None:
    terukur = sesi.scalar(select(func.count()).where(Persyaratan.beasiswa_id == b.id, Persyaratan.jenis != "jenjang"))
    berkas = sesi.scalar(select(func.count()).where(BerkasWajib.beasiswa_id == b.id))
    syarat = []
    if not terukur:
        calon = [x for x in data.get("persyaratan") or [] if isinstance(x, dict) and x.get("jenis") in JENIS_UKUR]
        for jenis in JENIS_UKUR:
            sah = [s for s in (pemantau_ai.syarat_valid(x, teks) for x in calon if x["jenis"] == jenis) if s]
            if len(sah) == 1:  # beberapa batas berarti berbeda menurut jenjang: tampil di rincian, tidak diukur
                syarat += sah
    nama_berkas = [] if berkas else [x[:120] for x in hasil.get("berkas", [])][:15]
    pemantau_ai._simpan_syarat(sesi, b, syarat, nama_berkas)


def ringkas(rincian: dict | None, maks: int = 1800) -> str:
    """Rincian sebagai satu baris teks untuk konteks asisten, atau kosong bila belum terbaca."""
    if not rincian or rincian.get("gagal"):
        return ""
    bagian = []
    for kunci, label in (("syarat", "syarat"), ("jadwal", "jadwal"), ("berkas", "berkas"), ("cara_daftar", "cara mendaftar"),
                         ("catatan", "catatan"), ("kontak", "kontak")):  # fmt: skip
        butir = rincian.get(kunci) or []
        isi = [x if isinstance(x, str) else f"{x.get('judul') or x.get('waktu')}: {x['teks']}" for x in butir]
        if isi:
            bagian.append(f"{label}: " + "; ".join(isi))
    if rincian.get("kuota"):
        bagian.insert(0, f"kuota: {rincian['kuota']}")
    return ". ".join(bagian)[:maks]


def perlu_dibaca(hari_ini: date):
    """Terbit dan belum punya rincian, atau pembacaan terakhirnya gagal lebih dari dua minggu lalu."""
    batas = datetime.combine(hari_ini - timedelta(days=COBA_LAGI_HARI), datetime.min.time(), UTC).isoformat()
    return Beasiswa.status == "terbit", or_(
        Beasiswa.rincian.is_(None),
        Beasiswa.rincian.has_key("gagal") & (Beasiswa.rincian["dibaca_pada"].astext < batas),
    )


def lengkapi_rincian(sesi: Session, settings: Settings, hari_ini: date, batas: int = 5) -> dict[str, int]:
    """Melengkapi beberapa beasiswa terbit per putaran, yang tenggatnya paling dekat lebih dulu."""
    hitung = {"lengkap": 0, "gagal": 0, "berhenti": 0}
    antre = sesi.scalars(
        select(Beasiswa)
        .where(*perlu_dibaca(hari_ini))
        .order_by(Beasiswa.tenggat.asc().nulls_last(), Beasiswa.id)
        .limit(batas)
    ).all()
    for i, b in enumerate(antre):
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
