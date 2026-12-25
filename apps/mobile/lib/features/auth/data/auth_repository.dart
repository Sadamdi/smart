import '../../../core/api_client.dart';
import '../../../core/token_storage.dart';
import '../domain/kode_akses.dart';
import '../domain/pengguna.dart';
import '../domain/verifikasi.dart';

class AuthRepository {
  AuthRepository(this._api, this._storage);

  final ApiClient _api;
  final TokenStorage _storage;

  Future<bool> adaToken() async => (await _storage.baca()) != null;

  Future<Pengguna> masuk(String email, String kataSandi) async {
    final r = await _api.post(
      '/auth/login',
      body: {'email': email, 'kata_sandi': kataSandi},
    );
    return _simpanSesi(r.data as Map<String, dynamic>);
  }

  Future<Pengguna> daftar(
    String nama,
    String email,
    String kataSandi, {
    String peran = 'mahasiswa',
  }) async {
    final r = await _api.post(
      '/auth/register',
      body: {
        'nama': nama,
        'email': email,
        'kata_sandi': kataSandi,
        'peran': peran,
      },
    );
    return _simpanSesi(r.data as Map<String, dynamic>);
  }

  /// True bila kodenya dikirim otomatis, false bila admin yang mengirim.
  Future<bool> mintaAturUlang(String email) async {
    final r = await _api.post('/auth/lupa-sandi', body: {'email': email});
    return (r.data as Map?)?['otomatis'] == true;
  }

  Future<IsiKode> periksaKode(String kode) async {
    final r = await _api.post('/auth/kode/periksa', body: {'kode': kode});
    return IsiKode.fromJson(r.data as Map<String, dynamic>);
  }

  /// Kode panjang dari tautan sudah menunjuk akunnya; kode 6 angka perlu disertai [email].
  /// Kode 6 angka ditukar kode panjang untuk mengisi kata sandi baru. Kode dan tautan di emailnya langsung mati.
  Future<String> tukarKodeSandi(String email, String kode) async =>
      ((await _api.post(
                '/auth/lupa-sandi/kode',
                body: {'email': email, 'kode': kode},
              )).data
              as Map)['kode']
          as String;

  Future<Pengguna> aturUlangSandi(String kode, String kataSandi) async {
    final r = await _api.post(
      '/auth/atur-ulang-sandi',
      body: {'kode': kode, 'kata_sandi_baru': kataSandi},
    );
    return _simpanSesi(r.data as Map<String, dynamic>);
  }

  Future<Pengguna> terimaUndanganBaru(
    String kode,
    String nama,
    String kataSandi,
  ) async {
    final r = await _api.post(
      '/auth/undangan/daftar',
      body: {'kode': kode, 'nama': nama, 'kata_sandi': kataSandi},
    );
    return _simpanSesi(r.data as Map<String, dynamic>);
  }

  /// Undangan untuk email yang sudah punya akun: pemiliknya membuktikan diri dengan kata sandinya.
  Future<Pengguna> terimaUndanganLama(
    String kode,
    String email,
    String kataSandi,
  ) async {
    await masuk(email, kataSandi);
    try {
      await _api.post('/auth/undangan/terima', body: {'kode': kode});
      return await saya();
    } on Object {
      await _storage.hapus(); // jangan tertinggal setengah masuk
      rethrow;
    }
  }

  Future<Pengguna> _simpanSesi(Map<String, dynamic> d) async {
    await _storage.simpan(
      PasanganToken(
        akses: d['token_akses'] as String,
        penyegar: d['token_penyegar'] as String,
      ),
    );
    // Login hanya mengembalikan token; pendaftaran mengembalikan token beserta pengguna.
    final p = d['pengguna'];
    if (p is Map<String, dynamic>) return Pengguna.fromJson(p);
    return saya();
  }

  /// Server mencabut semua sesi lama dan memberi token baru untuk perangkat ini.
  Future<Pengguna> gantiSandi(String baru, BuktiVerifikasi bukti) async =>
      _simpanSesi(
        (await _api.post(
              '/auth/ganti-kata-sandi',
              body: {'kata_sandi_baru': baru, ...bukti.toJson()},
            )).data
            as Map<String, dynamic>,
      );

  Future<Pengguna> gantiEmail(String email, BuktiVerifikasi bukti) async =>
      _simpanSesi(
        (await _api.post(
              '/auth/ganti-email',
              body: {'email_baru': email, ...bukti.toJson()},
            )).data
            as Map<String, dynamic>,
      );

  /// Meminta kode dan tautan verifikasi ke email.
  Future<PermintaanVerifikasi> mintaVerifikasi(MintaVerifikasi m) async =>
      PermintaanVerifikasi.fromJson(
        (await _api.post('/auth/verifikasi', body: m.toJson())).data
            as Map<String, dynamic>,
      );

  /// Kode benar membuka formulir perubahannya. Sesudah ini kode dan tautannya tidak berlaku lagi.
  Future<void> konfirmasiKode(String id, String kode) =>
      _api.post('/auth/verifikasi/$id/kode', body: {'kode': kode});

  Future<String> keadaanVerifikasi(String id) async =>
      ((await _api.get('/auth/verifikasi/$id')).data as Map)['status']
          as String;

  Future<Pengguna> verifikasiEmail(BuktiVerifikasi bukti) async {
    try {
      final r = await _api.post('/auth/verifikasi-email', body: bukti.toJson());
      return Pengguna.fromJson(r.data as Map<String, dynamic>);
    } on ApiException {
      // Tautan di email menyelesaikannya sendiri, jadi permintaan ini bisa datang terlambat.
      final p = await saya();
      if (p.emailTerverifikasi) return p;
      rethrow;
    }
  }

  Future<void> hapusAkun(BuktiVerifikasi bukti) =>
      _api.post('/me/hapus', body: bukti.toJson());

  Future<Pengguna> saya() async {
    final r = await _api.get('/me');
    return Pengguna.fromJson(r.data as Map<String, dynamic>);
  }

  Future<Pengguna> ubahProfil(ProfilMasukan m) async {
    final r = await _api.put('/me/profil', body: m.toJson());
    return Pengguna.fromJson(r.data as Map<String, dynamic>);
  }

  /// Daftar negara dan provinsi untuk pilihan domisili (tanpa autentikasi, data tetap).
  Future<ReferensiWilayah> wilayah() async {
    final r = await _api.get('/referensi/wilayah');
    return ReferensiWilayah.fromJson(r.data as Map<String, dynamic>);
  }

  Future<Pengguna> ubahPreferensi({
    required bool email,
    required bool push,
  }) async {
    final r = await _api.put(
      '/me/preferensi-notifikasi',
      body: {'email': email, 'push': push},
    );
    return Pengguna.fromJson(r.data as Map<String, dynamic>);
  }

  Future<void> lupakanToken() => _storage.hapus();

  Future<void> keluar() async {
    try {
      await _api.post('/auth/logout');
    } on ApiException {
      // Token dihapus di perangkat walau server tidak terjangkau.
    }
    await _storage.hapus();
  }
}
