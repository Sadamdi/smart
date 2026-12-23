import 'dart:convert';
import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:path_provider/path_provider.dart';

import 'lokal/kotak_sandi.dart';

/// Cache respons GET di penyimpanan perangkat, supaya data terakhir tetap bisa dibaca saat tanpa jaringan.
/// Berisi data milik pengguna sendiri: tersegel dengan kunci perangkat dan dikosongkan saat keluar.
class CacheLokal {
  CacheLokal([this._folder, this.kotak]);

  final KotakSandi? kotak;

  Directory? _folder;

  /// Benar bila respons terakhir yang tampil berasal dari cache (jaringan tidak tersedia).
  final luring = ValueNotifier<bool>(false);

  Future<Directory> _dir() async {
    final d =
        _folder ??
        Directory('${(await getApplicationSupportDirectory()).path}/cache_api');
    if (!d.existsSync()) d.createSync(recursive: true);
    return _folder = d;
  }

  Future<File> _berkas(String kunci) async => File(
    '${(await _dir()).path}/${kunci.hashCode.toUnsigned(32).toRadixString(16)}.json',
  );

  Future<void> simpan(String kunci, Object? data, Object? meta) async {
    try {
      final teks = jsonEncode({'k': kunci, 'data': data, 'meta': meta});
      await (await _berkas(kunci))
          .writeAsString(await (kotak?.segel(teks) ?? Future.value(teks)));
    } on Object {
      // Cache hanya pelengkap; galat tulis diabaikan.
    }
  }

  /// Mengembalikan {data, meta} bila ada dan kuncinya cocok.
  Future<Map<String, dynamic>?> baca(String kunci) async {
    try {
      final f = await _berkas(kunci);
      if (!f.existsSync()) return null;
      final teks = await f.readAsString();
      final m = jsonDecode(
        await (kotak?.buka(teks) ?? Future.value(teks)),
      ) as Map<String, dynamic>;
      return m['k'] == kunci ? m : null;
    } on Object {
      return null;
    }
  }

  Future<void> bersihkan() async {
    luring.value = false;
    try {
      final d = await _dir();
      if (d.existsSync()) d.deleteSync(recursive: true);
      _folder = null;
    } on Object {
      // abaikan
    }
  }
}
