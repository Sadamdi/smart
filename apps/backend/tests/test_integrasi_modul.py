"""Uji ujung ke ujung modul admin, rekomendasi, dokumen, interaksi, kalender, notifikasi, dan chatbot.

Memakai basis data sungguhan dalam transaksi luar yang selalu dibatalkan (lihat test_integrasi_db.py).
"""

import uuid
from datetime import date, timedelta

import pytest
from sqlalchemy import select, update

from app.core import totp
from app.core.config import Settings, get_settings
from app.core.errors import UpstreamUnavailable
from app.core.kolom import sidik
from app.models import Beasiswa, BerkasWajib, Interaksi, Pengguna, Persyaratan, Sumber
from tests.conftest import SETTINGS_UJI, kepala
from tests.test_integrasi_db import B, _daftar, klien_db, sesi  # noqa: F401 (fixture)

_S = get_settings()
pytestmark = [
    pytest.mark.usefixtures("klien_db"),
    pytest.mark.skipif(not _S.database_url or _S.app_env == "prod", reason="butuh DATABASE_URL pengembangan atau uji"),
]

HARI = date.today()


def _akun(klien, awalan="m"):
    return kepala(_daftar(klien, f"{awalan}-{uuid.uuid4().hex[:8]}@example.com")["token_akses"])


def _admin(klien, sesi):
    email = f"admin-{uuid.uuid4().hex[:8]}@example.com"
    _daftar(klien, email)
    sesi.execute(update(Pengguna).where(Pengguna.email_sidik == sidik(email, "email")).values(peran="admin"))
    sesi.flush()
    token = klien.post(f"{B}/auth/login", json={"email": email, "kata_sandi": "kata-sandi-panjang"}).json()["data"]
    # Endpoint admin mewajibkan verifikasi dua langkah: aktifkan dengan kode dari rahasia yang baru dibuat.
    h = kepala(token["token_akses"])
    rahasia = klien.post(f"{B}/auth/dua-langkah/mulai", headers=h).json()["data"]["rahasia"]
    kode = totp.kode_pada(rahasia, totp.langkah_kini())
    token = klien.post(f"{B}/auth/dua-langkah/aktifkan", headers=h, json={"kode": kode}).json()["data"]
    return kepala(token["token_akses"])


def _sumber(sesi):
    s = Sumber(id=uuid.uuid4(), nama="Sumber Uji", url=f"https://uji.example/{uuid.uuid4().hex}", jenis="input_manual")
    sesi.add(s)
    sesi.flush()
    return s


def _beasiswa(sesi, sumber, nama, tenggat=None, status="terbit", syarat=(), berkas=(), **kw):
    kw.setdefault("jenjang", ["S1"])
    b = Beasiswa(
        id=uuid.uuid4(),
        sumber_id=sumber.id,
        nama=nama,
        penyelenggara="Penyelenggara Uji",
        tenggat=tenggat,
        tautan_resmi="https://uji.example/" + uuid.uuid4().hex,
        status=status,
        **kw,
    )
    sesi.add(b)
    sesi.flush()
    for jenis, batas in syarat:
        sesi.add(Persyaratan(beasiswa_id=b.id, jenis=jenis, nilai_batas=batas))
    for nama_berkas in berkas:
        sesi.add(BerkasWajib(beasiswa_id=b.id, nama_berkas=nama_berkas))
    sesi.flush()
    return b


# ---------- admin ----------


def test_mahasiswa_tidak_boleh_mengakses_admin(klien_db):
    h = _akun(klien_db)
    assert klien_db.get(f"{B}/admin/antrean-validasi", headers=h).status_code == 403
    assert klien_db.get(f"{B}/admin/laporan").status_code == 401


