import '../../../core/api_client.dart';
import '../domain/profil_dosen.dart';

class DosenRepository {
  DosenRepository(this._api);

  final ApiClient _api;

  /// Profil akademik dosen, atau null bila belum diisi.
  Future<ProfilDosen?> ambil() async {
    final r = await _api.get('/me/dosen');
    final d = r.data;
    return d is Map<String, dynamic> ? ProfilDosen.fromJson(d) : null;
  }

  Future<ProfilDosen> simpan(ProfilDosen p) async {
    final r = await _api.put('/me/dosen', body: p.toJson());
    return ProfilDosen.fromJson(r.data as Map<String, dynamic>);
  }

  /// Mengambil ringkasan publikasi dari OpenAlex lewat ORCID atau ID OpenAlex.
  Future<ProfilDosen> ambilPublikasi() async {
    final r = await _api.post('/me/dosen/publikasi');
    return ProfilDosen.fromJson(r.data as Map<String, dynamic>);
  }
}
