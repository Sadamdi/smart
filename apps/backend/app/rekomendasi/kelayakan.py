"""Lapis pertama mesin rekomendasi: memeriksa tiap syarat beasiswa terhadap profil.

Fungsi di sini murni (tanpa basis data) supaya mudah diuji. Teks hasil tidak pernah menyatakan pasti diterima.
Syarat yang tidak dapat dikejar (domisili, jenis kampus, jenjang, usia, kewarganegaraan, penghasilan) yang gagal
langsung membuat kategori belum memenuhi. Syarat yang dapat dikejar dinilai dengan toleransi.
"""

import re
from dataclasses import dataclass, field
from datetime import date

from app.rekomendasi.konfigurasi import TOLERANSI, Toleransi
from app.rekomendasi.wilayah import BEDA, COCOK, NEGARA_ASAL, Wilayah, cocok_wilayah, negara_kanonik

MEMENUHI = "memenuhi"
HAMPIR = "hampir_memenuhi"
BELUM = "belum_memenuhi"

OK = "terpenuhi"
TOLERAN = "dalam_toleransi"
GAGAL = "gagal"
TIDAK_DIKETAHUI = "tidak_diketahui"


@dataclass
class ProfilKelayakan:
    jenjang: str | None = None
    semester: int | None = None
    ipk: float | None = None
    jenis_kampus: str | None = None
    kota_domisili: str | None = None
    negara_domisili: str | None = None  # kosong pada profil lama: syarat tingkat negara lalu belum dapat dipastikan
    provinsi_domisili: str | None = None
    daerah_asal: list[str] = field(default_factory=list)  # kota dan provinsi asal (profil lanjutan)
    tanggal_lahir: date | None = None
    penghasilan_orang_tua: int | None = None
    skor_bahasa: dict | None = None
    kewarganegaraan: str | None = None
    berkas_diunggah: set[str] = field(default_factory=set)
    jenjang_tuju: list[str] = field(default_factory=list)  # target studi dari profil lanjutan (mis. mahasiswa S1 menuju S2)
    peran: str | None = None  # "dosen" untuk profil dari portal dosen; selain itu profil mahasiswa atau umum
    status_kepegawaian: str | None = None  # dosen: tetap_pns, tetap_non_pns, pppk, tidak_tetap
    tahun_mulai_mengabdi: int | None = None  # dosen: untuk syarat masa kerja minimum
    tujuan_studi: str | None = None  # dosen: dalam_negeri, luar_negeri, atau keduanya
    jumlah_publikasi: int | None = None  # dosen: jumlah karya di OpenAlex; None bila belum dihubungkan
    kampus: str | None = None  # nama kampus asal; dosen: untuk syarat perguruan tinggi vokasi


@dataclass
class HasilSyarat:
    jenis: str
    status: str
    nilai: float  # 1 terpenuhi, 0 gagal, di antaranya untuk toleransi
    alasan: str | None = None
    kekurangan: str | None = None


def usia(tanggal_lahir: date, hari_ini: date) -> int:
    sebelum = (hari_ini.month, hari_ini.day) < (tanggal_lahir.month, tanggal_lahir.day)
    return hari_ini.year - tanggal_lahir.year - int(sebelum)


def _angka(batas: dict | None, kunci: str = "nilai") -> float | None:
    try:
        return float((batas or {})[kunci])
    except (KeyError, TypeError, ValueError):
        return None


def _daftar(batas: dict | None) -> list[str]:
    nilai = (batas or {}).get("nilai")
    if nilai is None:
        return []
    if isinstance(nilai, str):
        return [nilai]
    return [str(x) for x in nilai]


JENJANG_SAH = ("D3", "D4", "S1", "S2", "S3", "pascadoktoral")
# Program pascadoktoral sering tercatat S2 atau S3 oleh ekstraksi karena syaratnya menyebut gelar. Nama programnya lebih
# dapat dipercaya, jadi nama yang menyebut postdoc dipakai sebagai jenjang program.
_PASCADOKTORAL = re.compile(r"post[- ]?doc|postdoctoral|pasca[- ]?doktoral|pascadoktor")


