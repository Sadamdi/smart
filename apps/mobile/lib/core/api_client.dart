import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dio/dio.dart';

import 'cache_lokal.dart';
import 'lokal/mesin_lokal.dart';
import 'terowongan.dart';
import 'token_storage.dart';

/// Galat dari server dengan bentuk baku { success: false, error: { code, message } }.
class ApiException implements Exception {
  ApiException(this.code, this.message, this.status);

  final String code;
  final String message;
  final int status;

  bool get galatJaringan => code == 'NETWORK';

  @override
  String toString() => 'ApiException($code, $status): $message';
}

/// Alamat API diberikan lewat --dart-define=API_BASE_URL=...
const apiBaseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue:
      'http://10.0.2.2:8000/api/v1', // alamat host dari emulator Android
);

/// Membaca isi `data` dari respons baku, atau melempar [ApiException].
T ambilData<T>(Map<String, dynamic>? body, int status) {
  if (body != null && body['success'] == true) {
    return body['data'] as T;
  }
  final error = body?['error'];
  if (error is Map<String, dynamic>) {
    throw ApiException(
      (error['code'] ?? 'INTERNAL') as String,
      (error['message'] ?? 'Terjadi kesalahan pada server.') as String,
      status,
    );
  }
  throw ApiException('INTERNAL', 'Terjadi kesalahan pada server.', status);
}

Dio buatDio({String? baseUrl}) {
  return Dio(
    BaseOptions(
      baseUrl: baseUrl ?? apiBaseUrl,
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 20),
      validateStatus: (_) => true,
    ),
  );
}

ApiException _putus() => ApiException(
  'NETWORK',
  'Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.',
  0,
);

/// Jawaban perantara jaringan ketika server SMART sendiri tidak terjangkau; bukan jawaban aplikasi.
bool _serverTakTerjangkau(int? status, Object? badan) =>
    status != null &&
    (status == 502 ||
        status == 503 ||
        status == 504 ||
        (status >= 520 && status <= 530)) &&
    !(badan is Map && badan['error'] is Map);

/// Hasil respons baku: isi `data` dan `meta` (mis. kursor paginasi).
class Respons {
  const Respons(this.data, this.meta, {this.status = 200, this.etag});

  final int status;
  final String? etag;

  final dynamic data;
  final Map<String, dynamic>? meta;
}

/// Klien API: menyisipkan token akses, menyegarkan token otomatis satu kali
/// ketika menerima 401, dan menerjemahkan galat jaringan menjadi [ApiException].
class ApiClient {
  ApiClient({
    required this.dio,
    required this.storage,
    this.onSesiBerakhir,
    this.cache,
    this.lokal,
    this.terowongan,
  });

  /// Terowongan terenkripsi di atas TLS; null bila tidak dipakai (tes) dan mati sendiri bila server belum mendukung.
  final Terowongan? terowongan;

  /// Cache data terakhir untuk mode luring (baca saja); null bila tidak dipakai.
  final CacheLokal? cache;

  /// Mesin luring (hitung dan simpan di perangkat); null bila tidak dipakai.
  final MesinLokal? lokal;

  final Dio dio;
  final TokenStorage storage;

  /// Dipanggil bila penyegaran gagal; aplikasi kembali ke layar masuk.
  void Function()? onSesiBerakhir;

  Future<bool>? _sedangMenyegarkan;

  static const _jalurAuth = ['/auth/login', '/auth/register', '/auth/refresh'];

  Future<Respons> get(String jalur, {Map<String, dynamic>? query}) async {
    final l = lokal;
    if (l != null && l.aktif.value) {
      final r = l.layaniGet(jalur, query);
      if (r != null) return _denganRincian(jalur, query, r);
      // Mode luring aktif: tidak menghubungi server SMART. Pakai salinan terakhir bila ada.
      final kunci = '$jalur?${jsonEncode(query ?? const {})}';
      final salinan = await cache?.baca(kunci);
      if (salinan != null && !_jalurAuth.contains(jalur)) {
        final meta = salinan['meta'];
        return Respons(
          salinan['data'],
          meta is Map<String, dynamic> ? meta : null,
        );
      }
      throw ApiException(
        'LURING',
        'Mode luring aktif. Data ini belum tersedia di ponsel; matikan mode luring untuk memuatnya.',
        0,
      );
    }
    try {
      return await _getJaringan(jalur, query);
    } on ApiException catch (e) {
      if (!e.galatJaringan || l == null) rethrow;
      final r = l.layaniGet(jalur, query);
      if (r == null) rethrow;
      cache?.luring.value = true;
      return _denganRincian(jalur, query, r);
    }
  }

