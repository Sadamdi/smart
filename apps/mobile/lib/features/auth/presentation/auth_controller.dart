import 'package:get/get.dart';

import '../../../core/api_client.dart';
import '../../../core/dependensi.dart';
import '../../../core/lokal/mesin_lokal.dart';
import '../../chat/data/chat_repository.dart';
import '../data/auth_repository.dart';
import '../domain/kode_akses.dart';
import '../domain/pengguna.dart';
import '../domain/verifikasi.dart';

enum StatusAuth { memeriksa, keluar, masuk }

class AuthState {
  const AuthState(this.status, [this.pengguna]);

  final StatusAuth status;
  final Pengguna? pengguna;
}

/// Status masuk dan data pengguna. Router mengikuti [state]; layar membaca [pengguna] di dalam Obx.
class AuthController extends GetxController {
  final state = const AuthState(StatusAuth.memeriksa).obs;

  /// Penanda proses kirim dan pesan galat untuk formulir masuk dan daftar.
  final mengirim = false.obs;
  final galatForm = RxnString();

  AuthRepository get _repo => Get.find<AuthRepository>();

  Pengguna? get pengguna => state.value.pengguna;
  StatusAuth get status => state.value.status;

  @override
  void onInit() {
    super.onInit();
    Future.microtask(_mulai);
  }

  Future<void> _mulai() async {
    if (!await _repo.adaToken()) {
      state.value = const AuthState(StatusAuth.keluar);
      return;
    }
    // Tanpa jaringan, akun dibaca dari data di ponsel, jadi datanya harus sudah selesai dimuat.
    await Get.find<MesinLokal>().pemuatan;
    try {
      state.value = AuthState(StatusAuth.masuk, await _repo.saya());
    } on ApiException {
      // Token tidak valid atau server tidak terjangkau: minta masuk lagi.
      state.value = const AuthState(StatusAuth.keluar);
    }
  }

  /// Menjalankan [aksi] formulir dengan penanda kirim dan pesan galat.
  Future<void> _kirim(Future<Pengguna> Function() aksi) async {
    final p = await _coba(aksi);
    if (p != null) state.value = AuthState(StatusAuth.masuk, p);
  }

  /// Hasil [aksi], atau null dengan pesan di [galatForm] bila gagal.
  Future<T?> _coba<T extends Object>(Future<T> Function() aksi) async {
    mengirim.value = true;
    galatForm.value = null;
    try {
      return await aksi();
    } catch (e) {
      galatForm.value = pesanGalat(e);
      return null;
    } finally {
      mengirim.value = false;
    }
  }

  /// Null bila gagal; selain itu, apakah kodenya dikirim otomatis.
  Future<bool?> mintaAturUlang(String email) =>
      _coba(() => _repo.mintaAturUlang(email));

  /// Kode panjang untuk [aturUlangSandi], atau null bila kode 6 angkanya salah.
  Future<String?> tukarKodeSandi(String email, String kode) =>
      _coba(() => _repo.tukarKodeSandi(email, kode));

  /// Berhasil berarti langsung masuk.
  Future<void> aturUlangSandi(String kode, String sandi) =>
      _kirim(() => _repo.aturUlangSandi(kode, sandi));

  Future<IsiKode?> periksaKode(String kode) =>
      _coba(() => _repo.periksaKode(kode));

  /// Memakai kode sesuai jenisnya. Berhasil berarti langsung masuk.
  Future<void> pakaiKode(
    String kode,
    IsiKode isi, {
    required String nama,
    required String sandi,
  }) => _kirim(
    () => !isi.undangan
        ? _repo.aturUlangSandi(kode, sandi)
        : isi.sudahPunyaAkun
        ? _repo.terimaUndanganLama(kode, isi.email, sandi)
        : _repo.terimaUndanganBaru(kode, nama, sandi),
  );

  Future<void> masuk(String email, String sandi) =>
      _kirim(() => _repo.masuk(email, sandi));