def program_pascadoktoral(nama: str | None) -> bool:
    return bool(_PASCADOKTORAL.search((nama or "").lower()))


def dengan_jenjang_beasiswa(
    syarat: list[tuple[str, dict | None]], jenjang_beasiswa: list[str] | None, nama: str | None = None
) -> list[tuple[str, dict | None]]:
    """Kolom jenjang beasiswa dipakai sebagai syarat jenjang bila beasiswa belum punya syarat jenjang tercatat.

    Tanpa ini beasiswa "Under Graduate" (kolom S1) tanpa baris syarat jenjang akan dinyatakan memenuhi untuk mahasiswa S3.
    Program yang namanya menyebut postdoc selalu berjenjang pascadoktoral, apa pun jenjang yang tercatat.
    """
    if program_pascadoktoral(nama):
        return [(j, b) for j, b in syarat if j != "jenjang"] + [("jenjang", {"nilai": ["pascadoktoral"]})]
    jenjang = [x for x in (jenjang_beasiswa or []) if x in JENJANG_SAH]
    tercatat = [j for j, b in syarat if j == "jenjang" and _daftar(b)]
    if tercatat:
        # Syarat jenjang hasil ekstraksi kadang berisi jenjang prasyarat ("lulusan S1" pada beasiswa S2). Bila sama sekali
        # tidak beririsan dengan kolom jenjang beasiswa, kolom itulah jenjang program yang ditawarkan.
        diminta = {x for j, b in syarat if j == "jenjang" for x in _daftar(b)}
        if jenjang and not diminta & set(jenjang):
            return [(j, b) for j, b in syarat if j != "jenjang"] + [("jenjang", {"nilai": jenjang})]
        return syarat
    if not jenjang:
        return syarat
    return [*syarat, ("jenjang", {"nilai": jenjang})]


def _tidak_diketahui(jenis: str, label: str) -> HasilSyarat:
    return HasilSyarat(jenis, TIDAK_DIKETAHUI, 0.5, kekurangan=f"Lengkapi {label} di profil agar syarat ini dapat diperiksa")


def _ipk(jenis: str, batas: dict | None, profil: ProfilKelayakan, tol: Toleransi) -> HasilSyarat | None:
    minimum = _angka(batas)
    if minimum is None:
        return None
    if profil.ipk is None:
        return _tidak_diketahui(jenis, "IPK")
    if profil.ipk >= minimum:
        return HasilSyarat(jenis, OK, 1.0, f"IPK {profil.ipk:.2f} memenuhi syarat minimum {minimum:.2f}")
    selisih = round(minimum - profil.ipk, 2)
    if selisih <= tol.ipk:
        return HasilSyarat(
            jenis,
            TOLERAN,
            1 - selisih / (tol.ipk * 2),
            kekurangan=f"IPK kurang {selisih:.2f} dari syarat {minimum:.2f}",
        )
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"IPK {profil.ipk:.2f} di bawah syarat {minimum:.2f}")


def _semester(jenis: str, batas: dict | None, profil: ProfilKelayakan, tol: Toleransi) -> HasilSyarat | None:
    batas_sem = _angka(batas)
    if batas_sem is None:
        return None
    if profil.semester is None:
        return _tidak_diketahui(jenis, "semester")
    if jenis == "semester_minimum":
        if profil.semester >= batas_sem:
            return HasilSyarat(jenis, OK, 1.0, f"Semester {profil.semester} memenuhi batas minimum {int(batas_sem)}")
        if int(batas_sem - profil.semester) <= tol.semester:
            return HasilSyarat(jenis, TOLERAN, 0.5, kekurangan=f"Dapat mendaftar mulai semester {int(batas_sem)}")
        return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Syarat semester minimum {int(batas_sem)}")
    if profil.semester <= batas_sem:
        return HasilSyarat(jenis, OK, 1.0, f"Semester {profil.semester} dalam batas maksimum {int(batas_sem)}")
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Melewati batas semester maksimum {int(batas_sem)}")