  static final _jalurDetail = RegExp(r'^/beasiswa/[0-9a-fA-F-]{36}$');

  /// Paket luring tidak memuat rincian laman resmi karena besar. Bila detailnya pernah dibuka saat daring, rinciannya
  /// diambil dari salinan itu.
  Future<Respons> _denganRincian(
    String jalur,
    Map<String, dynamic>? query,
    Respons r,
  ) async {
    final data = r.data;
    if (data is! Map<String, dynamic> || !_jalurDetail.hasMatch(jalur)) {
      return r;
    }
    final m = await cache?.baca('$jalur?${jsonEncode(query ?? const {})}');
    final salinan = m?['data'];
    if (salinan is! Map || salinan['rincian'] == null) return r;
    return Respons({...data, 'rincian': salinan['rincian']}, r.meta);
  }

  Future<Respons> _getJaringan(
    String jalur,
    Map<String, dynamic>? query,
  ) async {
    final c = cache;
    if (c == null || _jalurAuth.contains(jalur)) {
      return _kirim('GET', jalur, query: query);
    }
    final kunci = '$jalur?${jsonEncode(query ?? const {})}';
    try {
      final r = await _kirim('GET', jalur, query: query);
      c.luring.value = false;
      unawaited(c.simpan(kunci, r.data, r.meta));
      _kirimAntreanBilaPerlu();
      return r;
    } on ApiException catch (e) {
      if (!e.galatJaringan) rethrow;
      // Mesin luring lebih dulu: hasilnya dihitung ulang dari profil terbaru, bukan salinan lama.
      if (lokal?.layaniGet(jalur, query) != null) rethrow;
      final m = await c.baca(kunci);
      if (m == null) rethrow;
      c.luring.value = true;
      final meta = m['meta'];
      return Respons(m['data'], meta is Map<String, dynamic> ? meta : null);
    }
  }

  Future<Respons> post(
    String jalur, {
    Object? body,
    Map<String, dynamic>? query,
  }) => _tulis('POST', jalur, body, query);

  Future<Respons> put(String jalur, {Object? body}) =>
      _tulis('PUT', jalur, body);

  Future<Respons> patch(String jalur, {Object? body}) =>
      _tulis('PATCH', jalur, body);

  Future<Respons> delete(String jalur) => _tulis('DELETE', jalur, null);

  /// Penulisan: dilayani lokal saat mode luring (dan masuk antrean), atau saat jaringan putus bila datanya sudah ada.
  Future<Respons> _tulis(
    String metode,
    String jalur,
    Object? body, [
    Map<String, dynamic>? query,
  ]) async {
    final l = lokal;
    if (l != null && l.aktif.value && body is! FormData) {
      final r = l.layaniTulis(metode, jalur, body);
      if (r != null) return r;
    }
    if (l != null &&
        l.aktif.value &&
        !_jalurAuth.contains(jalur) &&
        jalur != '/chat') {
      throw ApiException(
        'LURING',
        'Mode luring aktif. Fitur ini butuh server; matikan mode luring untuk memakainya.',
        0,
      );
    }
    try {
      final r = await _kirim(metode, jalur, body: body, query: query);
      l?.catatInteraksi(metode, jalur, body);
      if (metode == 'DELETE' && jalur == '/chat/riwayat') {
        l?.chat.hapusSemua(); // salinan di ponsel ikut hilang, bukan muncul lagi saat luring
      }
      if (metode == 'PUT' && jalur == '/me/profil') {
        l?.perbaruiProfil(r.data); // sama dengan profil dosen di bawah: rekomendasi luring ikut profil terbaru
      }
      if ((metode == 'PUT' && jalur == '/me/dosen') ||
          (metode == 'POST' && jalur == '/me/dosen/publikasi')) {
        l?.perbaruiProfilDosen(
          r.data,
        ); // rekomendasi luring langsung memakai profil akademik terbaru
      }
      return r;
    } on ApiException catch (e) {
      if (!e.galatJaringan || l == null || body is FormData) rethrow;
      final r = l.layaniTulis(metode, jalur, body);
      if (r == null) rethrow;
      cache?.luring.value = true;
      return r;
    }
  }

