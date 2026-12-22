from app.models import Pengguna
from app.rekomendasi.wilayah import NEGARA_ASAL
from app.repositories.dosen import ProfilDosenRepo
from app.repositories.pengguna import PenggunaRepo
from app.schemas.dosen import ProfilDosenOut
from app.schemas.pengguna import PenggunaOut, PreferensiNotifikasiIn, ProfilIn


def ubah_profil(repo: PenggunaRepo, pengguna: Pengguna, data: ProfilIn) -> Pengguna:
    """Mengubah hanya kolom yang dikirim. Vektor profil dihitung ulang oleh mesin rekomendasi (F5)."""
    for kolom, nilai in data.model_dump(exclude_unset=True).items():
        setattr(pengguna, kolom, nilai)
    # provinsi hanya berlaku untuk domisili di Indonesia; pindah negara mengosongkannya
    if pengguna.negara_domisili and pengguna.negara_domisili != NEGARA_ASAL:
        pengguna.provinsi_domisili = None
    return repo.simpan(pengguna)


def ubah_preferensi(repo: PenggunaRepo, pengguna: Pengguna, data: PreferensiNotifikasiIn) -> Pengguna:
    pengguna.preferensi_notifikasi = {"email": data.email, "push": data.push}
    return repo.simpan(pengguna)


def ekspor(pengguna: Pengguna, repo_dosen: ProfilDosenRepo) -> dict:
    """Ekspor data milik pengguna (privasi). Dosen juga menerima profil akademiknya. Tabel lain ditambahkan saat modulnya
    ada."""
    hasil = {"profil": PenggunaOut.model_validate(pengguna).model_dump(mode="json")}
    if pengguna.peran == "dosen":
        dosen = repo_dosen.milik(pengguna.id)
        hasil["profil_dosen"] = None if dosen is None else ProfilDosenOut.model_validate(dosen).model_dump(mode="json")
    return hasil
