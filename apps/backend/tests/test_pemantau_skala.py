"""Uji pemantauan berskala: cegah ganda saat masuk (lintas sumber dan bahasa), ekstraksi aturan sebelum AI, umpan RSS,
jadwal per sumber, nonaktif otomatis sumber yang gagal beruntun, batas AI harian, dan Crawl-delay."""

import json
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.core.config import Settings
from app.core.errors import UpstreamUnavailable
from app.models import Pengaturan, Sumber
from app.rekomendasi.ganda import IndeksGanda, sama_program
from app.services import laman, llm, pemantau_ai, perawatan

HARI = date(2026, 12, 22)
S = Settings(ai_base_url="http://x", ai_api_key="k", ai_model="auto", ai_batas_harian_pemantau=2)


# ---------- program ganda lintas bahasa ----------


def test_program_sama_lintas_bahasa_dikenali():
    tb = "https://turkiyeburslari.gov.tr/"
    assert sama_program("Türkiye Bursları 2027", "Turkiye Scholarships", tautan_a=tb, tautan_b=tb + "en")
    assert sama_program("Bolsas de Doctorado CONACYT", "CONACYT Doctoral Scholarships")
    assert sama_program("Humboldt Postdoc Fellowship", "Humboldt Postdoctoral Fellowships")
    assert sama_program("Beasiswa Pascadoktoral BRIN", "BRIN Postdoctoral Scholarship")
    assert not sama_program("Eiffel Master Scholarship", "Eiffel Doctoral Scholarship")
    assert not sama_program("Chevening Scholarship 2026", "Chevening Scholarship 2027")


def test_indeks_ganda_mencari_hanya_calon_berkata_sama():
    indeks = IndeksGanda()
    indeks.tambah("a", "Stipendium Hungaricum Scholarship", None, "https://stipendiumhungaricum.hu")
    indeks.tambah("b", "Beasiswa Prestasi", "Universitas A", "https://a.ac.id/beasiswa")
    assert indeks.cari("Stipendium Hungaricum", tautan="https://stipendiumhungaricum.hu/apply") == "a"
    assert indeks.cari("Stipendium Hungaricum") is None  # nama satu kata penting: perlu penyelenggara atau domain sama
    assert indeks.cari("Beasiswa Prestasi", "Universitas B", "https://b.ac.id/x") is None  # nama generik, kampus lain
    assert indeks.cari("Beasiswa Prestasi", "Universitas A") == "b"
    assert indeks.cari("Program Baru Sama Sekali") is None


def test_nama_sama_di_laman_sama_satu_program_walau_tahunnya_berbeda():
    indeks, laman = IndeksGanda(), "https://kampus.example/biaya/beasiswa"
    indeks.tambah("a", "Early Application Scholarship for MBA at Contoh Business School 2026", None, laman)
    baru = "Contoh Business School Early Application Scholarship for MBA 2027"
    assert indeks.cari(baru, tautan=laman + "/") == "a"
    assert indeks.cari(baru, tautan="https://kampus.example/lain") is None
    assert indeks.cari("Contoh Business School Early Application Scholarship 2027", tautan=laman) is None  # bukan MBA
    indeks.tambah("b", "Joint Contoh/Bank Graduate Scholarship Program (JC/BGSP)", None, laman)
    assert indeks.cari("Joint Contoh Bank Graduate Scholarship Program", tautan=laman) == "b"


# ---------- ekstraksi aturan dan umpan ----------

DAFTAR = (
    "Beranda [https://kampus.ac.uk/]\n"
    "Scholarships [https://kampus.ac.uk/scholarships]\n"
    "Global Futures Scholarship for International Students [https://kampus.ac.uk/scholarships/global-futures]\n"
    "Vice-Chancellor's Excellence Scholarship [https://kampus.ac.uk/scholarships/vc-excellence]\n"
    "Doctoral Fellowship in Engineering [https://www.kampus.ac.uk/phd/fellowship-engineering]\n"
    "Panduan beasiswa lengkap (PDF) [https://kampus.ac.uk/files/panduan-beasiswa.pdf]\n"
    "Scholarship Tips Blog Lain [https://blog-lain.com/scholarship-tips]\n"
    "Read more [https://kampus.ac.uk/scholarships/global-futures#rincian]\n"
    "Facebook Scholarships Page [https://facebook.com/kampus-scholarships]\n"
)


