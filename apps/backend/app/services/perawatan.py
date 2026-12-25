"""Perawatan data beasiswa dan sumber yang dijalankan penjadwal atau skrip: menandai beasiswa lewat tenggat sebagai
kedaluwarsa, mencatat kegagalan beruntun sumber (dan menonaktifkannya bila terlalu sering gagal), menentukan sumber yang
jatuh tempo dipantau menurut jadwalnya, dan menebak jenjang dari nama program bila kolom jenjang kosong."""

import re
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.models import Beasiswa, KodeAkses, Sumber, Verifikasi
from app.rekomendasi.kelayakan import program_pascadoktoral


def lewat_tenggat(sesi: Session, hari_ini: date) -> list[Beasiswa]:
    """Beasiswa terbit yang tenggatnya sudah lewat. Hari tenggat sendiri masih dianggap terbuka."""
    return list(
        sesi.scalars(
            select(Beasiswa)
            .where(Beasiswa.status == "terbit", Beasiswa.tenggat.is_not(None), Beasiswa.tenggat < hari_ini)
            .order_by(Beasiswa.tenggat)
        )
    )


def tandai_kedaluwarsa(sesi: Session, hari_ini: date) -> int:
    """Mengubah beasiswa terbit yang tenggatnya lewat menjadi kedaluwarsa. Aman diulang; mengembalikan jumlah yang diubah."""
    baris = lewat_tenggat(sesi, hari_ini)
    for b in baris:
        b.status = "kedaluwarsa"
    sesi.flush()
    return len(baris)


def bersihkan_kode_akses(sesi: Session, kini: datetime, hari: int = 30) -> None:
    """Kode yang selesai atau kedaluwarsa lebih dari [hari] dihapus karena memuat email; jejaknya tetap di log_audit."""
    batas = kini - timedelta(days=hari)
    selesai = or_(KodeAkses.dipakai_pada < batas, KodeAkses.dicabut_pada < batas, KodeAkses.kedaluwarsa_pada < batas)
    sesi.execute(delete(KodeAkses).where(selesai))
    sesi.execute(delete(Verifikasi).where(Verifikasi.kedaluwarsa_pada < kini - timedelta(days=2)))


# Sumber yang gagal dibaca sebanyak ini berturut-turut dinonaktifkan otomatis. Dengan jadwal mingguan, itu berarti sekitar
# lima minggu gagal, cukup panjang untuk melewati gangguan sementara (server sumber mati, IP diblokir sebentar).
BATAS_GAGAL_BERUNTUN = 5


def catat_hasil_sumber(sumber: Sumber, berhasil: bool, batas_gagal: int = BATAS_GAGAL_BERUNTUN) -> None:
    """Status perayapan terakhir dan jumlah gagal beruntun; berhasil sekali mengembalikan hitungan ke nol. Sumber yang gagal
    `batas_gagal` kali berturut-turut dinonaktifkan dan hanya diaktifkan lagi oleh admin."""
    sumber.status_terakhir = "berhasil" if berhasil else "gagal"
    sumber.gagal_beruntun = 0 if berhasil else (sumber.gagal_beruntun or 0) + 1
    if not berhasil and batas_gagal > 0 and sumber.gagal_beruntun >= batas_gagal:
        sumber.aktif = False


# Sumber yang tertunda karena gangguan layanan AI dicoba lagi pada malam berikutnya, bukan menunggu jadwal mingguannya.
JEDA_COBA_LAGI = timedelta(hours=20)


def tunda_karena_ai(sumber: Sumber, sekarang: datetime) -> None:
    """Memindahkan sumber ke belakang antrean setelah layanan AI gagal saat membacanya. Gangguan layanan AI bukan kesalahan
    sumber, jadi status terakhir dan hitungan gagal beruntun tidak berubah."""
    sumber.dipantau_pada = sekarang
    sumber.coba_lagi_pada = sekarang + JEDA_COBA_LAGI


# ---------- jadwal pemantauan per sumber ----------

ZONA_JADWAL = "Asia/Jakarta"


