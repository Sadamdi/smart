"""Layanan rekomendasi: menyusun masukan dari basis data, memanggil mesin, menyimpan hasil per pengguna."""

import re
import uuid
from collections import defaultdict
from datetime import date

from sqlalchemy import and_, case, delete, func, insert, or_, select, text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import Beasiswa, BerkasWajib, DokumenPengguna, Pengguna, Persyaratan, Rekomendasi
from app.rekomendasi.embedding import PengemasHash, teks_profil
from app.rekomendasi.kelayakan import ProfilKelayakan, dengan_jenjang_beasiswa
from app.rekomendasi.konfigurasi import VERSI_MODEL
from app.rekomendasi.mesin import HasilRekomendasi, MasukanBeasiswa, susun
from app.rekomendasi.peringkat import muat, skor_tersimpan, urut_ulang
from app.rekomendasi.wilayah import provinsi_kanonik
from app.services.kartu import sesuai_wilayah


def lanjutan(p: Pengguna) -> dict:
    return p.profil_lanjutan or {}


def teks_tambahan(p: Pengguna) -> str:
    """Kata kunci dari profil lanjutan dan catatan untuk lapisan kemiripan."""
    pl = lanjutan(p)
    bagian: list[str] = [p.catatan_tambahan or "", pl.get("fakultas") or "", pl.get("jurusan_sekolah") or ""]
    for kunci in ("organisasi", "prestasi", "sertifikat", "pengalaman"):
        bagian += [str(x.get("nama", "")) for x in pl.get(kunci, []) if isinstance(x, dict)]
    bagian += [str(k) for k in pl.get("keahlian", [])]
    ts = pl.get("target_studi") or {}
    bagian += [str(b) for b in ts.get("bidang", [])] + [str(n) for n in ts.get("negara", [])]
    return " ".join(x for x in bagian if x).strip()


def profil_dari(sesi: Session, p: Pengguna) -> ProfilKelayakan:
    berkas: set[str] = set()
    for d in sesi.scalars(select(DokumenPengguna).where(DokumenPengguna.pengguna_id == p.id)):
        berkas.add(d.jenis)
        berkas.add(d.nama_berkas)
    return ProfilKelayakan(
        jenjang=p.jenjang,
        semester=p.semester,
        ipk=float(p.ipk) if p.ipk is not None else None,
        jenis_kampus=p.jenis_kampus,
        kota_domisili=p.kota_domisili,
        negara_domisili=p.negara_domisili,
        provinsi_domisili=p.provinsi_domisili,
        daerah_asal=[x for x in (lanjutan(p).get("kota_asal"), lanjutan(p).get("provinsi_asal")) if x],
        tanggal_lahir=p.tanggal_lahir,
        penghasilan_orang_tua=p.penghasilan_orang_tua,
        skor_bahasa=p.skor_bahasa,
        kewarganegaraan=p.kewarganegaraan,
        berkas_diunggah=berkas,
        jenjang_tuju=[j for j in ((lanjutan(p).get("target_studi") or {}).get("jenjang") or []) if isinstance(j, str)],
    )


_BUKAN_KULIAH = re.compile(r"\b(pelatihan|pertukaran|training|short course|pelajar smp|smp, sma|siswa smp)\b")
_PEMDA = re.compile(
    r"\bpemerintah (?:kota|kabupaten|provinsi) ([a-z]+(?: [a-z]+)?)\b|\b(?:kabupaten|provinsi) ([a-z]+(?: [a-z]+)?)\b"
    r"|\b(?:pemkab|pemkot|pemprov|kab)\.? ([a-z]+)\b"
)
_KAMPUS = re.compile(r"^(universitas|institut|sekolah tinggi|politeknik|stikes|stie|stai|stmik|stikom|akademi)")
_KELOMPOK_NAMA = re.compile(
    r"\b(atlet|santri|guru|difabel|disabilitas|penyandang)\b|kurang\s*mampu|tidak\s*mampu|miskin"
    r"|\b(?:dosen|keagamaan|muhammadiyah|banggit|pjj)\b|lanjut doktor"
)


