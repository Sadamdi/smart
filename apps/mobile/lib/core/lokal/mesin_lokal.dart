/// Mesin luring: menyimpan paket data beasiswa dan profil di perangkat, menghitung kelayakan dan estimasi peluang
/// sendiri (kode yang sama dengan server, diuji paritasnya), melayani daftar rekomendasi, Jelajah, simpan beasiswa,
/// ubah profil, dan chatbot berbasis data lokal. Perubahan yang dibuat saat luring masuk antrean dan dikirim ke server
/// saat jaringan kembali. Hasil lokal tidak memakai kemiripan teks dan pemeringkat LightGBM, jadi urutan bawaannya
/// memakai skor kelayakan; angka kelayakan dan estimasi peluang sama dengan server.
library;

import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:path_provider/path_provider.dart';

import '../api_client.dart';
import 'chat_lokal.dart';
import 'gabung.dart';
import 'kelayakan.dart';
import 'kotak_sandi.dart';
import 'peluang.dart';
import 'urutan.dart';
import 'wilayah.dart';

class HasilLokal {
  HasilLokal(this.b, this.h, this.m, this.estimasi);

  final Map<String, dynamic> b;
  final HasilKelayakan h;
  final MetrikKartu m;
  final int? estimasi;

  DateTime? get tenggat =>
      b['tenggat'] == null ? null : DateTime.parse(b['tenggat'] as String);

  Map<String, dynamic> get ringkas => {
    'id': b['id'],
    'nama': b['nama'],
    'penyelenggara': b['penyelenggara'],
    'negara': b['negara'],
    'jenjang': b['jenjang'],
    'tenggat': b['tenggat'],
    'tautan_resmi': b['tautan_resmi'],
    'jenis_tautan': ?b['jenis_tautan'],
    'situs_penyelenggara': b['situs_penyelenggara'],
  };

  Map<String, dynamic> get kartu => {
    'kategori': h.kategori,
    'skor_kelayakan': m.skor,
    'syarat_terpenuhi': m.terpenuhi,
    'syarat_total': m.total,
    'luar_negeri': b['luar_negeri'],
    'estimasi_peluang': estimasi,
  };
}

class MesinLokal {
  MesinLokal([this._folder, this.otomatis = true, this.kotak]);

  /// Penyegel berkas milik pengguna; null pada tes. Daftar beasiswa adalah data publik sehingga tidak disegel.
  final KotakSandi? kotak;

  /// Sinkron otomatis di latar belakang (dimatikan pada tes).
  final bool otomatis;

  /// Bila benar, chatbot luring dijawab model AI di ponsel (bukan jawaban berbasis aturan).
  bool Function() adaModelAi = () => false;

  Directory? _folder;
  TabelWilayah? _tabel;
  List<Map<String, dynamic>> _beasiswa = [];
  Map<String, dynamic>? _profil;
  Set<String> _tersimpan = {};

  /// Kartu rekomendasi yang dilewati di ponsel ini.
  Set<String> _dilewati = {};
  Set<String> _berkas = {};
  List<Map<String, dynamic>> _antrean = [];
  List<HasilLokal>? _hasil;
  DateTime? _hari;
  double _kekuatan = 0;

  /// Sesi, pesan, dan salinan Memori Pintar di ponsel (lihat chat_lokal.dart).
  late final ChatLokal chat = ChatLokal(
    tulis: _tulis,
    antre: _antre,
    batalAntre: (cocok) {
      _antrean.removeWhere(cocok);
      _simpanAntrean();
    },
  );

  /// Mode luring dipilih pengguna: semua pembacaan dan penulisan dilayani lokal.
  final aktif = ValueNotifier<bool>(false);

  /// Sumber jawaban chatbot: otomatis (server bila ada jaringan, model di ponsel bila tidak), ponsel (selalu model di
  /// ponsel, walau ada internet), atau server. Mode luring selalu memakai ponsel.
  final modeAi = ValueNotifier<String>('otomatis');

  bool get aiLokalAktif => modeAi.value == 'ponsel';

  /// Jumlah perubahan yang menunggu dikirim ke server.
  final menunggu = ValueNotifier<int>(0);
  final terakhirSinkron = ValueNotifier<DateTime?>(null);
  final sedangSinkron = ValueNotifier<bool>(false);

  /// Perubahan yang nilainya juga berubah di tempat lain; menunggu pilihan pengguna.
  final bentrok = ValueNotifier<List<Map<String, dynamic>>>(const []);

  /// Beasiswa yang baru masuk pada sinkron terakhir, untuk kabar singkat setelah tersambung.
  int beasiswaBaru = 0;

  /// Penanda versi paket beasiswa di server (ETag); dikirim balik agar paket yang sama tidak diunduh lagi.
  String? etagBeasiswa;

  bool get siap => _tabel != null && _beasiswa.isNotEmpty && _profil != null;
  int get jumlahBeasiswa => _beasiswa.length;

  Future<Directory> _dir() async {
    final d =
        _folder ??
        Directory('${(await getApplicationSupportDirectory()).path}/lokal');
    if (!d.existsSync()) d.createSync(recursive: true);
    return _folder = d;
  }

  Future<File> _berkas_(String nama) async =>
      File('${(await _dir()).path}/$nama');

  Future<void> _rantai = Future.value();

  /// Selesai setelah semua penulisan berkas yang sudah diminta sampai ke penyimpanan.
  @visibleForTesting
  Future<void> get penulisanSelesai => _rantai;

  /// Penulisan diurutkan supaya dua perubahan beruntun pada berkas yang sama tidak saling menimpa terbalik.
  Future<void> _tulis(String nama, Object? isi) {
    final teks = jsonEncode(isi);
    return _rantai = _rantai.then((_) async {
      try {
        final segel = nama == 'beasiswa.json' ? null : kotak;
        await (await _berkas_(nama))
            .writeAsString(segel == null ? teks : await segel.segel(teks));
      } on Object {
        // penyimpanan lokal hanya pelengkap
      }
    });
  }

  Future<Object?> _baca(String nama) async {
    try {
      final f = await _berkas_(nama);
      if (!f.existsSync()) return null;
      final teks = await f.readAsString();
      final k = kotak;
      if (k == null) return jsonDecode(teks);
      final isi = jsonDecode(await k.buka(teks));
      if (nama != 'beasiswa.json' && !KotakSandi.tersegel(teks)) {
        await _tulis(nama, isi); // berkas dari versi lama: segel sekarang juga
      }
      return isi;
    } on Object {
      return null;
    }
  }

  /// Memuat tabel wilayah (aset) dan data yang sudah pernah disinkronkan.
  Future<void> muat({String? teksWilayah}) =>
      pemuatan = _muat(teksWilayah: teksWilayah);

  /// Pemuatan yang sedang atau sudah berjalan; null bila belum pernah diminta.
  Future<void>? pemuatan;