def test_alur_validasi_admin_sampai_terbit_dan_terlihat_mahasiswa(klien_db, sesi):
    admin, mhs = _admin(klien_db, sesi), _akun(klien_db)
    b = _beasiswa(
        sesi, _sumber(sesi), "Beasiswa Menunggu Admin", status="menunggu_validasi", alasan_ditandai="tenggat kosong"
    )
    antre = klien_db.get(f"{B}/admin/antrean-validasi", headers=admin).json()["data"]
    assert any(x["id"] == str(b.id) and x["alasan_ditandai"] == "tenggat kosong" for x in antre)
    # tenggat kurang dari tiga hari ditolak
    klien_db.put(f"{B}/admin/beasiswa/{b.id}", headers=admin, json={"tenggat": str(HARI + timedelta(days=1))})
    assert klien_db.post(f"{B}/admin/beasiswa/{b.id}/terbitkan", headers=admin).status_code == 422
    r = klien_db.put(
        f"{B}/admin/beasiswa/{b.id}",
        headers=admin,
        json={
            "tenggat": str(HARI + timedelta(days=20)),
            "persyaratan": [{"jenis": "ipk_minimum", "nilai_batas": {"nilai": 3.0}, "dapat_dikejar": True}],
            "berkas_wajib": ["Transkrip nilai"],
        },
    )
    assert r.status_code == 200 and r.json()["data"]["berkas_wajib"][0]["nama_berkas"] == "Transkrip nilai"
    assert klien_db.get(f"{B}/beasiswa/{b.id}", headers=mhs).status_code == 404  # belum terbit
    t = klien_db.post(f"{B}/admin/beasiswa/{b.id}/terbitkan", headers=admin)
    assert t.status_code == 200 and t.json()["data"]["status"] == "terbit"
    assert klien_db.get(f"{B}/beasiswa/{b.id}", headers=mhs).status_code == 200
    assert klien_db.post(f"{B}/admin/beasiswa/{b.id}/terbitkan", headers=admin).status_code == 409


def test_admin_dapat_menerbitkan_tanpa_tenggat_tertulis(klien_db, sesi):
    admin, mhs = _admin(klien_db, sesi), _akun(klien_db)
    b = _beasiswa(sesi, _sumber(sesi), "Beasiswa Tenggat Belum Diumumkan", status="menunggu_validasi")
    t = klien_db.post(f"{B}/admin/beasiswa/{b.id}/terbitkan", headers=admin)
    assert t.status_code == 200 and t.json()["data"]["tenggat"] is None
    d = klien_db.get(f"{B}/beasiswa/{b.id}", headers=mhs)
    assert d.status_code == 200 and d.json()["data"]["tenggat"] is None


def test_admin_menolak_dan_input_manual_dan_sumber(klien_db, sesi):
    admin = _admin(klien_db, sesi)
    _akun(klien_db)
    b = _beasiswa(sesi, _sumber(sesi), "Beasiswa Ditolak", status="menunggu_validasi")
    r = klien_db.post(f"{B}/admin/beasiswa/{b.id}/tolak", headers=admin, json={"alasan": "bukan beasiswa"})
    assert r.json()["data"]["status"] == "ditolak"
    manual = {
        "nama": f"Beasiswa Manual {uuid.uuid4().hex[:6]}",
        "tautan_resmi": "https://uji.example/manual",
        "tenggat": str(HARI + timedelta(days=30)),
        "persyaratan": [{"jenis": "ipk_minimum", "nilai_batas": {"nilai": 3.25}}],
        "berkas_wajib": ["Transkrip nilai"],
    }
    m = klien_db.post(f"{B}/admin/beasiswa", headers=admin, json=manual)
    assert m.status_code == 201 and m.json()["data"]["status"] == "menunggu_validasi"
    kembar = klien_db.post(f"{B}/admin/beasiswa", headers=admin, json=manual | {"nama": manual["nama"].upper()})
    assert kembar.status_code == 409 and "antrean" in kembar.json()["error"]["message"]
    nama = f"Sumber Baru {uuid.uuid4().hex[:6]}"
    s = klien_db.post(
        f"{B}/admin/sumber",
        headers=admin,
        json={"nama": nama, "url": f"https://baru.example/{uuid.uuid4().hex}", "jenis": "pantau_otomatis"},
    )
    assert s.status_code == 201
    u = klien_db.put(f"{B}/admin/sumber/{s.json()['data']['id']}", headers=admin, json={"aktif": False})
    assert u.json()["data"]["aktif"] is False
    assert any(x["nama"] == nama for x in klien_db.get(f"{B}/admin/sumber", headers=admin).json()["data"])
    lap = klien_db.get(f"{B}/admin/laporan", headers=admin).json()["data"]
    assert lap["beasiswa_per_status"]["ditolak"] >= 1 and lap["jumlah_mahasiswa"] >= 1