def _pilihan(
    jenis: str, batas: dict | None, nilai: str | None, label: str, teks_ok: str, huruf_kecil: bool = True
) -> HasilSyarat | None:
    diminta = _daftar(batas)
    if not diminta:
        return None
    if not nilai:
        return _tidak_diketahui(jenis, label)
    cocok = nilai.lower() in [d.lower() for d in diminta] if huruf_kecil else nilai in diminta
    if cocok:
        return HasilSyarat(jenis, OK, 1.0, teks_ok.format(nilai=nilai))
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Untuk {label} {', '.join(diminta)}")


_TERBUKA = ("all countries", "semua negara", "seluruh negara", "international", "internasional", "mancanegara")
_PENGECUALI = re.compile(r"\b(bukan|selain|kecuali|non|asing|foreign)\b")
# Kawasan yang pasti mencakup Indonesia. Asia Selatan, Asia Tengah, dan Asia Barat tidak termasuk.
_KAWASAN_INDONESIA = re.compile(r"\basean\b|asia tenggara|south[- ]?east(ern)? asia|^asia(n)?$|asia[- ]?pa(c|s)if")


def _kanon_negara(teks: str) -> str:
    """WNI, Warga Negara Indonesia, dan Indonesia dianggap sama; negara lain apa adanya dalam huruf kecil."""
    t = teks.lower().strip()
    return "indonesia" if re.search(r"\bwni\b|indonesia", t) else t


def _wilayah_profil(profil: ProfilKelayakan) -> Wilayah:
    return Wilayah(
        negara=profil.negara_domisili,
        provinsi=profil.provinsi_domisili,
        kota=profil.kota_domisili,
        tambahan=tuple(x for x in profil.daerah_asal if x),
    )


def _domisili_khusus(batas: dict | None, profil: ProfilKelayakan | None = None) -> HasilSyarat | None:
    """Bentuk syarat domisili yang bukan nama wilayah: kalimat negatif atau deskripsi non-geografis.

    Syarat "Indonesia" terpenuhi bila negara domisili Indonesia (atau belum diisi pada profil lama); domisili di
    luar negeri menggagalkannya.
    """
    diminta = _daftar(batas)
    if not diminta:
        return None
    for d in diminta:
        dl = d.lower().strip()
        if dl in ("indonesia", "wilayah indonesia", "seluruh indonesia") or dl.startswith("berdomisili di indonesia"):
            negara = negara_kanonik(profil.negara_domisili) if profil else None
            if negara and negara != NEGARA_ASAL:
                return HasilSyarat("domisili", GAGAL, 0.0, kekurangan="Untuk domisili di Indonesia")
            return HasilSyarat("domisili", OK, 1.0, "Berdomisili di Indonesia")
        if dl.startswith(("tidak ", "bukan ")):
            return HasilSyarat("domisili", OK, 1.0, "Syarat domisili tidak membatasi domisili Anda")
        if re.search(r"pesantren|pondok|sekolah|naungan|organisasi", dl) or len(dl.split()) > 5:
            return HasilSyarat("domisili", TOLERAN, 0.7, kekurangan="Periksa syarat domisili di laman resmi")
    return None


def _domisili(batas: dict | None, profil: ProfilKelayakan) -> HasilSyarat | None:
    diminta = _daftar(batas)
    if not diminta:
        return None
    khusus = _domisili_khusus(batas, profil)
    if khusus is not None:
        return khusus
    w = _wilayah_profil(profil)
    if w.kosong():
        return _tidak_diketahui("domisili", "negara, provinsi, dan kota domisili")
    hasil = [cocok_wilayah(d, w) for d in diminta]
    if COCOK in hasil:
        return HasilSyarat("domisili", OK, 1.0, "Domisili atau daerah asal sesuai")
    if BEDA in hasil:
        return HasilSyarat("domisili", GAGAL, 0.0, kekurangan=f"Untuk domisili {', '.join(diminta)}")
    return _tidak_diketahui("domisili", "negara, provinsi, dan kota domisili")