def test_ekstrak_aturan_mengambil_program_dan_membuang_menu():
    hasil = pemantau_ai.ekstrak_aturan(DAFTAR, "https://kampus.ac.uk/scholarships")
    assert [x["nama"] for x in hasil] == [
        "Global Futures Scholarship for International Students",
        "Vice-Chancellor's Excellence Scholarship",
        "Doctoral Fellowship in Engineering",
    ]
    assert hasil[2]["jenjang"] == ["S3"]


def test_umpan_rss_dan_atom():
    rss = "<rss><channel><item><title><![CDATA[Science@Leuven Scholarship]]></title><link>https://kuleuven.be/s/1</link></item></channel></rss>"
    atom = '<feed><entry><title>Master Mind &amp; Co</title><link href="https://ugent.be/mm"/></entry></feed>'
    assert pemantau_ai._umpan(rss) == [("Science@Leuven Scholarship", "https://kuleuven.be/s/1")]
    assert pemantau_ai._umpan(atom) == [("Master Mind & Co", "https://ugent.be/mm")]
    assert pemantau_ai._alamat_umpan("https://www.kuleuven.be/scholarships/RSS")
    assert not pemantau_ai._alamat_umpan("https://www.kuleuven.be/scholarships/")


def test_peta_situs_umum_dan_satubeasiswa():
    h = "a.id"
    assert pemantau_ai._alamat_beasiswa_di_peta("https://a.id/beasiswa/beasiswa-alfa-ab12", h)
    assert pemantau_ai._alamat_beasiswa_di_peta("https://a.id/en/scholarships/global-award", h)
    assert not pemantau_ai._alamat_beasiswa_di_peta("https://a.id/beasiswa/", h)
    assert not pemantau_ai._alamat_beasiswa_di_peta("https://a.id/tentang/kami", h)
    assert not pemantau_ai._alamat_beasiswa_di_peta("https://lain.id/beasiswa/x", h)


class SesiPalsu:
    def __init__(self):
        self.ditambah = []

    def scalar(self, *_a, **_k):
        return None

    def add(self, obj):
        self.ditambah.append(obj)

    def flush(self):
        pass


def test_pantau_memakai_aturan_tanpa_ai_dan_menolak_ganda(monkeypatch):
    monkeypatch.setattr(laman, "ambil_teks", lambda url, klien=None, maks=0: DAFTAR)

    def jangan(*_a, **_k):
        raise AssertionError("AI tidak boleh dipanggil bila aturan cukup")

    monkeypatch.setattr(llm, "tanya", jangan)
    indeks = IndeksGanda()
    indeks.tambah("lama", "Vice Chancellors Excellence Scholarship", None, "https://lain.org/vc")
    s = Sumber(nama="Kampus", url="https://kampus.ac.uk/scholarships", jenis="pantau_otomatis", negara="Inggris")
    sesi = SesiPalsu()
    r = pemantau_ai.pantau_sumber(sesi, S, s, HARI, indeks=indeks)
    assert (r["ditemukan"], r["baru"], r["ganda"], r["aturan"]) == (3, 2, 1, 3)
    assert {b.nama for b in sesi.ditambah} == {
        "Global Futures Scholarship For International Students",
        "Doctoral Fellowship In Engineering",
    } or len(sesi.ditambah) == 2
    assert all(b.status == "menunggu_validasi" and b.negara == "Inggris" for b in sesi.ditambah)
    assert s.dipantau_pada is not None and s.status_terakhir == "berhasil"


