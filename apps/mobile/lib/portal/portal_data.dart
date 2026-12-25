import 'package:dio/dio.dart';

import '../core/api_client.dart';
import '../features/beasiswa/domain/beasiswa.dart';

typedef Agenda = ({
  DateTime tanggal,
  String judul,
  String jenis,
  String? tautan,
  bool contoh,
});
typedef Butir = ({String judul, String isi});
typedef Halaman = ({List<BeasiswaRingkas> item, String? berikut});

/// Isi portal selain beasiswa. Sumbernya sama dengan portal web.
class KontenPortal {
  KontenPortal(Map<String, dynamic> j)
    : agenda = [
        for (final a in _peta(j['agenda']))
          (
            tanggal: DateTime.parse(a['tanggal'] as String),
            judul: a['judul'] as String,
            jenis: a['jenis'] as String,
            tautan: a['tautan'] as String?,
            contoh: a['contoh'] == true,
          ),
      ],
      tanya = [
        for (final t in _peta(j['tanya']))
          (judul: t['tanya'] as String, isi: t['jawab'] as String),
      ],
      panduan = _butir(j['panduan']),
      mentoring = _butir(j['mentoring']),
      skema = _butir(j['skema']),
      mitra = _butir(j['mitra']),
      arsip = _butir(j['arsip']);

  final List<Agenda> agenda;
  final List<Butir> tanya, panduan, mentoring, skema, mitra, arsip;

  static List<Map<String, dynamic>> _peta(Object? v) =>
      (v as List? ?? const []).cast<Map<String, dynamic>>();
  static List<Butir> _butir(Object? v) => [
    for (final b in _peta(v))
      (judul: b['judul'] as String, isi: b['isi'] as String),
  ];
}

class RingkasanPortal {
  RingkasanPortal(Map<String, dynamic> j)
    : jumlah = (j['jumlah'] as num).toInt(),
      segeraTutup = (j['segera_tutup'] as num).toInt(),
      negara = [
        for (final n in j['negara'] as List)
          NegaraTujuan.fromJson(n as Map<String, dynamic>),
      ];

  static const _bukanNegara = ['Internasional', 'Uni Eropa'];

  final int jumlah, segeraTutup;
  final List<NegaraTujuan> negara;

  int get dalamNegeri => negara
      .where((n) => !n.luarNegeri)
      .fold(0, (jumlah, n) => jumlah + n.jumlah);

  /// Tanpa entri yang bukan satu negara.
  int get negaraLuar => negara
      .where((n) => n.luarNegeri && !_bukanNegara.contains(n.nama))
      .length;
}

typedef Batang = ({String nilai, int jumlah});

/// Angka studi doktoral dosen dari laporan yang diunggah pengelola. Hanya jumlah, tanpa data perorangan.
class LaporanPortal {
  LaporanPortal(Map<String, dynamic> j)
    : jumlahData = (j['jumlah_data'] as num).toInt(),
      diperbarui = DateTime.tryParse(j['diperbarui'] as String? ?? '')
          ?.toLocal(),
      grafik = [
        for (final g in KontenPortal._peta(j['grafik']))
          (
            judul: g['judul'] as String,
            isi: [
              for (final x in KontenPortal._peta(g['isi']))
                (
                  nilai: x['nilai'] as String,
                  jumlah: (x['jumlah'] as num).toInt(),
                ),
            ],
          ),
      ];

  final int jumlahData;
  final DateTime? diperbarui;
  final List<({String judul, List<Batang> isi})> grafik;
}

/// Pembaca data publik. Ringkasan dan isi portal dibaca sekali per sesi; [segarkan] membacanya ulang.
class PortalData {
  PortalData(this._dio);

  final Dio _dio;
  Future<KontenPortal>? _konten;
  Future<RingkasanPortal>? _ringkasan;

  Future<Map<String, dynamic>> _baca(
    String jalur, [
    Map<String, dynamic>? kueri,
  ]) async {
    final Response<dynamic> r;
    try {
      r = await _dio.get<dynamic>('/publik$jalur', queryParameters: kueri);
    } on DioException {
      throw ApiException(
        'NETWORK',
        'Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi.',
        0,
      );
    }
    final badan = r.data is Map<String, dynamic>
        ? r.data as Map<String, dynamic>
        : null;
    ambilData<Object?>(badan, r.statusCode ?? 0);
    return badan!;
  }

  Future<KontenPortal> konten() => _konten ??= _sekali(
    _baca('/konten')
        .then((b) => KontenPortal(b['data'] as Map<String, dynamic>)),
    () => _konten = null,
  );

  Future<RingkasanPortal> ringkasan() => _ringkasan ??= _sekali(
    _baca('/ringkasan', {
      'jenjang': 'S3',
    }).then((b) => RingkasanPortal(b['data'] as Map<String, dynamic>)),
    () => _ringkasan = null,
  );

  /// Tidak disimpan, supaya Dashboard mengikuti laporan yang baru masuk setiap kali dibuka.
  Future<LaporanPortal> laporan() async =>
      LaporanPortal((await _baca('/laporan'))['data'] as Map<String, dynamic>);

  /// Kegagalan tidak disimpan, supaya percobaan berikutnya memanggil server lagi.
  Future<T> _sekali<T>(Future<T> f, void Function() lupakan) async {
    try {
      return await f;
    } catch (_) {
      lupakan();
      rethrow;
    }
  }

  void segarkan() => _konten = _ringkasan = null;

  Future<Halaman> beasiswa({
    String q = '',
    String negara = '',
    String wilayah = '',
    String? kursor,
  }) async {
    final b = await _baca('/beasiswa', {
      'jenjang': 'S3',
      'batas': 15,
      if (q.isNotEmpty) 'q': q,
      if (negara.isNotEmpty) 'negara': negara,
      if (wilayah.isNotEmpty) 'wilayah': wilayah,
      'kursor': ?kursor,
    });
    return (
      item: [
        for (final x in b['data'] as List)
          BeasiswaRingkas.fromJson(x as Map<String, dynamic>),
      ],
      berikut: (b['meta'] as Map?)?['kursor_berikut'] as String?,
    );
  }

  Future<BeasiswaDetail> detail(String id) async => BeasiswaDetail.fromJson(
    (await _baca('/beasiswa/$id'))['data'] as Map<String, dynamic>,
  );
}