  Future<void> _muat({String? teksWilayah}) async {
    final w =
        teksWilayah ?? await rootBundle.loadString('assets/data/wilayah.json');
    _tabel = TabelWilayah.dariJson(jsonDecode(w) as Map<String, dynamic>);
    final b = await _baca('beasiswa.json');
    if (b is List) {
      _beasiswa = [for (final x in b) Map<String, dynamic>.from(x as Map)];
    }
    final p = await _baca('profil.json');
    if (p is Map) _profil = Map<String, dynamic>.from(p);
    final t = await _baca('tersimpan.json');
    if (t is List) _tersimpan = {for (final x in t) '$x'};
    final dl = await _baca('dilewati.json');
    if (dl is List) _dilewati = {for (final x in dl) '$x'};
    final d = await _baca('berkas.json');
    if (d is List) _berkas = {for (final x in d) '$x'};
    chat.muat(
      pesan: await _baca('riwayat_chat.json'),
      sesi: await _baca('sesi_chat.json'),
      memori: await _baca('memori.json'),
    );
    final a = await _baca('antrean.json');
    if (a is List) {
      _antrean = [for (final x in a) Map<String, dynamic>.from(x as Map)];
    }
    final bt = await _baca('bentrok.json');
    if (bt is List) {
      bentrok.value = [for (final x in bt) Map<String, dynamic>.from(x as Map)];
    }
    final s = await _baca('status.json');
    if (s is Map) {
      aktif.value = (s['aktif'] ?? false) as bool;
      modeAi.value =
          (s['mode_ai'] as String?) ??
          ((s['ai_lokal'] ?? false) as bool ? 'ponsel' : 'otomatis');
      final ts = s['sinkron'] as String?;
      terakhirSinkron.value = ts == null ? null : DateTime.tryParse(ts);
      if (_beasiswa.isNotEmpty) etagBeasiswa = s['etag'] as String?;
    }
    menunggu.value = _antrean.length;
    _hasil = null;
  }

  Future<void> aturAktif(bool nilai) async {
    aktif.value = nilai;
    await _simpanStatus();
  }

  Future<void> aturModeAi(String nilai) async {
    modeAi.value = nilai;
    await _simpanStatus();
  }

  Future<void> _simpanStatus() => _tulis('status.json', {
    'aktif': aktif.value,
    'mode_ai': modeAi.value,
    'sinkron': terakhirSinkron.value?.toIso8601String(),
    'etag': etagBeasiswa,
  });

  /// Menyimpan paket hasil unduhan server. [beasiswa] null berarti paketnya tidak berubah sejak unduhan terakhir.
  Future<void> simpanSinkron({
    required List<Map<String, dynamic>>? beasiswa,
    String? etag,
    required Map<String, dynamic> profil,
    required Set<String> tersimpan,
    required Set<String> berkas,
  }) async {
    beasiswaBaru = 0;
    if (beasiswa != null) {
      final lama = {for (final b in _beasiswa) b['id']};
      if (lama.isNotEmpty) {
        beasiswaBaru = beasiswa.where((b) => !lama.contains(b['id'])).length;
      }
      _beasiswa = beasiswa;
      etagBeasiswa = etag;
    }
    _profil = profil;
    _tersimpan = tersimpan;
    _berkas = berkas;
    _hasil = null;
    terakhirSinkron.value = DateTime.now();
    if (beasiswa != null) await _tulis('beasiswa.json', beasiswa);
    await _tulis('profil.json', profil);
    await _tulis('tersimpan.json', tersimpan.toList());
    await _tulis('berkas.json', berkas.toList());
    await _simpanStatus();
  }

  /// Menyimpan profil akun terbaru setelah tersimpan di server; profil akademik dosen dipertahankan.
  void perbaruiProfil(Object? data) {
    final p = _profil;
    if (p == null || data is! Map) return;
    _profil = {...p, ...Map<String, dynamic>.from(data)};
    _hasil = null;
    _tulis('profil.json', _profil);
  }

  /// Menyimpan profil akademik dosen terbaru setelah tersimpan di server.
  void perbaruiProfilDosen(Object? data) {
    final p = _profil;
    if (p == null || data is! Map) return;
    _profil = {...p, 'profil_dosen': Map<String, dynamic>.from(data)};
    _hasil = null;
    _tulis('profil.json', _profil);
  }

  Future<void> bersihkan() async {
    aktif.value = false;
    menunggu.value = 0;
    terakhirSinkron.value = null;
    _beasiswa = [];
    _profil = null;
    _tersimpan = {};
    _dilewati = {};
    _berkas = {};
    _antrean = [];
    bentrok.value = const [];
    etagBeasiswa = null;
    _hasil = null;
    chat.kosongkan();
    // Sesudah penulisan yang masih berjalan, agar data akun lama tidak tertulis lagi setelah dihapus.
    await (_rantai = _rantai.then((_) async {
      try {
        final d = await _dir();
        if (d.existsSync()) d.deleteSync(recursive: true);
        _folder = null;
      } on Object {
        // abaikan
      }
    }));
  }

  // ---------- antrean ----------

  List<Map<String, dynamic>> get antrean => List.unmodifiable(_antrean);

  Future<void> _simpanAntrean() async {
    menunggu.value = _antrean.length;
    await _tulis('antrean.json', _antrean);
  }

  /// Perubahan yang sedang dikirim; tidak boleh digabung dengan perubahan baru karena isinya sudah berangkat.
  Map<String, dynamic>? _sedangKirim;
  static int _urut = 0;

  /// [dasar] adalah nilai kolom profil sebelum diubah, dipakai mengenali perubahan di tempat lain saat dikirim nanti.
  void _antre(
    String metode,
    String jalur,
    Object? body, {
    Map<String, dynamic>? dasar,
  }) {
    if (jalur == '/me/profil' || jalur == '/me/dosen') {
      // Beberapa perubahan profil berturut-turut digabung menjadi satu kiriman dengan nilai dasar yang paling awal.
      final i = _antrean.lastIndexWhere(
        (e) => e['j'] == jalur && !identical(e, _sedangKirim),
      );
      if (i >= 0) {
        final lama = _antrean[i];
        _antrean[i] = {
          ...lama,
          'b': {...lama['b'] as Map, ...body as Map<String, dynamic>},
          'dasar': {...?dasar, ...?(lama['dasar'] as Map?)},
        };
        _simpanAntrean();
        return;
      }
    } else if (jalur.contains('/interaksi')) {
      // Simpan lalu batal simpan pada beasiswa yang sama saling meniadakan.
      final id = jalur.split('/')[2];
      _antrean.removeWhere(
        (e) => (e['j'] as String).startsWith('/beasiswa/$id/interaksi'),
      );
    }
    _antrean.add({
      'id': '${DateTime.now().microsecondsSinceEpoch}-${_urut++}',
      'm': metode,
      'j': jalur,
      'b': body,
      'waktu': DateTime.now().toIso8601String(),
      'dasar': ?dasar,
    });
    _simpanAntrean();
  }

  /// Penolakan yang tidak akan berubah bila dikirim ulang; selain ini perubahan tetap menunggu.
  static bool _ditolakTetap(ApiException x) =>
      x.status >= 400 &&
      x.status < 500 &&
      !const {401, 408, 425, 429}.contains(x.status);

  /// Perubahan yang ditolak server pada pengiriman terakhir, untuk diberitahukan ke pengguna.
  List<String> ditolak = [];