def _warga(jenis: str, batas: dict | None, nilai: str | None) -> HasilSyarat | None:
    diminta = _daftar(batas)
    if not diminta:
        return None
    if any(k in d.lower() for d in diminta for k in _TERBUKA):
        return HasilSyarat(jenis, OK, 1.0, "Terbuka untuk berbagai kewarganegaraan")
    if not nilai:
        return _tidak_diketahui(jenis, "kewarganegaraan")
    k = _kanon_negara(nilai)
    if k == "indonesia" and any(_KAWASAN_INDONESIA.search(d.lower().strip()) for d in diminta):
        return HasilSyarat(jenis, OK, 1.0, "Kawasan yang disyaratkan mencakup Indonesia")
    # Syarat berupa kalimat deskriptif (daftar negara di laman, "negara berkembang", dst.) tidak dapat dipastikan
    # dari satu kata; jangan menyilang, minta pengguna memeriksa laman resmi.
    deskriptif = [
        d
        for d in diminta
        if not _PENGECUALI.search(d.lower())
        and (len(d.split()) > 4 or re.search(r"\b(negara|countries|country|dropdown|daftar|list)\b", d.lower()))
    ]
    for d in diminta:
        dl = d.lower()
        if k != _kanon_negara(d) and k not in dl:
            continue
        if _PENGECUALI.search(dl) and k in dl:
            continue  # misalnya "bukan Indonesia" atau "warga negara asing"
        return HasilSyarat(jenis, OK, 1.0, "Kewarganegaraan sesuai")
    if deskriptif:
        return HasilSyarat(jenis, TOLERAN, 0.7, kekurangan="Periksa daftar negara yang memenuhi syarat di laman resmi")
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Untuk warga negara {', '.join(diminta)}")


def _skor_bahasa(skor_bahasa: dict | None, nama: str) -> float | None:
    """Skor tes bahasa dari profil: kunci tak peka huruf besar, nilai teks angka diterima, nilai lain dianggap kosong."""
    for kunci, nilai in (skor_bahasa or {}).items():
        if str(kunci).strip().lower() != nama:
            continue
        try:
            angka = float(str(nilai).replace(",", ".").strip())
        except (TypeError, ValueError):
            return None
        return angka if angka == angka and angka >= 0 else None  # NaN dan negatif dianggap tidak ada
    return None


def _bahasa(jenis: str, batas: dict | None, profil: ProfilKelayakan, tol: Toleransi) -> HasilSyarat | None:
    minimum = _angka(batas)
    nama = str((batas or {}).get("jenis", "bahasa")).lower()
    if minimum is None:
        return None
    skor = _skor_bahasa(profil.skor_bahasa, nama)
    if skor is None:
        return HasilSyarat(jenis, TOLERAN, 0.5, kekurangan=f"Perlu sertifikat {nama.upper()} dengan skor {minimum:g}")
    if skor >= minimum:
        return HasilSyarat(jenis, OK, 1.0, f"Skor {nama.upper()} {skor:g} memenuhi syarat {minimum:g}")
    if (minimum - skor) / minimum <= tol.skor_bahasa_persen:
        return HasilSyarat(jenis, TOLERAN, 0.6, kekurangan=f"Perlu skor {nama.upper()} {minimum:g}, skor saat ini {skor:g}")
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Skor {nama.upper()} {skor:g} jauh di bawah {minimum:g}")


_CALON_BARU = re.compile(
    r"\b(siswa|pelajar|lulusan (sma|smk|ma|smp|satuan pendidikan)|lulusan sma|sederajat|calon mahasiswa)\b"
)
_PROFESI = re.compile(
    r"\b(santri|pondok pesantren|pesantren|guru|pendidik|tenaga kependidikan|nuptk|ustadz|ustadzah|pns|profesional|"
    r"dosen|pegawai|karyawan|atlet|penyandang|jurnalis|wartawan|journalists?|refugees?|pengungsi)\b"
)


