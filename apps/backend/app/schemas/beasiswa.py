import uuid
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, computed_field

from app.rekomendasi.tautan import jenis_tautan


class BeasiswaRingkas(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nama: str
    penyelenggara: str | None = None
    negara: str | None = None
    jenjang: list[str] | None = None
    tenggat: date | None = None
    tautan_resmi: str
    situs_penyelenggara: str | None = None  # domain untuk logo bila tautan resmi mengarah ke portal informasi

    @computed_field
    @property
    def jenis_tautan(self) -> str:
        """beasiswa (laman programnya), informasi (artikel portal), atau situs (beranda atau laman daftar)."""
        return jenis_tautan(self.tautan_resmi, self.nama)


class NegaraOut(BaseModel):
    negara: str
    jumlah: int
    luar_negeri: bool


class ProvinsiOut(BaseModel):
    """Beasiswa dalam negeri menurut provinsi kantor penyelenggaranya, bukan syarat domisili."""

    provinsi: str
    jumlah: int


class StatistikSeleksi(BaseModel):
    """Data seleksi yang dipublikasikan: kuota, pendaftar, penerima, rasio, dan sumbernya."""

    program: str
    periode: str
    jenjang: list[str] = []
    kuota: int | None = None
    pendaftar: int | None = None
    diterima: int | None = None
    rasio: float | None = None
    keandalan: str = "sedang"
    catatan: str | None = None
    sumber: str
    url: str


class KelayakanKartu(BaseModel):
    """Penilaian terhadap profil pengguna untuk kartu. Skor adalah skor kelayakan, bukan peluang diterima."""

    kategori: str | None = None  # memenuhi, hampir_memenuhi, belum_memenuhi
    skor_kelayakan: int | None = None  # 0 sampai 100; None bila belum ada syarat terukur
    syarat_terpenuhi: int = 0
    syarat_total: int = 0
    luar_negeri: bool = False
    # Estimasi peluang diterima (2 sampai 90), perkiraan dari kecocokan syarat, kekuatan profil, dan persaingan umum.
    estimasi_peluang: int | None = None


class BeasiswaKartu(BeasiswaRingkas, KelayakanKartu):
    pass


class PersyaratanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    jenis: str
    nilai_batas: dict | None = None
    dapat_dikejar: bool
    # Penilaian terhadap profil pengguna yang sedang masuk; None bila syarat hanya informasi.
    status: str | None = None  # terpenuhi, dalam_toleransi, gagal, tidak_diketahui
    catatan: str | None = None


class PersyaratanPublik(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    jenis: str
    nilai_batas: dict | None = None


class BerkasWajibOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nama_berkas: str


class SyaratRinci(BaseModel):
    judul: str = ""
    teks: str


class JadwalRinci(BaseModel):
    waktu: str
    teks: str


class BagianRinci(BaseModel):
    judul: str
    butir: list[str]


class RincianBeasiswa(BaseModel):
    """Isi laman resmi yang sudah dibuktikan dengan kutipannya. Bagian yang tidak tertulis di laman kosong."""

    manfaat: list[str] = []
    syarat: list[SyaratRinci] = []
    berkas: list[str] = []
    cara_daftar: list[str] = []
    jadwal: list[JadwalRinci] = []
    kuota: str | None = None
    kontak: list[str] = []
    catatan: list[str] = []
    lainnya: list[BagianRinci] = []  # bagian lain di laman resmi, dengan judul aslinya
    sumber: list[str] = []
    bahasa: str | None = None  # "id", "en", atau "lain": isi dari pengurai aturan memakai bahasa lamannya
    dibaca_pada: datetime | None = None


class BeasiswaDetail(BeasiswaRingkas, KelayakanKartu):
    manfaat: str | None = None
    rincian: RincianBeasiswa | None = None
    tanggal_diperiksa: datetime | None = None
    persyaratan: list[PersyaratanOut] = []
    berkas_wajib: list[BerkasWajibOut] = []
    alasan: list[str] = []
    catatan_kekurangan: list[str] = []
    alasan_peluang: list[str] = []
    dasar_peluang: str | None = None  # statistik (ada rasio terdokumentasi) atau perkiraan
    statistik_seleksi: list[StatistikSeleksi] = []
    tingkat_persaingan: str | None = None  # sangat_ketat, ketat, sedang, longgar (bila tanpa rasio terdokumentasi)


class BeasiswaPublik(BeasiswaRingkas):
    """Detail untuk pengunjung tanpa akun: isi laman resmi saja, tanpa penilaian terhadap profil."""

    manfaat: str | None = None
    rincian: RincianBeasiswa | None = None
    tanggal_diperiksa: datetime | None = None
    persyaratan: list[PersyaratanPublik] = []
    berkas_wajib: list[BerkasWajibOut] = []


class RingkasanPublik(BaseModel):
    jumlah: int
    segera_tutup: int  # bertenggat dalam 30 hari
    negara: list[NegaraOut]