  /// Mengirim antrean memakai [kirim]. Berhenti bila server tidak terjangkau. Perubahan profil dibandingkan dulu dengan
  /// nilai di server lewat [baca]: kolom yang juga berubah di tempat lain tidak ditimpa, melainkan masuk [bentrok].
  Future<void> kosongkanAntrean(
    Future<void> Function(String metode, String jalur, Object? body) kirim, {
    Future<Object?> Function(String jalur)? baca,
  }) async {
    ditolak = [];
    while (_antrean.isNotEmpty) {
      final e = _antrean.first;
      _sedangKirim = e;
      try {
        final body = await _siapkanKiriman(e, baca);
        if (body != _lewati) {
          await kirim(e['m'] as String, e['j'] as String, body);
        }
      } on ApiException catch (x) {
        if (!_ditolakTetap(x)) return;
        // mis. beasiswa sudah dihapus: lewati agar antrean tidak macet, dan catat supaya pengguna tahu
        ditolak.add(judulAntrean(e));
      } finally {
        _sedangKirim = null;
      }
      _antrean.remove(e);
      await _simpanAntrean();
    }
  }

  static const _lewati = Object();

  Future<Object?> _siapkanKiriman(
    Map<String, dynamic> e,
    Future<Object?> Function(String jalur)? baca,
  ) async {
    final dasar = e['dasar'];
    if (dasar is! Map || baca == null) return e['b'];
    final jalur = e['j'] as String;
    final milikku = Map<String, dynamic>.from(e['b'] as Map);
    final kini = await baca(jalur == '/me/profil' ? '/me' : jalur);
    final server = kini is Map
        ? Map<String, dynamic>.from(kini)
        : <String, dynamic>{};
    final g = gabungTigaArah(
      dasar: Map<String, dynamic>.from(dasar),
      milikku: milikku,
      server: server,
    );
    if (g.bentrok.isNotEmpty) {
      final kolom = {for (final b in g.bentrok) b.jalur};
      bentrok.value = [
        for (final b in bentrok.value)
          if (b['j'] != jalur || !kolom.contains(b['kolom'])) b,
        for (final b in g.bentrok)
          {
            'j': jalur,
            'kolom': b.jalur,
            'milikku': b.milikku,
            'server': b.server,
            'waktu': e['waktu'],
            'kunci': milikku.keys.toList(),
          },
      ];
      await _tulis('bentrok.json', bentrok.value);
    }
    final berubah = g.hasil.entries.any(
      (x) => !samaNilai(x.value, server[x.key]),
    );
    if (!berubah) return _lewati;
    if (jalur == '/me/dosen') {
      return g.hasil; // server mengganti seluruh profil akademik
    }
    return {
      for (final x in g.hasil.entries)
        if (!samaNilai(x.value, server[x.key])) x.key: x.value,
    };
  }

  /// Menerapkan pilihan pengguna untuk satu kolom yang berbeda. Nilai server sudah dipakai sejak sinkron, jadi hanya
  /// pilihan nilai ponsel yang perlu dikirim.
  Future<void> putuskanBentrok(
    Map<String, dynamic> b, {
    required bool pakaiMilikku,
  }) async {
    bentrok.value = [
      for (final x in bentrok.value)
        if (!identical(x, b)) x,
    ];
    await _tulis('bentrok.json', bentrok.value);
    final p = _profil;
    if (!pakaiMilikku || p == null) return;
    final jalur = b['j'] as String;
    final kini = jalur == '/me/dosen'
        ? Map<String, dynamic>.from((p['profil_dosen'] as Map?) ?? const {})
        : p;
    final bagian = (b['kolom'] as String).split('.');
    final nilai = bagian.length == 1
        ? b['milikku']
        : {...?(kini[bagian.first] as Map?), bagian[1]: b['milikku']};
    layaniTulis('PUT', jalur, <String, dynamic>{
      if (jalur == '/me/dosen')
        for (final k in b['kunci'] as List) '$k': kini[k],
      bagian.first: nilai,
    });
  }

  static const _labelKolom = {
    'nama': 'nama',
    'ipk': 'IPK',
    'ips_terakhir': 'IPS terakhir',
    'semester': 'semester',
    'jenjang': 'jenjang',
    'kampus': 'kampus',
    'jenis_kampus': 'jenis kampus',
    'program_studi': 'program studi',
    'kota_domisili': 'kota domisili',
    'provinsi_domisili': 'provinsi domisili',
    'negara_domisili': 'negara domisili',
    'tanggal_lahir': 'tanggal lahir',
    'penghasilan_orang_tua': 'penghasilan orang tua',
    'kewarganegaraan': 'kewarganegaraan',
    'skor_bahasa': 'skor bahasa',
    'kondisi_khusus': 'kondisi khusus',
    'catatan_tambahan': 'catatan tambahan',
    'ipk_terakhir': 'IPK terakhir',
    'toefl': 'TOEFL',
    'ielts': 'IELTS',
    'orcid': 'ORCID',
    'nidn': 'NIDN',
  };

  static String labelKolom(String kolom) {
    final k = kolom.split('.').last;
    return _labelKolom[k] ?? k.replaceAll('_', ' ');
  }

  String _namaBeasiswa(String id) {
    for (final b in _beasiswa) {
      if (b['id'] == id) return '${b['nama']}';
    }
    return 'beasiswa';
  }

  static bool _soalLewati(Map<String, dynamic> e) =>
      (e['j'] as String).endsWith('/lewati') ||
      ((e['b'] as Map?)?['aksi'] == 'lewati');

  /// Kalimat pendek untuk satu perubahan di antrean.
  String judulAntrean(Map<String, dynamic> e) {
    final jalur = e['j'] as String;
    final metode = e['m'] as String;
    if (jalur.contains('/interaksi')) {
      final nama = _namaBeasiswa(jalur.split('/')[2]);
      if (_soalLewati(e)) {
        return metode == 'DELETE' ? 'Munculkan lagi $nama' : 'Lewati $nama';
      }
      return metode == 'DELETE' ? 'Batal menyimpan $nama' : 'Simpan $nama';
    }
    if (jalur == '/me/profil' || jalur == '/me/dosen') {
      final dasar = (e['dasar'] as Map?) ?? const {};
      final kolom = [
        for (final x in (e['b'] as Map).entries)
          if (!samaNilai(x.value, dasar[x.key])) labelKolom('${x.key}'),
      ];
      if (kolom.isEmpty) return 'Ubah profil';
      return 'Ubah ${kolom.take(3).join(', ')}${kolom.length > 3 ? ', dan lainnya' : ''}';
    }
    if (jalur == '/me/lewati') return 'Munculkan lagi kartu yang dilewati';
    final apa = jalur.startsWith('/me/memori')
        ? 'memori'
        : jalur == '/chat/riwayat'
        ? 'semua riwayat percakapan'
        : 'percakapan';
    return switch (metode) {
      'POST' => 'Tambah $apa',
      'DELETE' => 'Hapus $apa',
      _ => 'Ubah $apa',
    };
  }

  /// Hanya simpan beasiswa dan ubah profil yang dapat dikembalikan ke keadaan semula di ponsel.
  bool bisaDibatalkan(Map<String, dynamic> e) =>
      !identical(e, _sedangKirim) &&
      ((e['j'] as String).contains('/interaksi') || e['dasar'] is Map);