_DOSEN = re.compile(r"\bdosen\b")
_DOSEN_TETAP = re.compile(r"\bdosen tetap\b")
_MASA_KERJA = re.compile(
    r"(?:masa kerja|mengabdi|pengalaman (?:kerja|mengajar)|bekerja)[^.;]{0,40}?"
    r"(?:minimal|minimum|paling sedikit|sekurang-kurangnya|min\.?)\s*(\d{1,2})\s*tahun"
    r"|(?:minimal|minimum|paling sedikit|sekurang-kurangnya)\s*(\d{1,2})\s*tahun[^.;]{0,40}?(?:masa kerja|mengabdi|bekerja)"
)
_TETAP = {"tetap_pns", "tetap_non_pns", "pppk"}


def _masa_kerja(teks: str, profil: ProfilKelayakan, hari_ini: date) -> HasilSyarat | None:
    m = _MASA_KERJA.search(teks)
    if not m:
        return None
    minimum = int(m.group(1) or m.group(2))
    if profil.tahun_mulai_mengabdi is None:
        return HasilSyarat(
            "lainnya", TIDAK_DIKETAHUI, 0.5, kekurangan=f"Perlu masa kerja minimal {minimum} tahun, isi tahun mulai mengabdi"
        )
    lama = hari_ini.year - profil.tahun_mulai_mengabdi
    if lama >= minimum:
        return HasilSyarat("lainnya", OK, 1.0, f"Masa kerja {lama} tahun memenuhi syarat {minimum} tahun")
    return HasilSyarat("lainnya", GAGAL, 0.0, kekurangan=f"Perlu masa kerja minimal {minimum} tahun, saat ini {lama} tahun")


_PUBLIKASI = re.compile(r"\b(publikasi|jurnal internasional|jurnal bereputasi|artikel ilmiah|scopus|terindeks)\b")


def _publikasi(teks: str, profil: ProfilKelayakan) -> HasilSyarat | None:
    """Syarat deskriptif yang menyebut publikasi, dinilai dari jumlah karya dosen yang terbaca di OpenAlex."""
    if not _PUBLIKASI.search(teks):
        return None
    if profil.jumlah_publikasi is None:
        return HasilSyarat(
            "lainnya",
            TIDAK_DIKETAHUI,
            0.6,
            kekurangan="Meminta rekam jejak publikasi, hubungkan ORCID atau OpenAlex di profil akademik",
        )
    if profil.jumlah_publikasi > 0:
        return HasilSyarat("lainnya", OK, 1.0, f"Memiliki {profil.jumlah_publikasi} karya tercatat di OpenAlex")
    return HasilSyarat("lainnya", TOLERAN, 0.4, kekurangan="Meminta rekam jejak publikasi, belum ada karya tercatat")


_VOKASI = re.compile(r"\bvokasi\b|\bvocational\b|\bpoliteknik\b")
_KAMPUS_VOKASI = re.compile(r"\bpoliteknik\b|\bpolitekn|\bvokasi\b|\bakademi\b|\bpolytechnic\b|\bpoltek")


def _vokasi(teks: str, profil: ProfilKelayakan) -> HasilSyarat | None:
    """Program bagi dosen perguruan tinggi vokasi. Hanya kampus yang namanya jelas vokasi (politeknik, akademi, sekolah
    vokasi) dinyatakan terpenuhi; selain itu belum dapat dipastikan, karena universitas dapat memiliki sekolah vokasi."""
    if not _VOKASI.search(teks):
        return None
    if profil.kampus and _KAMPUS_VOKASI.search(profil.kampus.lower()):
        return HasilSyarat("lainnya", OK, 1.0, "Kampus Anda perguruan tinggi vokasi")
    return HasilSyarat(
        "lainnya",
        TIDAK_DIKETAHUI,
        0.5,
        kekurangan="Ditujukan bagi dosen perguruan tinggi vokasi, pastikan kampus Anda termasuk",
    )