_HARI_CRON = {"0": "sun", "7": "sun", "1": "mon", "2": "tue", "3": "wed", "4": "thu", "5": "fri", "6": "sat"}


def pemicu_cron(ekspresi: str):
    """Pemicu APScheduler dari ekspresi cron lima kolom baku (hari 0 atau 7 = Minggu). CronTrigger.from_crontab pada
    APScheduler 3 menghitung hari dari Senin = 0, jadi angka hari diubah ke nama hari lebih dulu."""
    from apscheduler.triggers.cron import CronTrigger

    kolom = ekspresi.split()
    if len(kolom) != 5:
        raise ValueError("ekspresi cron harus lima kolom")
    menit, jam, tanggal, bulan, hari = kolom
    hari = re.sub(r"\d", lambda m: _HARI_CRON[m.group(0)], hari) if re.fullmatch(r"[0-7](,[0-7])*", hari) else hari
    return CronTrigger(minute=menit, hour=jam, day=tanggal, month=bulan, day_of_week=hari, timezone=ZONA_JADWAL)


def jatuh_tempo(sumber: Sumber, sekarang: datetime) -> bool:
    """Apakah sumber sudah waktunya dipantau lagi menurut kolom jadwal (ekspresi cron, zona Asia/Jakarta).

    Sumber yang belum pernah dipantau selalu jatuh tempo. Jadwal kosong atau tidak sah dianggap harian. Sumber yang
    tertunda karena gangguan layanan AI jatuh tempo pada waktu coba lagi, tanpa menunggu jadwalnya."""
    if sumber.coba_lagi_pada is not None:
        coba = sumber.coba_lagi_pada
        return (coba if coba.tzinfo else coba.replace(tzinfo=UTC)) <= sekarang
    terakhir = sumber.dipantau_pada
    if terakhir is None:
        return True
    if terakhir.tzinfo is None:
        terakhir = terakhir.replace(tzinfo=UTC)
    if sumber.jadwal:
        try:
            pemicu = pemicu_cron(sumber.jadwal)
            berikut = pemicu.get_next_fire_time(None, terakhir + timedelta(seconds=1))
            return berikut is not None and berikut <= sekarang
        except ValueError:
            pass
    return sekarang - terakhir >= timedelta(days=1)


def sumber_jatuh_tempo(sesi: Session, sekarang: datetime, batas: int | None = None) -> list[Sumber]:
    """Sumber pantau_otomatis aktif yang jatuh tempo, yang paling lama tidak dipantau lebih dulu, paling banyak `batas`."""
    semua = sesi.scalars(
        select(Sumber)
        .where(Sumber.jenis == "pantau_otomatis", Sumber.aktif.is_(True))
        .order_by(Sumber.dipantau_pada.asc().nulls_first(), Sumber.nama)
    )
    hasil = [s for s in semua if jatuh_tempo(s, sekarang)]
    return hasil if batas is None else hasil[:batas]


# Jenjang yang tertulis jelas pada nama program. Hanya dipakai untuk mengisi kolom jenjang yang kosong.
_POLA_JENJANG = (
    ("S1", re.compile(r"\b(s-?1|sarjana|undergraduate|under graduate|bachelor|lisans)\b")),
    ("S2", re.compile(r"\b(s-?2|magister|master|masters|yuksek lisans|graduate)\b")),
    ("S3", re.compile(r"\b(s-?3|doktor|doktoral|doctoral|doctorate|phd|ph\.d)\b")),
    ("D3", re.compile(r"\b(d-?3|diploma 3|diploma iii)\b")),
    ("D4", re.compile(r"\b(d-?4|diploma 4|diploma iv|sarjana terapan)\b")),
)


def jenjang_dari_nama(nama: str) -> list[str] | None:
    """Jenjang yang disebut nama program, misalnya Beasiswa Unggulan Keagamaan Magister dan Doktor menjadi S2 dan S3."""
    if program_pascadoktoral(nama):
        return ["pascadoktoral"]
    teks = nama.lower()
    if "undergraduate" in teks or "under graduate" in teks:
        teks = teks.replace("undergraduate", " sarjana ").replace("under graduate", " sarjana ")
    if "yuksek lisans" in teks or "yüksek lisans" in teks:
        teks = teks.replace("yüksek lisans", " magister ").replace("yuksek lisans", " magister ")
    hasil = [j for j, pola in _POLA_JENJANG if pola.search(teks)]
    return hasil or None