def _turunan(nama: str, penyelenggara: str | None, syarat: list[tuple[str, dict | None]]) -> list[tuple[str, dict | None]]:
    """Syarat tambahan yang tersirat pada nama dan penyelenggara, hanya bila syarat serupa belum tercatat:
    program pemerintah daerah (domisili) dan program kampus tertentu (mahasiswa kampus itu)."""
    ada = {j for j, _ in syarat}
    teks = f"{nama} {penyelenggara or ''}".lower()
    tambahan: list[tuple[str, dict | None]] = []
    if "domisili" not in ada:
        m = _PEMDA.search(teks)
        if m:
            kata = (m.group(1) or m.group(2) or m.group(3)).split()
            dua = " ".join(kata[:2])
            tambahan.append(("domisili", {"nilai": [dua if provinsi_kanonik(dua) else kata[0]]}))
    if _KAMPUS.match((penyelenggara or "").lower()) and "kampus" not in nama.lower():
        tambahan.append(("lainnya", {"teks": f"Khusus mahasiswa {penyelenggara}"}))
    if _KELOMPOK_NAMA.search(nama.lower()):
        tambahan.append(("lainnya", {"teks": f"Khusus mahasiswa kelompok tertentu pada nama program: {nama}"}))
    return tambahan


def _masukan(sesi: Session, hari_ini: date) -> list[MasukanBeasiswa]:
    baris = list(
        sesi.scalars(
            select(Beasiswa).where(
                Beasiswa.status == "terbit", or_(Beasiswa.tenggat.is_(None), Beasiswa.tenggat >= hari_ini)
            )
        )
    )
    syarat: dict[uuid.UUID, list[tuple[str, dict | None]]] = defaultdict(list)
    ids = [b.id for b in baris]
    if ids:
        for s in sesi.scalars(select(Persyaratan).where(Persyaratan.beasiswa_id.in_(ids))):
            syarat[s.beasiswa_id].append((s.jenis, s.nilai_batas))
    return [
        MasukanBeasiswa(
            b.id,
            b.nama,
            b.penyelenggara,
            b.manfaat,
            b.tenggat,
            dengan_jenjang_beasiswa(syarat.get(b.id, []), b.jenjang)
            + _turunan(b.nama, b.penyelenggara, syarat.get(b.id, [])),
        )
        for b in baris
        if not _BUKAN_KULIAH.search(b.nama.lower())
    ]


def _kunci_hitung(sesi: Session, p: Pengguna) -> None:
    """Beranda meminta ringkasan dan beberapa daftar sekaligus; tanpa kunci, hitung ulang yang serentak saling bentrok
    pada indeks unik (pengguna, beasiswa). Kunci penasihat tingkat transaksi menyerialkan hitung ulang per pengguna."""
    if sesi.get_bind().dialect.name == "postgresql":
        sesi.execute(text("select pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": str(p.id)})


def hitung(sesi: Session, p: Pengguna, hari_ini: date) -> list[HasilRekomendasi]:
    _kunci_hitung(sesi, p)
    hasil = susun(
        profil_dari(sesi, p),
        p.minat,
        p.program_studi,
        _masukan(sesi, hari_ini),
        hari_ini,
        kondisi_khusus=p.kondisi_khusus,
        catatan=teks_tambahan(p),
    )
    versi = VERSI_MODEL
    model = muat(get_settings().model_peringkat_path)
    if model is not None:
        hasil = urut_ulang(hasil, model, hari_ini)
        versi = f"{VERSI_MODEL}+{model.versi}"
    sesi.execute(delete(Rekomendasi).where(Rekomendasi.pengguna_id == p.id))
    if hasil:  # satu sisipan massal: sisipan per baris ke basis data jarak jauh membuat hitung ulang puluhan detik
        sesi.execute(
            insert(Rekomendasi),
            [
                {
                    "pengguna_id": p.id,
                    "beasiswa_id": h.beasiswa_id,
                    "skor": h.skor,
                    "skor_kelayakan": h.skor_kelayakan,
                    "skor_kemiripan": h.skor_kemiripan,
                    "kategori": h.kategori,
                    "alasan": h.alasan,
                    "catatan_kekurangan": h.catatan_kekurangan,
                    "versi_model": versi,
                }
                for h in hasil
            ],
        )
    p.vektor_profil = PengemasHash().kemas(
        teks_profil(p.minat, p.program_studi, p.jenjang, p.kondisi_khusus, teks_tambahan(p))
    )
    sesi.flush()
    return hasil