def _sasaran_dosen(teks: str, profil: ProfilKelayakan, hari_ini: date) -> HasilSyarat | None:
    """Syarat kelompok sasaran bagi profil dosen: status kepegawaian, masa kerja, publikasi, dan perguruan tinggi vokasi.
    Bila salah satu syarat tambahan lebih lemah daripada hasil lainnya, syarat itu yang dipakai, karena semua syarat harus
    terpenuhi."""
    hasil = _kepegawaian_dosen(teks, profil, hari_ini)
    for tambahan in (_publikasi(teks, profil), _vokasi(teks, profil)):
        if tambahan is None:
            continue
        if hasil is None or (tambahan.status != OK and tambahan.nilai < hasil.nilai):
            hasil = tambahan
    return hasil


def _kepegawaian_dosen(teks: str, profil: ProfilKelayakan, hari_ini: date) -> HasilSyarat | None:
    if _DOSEN.search(teks):
        kerja = _masa_kerja(teks, profil, hari_ini)
        if kerja is not None and kerja.status == GAGAL:
            return kerja
        if _DOSEN_TETAP.search(teks):
            if profil.status_kepegawaian is None:
                return HasilSyarat(
                    "lainnya", TIDAK_DIKETAHUI, 0.7, kekurangan="Ditujukan bagi dosen tetap, isi status kepegawaian"
                )
            if profil.status_kepegawaian not in _TETAP:
                return HasilSyarat("lainnya", GAGAL, 0.0, kekurangan="Ditujukan bagi dosen tetap")
        if kerja is not None and kerja.status != OK:
            return kerja
        return HasilSyarat("lainnya", OK, 1.0, "Program ditujukan bagi dosen")
    kerja = _masa_kerja(teks, profil, hari_ini)
    if kerja is not None:
        return kerja
    if _CALON_BARU.search(teks):
        return HasilSyarat("lainnya", TOLERAN, 0.2, kekurangan="Ditujukan bagi calon mahasiswa baru atau pelajar")
    return None


def _kelompok_sasaran(batas: dict | None, profil: ProfilKelayakan, hari_ini: date | None = None) -> HasilSyarat | None:
    """Syarat deskriptif yang menyebut kelompok sasaran khusus. Profil mahasiswa belum memuat status itu, jadi tidak dapat
    dipastikan: dinilai dalam toleransi dengan skor rendah agar tidak mengalahkan beasiswa yang jelas sesuai. Profil dosen
    memuat status kepegawaian dan masa kerja, jadi program untuk dosen dapat dinilai langsung."""
    teks = str((batas or {}).get("teks", "")).lower()
    if not teks:
        return None
    if profil.peran == "dosen":
        hasil = _sasaran_dosen(teks, profil, hari_ini or date.today())
        if hasil is not None:
            return hasil
    if _CALON_BARU.search(teks) and (profil.semester or 0) >= 1:
        return HasilSyarat(
            "lainnya", TOLERAN, 0.3, kekurangan="Ditujukan bagi calon mahasiswa baru atau pelajar, periksa laman resmi"
        )
    if teks.startswith("khusus mahasiswa "):  # kampus penyelenggara atau kelompok tertentu pada nama program
        return HasilSyarat(
            "lainnya", TOLERAN, 0.3, kekurangan="Ditujukan bagi mahasiswa kampus penyelenggara, pastikan kampus Anda sesuai"
        )
    if teks.startswith("ditujukan bagi kelompok khusus"):  # jurnalis, ilmuwan dalam pengasingan, pengungsi
        return HasilSyarat(
            "lainnya",
            TOLERAN,
            0.3,
            kekurangan="Ditujukan bagi kelompok khusus, misalnya jurnalis atau ilmuwan dalam pengasingan",
        )
    if _PROFESI.search(teks):
        return HasilSyarat(
            "lainnya",
            TOLERAN,
            0.3,
            kekurangan="Ditujukan bagi kelompok tertentu (santri, pendidik, profesional, dll.), pastikan Anda termasuk",
        )
    return None


# Lanjutan jenjang yang lazim: mahasiswa tingkat akhir boleh mendaftar program jenjang berikutnya (lulus sebelum berangkat).
_LANJUT = {"S1": ("S2", 7), "D4": ("S2", 7), "S2": ("S3", 3)}