  Future<void> daftar(
    String nama,
    String email,
    String sandi, {
    String peran = 'mahasiswa',
  }) => _kirim(() async {
    final p = await _repo.daftar(nama, email, sandi, peran: peran);
    // Verifikasi hanya disarankan. Bila kodenya gagal dikirim, pendaftar langsung masuk dan diingatkan di Beranda.
    try {
      final v = await _repo.mintaVerifikasi(
        const MintaVerifikasi(TujuanVerifikasi.emailAkun),
      );
      if (v.perlu) verifikasiAwal = v;
    } on Object {
      verifikasiAwal = null;
    }
    return p;
  });

  /// Kode yang dikirim saat mendaftar. Selama terisi, router menampilkan ajakan verifikasi.
  PermintaanVerifikasi? verifikasiAwal;

  void lewatiVerifikasi() {
    verifikasiAwal = null;
    state.refresh();
  }

  /// Membersihkan pesan galat saat berpindah antara layar masuk dan daftar.
  void bersihkanForm() {
    galatForm.value = null;
    mengirim.value = false;
  }

  /// Isian mulai diperbaiki: pesan galat lama tidak lagi berlaku.
  void bersihkanGalat() => galatForm.value = null;

  Future<void> ubahProfil(ProfilMasukan m) async {
    final p = await _repo.ubahProfil(m);
    state.value = AuthState(StatusAuth.masuk, p);
  }

  Future<void> ubahPreferensi({required bool email, required bool push}) async {
    final p = await _repo.ubahPreferensi(email: email, push: push);
    state.value = AuthState(StatusAuth.masuk, p);
  }

  Future<void> gantiSandi(String baru, BuktiVerifikasi bukti) async =>
      perbaruiPengguna(await _repo.gantiSandi(baru, bukti));

  Future<void> gantiEmail(String email, BuktiVerifikasi bukti) async =>
      perbaruiPengguna(await _repo.gantiEmail(email, bukti));

  Future<void> verifikasiEmail(BuktiVerifikasi bukti) async {
    final p = await _repo.verifikasiEmail(bukti);
    verifikasiAwal = null;
    perbaruiPengguna(p);
  }

  Future<void> hapusAkun(BuktiVerifikasi bukti) => _repo.hapusAkun(bukti);

  void perbaruiPengguna(Pengguna p) =>
      state.value = AuthState(StatusAuth.masuk, p);

  /// Membaca ulang akun dari server, misalnya setelah peran berubah karena pengajuan disetujui.
  Future<void> muatUlangPengguna() async {
    state.value = AuthState(StatusAuth.masuk, await _repo.saya());
  }

  /// Menyalin perubahan yang masih tertunda (profil, chat buatan ponsel) ke server sebelum data lokal dihapus.
  /// Gagal atau lewat 10 detik (tanpa jaringan): keluar tetap berjalan.
  Future<void> _sinkronSebelumKeluar() async {
    try {
      await Future.wait([
        if (Get.isRegistered<ChatRepository>())
          Get.find<ChatRepository>().sinkronkan(),
        if (Get.isRegistered<ApiClient>()) Get.find<ApiClient>().sinkronkan(),
      ]).timeout(const Duration(seconds: 10));
    } on Object {
      // tanpa jaringan: lanjut keluar
    }
  }

  Future<void> keluar() async {
    await _sinkronSebelumKeluar();
    await _repo.keluar();
    state.value = const AuthState(StatusAuth.keluar);
    bersihkanDataSesi();
  }

  /// Akun sudah dihapus di server: buang token dan data ponsel tanpa mengirim apa pun lagi.
  Future<void> akunDihapus() async {
    await _repo.lupakanToken();
    sesiBerakhir();
  }

  /// Dipanggil klien API ketika penyegaran token gagal.
  void sesiBerakhir() {
    if (status != StatusAuth.keluar) {
      state.value = const AuthState(StatusAuth.keluar);
      bersihkanDataSesi();
    }
  }
}