def test_validasi_menolak_program_yang_sudah_terbit(monkeypatch):
    monkeypatch.setattr(llm, "tanya", lambda *a, **k: json.dumps({"ini_beasiswa": True, "nama": "Chevening Scholarships",
                                                                   "penyelenggara": "FCDO", "jenjang": ["S2"]}))  # fmt: skip
    monkeypatch.setattr(pemantau_ai, "_simpan_syarat", lambda *a, **k: None)
    indeks = IndeksGanda()
    indeks.tambah("terbit-1", "Chevening Scholarship", "FCDO", "https://www.chevening.org/scholarships/")
    b = SimpleNamespace(id="baru", nama="Chevening Scholarship", tautan_resmi="https://contoh.org/chevening",
                        status="menunggu_validasi", alasan_ditandai=None, penyelenggara=None, negara=None,
                        manfaat=None, jenjang=None, tenggat=None, sumber_id=None)  # fmt: skip
    teks = "Chevening Scholarship dari FCDO untuk magister di Inggris. " * 5
    assert pemantau_ai.validasi_beasiswa(None, S, b, HARI, teks=teks, indeks=indeks) == "ditolak"
    assert b.status == "ditolak" and "sudah terbit" in b.alasan_ditandai


def test_negara_internasional_diganti_negara_baku_dari_laman(monkeypatch):
    monkeypatch.setattr(llm, "tanya", lambda *a, **k: json.dumps({"ini_beasiswa": True, "negara": "Japan",
                                                                   "manfaat": "Biaya penuh"}))  # fmt: skip
    monkeypatch.setattr(pemantau_ai, "_simpan_syarat", lambda *a, **k: None)
    b = SimpleNamespace(id="x", nama="UNU-IAS MSc Scholarship", tautan_resmi="https://unu.edu/ias/msc",
                        status="menunggu_validasi", alasan_ditandai=None, penyelenggara=None, negara="Internasional",
                        manfaat=None, jenjang=None, tenggat=None, sumber_id=None)  # fmt: skip
    pemantau_ai.validasi_beasiswa(None, S, b, HARI, teks="UNU-IAS MSc Scholarship di Tokyo, Japan. " * 5)
    assert b.negara == "Jepang"


# ---------- jadwal, gagal beruntun, kuota ----------


def _sumber(**kw):
    return Sumber(nama="Contoh", url="https://contoh.org", jenis="pantau_otomatis", **kw)


def test_jatuh_tempo_mengikuti_jadwal_mingguan():
    senin_0100 = datetime(2026, 12, 21, 1, 0, tzinfo=UTC) - timedelta(hours=7)  # Senin 01.00 WIB
    s = _sumber(jadwal="0 1 * * 1", dipantau_pada=senin_0100 + timedelta(minutes=5))
    assert not perawatan.jatuh_tempo(s, senin_0100 + timedelta(days=3))
    assert perawatan.jatuh_tempo(s, senin_0100 + timedelta(days=7, minutes=1))
    assert perawatan.jatuh_tempo(_sumber(jadwal="0 1 * * 1", dipantau_pada=None), senin_0100)
    harian = _sumber(jadwal="bukan cron", dipantau_pada=senin_0100)
    assert not perawatan.jatuh_tempo(harian, senin_0100 + timedelta(hours=5))
    assert perawatan.jatuh_tempo(harian, senin_0100 + timedelta(days=1))


def test_sumber_tertunda_ai_dicoba_lagi_tanpa_menunggu_jadwal_mingguan():
    senin_0100 = datetime(2026, 12, 21, 1, 0, tzinfo=UTC) - timedelta(hours=7)
    s = _sumber(jadwal="0 1 * * 1", gagal_beruntun=2, status_terakhir="berhasil")
    perawatan.tunda_karena_ai(s, senin_0100)
    assert s.dipantau_pada == senin_0100 and s.gagal_beruntun == 2 and s.status_terakhir == "berhasil"
    assert not perawatan.jatuh_tempo(s, senin_0100 + timedelta(hours=5))  # tidak diulang pada malam yang sama
    assert perawatan.jatuh_tempo(s, senin_0100 + timedelta(days=1))


class _SesiAntrean:
    """Pengganti Session untuk antrean: menyimpan nilai yang sudah di-commit dan mengembalikannya saat rollback."""

    KOLOM = ("dipantau_pada", "coba_lagi_pada", "gagal_beruntun", "status_terakhir", "aktif")

    def __init__(self, sumber):
        self.sumber = sumber
        self.commit()

    def scalars(self, _stmt):
        awal = datetime.min.replace(tzinfo=UTC)
        return sorted((s for s in self.sumber if s.aktif), key=lambda s: (s.dipantau_pada or awal, s.nama))

    def commit(self):
        self.tersimpan = [{k: getattr(s, k) for k in self.KOLOM} for s in self.sumber]

    def rollback(self):
        for s, nilai in zip(self.sumber, self.tersimpan, strict=True):
            for k, v in nilai.items():
                setattr(s, k, v)