  /// Membatalkan perubahan yang belum terkirim dan memulihkan nilai sebelumnya.
  Future<void> batalkan(Map<String, dynamic> e) async {
    if (!bisaDibatalkan(e) || !_antrean.remove(e)) return;
    final jalur = e['j'] as String;
    if (jalur.contains('/interaksi')) {
      final id = jalur.split('/')[2];
      final lewat = _soalLewati(e);
      final isi = lewat ? _dilewati : _tersimpan;
      e['m'] == 'DELETE' ? isi.add(id) : isi.remove(id);
      await _tulis(lewat ? 'dilewati.json' : 'tersimpan.json', isi.toList());
    } else {
      final dasar = Map<String, dynamic>.from(e['dasar'] as Map);
      jalur == '/me/dosen'
          ? perbaruiProfilDosen({
              ...?(_profil?['profil_dosen'] as Map?),
              ...dasar,
            })
          : perbaruiProfil(dasar);
    }
    await _simpanAntrean();
  }

  /// Simpan dan lewati yang sudah diterima server, agar daftarnya tetap benar saat luring.
  void catatInteraksi(String metode, String jalur, Object? body) {
    if (siap) _ubahInteraksi(metode, jalur, body);
  }

  /// Benar bila perubahan ini dikenal dan sudah diterapkan ke data di ponsel.
  bool _ubahInteraksi(String metode, String jalur, Object? body) {
    if (metode == 'DELETE' && jalur == '/me/lewati') {
      _dilewati.clear();
      _tulis('dilewati.json', const []);
      return true;
    }
    final m = RegExp(r'^/beasiswa/([^/]+)/interaksi(?:/(simpan|lewati))?$')
        .firstMatch(jalur);
    if (m == null) return false;
    final aksi = metode == 'DELETE'
        ? m.group(2)
        : body is Map
        ? body['aksi']
        : null;
    if (aksi != 'simpan' && aksi != 'lewati') {
      return false; // klik dan rencana daftar tidak dilayani lokal
    }
    final isi = aksi == 'simpan' ? _tersimpan : _dilewati;
    metode == 'DELETE' ? isi.remove(m.group(1)) : isi.add(m.group(1)!);
    _tulis(aksi == 'simpan' ? 'tersimpan.json' : 'dilewati.json', isi.toList());
    return true;
  }

  // ---------- profil ----------

  /// Profil dosen ikut disinkronkan di bawah kunci profil_dosen; dosen memakai profil akademiknya, seperti di server.
  ProfilKelayakan? _profilDosen() {
    final p = _profil ?? const {};
    final d = (p['profil_dosen'] as Map?)?.cast<String, dynamic>();
    if (p['peran'] != 'dosen' || d == null) return null;
    final pl = (p['profil_lanjutan'] as Map?)?.cast<String, dynamic>() ?? {};
    String? s(String k) => d[k] as String?;
    // pascadoktoral tercatat sebagai jenjang program (sama dengan backend), jadi dicocokkan langsung
    final tuju = s('jenjang_target');
    return ProfilKelayakan(
      jenjang: s('pendidikan_terakhir'),
      ipk: d['ipk_terakhir'] == null
          ? null
          : double.tryParse('${d['ipk_terakhir']}'),
      jenisKampus: s('jenis_kampus'),
      kotaDomisili: p['kota_domisili'] as String?,
      negaraDomisili: p['negara_domisili'] as String?,
      provinsiDomisili: p['provinsi_domisili'] as String?,
      daerahAsal: [
        for (final x in [pl['kota_asal'], pl['provinsi_asal']])
          if (x is String && x.isNotEmpty) x,
      ],
      tanggalLahir: s('tanggal_lahir') == null
          ? null
          : DateTime.tryParse(s('tanggal_lahir')!),
      skorBahasa: (d['skor_bahasa'] as Map?)?.cast<String, dynamic>(),
      kewarganegaraan: p['kewarganegaraan'] as String?,
      berkasDiunggah: _berkas,
      jenjangTuju: tuju == null ? const [] : [tuju],
      peran: 'dosen',
      statusKepegawaian: s('status_kepegawaian'),
      tahunMulaiMengabdi: (d['tahun_mulai_mengabdi'] as num?)?.toInt(),
      jumlahPublikasi: ((d['publikasi'] as Map?)?['jumlah_karya'] as num?)
          ?.toInt(),
      kampus: p['kampus'] as String?,
    );
  }

  ProfilKelayakan _profilKelayakan() {
    final dosen = _profilDosen();
    if (dosen != null) return dosen;
    final p = _profil ?? const {};
    final pl = (p['profil_lanjutan'] as Map?)?.cast<String, dynamic>() ?? {};
    final tuju =
        ((pl['target_studi'] as Map?)?['jenjang'] as List?) ?? const [];
    String? s(String k) => p[k] as String?;
    return ProfilKelayakan(
      jenjang: s('jenjang'),
      semester: p['semester'] as int?,
      ipk: p['ipk'] == null ? null : double.tryParse('${p['ipk']}'),
      jenisKampus: s('jenis_kampus'),
      kotaDomisili: s('kota_domisili'),
      negaraDomisili: s('negara_domisili'),
      provinsiDomisili: s('provinsi_domisili'),
      daerahAsal: [
        for (final x in [pl['kota_asal'], pl['provinsi_asal']])
          if (x is String && x.isNotEmpty) x,
      ],
      tanggalLahir: s('tanggal_lahir') == null
          ? null
          : DateTime.tryParse(s('tanggal_lahir')!),
      penghasilanOrangTua: p['penghasilan_orang_tua'] as num?,
      skorBahasa: (p['skor_bahasa'] as Map?)?.cast<String, dynamic>(),
      kewarganegaraan: s('kewarganegaraan'),
      berkasDiunggah: _berkas,
      jenjangTuju: [
        for (final x in tuju)
          if (x is String) x,
      ],
    );
  }

  /// Saran pertanyaan dari basis data di ponsel (tanpa jaringan, tanpa model): beasiswa paling cocok dan tenggat terdekat.
  List<String> saranData() {
    if (!siap) return const [];
    final hasil = hitung();
    if (hasil.isEmpty) return const [];
    final cocok = [...hasil]
      ..sort((a, b) => (b.m.skor ?? 0).compareTo(a.m.skor ?? 0));
    final sekarang = DateTime.now();
    final dekat =
        hasil.where((x) => x.tenggat?.isAfter(sekarang) ?? false).toList()
          ..sort((a, b) => a.tenggat!.compareTo(b.tenggat!));
    return [
      'Syarat lengkap ${cocok.first.b['nama']}',
      if (dekat.isNotEmpty) 'Kapan tenggat ${dekat.first.b['nama']}?',
      if (cocok.length > 1)
        'Bandingkan ${cocok[0].b['nama']} dan ${cocok[1].b['nama']}',
    ];
  }