# ---------- rekomendasi ----------


def test_rekomendasi_per_kategori_dengan_alasan_dan_catatan(klien_db, sesi):
    h = _akun(klien_db)
    klien_db.put(
        f"{B}/me/profil",
        headers=h,
        json={
            "jenjang": "S1",
            "semester": 5,
            "ipk": "3.50",
            "jenis_kampus": "negeri",
            "program_studi": "Teknik Informatika",
            "minat": ["teknologi"],
        },
    )
    s = _sumber(sesi)
    ok = _beasiswa(
        sesi,
        s,
        "Beasiswa Teknologi Uji",
        HARI + timedelta(days=30),
        syarat=[("ipk_minimum", {"nilai": 3.0}), ("jenjang", {"nilai": ["S1"]})],
        manfaat="teknologi informatika",
    )
    hampir = _beasiswa(
        sesi, s, "Beasiswa Prestasi Uji", HARI + timedelta(days=30), syarat=[("ipk_minimum", {"nilai": 3.65})]
    )
    belum = _beasiswa(
        sesi, s, "Beasiswa Magister Uji", HARI + timedelta(days=30), syarat=[("jenjang", {"nilai": ["S2"]})], jenjang=["S2"]
    )
    data = klien_db.get(f"{B}/rekomendasi?urut=kecocokan", headers=h).json()["data"]
    kategori = {x["beasiswa"]["id"]: x for x in data}
    assert kategori[str(ok.id)]["kategori"] == "memenuhi" and kategori[str(ok.id)]["alasan"]
    assert kategori[str(hampir.id)]["kategori"] == "hampir_memenuhi"
    assert any("IPK kurang" in c for c in kategori[str(hampir.id)]["catatan_kekurangan"])
    assert kategori[str(belum.id)]["kategori"] == "belum_memenuhi"
    # Kalender memuat tenggat beasiswa yang direkomendasikan (memenuhi dan hampir), bukan yang belum memenuhi.
    kal = {
        x["ref_id"]: x
        for x in klien_db.get(f"{B}/me/kalender?dari={HARI}&sampai={HARI + timedelta(days=60)}", headers=h).json()["data"]
    }
    assert kal[str(ok.id)]["jenis"] == "rekomendasi" and kal[str(ok.id)]["kategori"] == "memenuhi"
    assert kal[str(hampir.id)]["kategori"] == "hampir_memenuhi"
    assert str(belum.id) not in kal
    urutan = [x["kategori"] for x in data]
    assert urutan == sorted(urutan, key=["memenuhi", "hampir_memenuhi", "belum_memenuhi"].index)
    # Urutan bawaan: urutan model di dalam kategori; kategori memenuhi tetap paling atas.
    awal = [x["kategori"] for x in klien_db.get(f"{B}/rekomendasi", headers=h).json()["data"]]
    assert awal == sorted(awal, key=["memenuhi", "hampir_memenuhi", "belum_memenuhi"].index)
    # urut=peluang: estimasi tertinggi dulu, yang belum punya estimasi di akhir.
    bawaan = klien_db.get(f"{B}/rekomendasi?urut=peluang", headers=h).json()["data"]
    pel = [x["estimasi_peluang"] if x["estimasi_peluang"] is not None else -1 for x in bawaan]
    assert pel == sorted(pel, reverse=True)
    # Filter peluang minimal
    ambang = max(pel)
    tersaring = klien_db.get(f"{B}/rekomendasi?min_peluang={ambang}", headers=h).json()["data"]
    assert tersaring and all((x["estimasi_peluang"] or 0) >= ambang for x in tersaring)
    assert all("skor" not in x for x in data)  # tidak ada persen peluang
    only = klien_db.get(f"{B}/rekomendasi?kategori=memenuhi", headers=h).json()["data"]
    assert only and all(x["kategori"] == "memenuhi" for x in only)
    ring = klien_db.get(f"{B}/rekomendasi/ringkasan", headers=h).json()["data"]
    assert ring["memenuhi"] >= 1 and ring["hampir_memenuhi"] >= 1 and ring["belum_memenuhi"] >= 1
    # profil berubah lalu hitung ulang: IPK naik, beasiswa prestasi kini memenuhi
    klien_db.put(f"{B}/me/profil", headers=h, json={"ipk": "3.80"})
    r = klien_db.post(f"{B}/rekomendasi/hitung-ulang", headers=h).json()["data"]
    assert {x["beasiswa"]["id"]: x["kategori"] for x in r}[str(hampir.id)] == "memenuhi"