def _jenjang(jenis: str, batas: dict | None, profil: ProfilKelayakan) -> HasilSyarat | None:
    """Jenjang saat ini cocok bila ada di daftar. Bila tidak, jenjang tujuan di profil lanjutan atau kelulusan yang
    dekat (S1 semester 7 ke atas menuju S2, S2 semester 3 ke atas menuju S3) tetap dinilai, bukan langsung gagal."""
    diminta = _daftar(batas)
    if not diminta:
        return None
    if not profil.jenjang and not profil.jenjang_tuju:
        return _tidak_diketahui(jenis, "jenjang")
    tuju = [t for t in profil.jenjang_tuju if t in diminta]
    if tuju and profil.peran == "dosen":
        # dosen yang menyebut target: alasan mengikuti jenjang tujuan, bukan pendidikan terakhir
        return HasilSyarat(jenis, OK, 1.0, f"Jenjang tujuan {tuju[0]} sesuai")
    if profil.jenjang in diminta:
        if profil.peran == "dosen" and profil.jenjang_tuju:
            return HasilSyarat(jenis, OK, 1.0, f"Jenjang {profil.jenjang} sesuai pendidikan terakhir Anda")
        return HasilSyarat(jenis, OK, 1.0, f"Jenjang {profil.jenjang} sesuai")
    if "pascadoktoral" in diminta and profil.jenjang == "S3":
        return HasilSyarat(jenis, OK, 1.0, "Program pascadoktoral bagi pemegang gelar doktor")
    if tuju:
        return HasilSyarat(jenis, OK, 1.0, f"Jenjang tujuan {tuju[0]} sesuai")
    lanjut = _LANJUT.get(profil.jenjang or "")
    if lanjut and lanjut[0] in diminta and (profil.semester or 0) >= lanjut[1]:
        return HasilSyarat(
            jenis, TOLERAN, 0.8, kekurangan=f"Program {lanjut[0]}: kamu perlu lulus {profil.jenjang} lebih dulu"
        )
    return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Untuk jenjang {', '.join(diminta)}")


def periksa_syarat(
    jenis: str, batas: dict | None, profil: ProfilKelayakan, hari_ini: date, tol: Toleransi = TOLERANSI
) -> HasilSyarat | None:
    """None untuk syarat yang hanya informasi (jenis lainnya) atau tanpa batas terukur."""
    if jenis == "ipk_minimum":
        return _ipk(jenis, batas, profil, tol)
    if jenis in ("semester_minimum", "semester_maksimum"):
        # semester hanya berlaku bagi mahasiswa yang sedang kuliah; dosen mendaftar sebagai calon mahasiswa jenjang lanjut
        return None if profil.peran == "dosen" else _semester(jenis, batas, profil, tol)
    if jenis == "jenjang":
        return _jenjang(jenis, batas, profil)
    if jenis == "jenis_kampus":
        return _pilihan(jenis, batas, profil.jenis_kampus, "kampus", "Kampus {nilai} sesuai")
    if jenis == "domisili":
        return _domisili(batas, profil)
    if jenis == "kewarganegaraan":
        return _warga(jenis, batas, profil.kewarganegaraan)
    if jenis == "usia_maksimum":
        maks = _angka(batas)
        if maks is None:
            return None
        if profil.tanggal_lahir is None:
            return _tidak_diketahui(jenis, "tanggal lahir")
        u = usia(profil.tanggal_lahir, hari_ini)
        if u <= maks:
            return HasilSyarat(jenis, OK, 1.0, f"Usia {u} tahun dalam batas {int(maks)} tahun")
        return HasilSyarat(jenis, GAGAL, 0.0, kekurangan=f"Batas usia {int(maks)} tahun")
    if jenis == "penghasilan_maksimum":
        if profil.peran == "dosen":  # batas penghasilan orang tua ditujukan bagi calon mahasiswa yang masih ditanggung
            return None
        maks = _angka(batas)
        if maks is None:
            return None
        if profil.penghasilan_orang_tua is None:
            return _tidak_diketahui(jenis, "penghasilan orang tua")
        if profil.penghasilan_orang_tua <= maks:
            return HasilSyarat(jenis, OK, 1.0, "Penghasilan orang tua dalam batas")
        return HasilSyarat(jenis, GAGAL, 0.0, kekurangan="Penghasilan orang tua melebihi batas")
    if jenis == "sertifikat_bahasa":
        return _bahasa(jenis, batas, profil, tol)
    if jenis == "lainnya":
        return _kelompok_sasaran(batas, profil, hari_ini)
    if jenis == "berkas_pendukung":
        nama = str((batas or {}).get("nama", "")).strip()
        if not nama:
            return None
        if nama.lower() in {b.lower() for b in profil.berkas_diunggah}:
            return HasilSyarat(jenis, OK, 1.0, f"Berkas {nama} sudah tersedia")
        return HasilSyarat(jenis, TOLERAN, 0.7, kekurangan=f"Siapkan berkas {nama}")
    return None


