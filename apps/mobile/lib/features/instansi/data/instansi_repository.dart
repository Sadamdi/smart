import 'package:dio/dio.dart';

import '../../../core/api_client.dart';
import '../../../core/simpan_berkas.dart';
import '../domain/instansi.dart';

class InstansiRepository {
  InstansiRepository(this._api);

  final ApiClient _api;

  Future<PengajuanSaya?> pengajuanSaya() async {
    final r = await _api.get('/instansi/pengajuan/saya');
    final d = r.data;
    return d is Map<String, dynamic> ? PengajuanSaya.fromJson(d) : null;
  }

  Future<PengajuanSaya> ajukan(Map<String, dynamic> muatan) async {
    final r = await _api.post('/instansi/pengajuan', body: muatan);
    return PengajuanSaya.fromJson(r.data as Map<String, dynamic>);
  }

  Future<RingkasanInstansi> ringkasan() async {
    final r = await _api.get('/instansi/ringkasan');
    return RingkasanInstansi.fromJson(r.data as Map<String, dynamic>);
  }

  Future<HalamanDosen> dosen({
    String? cari,
    int halaman = 1,
    int perHalaman = 25,
  }) async {
    final r = await _api.get(
      '/instansi/dosen',
      query: {'cari': cari, 'halaman': halaman, 'per_halaman': perHalaman},
    );
    return HalamanDosen.fromJson(r.data as Map<String, dynamic>);
  }

  /// Menambah dosen, atau memperbarui bila [id] diisi.
  Future<void> simpanDosen(Map<String, dynamic> isi, {String? id}) => id == null
      ? _api.post('/instansi/dosen', body: isi)
      : _api.put('/instansi/dosen/$id', body: isi);

  /// Templat dari server, jadi kolomnya selalu sama dengan yang diperiksa saat diunggah.
  Future<bool> simpanTemplat(String bentuk) => unduhLaluSimpan(
    _api,
    '/instansi/dosen/templat?bentuk=$bentuk',
    'templat-data-dosen.$bentuk',
  );

  Future<bool> simpanSemuaDosen() =>
      unduhLaluSimpan(_api, '/instansi/dosen/ekspor', 'data-dosen.xlsx');

  Future<void> hapusDosen(String id) => _api.delete('/instansi/dosen/$id');

  /// Tanpa [simpan] server hanya memeriksa dan mengembalikan pratinjau; dengan [simpan] semua baris disimpan
  /// sekaligus, atau tidak sama sekali bila ada baris yang bermasalah.
  Future<HasilUnggah> unggah(
    String nama,
    List<int> isi, {
    bool simpan = false,
  }) async {
    final form = FormData.fromMap({
      'berkas': MultipartFile.fromBytes(isi, filename: nama),
    });
    final r = await _api.post(
      '/instansi/dosen/unggah',
      body: form,
      query: {'simpan': simpan},
    );
    return HasilUnggah.fromJson(r.data as Map<String, dynamic>);
  }
}