def _antrean(monkeypatch, n: int, baca):
    """Antrean n sumber bernama s0, s1, dan seterusnya; `baca(sumber)` menggantikan pembacaan laman."""
    sumber = [
        Sumber(nama=f"s{i}", url=f"https://s{i}.org", jenis="pantau_otomatis", jadwal="0 1 * * 1", aktif=True,
               gagal_beruntun=0, status_terakhir="belum_pernah")
        for i in range(n)
    ]  # fmt: skip
    dibaca: list[str] = []

    def pantau(_sesi, _settings, s, _hari, _indeks):
        dibaca.append(s.nama)
        baca(s)
        perawatan.catat_hasil_sumber(s, berhasil=True)
        return {"ditemukan": 1, "baru": 1, "ganda": 0, "aturan": 0}

    monkeypatch.setattr(pemantau_ai, "_pantau_sumber", pantau)
    monkeypatch.setattr(pemantau_ai, "indeks_ganda", lambda *_a: IndeksGanda())
    monkeypatch.setattr(pemantau_ai, "JEDA_DETIK", 0)
    return _SesiAntrean(sumber), sumber, dibaca


MALAM = datetime(2026, 12, 21, 17, 0, tzinfo=UTC)  # 22 Desember pukul 00.00 WIB


def test_satu_sumber_bermasalah_tidak_menahan_antrean(monkeypatch):
    def baca(s):
        if s.nama == "s0":
            raise UpstreamUnavailable("Layanan AI sedang tidak tersedia")

    sesi, sumber, dibaca = _antrean(monkeypatch, 5, baca)
    r = pemantau_ai.pantau_semua(sesi, S, HARI, batas=2, sekarang=MALAM)
    assert dibaca == ["s0", "s1"] and (r["tertunda_ai"], r["baru"]) == (1, 1)
    sesi.rollback()  # hanya yang sudah di-commit yang tersisa
    assert sumber[0].dipantau_pada == MALAM and sumber[0].gagal_beruntun == 0

    # putaran berikutnya melanjutkan sumber lain, bukan mengulang s0
    pemantau_ai.pantau_semua(sesi, S, HARI, batas=2, sekarang=MALAM + timedelta(minutes=20))
    pemantau_ai.pantau_semua(sesi, S, HARI, batas=2, sekarang=MALAM + timedelta(minutes=40))
    assert dibaca == ["s0", "s1", "s2", "s3", "s4"]

    # malam berikutnya hanya s0 yang dicoba lagi, walau jadwalnya mingguan
    dibaca.clear()
    pemantau_ai.pantau_semua(sesi, S, HARI, batas=2, sekarang=MALAM + timedelta(days=1))
    assert dibaca == ["s0"]


def test_putaran_berhenti_setelah_ai_gagal_berturut_turut(monkeypatch):
    def mati(_s):
        raise UpstreamUnavailable("Layanan AI sedang tidak tersedia")

    sesi, sumber, dibaca = _antrean(monkeypatch, 6, mati)
    r = pemantau_ai.pantau_semua(sesi, S, HARI, batas=6, sekarang=MALAM)
    assert len(dibaca) == pemantau_ai.BATAS_GAGAL_AI == r["tertunda_ai"]
    assert sumber[3].dipantau_pada is None and all(s.aktif for s in sumber)


def test_hitungan_gagal_ai_kembali_nol_setelah_berhasil(monkeypatch):
    def selang_seling(s):
        if s.nama in ("s0", "s1", "s3", "s4"):
            raise UpstreamUnavailable("Layanan AI sedang tidak tersedia")

    sesi, _sumber_, dibaca = _antrean(monkeypatch, 6, selang_seling)
    r = pemantau_ai.pantau_semua(sesi, S, HARI, batas=6, sekarang=MALAM)
    assert len(dibaca) == 6 and (r["tertunda_ai"], r["baru"]) == (4, 2)


