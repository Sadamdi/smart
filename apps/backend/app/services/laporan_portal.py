"""Laporan studi doktoral yang diunggah pengelola portal sebagai Excel atau CSV.

Format laporannya belum ditetapkan, jadi tidak ada kolom wajib: pengelola memilih sendiri kolom yang menjadi grafik. Satu
baris dihitung sebagai satu dosen. Berkas dan barisnya tidak pernah disimpan, hanya jumlah per nilai, sehingga nama dan
nomor identitas tidak masuk basis data. Laporan dengan nama yang sama diganti, yang namanya berbeda dijumlahkan.
"""

import re
import uuid
from collections import Counter
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.errors import NotFound, ValidationFailed
from app.models import Pengaturan
from app.schemas.instansi import JumlahPerNilai
from app.schemas.portal import GrafikLaporan, KolomLaporan, LaporanMasuk, LaporanPortal, PeriksaLaporan
from app.services import berkas_tabel

KUNCI = "laporan_portal"
KOSONG, LAINNYA = "Belum diisi", "Lainnya"
LAPORAN_MAKS, GRAFIK_MAKS, BARIS_MAKS = 60, 12, 5000
NILAI_SIMPAN, NILAI_TAMPIL = 200, 12

_PRIBADI = set(
    "nidn nuptk nip nik nim npm npwp ktp paspor email surel hp telp telepon wa whatsapp kontak alamat rekening orcid ttl "
    "lahir".split()
)
_ORANG = {"dosen", "peserta", "pegawai", "karyawan", "mahasiswa", "promotor", "kopromotor", "pembimbing", "penguji"}
_LEMBAGA = set(
    "kampus universitas university perguruan pt institusi instansi lembaga fakultas jurusan prodi program negara kota "
    "provinsi beasiswa".split()
)
_WAKTU = {"tanggal", "tgl", "timestamp", "date"}
_SARAN = re.compile(
    r"kampus|universitas|perguruan|institusi|instansi|fakultas|prodi|program|negara|beasiswa|pendanaan|sumber dana|status|"
    r"tahap|progres|semester|tahun|angkatan|jenjang|jabatan|bidang|rumpun|kelamin|target",
    re.IGNORECASE,
)
# Surel, atau nomor 9 digit ke atas. Tahun akademik seperti 2023-2024 hanya 8 digit.
_NILAI_PRIBADI = re.compile(r"^[^@\s]+@[^@\s]+$|^\+?(?:\d[\s.\-]*){9,}$")
_NILAI_ORANG = re.compile(r"\b(?:dr|prof|drs|dra|hj?)\.\s|,\s*(?:s|m|ph)\.\s*\w", re.IGNORECASE)