  List<HasilLokal> hitung([DateTime? sekarang]) {
    final hari0 = sekarang ?? DateTime.now();
    final hari = DateTime(hari0.year, hari0.month, hari0.day);
    if (_hasil != null && _hari == hari) return _hasil!;
    final profil = _profilKelayakan();
    final pl = (_profil?['profil_lanjutan'] as Map?)?.cast<String, dynamic>();
    final kuat = kekuatanProfil(
      profil.ipk,
      pl,
      profil.skorBahasa == null || profil.skorBahasa!.isEmpty
          ? null
          : profil.skorBahasa,
    );
    _kekuatan = kuat;
    final hasil = <HasilLokal>[];
    for (final b in _beasiswa) {
      final tg = b['tenggat'] == null
          ? null
          : DateTime.parse(b['tenggat'] as String);
      if (tg != null && tg.isBefore(hari)) continue;
      final syarat = <Syarat>[
        for (final s in (b['syarat'] as List? ?? const []))
          ((s as List)[0] as String, (s[1] as Map?)?.cast<String, dynamic>()),
      ];
      final h = nilaiKelayakan(_tabel!, syarat, profil, hari);
      final m = metrik(h.skor, h.alasan, h.catatan);
      final est = estimasiPeluang(
        kategori: h.kategori,
        adaSyaratTerukur: m.total > 0,
        nama: b['nama'] as String,
        penyelenggara: b['penyelenggara'] as String?,
        luarNegeri: (b['luar_negeri'] ?? false) as bool,
        kekuatan: kuat,
        dasarStatistik: (b['dasar_statistik'] as num?)?.toDouble(),
        jumlahSyarat: m.total,
      );
      hasil.add(HasilLokal(b, h, m, est));
    }
    const urutan = {memenuhi: 0, hampir: 1, belum: 2};
    // skor urutan memakai faktor kepercayaan seperti backend; kategori dan skor yang ditampilkan tidak berubah
    double skorUrut(HasilLokal x) =>
        x.h.skor *
        kepercayaan(x.h.jumlahTerukur) *
        (bedaTarget(profil, x.b['syarat'] as List?) ? pengaliBedaTujuan : 1.0);
    hasil.sort((a, b) {
      final k = urutan[a.h.kategori]!.compareTo(urutan[b.h.kategori]!);
      if (k != 0) return k;
      final s = skorUrut(b).compareTo(skorUrut(a));
      if (s != 0) return s;
      return (a.tenggat ?? DateTime(9999)).compareTo(
        b.tenggat ?? DateTime(9999),
      );
    });
    _hari = hari;
    return _hasil = buangGanda(
      hasil,
      (x) => (
        nama: '${x.b['nama'] ?? ''}',
        penyelenggara: x.b['penyelenggara'] as String?,
        tautan: x.b['tautan_resmi'] as String?,
      ),
    );
  }

  bool _wilayahSesuai(HasilLokal x, String? wilayah) {
    final luar = (x.b['luar_negeri'] ?? false) as bool;
    if (wilayah == 'luar') return luar;
    if (wilayah == 'dalam') return !luar;
    return true;
  }

  // ---------- pembacaan ----------

  Respons? layaniGet(String jalur, Map<String, dynamic>? query) {
    final c = chat.layaniGet(jalur, query);
    if (c != null) return c;
    if (!siap) return null;
    final q = query ?? const <String, dynamic>{};
    switch (jalur) {
      case '/me':
        return Respons(_profil, null);
      case '/me/dosen':
        final p = _profil;
        if (p?['peran'] != 'dosen' || !p!.containsKey('profil_dosen')) {
          return null; // paket lama tanpa profil dosen: pakai salinan jawaban server
        }
        return Respons(p['profil_dosen'], null);
      case '/rekomendasi':
        var daftar = hitung()
            .where((x) => _wilayahSesuai(x, q['wilayah'] as String?))
            .toList();
        if ('${q['tanpa_dilewati']}' == 'true') {
          daftar = daftar.where((x) => !_dilewati.contains(x.b['id'])).toList();
        }
        final kat = q['kategori'] as String?;
        if (kat != null && kat.isNotEmpty) {
          daftar = daftar.where((x) => x.h.kategori == kat).toList();
        }
        final minP = int.tryParse('${q['min_peluang'] ?? 0}') ?? 0;
        if (minP > 0) {
          daftar = daftar.where((x) => (x.estimasi ?? 0) >= minP).toList();
        }
        // Bawaan kecocokan: urutan hitung() (kategori lalu skor), sama dengan server.
        final urut = (q['urut'] ?? 'kecocokan') as String;
        if (urut == 'peluang') {
          daftar.sort((a, b) => (b.estimasi ?? -1).compareTo(a.estimasi ?? -1));
        } else if (urut == 'tenggat') {
          // Sesuai dulu (memenuhi, hampir, belum), lalu tenggat terdekat; tanpa tenggat di akhir kategorinya.
          const urutan = {memenuhi: 0, hampir: 1, belum: 2};
          daftar.sort((a, b) {
            final k = urutan[a.h.kategori]!.compareTo(urutan[b.h.kategori]!);
            if (k != 0) return k;
            final d = (a.tenggat ?? DateTime(9999)).compareTo(
              b.tenggat ?? DateTime(9999),
            );
            if (d != 0) return d;
            return b.h.skor.compareTo(a.h.skor);
          });
        }
        final batas = int.tryParse('${q['batas'] ?? 0}') ?? 0;
        if (batas > 0 && daftar.length > batas) {
          daftar = daftar.sublist(0, batas);
        }
        return Respons([
          for (final x in daftar)
            {
              'beasiswa': x.ringkas,
              ...x.kartu,
              'alasan': x.h.alasan,
              'catatan_kekurangan': x.h.catatan,
              'tenggat': x.b['tenggat'],
            },
        ], null);
      case '/rekomendasi/ringkasan':
        final hasil = {memenuhi: 0, hampir: 0, belum: 0};
        for (final x in hitung().where(
          (x) => _wilayahSesuai(x, q['wilayah'] as String?),
        )) {
          hasil[x.h.kategori] = hasil[x.h.kategori]! + 1;
        }
        return Respons(hasil, null);
      case '/beasiswa':
        return _jelajah(q);
      case '/beasiswa/negara':
        return _negara();
      case '/beasiswa/provinsi':
        return _provinsi();
      case '/me/tersimpan':
        return Respons([
          for (final x in hitung().where((x) => _tersimpan.contains(x.b['id'])))
            {'beasiswa': x.ringkas},
        ], null);
      case '/chat/status':
        return Respons({'tersedia': true}, null);
      case '/me/kalender':
        return _kalender(q);
    }
    final d = RegExp(r'^/beasiswa/([^/]+)$').firstMatch(jalur);
    if (d != null) return _detail(d.group(1)!);
    return null;
  }

  static const _dapatDikejar = {
    'ipk_minimum',
    'sertifikat_bahasa',
    'semester_minimum',
    'berkas_pendukung',
  };