def _usang(sesi: Session, p: Pengguna) -> bool:
    """Hasil tersimpan dihitung ulang bila belum ada, profil berubah setelahnya, atau versi aturan berganti."""
    # Satu kueri (bukan dua): tiap kueri ke basis data jarak jauh memakan sekitar 240 ms.
    lama_ver = case((func.coalesce(Rekomendasi.versi_model, "").like(f"{VERSI_MODEL}%"), 0), else_=1)
    terbaru, ada_lama = sesi.execute(
        select(func.max(Rekomendasi.diubah_pada), func.max(lama_ver)).where(Rekomendasi.pengguna_id == p.id)
    ).one()
    if terbaru is None:
        return True
    if p.diubah_pada is not None and p.diubah_pada > terbaru:
        return True
    return bool(ada_lama)


def pastikan(sesi: Session, p: Pengguna, hari_ini: date, paksa: bool = False) -> None:
    if paksa or _usang(sesi, p):
        _kunci_hitung(sesi, p)
        if paksa or _usang(sesi, p):  # periksa lagi: permintaan lain mungkin sudah menghitung saat menunggu kunci
            hitung(sesi, p, hari_ini)


def peta(sesi: Session, p: Pengguna, beasiswa_ids: list, hari_ini: date) -> dict:
    """Hasil rekomendasi pengguna untuk sekumpulan beasiswa (dipakai kartu di Jelajah), id beasiswa menjadi kunci."""
    if not beasiswa_ids:
        return {}
    pastikan(sesi, p, hari_ini)
    baris = sesi.scalars(
        select(Rekomendasi).where(Rekomendasi.pengguna_id == p.id, Rekomendasi.beasiswa_id.in_(beasiswa_ids))
    ).all()
    return {r.beasiswa_id: r for r in baris}


def daftar(
    sesi: Session,
    p: Pengguna,
    hari_ini: date,
    kategori: str | None,
    paksa: bool = False,
    wilayah: str | None = None,
    batas: int | None = None,
) -> list[tuple[Rekomendasi, Beasiswa]]:
    pastikan(sesi, p, hari_ini, paksa)
    stmt = (
        select(Rekomendasi, Beasiswa)
        .join(Beasiswa, Beasiswa.id == Rekomendasi.beasiswa_id)
        .where(
            Rekomendasi.pengguna_id == p.id,
            Beasiswa.status == "terbit",
            or_(Beasiswa.tenggat.is_(None), Beasiswa.tenggat >= hari_ini),
        )
    )
    if kategori:
        stmt = stmt.where(Rekomendasi.kategori == kategori)
    urutan = {"memenuhi": 0, "hampir_memenuhi": 1, "belum_memenuhi": 2}
    baris = [(r, b) for r, b in sesi.execute(stmt).all() if sesuai_wilayah(b.negara, wilayah)]
    # Di dalam kategori yang sama, urutan memakai skor model pemeringkat; tanpa model memakai skor gabungan.
    model = muat(get_settings().model_peringkat_path)
    nilai = (
        skor_tersimpan(model, [(r, b.tenggat) for r, b in baris], hari_ini)
        if model is not None
        else [float(r.skor) for r, _ in baris]
    )
    pasangan = sorted(
        zip(baris, nilai, strict=True),
        key=lambda x: (urutan[x[0][0].kategori], -x[1], x[0][1].tenggat or date.max),
    )
    baris = [x for x, _ in pasangan]
    return baris[:batas] if batas else baris