  bool _mengantre = false;

  void _kirimAntreanBilaPerlu() {
    final l = lokal;
    if (l == null || l.aktif.value || l.menunggu.value == 0 || _mengantre) {
      return;
    }
    unawaited(sinkronkan());
  }

  /// Mengirim perubahan yang tertunda lalu mengunduh paket data terbaru untuk dipakai saat luring.
  Future<bool> sinkronkan() async {
    final l = lokal;
    if (l == null || _mengantre) return false;
    _mengantre = true;
    l.sedangSinkron.value = true;
    try {
      await l.kosongkanAntrean(
        (m, j, b) => _kirim(m, j, body: b),
        baca: (j) async => (await _kirim('GET', j)).data,
      );
      if (l.menunggu.value > 0) return false;
      final paket = await _kirim(
        'GET',
        '/beasiswa/sinkron',
        header: {'If-None-Match': ?l.etagBeasiswa},
      );
      final beasiswa = paket.status == 304 ? null : paket.data as List;
      final profil = Map<String, dynamic>.from(
        (await _kirim('GET', '/me')).data as Map,
      );
      if (profil['peran'] == 'dosen') {
        // mesin luring menilai syarat dosen dari profil akademiknya, sama dengan server
        profil['profil_dosen'] = (await _kirim('GET', '/me/dosen')).data;
      }
      final tersimpan = (await _kirim('GET', '/me/tersimpan')).data as List;
      final dokumen = (await _kirim('GET', '/me/dokumen')).data as List;
      await l.simpanSinkron(
        beasiswa: beasiswa == null
            ? null
            : [for (final x in beasiswa) Map<String, dynamic>.from(x as Map)],
        etag: paket.etag,
        profil: Map<String, dynamic>.from(profil),
        tersimpan: {
          for (final x in tersimpan)
            ((x as Map)['beasiswa'] as Map)['id'] as String,
        },
        berkas: {
          for (final x in dokumen) ...[
            (x as Map)['jenis'] as String,
            x['nama_berkas'] as String,
          ],
        },
      );
      cache?.luring.value = false;
      return true;
    } on ApiException {
      return false;
    } finally {
      _mengantre = false;
      l.sedangSinkron.value = false;
    }
  }

  /// Membuka aliran SSE (POST) dan menghasilkan pasangan (peristiwa, data). Membatalkan langganan atau [batal] memutus
  /// koneksi sehingga server menghentikan jawaban. Token disegarkan satu kali bila 401.
  Stream<(String, String)> alirSse(
    String jalur,
    Object? body, {
    CancelToken? batal,
  }) async* {
    Future<Response<ResponseBody>> buka(String? token) =>
        dio.post<ResponseBody>(
          jalur,
          data: body,
          cancelToken: batal,
          options: Options(
            responseType: ResponseType.stream,
            receiveTimeout: const Duration(minutes: 5),
            headers: {
              'Accept': 'text/event-stream',
              if (token != null) 'Authorization': 'Bearer $token',
            },
          ),
        );
    Response<ResponseBody> res;
    try {
      res = await buka((await storage.baca())?.akses);
      if (res.statusCode == 401 && await _segarkan()) {
        res = await buka((await storage.baca())?.akses);
      }
    } on DioException catch (e) {
      if (CancelToken.isCancel(e)) return;
      throw ApiException(
        'NETWORK',
        'Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.',
        0,
      );
    }
    if (res.statusCode != 200) {
      final teks = await utf8.decodeStream(res.data!.stream);
      Map<String, dynamic>? b;
      try {
        b = jsonDecode(teks) as Map<String, dynamic>;
      } on Object {
        b = null;
      }
      ambilData<dynamic>(b, res.statusCode ?? 0);
      throw ApiException(
        'INTERNAL',
        'Terjadi kesalahan pada server.',
        res.statusCode ?? 0,
      );
    }
    var sisa = '';
    try {
      await for (final potongan in res.data!.stream.cast<List<int>>().transform(
        utf8.decoder,
      )) {
        sisa += potongan;
        int i;
        while ((i = sisa.indexOf('\n\n')) >= 0) {
          final blok = sisa.substring(0, i);
          sisa = sisa.substring(i + 2);
          var peristiwa = 'message';
          final data = StringBuffer();
          for (final baris in blok.split('\n')) {
            if (baris.startsWith('event:')) {
              peristiwa = baris.substring(6).trim();
            }
            if (baris.startsWith('data:')) {
              data.write(baris.substring(5).trim());
            }
          }
          yield (peristiwa, data.toString());
        }
      }
    } on DioException catch (e) {
      if (CancelToken.isCancel(e)) return;
      throw ApiException(
        'NETWORK',
        'Koneksi terputus saat menerima jawaban.',
        0,
      );
    }
  }