def test_rekomendasi_dosen_memakai_profil_akademik(klien_db, sesi):
    r = klien_db.post(
        f"{B}/auth/register",
        json={
            "nama": "Dosen Uji",
            "email": f"dosen-{uuid.uuid4().hex[:8]}@example.ac.id",
            "kata_sandi": "kata-sandi-panjang",
            "peran": "dosen",
        },
    )
    assert r.status_code == 201, r.text
    h = kepala(r.json()["data"]["token_akses"])
    s = _sumber(sesi)
    doktor = _beasiswa(
        sesi,
        s,
        "Beasiswa Studi Doktor Dosen Uji",
        HARI + timedelta(days=45),
        syarat=[
            ("jenjang", {"nilai": ["S3"]}),
            ("usia_maksimum", {"nilai": 45}),
            ("lainnya", {"teks": "Dosen tetap dengan masa kerja minimal 2 tahun"}),
        ],
        jenjang=["S3"],
        manfaat="riset sistem rekomendasi dan kecerdasan buatan",
    )
    sarjana = _beasiswa(sesi, s, "Beasiswa Sarjana Uji", HARI + timedelta(days=45), syarat=[("jenjang", {"nilai": ["S1"]})])
    nomor = str(uuid.uuid4().int)[:10]
    profil = {
        "jenis_identitas": "nidn",
        "nomor_identitas": nomor,
        "pendidikan_terakhir": "S2",
        "bidang_ilmu": "Informatika",
        "minat_riset": ["sistem rekomendasi", "kecerdasan buatan"],
        "jenjang_target": "S3",
        "tanggal_lahir": "1990-05-17",
        "status_kepegawaian": "tetap_non_pns",
        "tahun_mulai_mengabdi": HARI.year - 6,
        "tujuan_studi": "keduanya",
    }
    r = klien_db.put(f"{B}/me/dosen", headers=h, json=profil)
    assert r.status_code == 200, r.text
    assert r.json()["data"]["status_kepegawaian"] == "tetap_non_pns"
    data = {x["beasiswa"]["id"]: x for x in klien_db.get(f"{B}/rekomendasi", headers=h).json()["data"]}
    assert data[str(doktor.id)]["kategori"] == "memenuhi"
    assert any("dosen" in a.lower() for a in data[str(doktor.id)]["alasan"])
    assert data[str(sarjana.id)]["kategori"] == "belum_memenuhi"
    # Status kepegawaian berubah: hasil dihitung ulang tanpa menekan tombol hitung ulang.
    r = klien_db.put(f"{B}/me/dosen", headers=h, json={**profil, "status_kepegawaian": "tidak_tetap"})
    assert r.status_code == 200, r.text
    data = {x["beasiswa"]["id"]: x for x in klien_db.get(f"{B}/rekomendasi", headers=h).json()["data"]}
    assert data[str(doktor.id)]["kategori"] == "belum_memenuhi"
    assert any("dosen tetap" in c.lower() for c in data[str(doktor.id)]["catatan_kekurangan"])


def test_rekomendasi_tidak_memuat_beasiswa_tertunda_atau_lewat(klien_db, sesi):
    h = _akun(klien_db)
    s = _sumber(sesi)
    tunda = _beasiswa(sesi, s, "Tertunda", HARI + timedelta(days=30), status="menunggu_validasi")
    lewat = _beasiswa(sesi, s, "Lewat", HARI - timedelta(days=2))
    ids = {x["beasiswa"]["id"] for x in klien_db.get(f"{B}/rekomendasi", headers=h).json()["data"]}
    assert str(tunda.id) not in ids and str(lewat.id) not in ids


# ---------- dokumen ----------


