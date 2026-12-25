import '../../../core/api_client.dart';
import '../domain/beasiswa.dart';

class BeasiswaRepository {
  BeasiswaRepository(this._api);

  final ApiClient _api;

  Future<HalamanBeasiswa> daftar({
    String? q,
    String? jenjang,
    String? wilayah,
    String? negara,
    String? provinsi,
    String? kursor,
    int batas = 10,
  }) async {
    final r = await _api.get(
      '/beasiswa',
      query: {
        'q': q,
        'jenjang': jenjang,
        'wilayah': wilayah,
        'negara': negara,
        'provinsi': provinsi,
        'kursor': kursor,
        'batas': batas,
      },
    );
    return HalamanBeasiswa([
      for (final x in r.data as List)
        BeasiswaRingkas.fromJson(x as Map<String, dynamic>),
    ], r.meta?['kursor_berikut'] as String?);
  }

  Future<List<NegaraTujuan>> negara() async {
    final r = await _api.get('/beasiswa/negara');
    return [
      for (final x in r.data as List)
        NegaraTujuan.fromJson(x as Map<String, dynamic>),
    ];
  }

  /// Provinsi kantor penyelenggara beasiswa dalam negeri beserta jumlahnya.
  Future<List<NegaraTujuan>> provinsi() async {
    final r = await _api.get('/beasiswa/provinsi');
    return [
      for (final x in r.data as List)
        NegaraTujuan(
          (x as Map<String, dynamic>)['provinsi'] as String,
          (x['jumlah'] as num).toInt(),
          luarNegeri: false,
        ),
    ];
  }

  Future<BeasiswaDetail> detail(String id) async {
    final r = await _api.get('/beasiswa/$id');
    return BeasiswaDetail.fromJson(r.data as Map<String, dynamic>);
  }

  Future<void> catatKlik(String id) =>
      _api.post('/beasiswa/$id/interaksi', body: {'aksi': 'klik'});

  Future<void> simpan(String id) =>
      _api.post('/beasiswa/$id/interaksi', body: {'aksi': 'simpan'});

  Future<void> hapusSimpan(String id) =>
      _api.delete('/beasiswa/$id/interaksi/simpan');

  Future<void> rencanaDaftar(String id, String status) => _api.post(
    '/beasiswa/$id/interaksi',
    body: {'aksi': 'rencana_daftar', 'status_rencana': status},
  );

  Future<Set<String>> idTersimpan() async {
    final r = await _api.get('/me/tersimpan');
    return {
      for (final x in r.data as List)
        ((x as Map<String, dynamic>)['beasiswa'] as Map<String, dynamic>)['id']
            as String,
    };
  }

  /// Status rencana daftar per beasiswa tersimpan.
  Future<Map<String, String>> rencanaTersimpan() async {
    final r = await _api.get('/me/tersimpan');
    return {
      for (final x in r.data as List)
        if ((x as Map<String, dynamic>)['status_rencana'] case final String s)
          (x['beasiswa'] as Map<String, dynamic>)['id'] as String: s,
    };
  }

  /// Beasiswa yang disimpan pengguna, sesuai urutan dari server.
  Future<List<BeasiswaRingkas>> daftarTersimpan() async {
    final r = await _api.get('/me/tersimpan');
    return [
      for (final x in r.data as List)
        BeasiswaRingkas.fromJson(
          (x as Map<String, dynamic>)['beasiswa'] as Map<String, dynamic>,
        ),
    ];
  }
}