def _filter_wilayah_sql(wilayah: str | None):
    """Sama dengan kartu.luar_negeri: luar negeri bila negara tercatat dan bukan Indonesia."""
    luar = and_(
        func.length(func.trim(func.coalesce(Beasiswa.negara, ""))) > 0, ~func.lower(Beasiswa.negara).like("%indonesia%")
    )
    if wilayah == "luar":
        return luar
    if wilayah == "dalam":
        return ~luar
    return None


def ringkasan(sesi: Session, p: Pengguna, hari_ini: date, wilayah: str | None = None) -> dict[str, int]:
    """Jumlah per kategori lewat satu kueri agregat. Sebelumnya memuat dan mengurutkan seluruh daftar (sekitar 1,5 detik)."""
    pastikan(sesi, p, hari_ini)
    stmt = (
        select(Rekomendasi.kategori, func.count())
        .join(Beasiswa, Beasiswa.id == Rekomendasi.beasiswa_id)
        .where(
            Rekomendasi.pengguna_id == p.id,
            Beasiswa.status == "terbit",
            or_(Beasiswa.tenggat.is_(None), Beasiswa.tenggat >= hari_ini),
        )
        .group_by(Rekomendasi.kategori)
    )
    saring = _filter_wilayah_sql(wilayah)
    if saring is not None:
        stmt = stmt.where(saring)
    hasil = {"memenuhi": 0, "hampir_memenuhi": 0, "belum_memenuhi": 0}
    for kategori, jumlah in sesi.execute(stmt).all():
        hasil[kategori] = int(jumlah)
    return hasil


def sinkron(sesi: Session, hari_ini: date) -> list[dict]:
    """Paket data beasiswa untuk mode luring di perangkat: setiap beasiswa terbit beserta syarat efektif (sama dengan yang
    dipakai mesin kelayakan di server) dan data pendukung estimasi peluang, sehingga perangkat dapat menghitung sendiri."""
    from app.rekomendasi import statistik
    from app.rekomendasi.peluang import tingkat_persaingan
    from app.services.kartu import luar_negeri

    masukan = {m.id: m for m in _masukan(sesi, hari_ini)}
    hasil: list[dict] = []
    if not masukan:
        return hasil
    berkas: dict[uuid.UUID, list[dict]] = defaultdict(list)
    for w in sesi.scalars(select(BerkasWajib).where(BerkasWajib.beasiswa_id.in_(list(masukan)))):
        berkas[w.beasiswa_id].append({"id": str(w.id), "nama_berkas": w.nama_berkas})
    for b in sesi.scalars(select(Beasiswa).where(Beasiswa.id.in_(list(masukan)))):
        m = masukan[b.id]
        luar = luar_negeri(b.negara)
        entri = statistik.cari(b.nama, b.penyelenggara, b.jenjang)
        dasar = statistik.rasio_terbaru(entri)
        hasil.append(
            {
                "id": str(b.id),
                "nama": b.nama,
                "penyelenggara": b.penyelenggara,
                "negara": b.negara,
                "jenjang": b.jenjang,
                "tenggat": b.tenggat.isoformat() if b.tenggat else None,
                "tautan_resmi": b.tautan_resmi,
                "manfaat": b.manfaat,
                "tanggal_diperiksa": b.tanggal_diperiksa.isoformat() if b.tanggal_diperiksa else None,
                "berkas_wajib": berkas.get(b.id, []),
                "statistik": entri,
                "syarat": [[j, bt] for j, bt in m.syarat],
                "luar_negeri": luar,
                "dasar_statistik": dasar,
                "tingkat": None if dasar is not None else tingkat_persaingan(b.nama, b.penyelenggara, luar),
            }
        )
    return hasil