def test_unggah_cv_dibaca_dikoreksi_dan_diterapkan_ke_profil(klien_db, tmp_path):
    from app.core.config import get_settings
    from app.main import app

    app.dependency_overrides[get_settings] = lambda: Settings(**{**SETTINGS_UJI.model_dump(), "upload_dir": str(tmp_path)})
    h = _akun(klien_db)
    cv = "Nama: Uji\nIPK 3,80 dari 4,00\nSemester 5\nTOEFL ITP 520\nKetua BEM Fakultas Sains\n"
    r = klien_db.post(
        f"{B}/me/dokumen", headers=h, data={"jenis": "cv"}, files={"berkas": ("cv.txt", cv.encode(), "text/plain")}
    )
    assert r.status_code == 201, r.text
    d = r.json()["data"]
    assert (
        d["status_baca"] == "selesai"
        and d["hasil_baca"]["ipk"] == 3.8
        and d["hasil_baca"]["skor_bahasa"] == {"toefl": 520.0}
    )
    assert d["hasil_baca"]["semester"] == 5 and d["hasil_baca"]["pengalaman_organisasi"]
    # berkas asli tersimpan di server dan bisa dilihat kembali (web dan HP)
    assert d["ada_berkas"] is True
    asli = klien_db.get(f"{B}/me/dokumen/{d['id']}/berkas", headers=h)
    assert asli.status_code == 200 and asli.content == cv.encode()
    assert klien_db.get(f"{B}/me/dokumen/{d['id']}/berkas").status_code == 401
    kor = klien_db.put(
        f"{B}/me/dokumen/{d['id']}/hasil-baca", headers=h, json={"hasil_baca": {**d["hasil_baca"], "ipk": 3.7}}
    )
    assert kor.json()["data"]["hasil_baca"]["ipk"] == 3.7
    t = klien_db.post(f"{B}/me/dokumen/{d['id']}/terapkan-ke-profil", headers=h).json()["data"]
    assert set(t["kolom_terisi"]) == {"ipk", "semester", "skor_bahasa", "profil_lanjutan.organisasi"}
    assert klien_db.get(f"{B}/me", headers=h).json()["data"]["ipk"] == "3.70"
    assert len(klien_db.get(f"{B}/me/dokumen", headers=h).json()["data"]) == 1
    assert klien_db.delete(f"{B}/me/dokumen/{d['id']}", headers=h).status_code == 200
    assert not list(tmp_path.rglob("*.txt"))  # berkas ikut terhapus dari server
    assert klien_db.get(f"{B}/me/dokumen/{d['id']}", headers=h).status_code == 404
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI


def test_unggah_menolak_tipe_ukuran_dan_isolasi_pengguna(klien_db, tmp_path):
    from app.core.config import get_settings
    from app.main import app

    app.dependency_overrides[get_settings] = lambda: Settings(
        **{**SETTINGS_UJI.model_dump(), "upload_dir": str(tmp_path), "upload_maks_byte": 100}
    )
    a, b = _akun(klien_db, "a"), _akun(klien_db, "b")
    assert (
        klien_db.post(
            f"{B}/me/dokumen", headers=a, data={"jenis": "cv"}, files={"berkas": ("x.exe", b"MZ", "application/x")}
        ).status_code
        == 422
    )
    assert (
        klien_db.post(
            f"{B}/me/dokumen", headers=a, data={"jenis": "cv"}, files={"berkas": ("x.txt", b"a" * 200, "text/plain")}
        ).status_code
        == 422
    )
    ok = klien_db.post(
        f"{B}/me/dokumen", headers=a, data={"jenis": "cv"}, files={"berkas": ("x.txt", b"IPK 3,5", "text/plain")}
    ).json()["data"]
    assert klien_db.get(f"{B}/me/dokumen/{ok['id']}", headers=b).status_code == 404
    assert klien_db.get(f"{B}/me/dokumen", headers=b).json()["data"] == []
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI


# ---------- interaksi, checklist, kalender, notifikasi ----------