def _kosong(sesi: Session) -> list[Beasiswa]:
    return list(
        sesi.scalars(
            select(Beasiswa)
            .where(Beasiswa.status == "terbit", (Beasiswa.jenjang.is_(None)) | (Beasiswa.tenggat.is_(None)))
            .order_by(Beasiswa.dibuat_pada)
        )
    )


def lengkapi_dengan_aturan(sesi: Session) -> list[tuple[Beasiswa, dict]]:
    """Tahap tanpa AI: jenjang kosong diisi dari nama program. Mengubah objek di sesi; pemanggil yang menyimpan."""
    rencana: list[tuple[Beasiswa, dict]] = []
    for b in _kosong(sesi):
        if b.jenjang:
            continue
        jenjang = jenjang_dari_nama(b.nama)
        if jenjang:
            b.jenjang = jenjang
            rencana.append((b, {"jenjang": jenjang}))
    sesi.flush()
    return rencana


def lengkapi_dengan_ai(sesi: Session, settings: Settings, hari_ini: date, batas: int = 20) -> list[tuple[Beasiswa, dict]]:
    """Tahap AI: membaca ulang laman resmi untuk beasiswa yang jenjang atau tenggatnya kosong, paling banyak `batas`.
    Hanya kolom kosong yang diisi; tenggat wajib disertai kutipan persis dari laman. Beasiswa yang lamannya gagal dibaca
    atau tidak lagi menjelaskan program itu dilewati."""
    from app.core.errors import UpstreamUnavailable, ValidationFailed
    from app.models import Persyaratan
    from app.services import laman
    from app.services import pemantau_ai as p

    rencana: list[tuple[Beasiswa, dict]] = []
    for b in _kosong(sesi)[:batas]:
        try:
            penuh = laman.ambil_teks(b.tautan_resmi, maks=p.POTONGAN * p.POTONGAN_MAKS)
        except laman.LamanGagal:
            continue
        teks = p._cuplikan(penuh, b.nama)
        if len(teks) < 80:
            continue
        try:
            data = p._json_dari(
                p.tanya_ai(
                    sesi,
                    settings,
                    p.SISTEM,
                    p.PROMPT_DETAIL.format(nama=b.nama, url=b.tautan_resmi, jenis=sorted(p._JENIS_SYARAT), teks=teks),
                    timeout=90,
                )
            )
        except ValidationFailed:
            continue
        except UpstreamUnavailable:
            break  # layanan AI mati: hentikan, sisanya dicoba pada jalan berikutnya
        if data.get("ini_beasiswa") is not True:
            continue
        ubah: dict = {}
        if not b.jenjang:
            jenjang = p._jenjang_sah(data.get("jenjang"))
            if jenjang:
                b.jenjang = jenjang
                ubah["jenjang"] = jenjang
        if b.tenggat is None:
            tenggat = p.tenggat_terverifikasi(data.get("tenggat"), data.get("kutipan_tenggat"), teks)
            if tenggat is not None:
                b.tenggat = tenggat
                ubah["tenggat"] = tenggat.isoformat()
                if tenggat < hari_ini:
                    b.status = "kedaluwarsa"
                    ubah["status"] = "kedaluwarsa"
        ada_syarat = sesi.scalar(select(Persyaratan.id).where(Persyaratan.beasiswa_id == b.id).limit(1))
        if ada_syarat is None:
            syarat = [s for s in (p.syarat_valid(x, teks) for x in (data.get("persyaratan") or [])[:30]) if s]
            if syarat:
                p._simpan_syarat(sesi, b, syarat, (data.get("berkas") or [])[:15])
                ubah["syarat"] = len(syarat)
        if ubah:
            rencana.append((b, ubah))
        sesi.flush()
    return rencana