  /// Detail beasiswa dari paket lokal, dinilai terhadap profil di ponsel.
  Respons? _detail(String id) {
    final x = hitung().where((e) => e.b['id'] == id).firstOrNull;
    if (x == null) return null;
    final syarat = (x.b['syarat'] as List? ?? const []);
    final dasar = (x.b['dasar_statistik'] as num?)?.toDouble();
    final tingkat = dasar != null
        ? null
        : tingkatPersaingan(
            '${x.b['nama']}',
            x.b['penyelenggara'] as String?,
            (x.b['luar_negeri'] ?? false) as bool,
          );
    return Respons({
      ...x.ringkas,
      ...x.kartu,
      'manfaat': x.b['manfaat'],
      'tanggal_diperiksa': x.b['tanggal_diperiksa'],
      'persyaratan': [
        for (var i = 0; i < syarat.length; i++)
          {
            'jenis': (syarat[i] as List)[0],
            'nilai_batas': syarat[i][1],
            'dapat_dikejar': _dapatDikejar.contains((syarat[i] as List)[0]),
            'status': i < x.h.rincian.length ? x.h.rincian[i]?.status : null,
            'catatan': i < x.h.rincian.length
                ? (x.h.rincian[i]?.status == 'terpenuhi'
                      ? x.h.rincian[i]?.alasan
                      : x.h.rincian[i]?.kekurangan)
                : null,
          },
      ],
      'berkas_wajib': x.b['berkas_wajib'] ?? const [],
      'alasan': x.h.alasan,
      'catatan_kekurangan': x.h.catatan,
      'alasan_peluang': x.estimasi == null
          ? const <String>[]
          : alasanPeluang(
              x.h.kategori,
              tingkat,
              _kekuatan,
              dasar != null,
              x.m.total < syaratCukup,
            ),
      'dasar_peluang': dasar != null ? 'statistik' : 'perkiraan',
      'statistik_seleksi': x.b['statistik'] ?? const [],
      'tingkat_persaingan': tingkat,
    }, null);
  }

  String _iso(DateTime d) =>
      '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

  /// Kalender: tenggat beasiswa tersimpan dan rekomendasi (memenuhi atau hampir) pada rentang yang diminta.
  Respons _kalender(Map<String, dynamic> q) {
    final sekarang = DateTime.now();
    final hariIni = DateTime(sekarang.year, sekarang.month, sekarang.day);
    final dari = DateTime.tryParse('${q['dari'] ?? ''}') ?? hariIni;
    final sampai =
        DateTime.tryParse('${q['sampai'] ?? ''}') ??
        hariIni.add(const Duration(days: 120));
    final acara = <Map<String, dynamic>>[];
    var rekom = 0;
    for (final x in hitung()) {
      final tg = x.tenggat;
      if (tg == null || tg.isBefore(dari) || tg.isAfter(sampai)) continue;
      final simpan = _tersimpan.contains(x.b['id']);
      if (simpan) {
        acara.add({
          'jenis': 'tenggat',
          'tanggal': _iso(tg),
          'judul': x.b['nama'],
          'ref_id': x.b['id'],
          'selesai': false,
        });
      } else if (x.h.kategori != belum && !tg.isBefore(hariIni) && rekom < 60) {
        rekom++;
        acara.add({
          'jenis': 'rekomendasi',
          'tanggal': _iso(tg),
          'judul': x.b['nama'],
          'ref_id': x.b['id'],
          'selesai': false,
          'kategori': x.h.kategori,
        });
      }
    }
    acara.sort((a, b) => '${a['tanggal']}'.compareTo('${b['tanggal']}'));
    return Respons(acara, null);
  }

  /// Negara yang punya beasiswa beserta jumlahnya, terbanyak dahulu; bentuknya sama dengan server.
  Respons _negara() {
    final jumlah = <String, int>{};
    final luar = <String, bool>{};
    for (final x in hitung()) {
      final n = '${x.b['negara'] ?? ''}'.trim();
      if (n.isEmpty) continue;
      jumlah[n] = (jumlah[n] ?? 0) + 1;
      luar[n] = (x.b['luar_negeri'] ?? false) as bool;
    }
    final urut = jumlah.keys.toList()
      ..sort((a, b) {
        final j = jumlah[b]!.compareTo(jumlah[a]!);
        return j != 0 ? j : a.compareTo(b);
      });
    return Respons([
      for (final n in urut)
        {'negara': n, 'jumlah': jumlah[n], 'luar_negeri': luar[n]},
    ], null);
  }

  Respons _provinsi() {
    final jumlah = <String, int>{};
    for (final x in hitung()) {
      final p = '${x.b['provinsi'] ?? ''}';
      if (p.isNotEmpty) jumlah[p] = (jumlah[p] ?? 0) + 1;
    }
    final urut = jumlah.keys.toList()
      ..sort((a, b) {
        final j = jumlah[b]!.compareTo(jumlah[a]!);
        return j != 0 ? j : a.compareTo(b);
      });
    return Respons([
      for (final p in urut) {'provinsi': p, 'jumlah': jumlah[p]},
    ], null);
  }

  Respons _jelajah(Map<String, dynamic> q) {
    var daftar = hitung()
        .where((x) => _wilayahSesuai(x, q['wilayah'] as String?))
        .toList();
    final negara = '${q['negara'] ?? ''}'.toLowerCase();
    if (negara.isNotEmpty) {
      daftar = daftar
          .where((x) => '${x.b['negara'] ?? ''}'.toLowerCase() == negara)
          .toList();
    }
    final provinsi = '${q['provinsi'] ?? ''}';
    if (provinsi.isNotEmpty) {
      daftar = daftar.where((x) => x.b['provinsi'] == provinsi).toList();
    }
    final kata = ('${q['q'] ?? ''}').toLowerCase().trim();
    if (kata.isNotEmpty) {
      daftar = daftar
          .where(
            (x) =>
                '${x.b['nama']} ${x.b['penyelenggara'] ?? ''} ${x.b['negara'] ?? ''}'
                    .toLowerCase()
                    .contains(kata),
          )
          .toList();
    }
    final jenjang = '${q['jenjang'] ?? ''}';
    if (jenjang.isNotEmpty) {
      daftar = daftar
          .where(
            (x) => ((x.b['jenjang'] as List?) ?? const []).contains(jenjang),
          )
          .toList();
    }
    daftar.sort(
      (a, b) =>
          (a.tenggat ?? DateTime(9999)).compareTo(b.tenggat ?? DateTime(9999)),
    );
    final batas = int.tryParse('${q['batas'] ?? 20}') ?? 20;
    final awal = int.tryParse('${q['kursor'] ?? 0}') ?? 0;
    final halaman = daftar.skip(awal).take(batas).toList();
    final berikut = awal + batas < daftar.length ? '${awal + batas}' : null;
    return Respons(
      [
        for (final x in halaman) {...x.ringkas, ...x.kartu},
      ],
      {'kursor_berikut': berikut},
    );
  }

  // ---------- penulisan ----------