_LEMAH = {"jenjang", "berkas_pendukung"}
# Syarat terukur selain jenjang dan berkas yang diperlukan agar boleh disebut memenuhi. Satu syarat cukup; kehati-hatian soal
# data tipis dilakukan di estimasi peluang (diredam) supaya hitungan Memenuhi, Hampir, Belum di Beranda tetap berguna.
SYARAT_KUAT_MINIMUM = 1


@dataclass
class HasilKelayakan:
    kategori: str
    skor: float
    alasan: list[str]
    catatan_kekurangan: list[str]
    # syarat terukur selain jenjang dan berkas; makin sedikit, makin kecil kepercayaan pada skor kelayakan
    jumlah_terukur: int = 0


def _unik(teks: list[str]) -> list[str]:
    """Kalimat ganda dibuang dengan urutan tetap, mis. dua syarat yang sama-sama menyebut program bagi dosen."""
    return list(dict.fromkeys(teks))


def nilai_kelayakan(
    syarat: list[tuple[str, dict | None]], profil: ProfilKelayakan, hari_ini: date, tol: Toleransi = TOLERANSI
) -> HasilKelayakan:
    hasil = [h for j, b in syarat if (h := periksa_syarat(j, b, profil, hari_ini, tol)) is not None]
    if not hasil:
        # Tanpa syarat terukur tidak dapat dinyatakan memenuhi: ditandai hampir memenuhi dengan catatan yang jelas.
        return HasilKelayakan(HAMPIR, 0.4, [], ["Syarat belum tercatat, periksa laman resmi"])
    alasan = _unik([h.alasan for h in hasil if h.status == OK and h.alasan])
    kurang = _unik([h.kekurangan for h in hasil if h.status in (TOLERAN, TIDAK_DIKETAHUI) and h.kekurangan])
    skor = sum(h.nilai for h in hasil) / len(hasil)
    terukur = sum(1 for h in hasil if h.jenis not in _LEMAH)
    gagal = [h for h in hasil if h.status == GAGAL]
    if gagal:
        return HasilKelayakan(BELUM, skor, alasan, _unik([h.kekurangan for h in gagal if h.kekurangan] + kurang), terukur)
    if all(h.status == OK for h in hasil):
        kuat = [h for h in hasil if h.jenis not in _LEMAH]
        if not kuat:
            # Hanya jenjang (atau berkas) yang terukur: belum cukup untuk menyatakan memenuhi.
            return HasilKelayakan(
                HAMPIR,
                min(skor, 0.5),
                alasan,
                ["Hanya jenjang yang tercatat, periksa syarat lain di laman resmi"],
                terukur,
            )
        if len(kuat) < SYARAT_KUAT_MINIMUM:
            # Satu syarat terukur (mis. hanya kewarganegaraan) terlalu tipis untuk disebut memenuhi.
            return HasilKelayakan(
                HAMPIR,
                min(skor, 0.5),
                alasan,
                ["Syarat terukur masih sedikit, periksa syarat lain di laman resmi"],
                terukur,
            )
        return HasilKelayakan(MEMENUHI, skor, alasan, [], terukur)
    return HasilKelayakan(HAMPIR, skor, alasan, kurang, terukur)