def test_urungkan_satu_kartu_yang_dilewati(klien_db, sesi):
    h, lain = _akun(klien_db), _akun(klien_db, "n")
    satu, dua = (_beasiswa(sesi, _sumber(sesi), f"Beasiswa Lewat {n}", HARI + timedelta(days=40)) for n in ("Satu", "Dua"))
    for kepala_, b in ((h, satu), (h, dua), (lain, satu)):
        assert klien_db.post(f"{B}/beasiswa/{b.id}/interaksi", headers=kepala_, json={"aksi": "lewati"}).status_code == 201
    assert klien_db.delete(f"{B}/beasiswa/{satu.id}/interaksi/lewati", headers=h).status_code == 200
    sisa = sesi.execute(
        select(Interaksi.pengguna_id, Interaksi.beasiswa_id).where(
            Interaksi.aksi == "lewati", Interaksi.beasiswa_id.in_([satu.id, dua.id])
        )
    ).all()
    # hanya kartu itu milik pengguna itu yang muncul lagi
    assert sorted(str(b) for _, b in sisa) == sorted([str(satu.id), str(dua.id)])
    assert len({p for p, _ in sisa}) == 2


def test_simpan_checklist_kalender_tugas_dan_notifikasi(klien_db, sesi):
    h = _akun(klien_db)
    b = _beasiswa(sesi, _sumber(sesi), "Beasiswa Simpan Uji", HARI + timedelta(days=5), berkas=["KTP", "Transkrip"])
    lain = _beasiswa(sesi, _sumber(sesi), "Beasiswa Jauh", HARI + timedelta(days=90), berkas=["Esai"])
    assert klien_db.post(f"{B}/beasiswa/{b.id}/interaksi", headers=h, json={"aksi": "rencana_daftar"}).status_code == 422
    assert klien_db.post(f"{B}/beasiswa/{b.id}/interaksi", headers=h, json={"aksi": "simpan"}).status_code == 201
    klien_db.post(f"{B}/beasiswa/{b.id}/interaksi", headers=h, json={"aksi": "simpan"})  # idempotent
    klien_db.post(
        f"{B}/beasiswa/{b.id}/interaksi", headers=h, json={"aksi": "rencana_daftar", "status_rencana": "akan_daftar"}
    )
    klien_db.post(f"{B}/beasiswa/{lain.id}/interaksi", headers=h, json={"aksi": "klik"})
    ter = klien_db.get(f"{B}/me/tersimpan", headers=h).json()["data"]
    assert [x["beasiswa"]["id"] for x in ter] == [str(b.id)] and ter[0]["status_rencana"] == "akan_daftar"
    cl = klien_db.get(f"{B}/me/checklist", headers=h).json()["data"]
    assert [x["nama_berkas"] for x in cl[0]["berkas"]] == ["KTP", "Transkrip"] and not any(
        x["selesai"] for x in cl[0]["berkas"]
    )
    ktp = cl[0]["berkas"][0]["id"]
    assert klien_db.put(f"{B}/me/checklist/{ktp}", headers=h, json={"selesai": True}).status_code == 200
    assert klien_db.get(f"{B}/me/checklist", headers=h).json()["data"][0]["berkas"][0]["selesai"] is True
    # berkas beasiswa yang tidak disimpan tidak dapat dicentang
    berkas_lain = sesi.query(BerkasWajib).filter_by(beasiswa_id=lain.id).one()
    assert klien_db.put(f"{B}/me/checklist/{berkas_lain.id}", headers=h, json={"selesai": True}).status_code == 404
    # tugas pribadi dan kalender
    t = klien_db.post(
        f"{B}/me/tugas", headers=h, json={"judul": "Minta surat rekomendasi", "tanggal": str(HARI + timedelta(days=2))}
    )
    assert t.status_code == 201
    kal = klien_db.get(f"{B}/me/kalender", headers=h).json()["data"]
    assert [a["jenis"] for a in kal] == ["tugas", "tenggat"]
    tid = t.json()["data"]["id"]
    assert klien_db.put(f"{B}/me/tugas/{tid}", headers=h, json={"selesai": True}).json()["data"]["selesai"] is True
    assert klien_db.get(f"{B}/me/kalender?dari={HARI}&sampai={HARI - timedelta(days=1)}", headers=h).status_code == 422
    # notifikasi tenggat muncul sekali, tidak ganda
    n1 = klien_db.get(f"{B}/notifikasi", headers=h).json()["data"]
    n2 = klien_db.get(f"{B}/notifikasi", headers=h).json()["data"]
    assert len(n1) == len(n2) == 1 and "5 hari lagi" in n1[0]["pesan"] and not n1[0]["dibaca"]
    assert klien_db.put(f"{B}/notifikasi/{n1[0]['id']}/baca", headers=h).status_code == 200
    assert klien_db.get(f"{B}/notifikasi", headers=h).json()["data"][0]["dibaca"] is True
    assert klien_db.put(f"{B}/notifikasi/baca-semua", headers=h).status_code == 200
    # batal simpan
    assert klien_db.delete(f"{B}/beasiswa/{b.id}/interaksi/simpan", headers=h).status_code == 200
    assert klien_db.get(f"{B}/me/tersimpan", headers=h).json()["data"] == []
    assert klien_db.delete(f"{B}/me/tugas/{tid}", headers=h).status_code == 200