  /// Mengunduh berkas biner (mis. dokumen asli) ke [simpanKe], dengan token dan satu kali penyegaran.
  Future<void> unduh(
    String jalur,
    String simpanKe, {
    String pesanGagal = 'Berkas asli tidak tersimpan di server.',
  }) async {
    final t = terowongan;
    final alamat = Uri.parse(jalur);
    Future<Response<dynamic>> coba(String? token) async {
      if (t != null && t.aktif) {
        final h = await t.kirim(
          'GET',
          alamat.path,
          query: alamat.queryParameters,
          token: token,
        );
        if (h != null) {
          if (h.status == 200) await File(simpanKe).writeAsBytes(h.badan);
          return Response<dynamic>(
            requestOptions: RequestOptions(path: jalur),
            statusCode: h.status,
          );
        }
      }
      return dio.download(
        jalur,
        simpanKe,
        options: Options(
          headers: {if (token != null) 'Authorization': 'Bearer $token'},
        ),
      );
    }

    try {
      var res = await coba((await storage.baca())?.akses);
      if (res.statusCode == 401 && await _segarkan()) {
        res = await coba((await storage.baca())?.akses);
      }
      if (res.statusCode != 200) {
        throw ApiException('NOT_FOUND', pesanGagal, res.statusCode ?? 0);
      }
    } on DioException {
      throw ApiException(
        'NETWORK',
        'Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.',
        0,
      );
    }
  }

  /// Benar bila server menjawab; dipakai saat menunggu sambungan kembali, tanpa token dan tanpa efek samping.
  Future<bool> tersambung() async {
    try {
      final r = await dio.get<dynamic>(
        '/health',
        options: Options(receiveTimeout: const Duration(seconds: 6)),
      );
      return r.statusCode == 200;
    } on DioException {
      return false;
    }
  }

  /// Mengambil berkas biner ke memori (mis. foto profil). Null bila tidak ada.
  Future<Uint8List?> biner(String jalur) async {
    final t = terowongan;
    Future<(int, List<int>)> coba(String? token) async {
      if (t != null && t.aktif) {
        final h = await t.kirim('GET', jalur, token: token);
        if (h != null) return (h.status, h.badan);
      }
      final r = await dio.get<List<int>>(
        jalur,
        options: Options(
          responseType: ResponseType.bytes,
          headers: {if (token != null) 'Authorization': 'Bearer $token'},
        ),
      );
      return (r.statusCode ?? 0, r.data ?? const []);
    }

    try {
      var (status, isi) = await coba((await storage.baca())?.akses);
      if (status == 401 && await _segarkan()) {
        (status, isi) = await coba((await storage.baca())?.akses);
      }
      if (_serverTakTerjangkau(status, null)) throw _putus();
      return status == 200 ? Uint8List.fromList(isi) : null;
    } on DioException {
      throw _putus();
    }
  }