  Respons? layaniTulis(String metode, String jalur, Object? body) {
    final c = chat.layaniTulis(metode, jalur, body);
    if (c != null) return c;
    if (!siap) return null;
    if (metode == 'PUT' &&
        jalur == '/me/profil' &&
        body is Map<String, dynamic>) {
      final dasar = {for (final k in body.keys) k: _profil![k]};
      _profil = {..._profil!, ...body};
      _hasil = null;
      _tulis('profil.json', _profil);
      _antre(metode, jalur, body, dasar: dasar);
      return Respons(_profil, null);
    }
    if (metode == 'PUT' &&
        jalur == '/me/dosen' &&
        body is Map<String, dynamic> &&
        _profil!['peran'] == 'dosen') {
      final lama = (_profil!['profil_dosen'] as Map?)?.cast<String, dynamic>();
      final baru = {...?lama, ...body};
      if (lama?['orcid'] != body['orcid'] ||
          lama?['openalex_id'] != body['openalex_id']) {
        // ringkasan publikasi milik identitas lama tidak lagi berlaku, sama dengan server
        baru['publikasi'] = null;
        baru['publikasi_diperbarui'] = null;
      }
      perbaruiProfilDosen(baru);
      _antre(
        metode,
        jalur,
        body,
        dasar: {for (final k in body.keys) k: lama?[k]},
      );
      return Respons(baru, null);
    }
    if (_ubahInteraksi(metode, jalur, body)) {
      _antre(metode, jalur, body);
      return Respons({}, null);
    }
    if (metode == 'POST' && jalur == '/rekomendasi/hitung-ulang') {
      _hasil = null;
      return layaniGet('/rekomendasi', const {});
    }
    if (metode == 'POST' && jalur == '/chat' && body is Map) {
      if (adaModelAi() && !aktif.value) {
        return null; // jaringan putus tetapi model siap: biarkan jalur model menjawab
      }
      final j = _jawabChat('${body['pesan'] ?? ''}');
      chat.catatChat({...j, 'sesi_id': body['sesi_id'], 'lokal': true});
      return Respons(j, null);
    }
    return null;
  }

  // ---------- chatbot lokal ----------

  /// Tautan laman resmi beasiswa yang namanya sama dengan [nama], dari paket lokal.
  String? tautanResmi(String nama) {
    for (final b in _beasiswa) {
      if (b['nama'] == nama) return b['tautan_resmi'] as String?;
    }
    return null;
  }

  /// Beasiswa yang dipakai pada konteks terakhir (untuk ditampilkan sebagai sumber jawaban).
  List<Map<String, dynamic>> sumberTerakhir = const [];

  /// Alat simulasi: hitung ulang rekomendasi bila IPK diganti, tanpa mengubah profil.
  String _simulasiIpk(double ipk) {
    final hari0 = DateTime.now();
    final hari = DateTime(hari0.year, hari0.month, hari0.day);
    final profil = _profilKelayakan().salin(ipk: ipk);
    final hitungan = {memenuhi: 0, hampir: 0, belum: 0};
    final baru = <(String, String, int?)>[];
    final lama = {for (final x in hitung()) '${x.b['id']}': x.h.kategori};
    for (final b in _beasiswa) {
      final tg = b['tenggat'] == null
          ? null
          : DateTime.parse(b['tenggat'] as String);
      if (tg != null && tg.isBefore(hari)) continue;
      final syarat = <Syarat>[
        for (final x in (b['syarat'] as List? ?? const []))
          ((x as List)[0] as String, (x[1] as Map?)?.cast<String, dynamic>()),
      ];
      final h = nilaiKelayakan(_tabel!, syarat, profil, hari);
      hitungan[h.kategori] = hitungan[h.kategori]! + 1;
      if (lama['${b['id']}'] != null &&
          lama['${b['id']}'] != memenuhi &&
          h.kategori == memenuhi) {
        baru.add(('${b['nama']}', h.kategori, null));
      }
    }
    final buf = StringBuffer(
      'HASIL ALAT SIMULASI (dihitung di ponsel): bila IPK $ipk, memenuhi ${hitungan[memenuhi]}, hampir memenuhi ${hitungan[hampir]}, belum memenuhi ${hitungan[belum]}.',
    );
    if (baru.isNotEmpty) {
      buf.write(
        ' Beasiswa yang baru menjadi memenuhi: ${baru.take(5).map((e) => e.$1).join('; ')}.',
      );
    }
    return buf.toString();
  }

  /// Profil singkat untuk model AI, tanpa nama, tanggal lahir, dan nomor identitas. Dosen memakai profil akademiknya,
  /// sama dengan Asisten di server.
  String _profilUntukModel() {
    final p = _profil ?? const {};
    final d = (p['profil_dosen'] as Map?)?.cast<String, dynamic>();
    final Map<String, dynamic> isi;
    if (p['peran'] == 'dosen') {
      isi = {
        'peran': 'dosen',
        if (d == null) 'catatan': 'profil akademik belum diisi',
        'jabatan fungsional': d?['jabatan_fungsional'],
        'status kepegawaian': d?['status_kepegawaian'],
        'tahun mulai mengabdi': d?['tahun_mulai_mengabdi'],
        'pendidikan terakhir': d?['pendidikan_terakhir'],
        'IPK': d?['ipk_terakhir'],
        'bidang ilmu': d?['bidang_ilmu'],
        'minat riset': (d?['minat_riset'] as List?)?.join('; '),
        'jenjang target': d?['jenjang_target'],
        'tujuan studi': d?['tujuan_studi'],
        'negara tujuan': (d?['negara_tujuan'] as List?)?.join('; '),
        'jumlah publikasi': (d?['publikasi'] as Map?)?['jumlah_karya'],
      };
    } else {
      isi = {
        'peran': 'mahasiswa',
        'jenjang': p['jenjang'],
        'semester': p['semester'],
        'IPK': p['ipk'],
        'program studi': p['program_studi'],
      };
    }
    return [
      for (final e in {...isi, 'kota': p['kota_domisili']}.entries)
        if (e.value != null && '${e.value}'.isNotEmpty) '${e.key} ${e.value}',
    ].join(', ');
  }

  /// Beasiswa di negara yang disebut [pesan], yang paling mungkin cocok lebih dulu; kosong bila tidak ada yang disebut.
  List<HasilLokal> _diNegara(String pesan, List<HasilLokal> semua) {
    final t = pesan.toLowerCase();
    final disebut = <String, bool>{};
    bool cocok(HasilLokal x) {
      final n = '${x.b['negara'] ?? ''}'.trim().toLowerCase();
      return n.isNotEmpty &&
          disebut.putIfAbsent(
            n,
            () => RegExp('\\b${RegExp.escape(n)}\\b').hasMatch(t),
          );
    }

    return semua.where(cocok).toList()
      ..sort((a, b) => (b.estimasi ?? -1).compareTo(a.estimasi ?? -1));
  }