def test_tugas_dan_notifikasi_milik_orang_lain_tidak_dapat_diakses(klien_db, sesi):
    a, b = _akun(klien_db, "a"), _akun(klien_db, "b")
    tid = klien_db.post(f"{B}/me/tugas", headers=a, json={"judul": "Rahasia", "tanggal": str(HARI)}).json()["data"]["id"]
    assert klien_db.put(f"{B}/me/tugas/{tid}", headers=b, json={"selesai": True}).status_code == 404
    assert klien_db.delete(f"{B}/me/tugas/{tid}", headers=b).status_code == 404


# ---------- chatbot ----------


def test_chat_memakai_data_basis_data_dan_menyimpan_riwayat(klien_db, sesi, monkeypatch):
    sesi.execute(update(Beasiswa).values(status="kedaluwarsa"))  # abaikan data nyata; hanya data uji yang dipakai
    sesi.flush()
    h = _akun(klien_db)
    b = _beasiswa(sesi, _sumber(sesi), "Beasiswa Tanoto Uji", HARI + timedelta(days=30), manfaat="Rp 1.000.000 per bulan")
    diterima = {}

    def palsu(settings, sistem, pesan, timeout=30.0):
        diterima["sistem"], diterima["pesan"] = sistem, pesan
        return "Beasiswa Tanoto Uji memiliki tenggat sesuai data."

    monkeypatch.setattr("app.services.llm.tanya", palsu)
    r = klien_db.post(f"{B}/chat", headers=h, json={"pesan": "Apa manfaat beasiswa Tanoto?"})
    assert r.status_code == 200, r.text
    d = r.json()["data"]
    assert "Tanoto" in d["jawaban"] and any(x["id"] == str(b.id) for x in d["rujukan"])
    assert "HANYA data" in diterima["sistem"] and "Rp 1.000.000 per bulan" in diterima["pesan"]
    assert len(klien_db.get(f"{B}/chat/riwayat", headers=h).json()["data"]) == 1
    assert klien_db.delete(f"{B}/chat/riwayat", headers=h).status_code == 200
    assert klien_db.get(f"{B}/chat/riwayat", headers=h).json()["data"] == []


def test_chat_layanan_ai_mati_memberi_pesan_jelas_dan_batas_panjang(klien_db):
    h = _akun(klien_db)
    assert klien_db.get(f"{B}/chat/status", headers=h).json()["data"]["tersedia"] is False
    r = klien_db.post(f"{B}/chat", headers=h, json={"pesan": "halo"})
    assert r.status_code == 503 and r.json()["error"]["code"] == "UPSTREAM_UNAVAILABLE"
    assert klien_db.post(f"{B}/chat", headers=h, json={"pesan": "x" * 2001}).status_code == 422
    assert klien_db.get(f"{B}/chat/riwayat", headers=h).json()["data"] == []


def test_chat_batas_harian(klien_db, monkeypatch):
    from app.core.config import get_settings
    from app.main import app

    app.dependency_overrides[get_settings] = lambda: Settings(**{**SETTINGS_UJI.model_dump(), "ai_batas_harian": 1})
    h = _akun(klien_db)
    monkeypatch.setattr("app.services.llm.tanya", lambda *a, **k: "ok")
    assert klien_db.post(f"{B}/chat", headers=h, json={"pesan": "satu"}).status_code == 200
    assert klien_db.post(f"{B}/chat", headers=h, json={"pesan": "dua"}).status_code == 429
    app.dependency_overrides[get_settings] = lambda: SETTINGS_UJI