def _kunci(teks: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", teks.lower()))


def _sel(baris: berkas_tabel.Baris, i: int) -> str:
    teks = " ".join(baris[i][0].split())[:80] if i < len(baris) else ""
    return "" if teks in {"-", "–", "—"} else teks


def _tabel(baris: list[berkas_tabel.Baris]) -> tuple[list[str], list[berkas_tabel.Baris]]:
    """Judul kolom dan isinya. Kop surat di atas tabel dilewati, begitu pula baris total dan catatan di bawahnya."""
    isi = [sum(1 for t, _ in b if t) for b in baris]
    lebar = max(isi[:30], default=0)
    awal = next((i for i, n in enumerate(isi[:30]) if n and n >= lebar * 0.6), None)
    if awal is None:
        raise ValidationFailed("Berkas kosong. Isi judul kolom di baris pertama, lalu data di bawahnya")
    judul = [_sel(baris[awal], i) for i in range(len(baris[awal]))]
    kolom = sum(1 for j in judul if j)
    data = []
    for b, n in zip(baris[awal + 1 :], isi[awal + 1 :], strict=True):
        pertama = next((t for t, _ in b if t), "")
        if n == 0 or (kolom > 2 and n == 1) or re.match(r"(?:total|jumlah)\b", pertama, re.IGNORECASE):
            continue
        data.append(b)
    if not data:
        raise ValidationFailed("Belum ada data di bawah judul kolom")
    if len(data) > BARIS_MAKS:
        raise ValidationFailed(f"Paling banyak {BARIS_MAKS} baris per berkas")
    return judul, data


def _hitung(nilai: list[str]) -> Counter[str]:
    """Jumlah per nilai tanpa membedakan huruf besar dan kecil; ejaan yang paling sering dipakai yang ditampilkan."""
    return _gabung([Counter(v or KOSONG for v in nilai)])


def _gabung(semua: list[Counter[str]]) -> Counter[str]:
    kelompok: dict[str, Counter[str]] = {}
    for c in semua:
        for v, n in c.items():
            kelompok.setdefault(v.casefold(), Counter())[v] += n
    return Counter({c.most_common(1)[0][0]: c.total() for c in kelompok.values()})


def _larangan(judul: str, nilai: list[str]) -> str | None:
    """Alasan sebuah kolom tidak boleh tampil di portal yang terbuka untuk umum."""
    kata = set(_kunci(judul).split())
    isi = [v for v in nilai if v]
    if kata & _PRIBADI or ("nama" in kata and not kata & _LEMBAGA) or _kunci(judul) in _ORANG:
        return "Data pribadi"
    if not isi:
        return "Kolom kosong"
    if sum(bool(_NILAI_PRIBADI.search(v) or _NILAI_ORANG.search(v)) for v in isi) > len(isi) * 0.3:
        return "Isinya tampak seperti data pribadi"
    if kata & _WAKTU:
        return "Tanggal tidak dapat dijumlahkan"
    if len(isi) >= 10 and len({v.casefold() for v in isi}) > len(isi) * 0.8:
        return "Isinya hampir semua berbeda"
    return None


def _kolom(judul: list[str], data: list[berkas_tabel.Baris]) -> list[tuple[KolomLaporan, Counter[str]]]:
    hasil: list[tuple[KolomLaporan, Counter[str]]] = []
    for i, j in enumerate(judul):
        if not j or any(_kunci(k.judul) == _kunci(j) for k, _ in hasil):
            continue
        nilai = [_sel(b, i) for b in data]
        jumlah, larangan = _hitung(nilai), _larangan(j, nilai)
        terisi = Counter({v: n for v, n in jumlah.items() if v != KOSONG})
        hasil.append(
            (
                KolomLaporan(
                    judul=j,
                    larangan=larangan,
                    disarankan=larangan is None and bool(_SARAN.search(j)),
                    ragam=len(terisi),
                    contoh=[] if larangan else [JumlahPerNilai(nilai=v, jumlah=n) for v, n in terisi.most_common(4)],
                ),
                jumlah,
            )
        )
    return hasil


def periksa(nama_berkas: str, isi: bytes) -> PeriksaLaporan:
    judul, data = _tabel(berkas_tabel.baca(nama_berkas, isi))
    return PeriksaLaporan(jumlah_baris=len(data), kolom=[k for k, _ in _kolom(judul, data)])


# ---------- penyimpanan: satu baris pengaturan berisi daftar laporan, tiap laporan hanya memuat jumlah ----------


def _baca(sesi: Session, kunci: bool = False) -> tuple[Pengaturan | None, list[dict]]:
    baris = sesi.get(Pengaturan, KUNCI, with_for_update=True) if kunci else sesi.get(Pengaturan, KUNCI)
    return baris, list(baris.nilai.get("laporan", [])) if baris else []


def _tulis(sesi: Session, baris: Pengaturan | None, laporan: list[dict]) -> None:
    if baris is None:
        sesi.add(Pengaturan(kunci=KUNCI, nilai={"laporan": laporan}))
    else:
        baris.nilai = {"laporan": laporan}
    sesi.commit()


def _masuk(x: dict) -> LaporanMasuk:
    umum = {k: x[k] for k in ("id", "nama", "jumlah_baris", "diunggah_pada")}
    return LaporanMasuk(**umum, kolom=[g["judul"] for g in x["grafik"]])


def daftar(sesi: Session) -> list[LaporanMasuk]:
    return [_masuk(x) for x in reversed(_baca(sesi)[1])]


def simpan(sesi: Session, nama_berkas: str, isi: bytes, nama: str, pilihan: list[str]) -> LaporanMasuk:
    nama = " ".join(nama.split())[:80]
    if not nama:
        raise ValidationFailed("Nama laporan wajib diisi")
    judul, data = _tabel(berkas_tabel.baca(nama_berkas, isi))
    kolom = {_kunci(k.judul): (k, c) for k, c in _kolom(judul, data)}
    dipilih = list(dict.fromkeys(_kunci(p) for p in pilihan))
    if not 1 <= len(dipilih) <= GRAFIK_MAKS:
        raise ValidationFailed(f"Pilih 1 sampai {GRAFIK_MAKS} kolom untuk ditampilkan")
    grafik = []
    for p in dipilih:
        if p not in kolom:
            raise ValidationFailed("Ada kolom pilihan yang tidak ditemukan di berkas. Unggah ulang berkasnya")
        k, jumlah = kolom[p]
        if k.larangan:
            raise ValidationFailed(f"Kolom {k.judul} tidak dapat ditampilkan: {k.larangan.lower()}")
        teratas = dict(jumlah.most_common(NILAI_SIMPAN))
        if sisa := jumlah.total() - sum(teratas.values()):
            teratas[LAINNYA] = teratas.get(LAINNYA, 0) + sisa
        grafik.append({"judul": k.judul, "jumlah": teratas})

    baris, ada = _baca(sesi, kunci=True)
    laporan = [x for x in ada if x["nama"].casefold() != nama.casefold()]
    if len(laporan) >= LAPORAN_MAKS:
        raise ValidationFailed(f"Paling banyak {LAPORAN_MAKS} laporan. Hapus laporan lama lebih dulu")
    baru = {
        "id": str(uuid.uuid4()),
        "nama": nama,
        "jumlah_baris": len(data),
        "diunggah_pada": datetime.now(UTC).isoformat(),
        "grafik": grafik,
    }
    _tulis(sesi, baris, [*laporan, baru])
    return _masuk(baru)


def hapus(sesi: Session, laporan_id: uuid.UUID) -> None:
    baris, ada = _baca(sesi, kunci=True)
    sisa = [x for x in ada if x["id"] != str(laporan_id)]
    if len(sisa) == len(ada):
        raise NotFound("Laporan tidak ditemukan")
    _tulis(sesi, baris, sisa)


def _angka(v: str) -> float | None:
    try:
        return float(v.replace(",", "."))
    except ValueError:
        return None


def _susun(judul: str, jumlah: Counter[str]) -> GrafikLaporan:
    kosong, lain = jumlah.pop(KOSONG, 0), jumlah.pop(LAINNYA, 0)
    atas = jumlah.most_common(NILAI_TAMPIL)
    lain += jumlah.total() - sum(n for _, n in atas)
    if all(_angka(v) is not None for v, _ in atas):  # tahun dan semester dibaca berurutan, bukan menurut jumlah
        atas.sort(key=lambda x: _angka(x[0]) or 0)
    ekor = [(LAINNYA, lain), (KOSONG, kosong)]
    return GrafikLaporan(judul=judul, isi=[JumlahPerNilai(nilai=v, jumlah=n) for v, n in [*atas, *ekor] if n])


def tampil(sesi: Session) -> LaporanPortal:
    """Gabungan semua laporan untuk Dashboard. Kolom berjudul sama dari laporan berbeda menjadi satu grafik."""
    semua = _baca(sesi)[1]
    judul: dict[str, str] = {}
    isi: dict[str, list[Counter[str]]] = {}
    for x in reversed(semua):  # urutan dan ejaan judul mengikuti laporan terbaru
        for g in x["grafik"]:
            k = _kunci(g["judul"])
            judul.setdefault(k, g["judul"])
            isi.setdefault(k, []).append(Counter(g["jumlah"]))
    return LaporanPortal(
        jumlah_data=sum(x["jumlah_baris"] for x in semua),
        jumlah_laporan=len(semua),
        diperbarui=semua[-1]["diunggah_pada"] if semua else None,
        grafik=[_susun(judul[k], _gabung(c)) for k, c in isi.items()],
    )