  /// Ringkasan data untuk model AI: profil singkat dan beasiswa yang relevan dengan [pesan].
  String konteksChat(String pesan) {
    final t = pesan.toLowerCase();
    final semua = hitung();
    final buf = StringBuffer('Profil: ${_profilUntukModel()}.\n');
    final memori = chat.ringkasMemori();
    if (memori.isNotEmpty) {
      buf.writeln('Memori tentang pengguna:\n- ${memori.join('\n- ')}');
    }
    final disebut = semua
        .where((x) {
          final kata = ('${x.b['nama']}')
              .toLowerCase()
              .split(RegExp(r'\s+'))
              .where(
                (k) =>
                    k.length > 3 &&
                    !{'beasiswa', 'program', 'untuk', 'tahun'}.contains(k),
              )
              .take(2)
              .toList();
          return kata.isNotEmpty && kata.every(t.contains);
        })
        .take(2)
        .toList();
    final pilih = <HasilLokal>[
      ...disebut,
      ..._diNegara(pesan, semua).where((x) => !disebut.contains(x)).take(4),
    ];
    final urut =
        semua.where((x) => x.h.kategori != belum && !pilih.contains(x)).toList()
          ..sort((a, b) => (b.estimasi ?? -1).compareTo(a.estimasi ?? -1));
    if (RegExp(r'tenggat|deadline|kapan').hasMatch(t)) {
      final dekat =
          semua
              .where(
                (x) =>
                    x.tenggat != null &&
                    x.h.kategori != belum &&
                    !pilih.contains(x),
              )
              .toList()
            ..sort((a, b) => a.tenggat!.compareTo(b.tenggat!));
      pilih.addAll(dekat.take(4));
    }
    pilih.addAll(urut.take(6 - pilih.length.clamp(0, 5)));
    buf.writeln('Beasiswa:');
    for (final x in pilih) {
      final syarat = [
        for (final s in (x.b['syarat'] as List? ?? const []).take(
          disebut.contains(x) ? 12 : 4,
        ))
          '${(s as List)[0]} ${jsonEncode(s[1])}',
      ];
      buf.writeln(
        '- ${x.b['nama']} | ${x.b['penyelenggara'] ?? 'penyelenggara belum tercatat'} | negara ${x.b['negara'] ?? 'belum tercatat'} | tenggat ${_tgl(x.b['tenggat'] as String?)} | kategori ${x.h.kategori.replaceAll('_', ' ')} | estimasi peluang ${x.estimasi ?? 'belum ada'} persen (perkiraan) | syarat: ${syarat.join('; ')}',
      );
    }
    sumberTerakhir = [
      for (final x in pilih)
        {
          'id': x.b['id'],
          'nama': x.b['nama'],
          'tautan_resmi': x.b['tautan_resmi'],
        },
    ];
    final m = RegExp(
      r'ipk\s*(?:menjadi|jadi|naik|=|di|ke)?\s*(\d)[.,](\d{1,2})',
    ).firstMatch(t);
    if (m != null &&
        RegExp(r'jika|kalau|andai|seandainya|bagaimana').hasMatch(t)) {
      final ipk = double.tryParse('${m.group(1)}.${m.group(2)}');
      if (ipk != null && ipk >= 0 && ipk <= 4) buf.writeln(_simulasiIpk(ipk));
    }
    return buf.toString();
  }

  String _tgl(String? iso) {
    if (iso == null) return 'belum diumumkan';
    final d = DateTime.parse(iso);
    const bln = [
      'Januari',
      'Februari',
      'Maret',
      'April',
      'Mei',
      'Juni',
      'Juli',
      'Agustus',
      'September',
      'Oktober',
      'November',
      'Desember',
    ];
    return '${d.day} ${bln[d.month - 1]} ${d.year}';
  }

  Map<String, dynamic> _jawabChat(String pesan) {
    final t = pesan.toLowerCase();
    final semua = hitung();
    final rujukan = <HasilLokal>[];
    String jawab;
    final sebut = semua
        .where((x) {
          final nama = ('${x.b['nama']}').toLowerCase();
          final kata = nama
              .split(RegExp(r'\s+'))
              .where(
                (k) =>
                    k.length > 3 &&
                    !{'beasiswa', 'program', 'untuk', 'tahun'}.contains(k) &&
                    // nama negara saja menunjuk banyak program, bukan program ini
                    k != '${x.b['negara'] ?? ''}'.toLowerCase(),
              )
              .toList();
          return t.contains(nama) ||
              (kata.isNotEmpty && kata.take(2).every(t.contains));
        })
        .take(2)
        .toList();
    String baris(HasilLokal x) =>
        '- ${x.b['nama']} (${x.b['penyelenggara'] ?? 'penyelenggara belum tercatat'}), tenggat ${_tgl(x.b['tenggat'] as String?)}';
    if (sebut.isNotEmpty &&
        (t.contains('syarat') ||
            t.contains('info') ||
            t.contains('detail') ||
            t.contains('tentang') ||
            sebut.length == 1)) {
      final x = sebut.first;
      rujukan.add(x);
      final syarat = [
        for (final s in (x.b['syarat'] as List? ?? const []))
          '${(s as List)[0]}: ${jsonEncode(s[1])}',
      ];
      jawab =
          '${x.b['nama']} diselenggarakan ${x.b['penyelenggara'] ?? 'penyelenggara belum tercatat'}. Tenggat ${_tgl(x.b['tenggat'] as String?)}. '
          'Kategori untukmu: ${x.h.kategori.replaceAll('_', ' ')}. '
          '${syarat.isEmpty ? 'Syarat belum tercatat, periksa laman resmi.' : 'Syarat tercatat: ${syarat.join('; ')}.'}';
    } else if (RegExp(r'tenggat|deadline|kapan|batas').hasMatch(t)) {
      final dekat =
          semua
              .where((x) => x.tenggat != null && x.h.kategori != belum)
              .toList()
            ..sort((a, b) => a.tenggat!.compareTo(b.tenggat!));
      rujukan.addAll(dekat.take(3));
      jawab = dekat.isEmpty
          ? 'Belum ada beasiswa bertenggat yang sesuai di data lokal.'
          : 'Tenggat terdekat yang sesuai untukmu:\n${dekat.take(3).map(baris).join('\n')}';
    } else if (_diNegara(pesan, semua) case final n when n.isNotEmpty) {
      rujukan.addAll(n.take(3));
      jawab =
          'Beasiswa di ${n.first.b['negara']} yang tersimpan di ponsel:\n${n.take(3).map(baris).join('\n')}';
    } else if (RegExp(r'luar negeri|abroad|overseas').hasMatch(t)) {
      final l = semua
          .where(
            (x) =>
                (x.b['luar_negeri'] ?? false) as bool && x.h.kategori != belum,
          )
          .take(3)
          .toList();
      rujukan.addAll(l);
      jawab = l.isEmpty
          ? 'Belum ada beasiswa luar negeri yang sesuai di data lokal.'
          : 'Beasiswa luar negeri yang mungkin cocok:\n${l.map(baris).join('\n')}';
    } else {
      final urut = semua.where((x) => x.h.kategori != belum).toList()
        ..sort((a, b) => (b.estimasi ?? -1).compareTo(a.estimasi ?? -1));
      rujukan.addAll(urut.take(3));
      jawab = urut.isEmpty
          ? 'Belum ada rekomendasi di data lokal. Lengkapi profil lalu sinkronkan saat ada jaringan.'
          : 'Mode luring: saya menjawab dari data di perangkat, bukan dari layanan AI. Beasiswa yang paling mungkin cocok:\n${urut.take(3).map(baris).join('\n')}';
    }
    jawab += '\nHasil ini bantuan memilih dan bukan jaminan diterima. Saat ada jaringan, Asisten dapat menjawab lebih lengkap.';
    return {
      'id':
          '00000000-0000-4000-8000-${DateTime.now().millisecondsSinceEpoch.toRadixString(16).padLeft(12, '0')}',
      'pesan': pesan,
      'jawaban': jawab,
      'sumber': 'lokal',
      'waktu': DateTime.now().toIso8601String(),
      'rujukan': [
        for (final x in rujukan)
          {
            'id': x.b['id'],
            'nama': x.b['nama'],
            'tautan_resmi': x.b['tautan_resmi'],
          },
      ],
    };
  }
}