  Future<Response<dynamic>> _sekali(
    String metode,
    String jalur,
    Map<String, dynamic>? query,
    Object? body,
    String? token, [
    Map<String, String> header = const {},
  ]) async {
    final t = terowongan;
    try {
      if (t != null && t.aktif) {
        final h = await t.kirim(
          metode,
          jalur,
          query: query,
          body: body,
          token: token,
          header: header,
        );
        if (h != null) {
          dynamic data;
          if (h.badan.isNotEmpty) {
            try {
              data = h.json ? jsonDecode(h.teks) : h.teks;
            } on FormatException {
              data = h.teks;
            }
          }
          return Response<dynamic>(
            requestOptions: RequestOptions(path: jalur),
            statusCode: h.status,
            data: data,
            headers: Headers.fromMap({
              for (final e in h.header.entries) e.key: [e.value],
            }),
          );
        }
      }
      return await dio.request<dynamic>(
        jalur,
        data: body,
        queryParameters: query,
        options: Options(
          method: metode,
          headers: {
            ...header,
            if (token != null) 'Authorization': 'Bearer $token',
          },
          // Unggahan dibaca AI di server dan bisa memakan puluhan detik.
          sendTimeout: body is FormData ? const Duration(minutes: 3) : null,
          receiveTimeout: dibacaAi(jalur, body)
              ? const Duration(minutes: 3)
              : null,
        ),
      );
    } on DioException catch (e) {
      throw ApiException(
        'NETWORK',
        'Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.',
        e.response?.statusCode ?? 0,
      );
    }
  }

  Future<Respons> _kirim(
    String metode,
    String jalur, {
    Map<String, dynamic>? query,
    Object? body,
    Map<String, String> header = const {},
  }) async {
    final bersih = <String, dynamic>{
      for (final e in (query ?? {}).entries)
        if (e.value != null && e.value != '') e.key: e.value,
    };
    final pasang = await storage.baca();
    var res = await _sekali(metode, jalur, bersih, body, pasang?.akses, header);
    if (res.statusCode == 401 && !_jalurAuth.contains(jalur)) {
      final ok = await _segarkan();
      if (ok) {
        final baru = await storage.baca();
        res = await _sekali(metode, jalur, bersih, body, baru?.akses, header);
      }
      if (!ok || res.statusCode == 401) {
        await storage.hapus();
        unawaited(cache?.bersihkan());
        onSesiBerakhir?.call();
      }
    }
    if (_serverTakTerjangkau(res.statusCode, res.data)) throw _putus();
    final etag = res.headers.value('etag');
    if (res.statusCode == 304) {
      return Respons(null, null, status: 304, etag: etag);
    }
    final b = res.data is Map<String, dynamic>
        ? res.data as Map<String, dynamic>
        : null;
    final data = ambilData<dynamic>(b, res.statusCode ?? 0);
    final meta = b?['meta'];
    return Respons(
      data,
      meta is Map<String, dynamic> ? meta : null,
      status: res.statusCode ?? 200,
      etag: etag,
    );
  }

  /// Satu penyegaran pada satu waktu; permintaan lain menunggu hasilnya.
  Future<bool> _segarkan() {
    return _sedangMenyegarkan ??= _jalankanSegar().whenComplete(
      () => _sedangMenyegarkan = null,
    );
  }

  Future<bool> _jalankanSegar() async {
    final pasang = await storage.baca();
    if (pasang == null) return false;
    try {
      final res = await _sekali('POST', '/auth/refresh', null, {
        'token_penyegar': pasang.penyegar,
      }, null);
      if (_serverTakTerjangkau(res.statusCode, res.data)) throw _putus();
      final b = res.data is Map<String, dynamic>
          ? res.data as Map<String, dynamic>
          : null;
      final d = ambilData<Map<String, dynamic>>(b, res.statusCode ?? 0);
      await storage.simpan(
        PasanganToken(
          akses: d['token_akses'] as String,
          penyegar: d['token_penyegar'] as String,
        ),
      );
      return true;
    } on ApiException catch (e) {
      // Jaringan putus tepat saat menyegarkan bukan berarti sesi berakhir: data dan perubahan luring harus tetap ada.
      if (e.galatJaringan || e.status >= 500) throw _putus();
      return false;
    }
  }
}