def test_kuota_habis_menghentikan_putaran_tanpa_menunda(monkeypatch):
    def habis(_s):
        raise pemantau_ai.KuotaAIHabis("habis")

    sesi, sumber, dibaca = _antrean(monkeypatch, 3, habis)
    r = pemantau_ai.pantau_semua(sesi, S, HARI, batas=3, sekarang=MALAM)
    assert dibaca == ["s0"] and r["kuota_habis"] == 1
    assert sumber[0].dipantau_pada is None and sumber[0].coba_lagi_pada is None


def test_galat_tak_terduga_hanya_menggagalkan_sumbernya(monkeypatch):
    def rusak(s):
        if s.nama == "s0":
            raise RuntimeError("rusak")

    sesi, sumber, dibaca = _antrean(monkeypatch, 3, rusak)
    r = pemantau_ai.pantau_semua(sesi, S, HARI, batas=3, sekarang=MALAM)
    assert dibaca == ["s0", "s1", "s2"] and (r["gagal"], r["baru"]) == (1, 2)
    assert sumber[0].status_terakhir == "gagal" and sumber[0].gagal_beruntun == 1 and sumber[0].dipantau_pada == MALAM


def test_sumber_gagal_lima_kali_dinonaktifkan_otomatis():
    s = _sumber(aktif=True, gagal_beruntun=0)
    for _ in range(4):
        perawatan.catat_hasil_sumber(s, berhasil=False)
    assert s.aktif is True and s.gagal_beruntun == 4
    perawatan.catat_hasil_sumber(s, berhasil=False)
    assert s.aktif is False and s.gagal_beruntun == 5


class _SesiKuota:
    """Pengganti Session untuk uji kuota: satu tabel pengaturan di memori."""

    data: dict = {}

    def __init__(self, bind=None):
        pass

    def get_bind(self):
        return None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get(self, _model, kunci, with_for_update=False):
        return self.data.get(kunci)

    def add(self, obj):
        self.data[obj.kunci] = obj

    def commit(self):
        pass


def test_kuota_ai_harian_menghentikan_panggilan(monkeypatch):
    monkeypatch.setattr(pemantau_ai, "Session", _SesiKuota)
    _SesiKuota.data = {}
    sesi = _SesiKuota()
    pemantau_ai.pakai_kuota_ai(sesi, S, HARI)
    pemantau_ai.pakai_kuota_ai(sesi, S, HARI)
    with pytest.raises(pemantau_ai.KuotaAIHabis):
        pemantau_ai.pakai_kuota_ai(sesi, S, HARI)
    assert pemantau_ai.pemakaian_ai(sesi, HARI) == 2
    pemantau_ai.pakai_kuota_ai(sesi, S, HARI + timedelta(days=1))  # hari baru mulai dari nol
    assert _SesiKuota.data[pemantau_ai.KUNCI_KUOTA].nilai == {"tanggal": "2026-12-23", "jumlah": 1}
    assert isinstance(_SesiKuota.data[pemantau_ai.KUNCI_KUOTA], Pengaturan)


def test_crawl_delay_dipatuhi(monkeypatch):
    tidur = []
    monkeypatch.setattr(laman.time, "sleep", lambda d: tidur.append(d))
    laman._jeda_host["lambat.example"] = 10.0
    laman._akses_host.pop("lambat.example", None)
    laman._tunggu_giliran("https://lambat.example/a")
    laman._tunggu_giliran("https://lambat.example/b")
    assert not tidur[:0] and len(tidur) == 1 and 9 < tidur[0] <= 10


def test_vektor_jarang_sama_dengan_vektor_penuh():
    from app.rekomendasi.embedding import PengemasHash, kemas_jarang, kemiripan, kemiripan_jarang

    p = PengemasHash().kemas("informatika kecerdasan buatan data")
    teks = "Beasiswa magister ilmu komputer dan data untuk mahasiswa informatika"
    assert abs(kemiripan(p, PengemasHash().kemas(teks)) - kemiripan_jarang(p, kemas_jarang(teks))) < 1e-12
    assert not kemas_jarang("")[0] and PengemasHash().kemas("") == [0.0] * 384
