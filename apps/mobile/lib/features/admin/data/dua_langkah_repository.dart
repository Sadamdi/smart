import '../../../core/api_client.dart';
import '../../../core/token_storage.dart';

class StatusDuaLangkah {
  const StatusDuaLangkah({
    required this.wajib,
    required this.aktif,
    required this.terverifikasi,
  });

  final bool wajib;
  final bool aktif;
  final bool terverifikasi;

  factory StatusDuaLangkah.fromJson(Map<String, dynamic> j) => StatusDuaLangkah(
    wajib: (j['wajib'] ?? false) as bool,
    aktif: (j['aktif'] ?? false) as bool,
    terverifikasi: (j['terverifikasi'] ?? false) as bool,
  );
}

/// Verifikasi dua langkah (TOTP) untuk admin sistem. Token baru dari server langsung disimpan.
class DuaLangkahRepository {
  DuaLangkahRepository(this._api, this._storage);

  final ApiClient _api;
  final TokenStorage _storage;

  Future<StatusDuaLangkah> status() async {
    final r = await _api.get('/auth/dua-langkah/status');
    return StatusDuaLangkah.fromJson(r.data as Map<String, dynamic>);
  }

  /// Membuat rahasia baru; mengembalikan rahasia dan alamat otpauth.
  Future<({String rahasia, String uri})> mulai() async {
    final r = await _api.post('/auth/dua-langkah/mulai');
    final d = r.data as Map<String, dynamic>;
    return (rahasia: d['rahasia'] as String, uri: d['uri'] as String);
  }

  Future<void> aktifkan(String kode) =>
      _simpanToken('/auth/dua-langkah/aktifkan', kode);

  Future<void> verifikasi(String kode) =>
      _simpanToken('/auth/dua-langkah/verifikasi', kode);

  Future<void> _simpanToken(String jalur, String kode) async {
    final r = await _api.post(jalur, body: {'kode': bersihkanKode(kode)});
    final d = r.data as Map<String, dynamic>;
    await _storage.simpan(
      PasanganToken(
        akses: d['token_akses'] as String,
        penyegar: d['token_penyegar'] as String,
      ),
    );
  }
}

/// Membuang spasi dan tanda hubung dari kode yang diketik.
String bersihkanKode(String kode) => kode.replaceAll(RegExp(r'[\s-]'), '');

/// Kode sah bila tepat 6 digit setelah dibersihkan.
bool kodeSah(String kode) => RegExp(r'^\d{6}$').hasMatch(bersihkanKode(kode));

/// Rahasia ditampilkan per empat huruf agar mudah disalin.
String kelompokkanRahasia(String rahasia) {
  final b = StringBuffer();
  for (var i = 0; i < rahasia.length; i++) {
    if (i > 0 && i % 4 == 0) b.write(' ');
    b.write(rahasia[i]);
  }
  return b.toString();
}