def test_llm_tanya_mengalir_lalu_cara_biasa_bila_kosong(monkeypatch):
    from app.services import llm

    st = SETTINGS_UJI.model_copy(update={"ai_base_url": "https://ai.example", "ai_api_key": "uji", "ai_model": "model-uji"})
    monkeypatch.setattr(llm, "tanya_stream", lambda *a, **k: iter(["satu ", "dua"]))
    assert llm.tanya(st, "s", "p") == "satu dua"

    class Jawab:
        def raise_for_status(self): ...

        def json(self):
            return {"choices": [{"message": {"content": "utuh"}}]}

    monkeypatch.setattr(llm, "tanya_stream", lambda *a, **k: iter([]))
    monkeypatch.setattr(llm.httpx, "post", lambda *a, **k: Jawab())
    assert llm.tanya(st, "s", "p") == "utuh"


def test_llm_tanya_tanpa_konfigurasi_melempar_galat():
    from app.services import llm

    with pytest.raises(UpstreamUnavailable):
        llm.tanya(SETTINGS_UJI, "s", "p")


def test_sinkron_paket_beasiswa_untuk_mode_luring(klien_db, sesi):
    h = _akun(klien_db)
    s = _sumber(sesi)
    b = _beasiswa(sesi, s, "Beasiswa Paket Luring", HARI + timedelta(days=30), syarat=[("ipk_minimum", {"nilai": 3.0})])
    tunda = _beasiswa(sesi, s, "Tidak Terbit", HARI + timedelta(days=30), status="menunggu_validasi")
    assert klien_db.get(f"{B}/beasiswa/sinkron").status_code == 401
    r = klien_db.get(f"{B}/beasiswa/sinkron", headers=h)
    paket = {x["id"]: x for x in r.json()["data"]}
    etag = r.headers["etag"]
    for tanda in (etag, f"W/{etag}"):  # tidak berubah: tanpa unduhan ulang
        sama = klien_db.get(f"{B}/beasiswa/sinkron", headers={**h, "If-None-Match": tanda})
        assert sama.status_code == 304 and not sama.content
    assert klien_db.get(f"{B}/beasiswa/sinkron", headers={**h, "If-None-Match": '"lama"'}).status_code == 200
    assert str(tunda.id) not in paket
    item = paket[str(b.id)]
    jenis = [j for j, _ in item["syarat"]]
    assert "ipk_minimum" in jenis and "jenjang" in jenis  # jenjang beasiswa ikut menjadi syarat efektif
    assert item["luar_negeri"] is False and item["tautan_resmi"].startswith("https://uji.example/")


def test_chat_stream_mengirim_potongan_lalu_menyimpan_riwayat(klien_db, sesi, monkeypatch):
    h = _akun(klien_db)
    s = _sumber(sesi)
    _beasiswa(sesi, s, "Beasiswa Aliran Uji", HARI + timedelta(days=20))
    monkeypatch.setattr("app.services.llm.tersedia", lambda *_: True)
    monkeypatch.setattr("app.services.llm.tanya_stream", lambda *a, **k: iter(["Halo ", "dari ", "**AI**"]))
    r = klien_db.post(f"{B}/chat/stream", headers=h, json={"pesan": "info Aliran Uji"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
    isi = r.text
    assert isi.count("event: token") == 3 and "event: selesai" in isi and "**AI**" in isi
    riwayat = klien_db.get(f"{B}/chat/riwayat", headers=h).json()["data"]
    assert riwayat[-1]["jawaban"] == "Halo dari **AI**"
    assert klien_db.post(f"{B}/chat/stream", json={"pesan": "x"}).status_code == 401


def test_chat_stream_galat_layanan_tidak_menyimpan(klien_db, monkeypatch):
    from app.core.errors import UpstreamUnavailable

    h = _akun(klien_db)

    def rusak(*a, **k):
        raise UpstreamUnavailable("Layanan AI sedang tidak tersedia, coba lagi nanti")
        yield  # pragma: no cover

    monkeypatch.setattr("app.services.llm.tanya_stream", rusak)
    r = klien_db.post(f"{B}/chat/stream", headers=h, json={"pesan": "halo"})
    assert "event: galat" in r.text and "event: selesai" not in r.text
    assert klien_db.get(f"{B}/chat/riwayat", headers=h).json()["data"] == []
