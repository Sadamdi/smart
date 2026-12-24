import 'dart:convert';

import 'package:cryptography/cryptography.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Tempat menyimpan kunci perangkat. Bawaannya Keystore Android lewat penyimpanan aman; tes memakai versi memori.
abstract class SimpananKunci {
  Future<String?> baca();
  Future<void> simpan(String nilai);
}

class SimpananKunciAman implements SimpananKunci {
  SimpananKunciAman([FlutterSecureStorage? s])
    : _s = s ?? const FlutterSecureStorage();

  final FlutterSecureStorage _s;
  static const _nama = 'kunci_data_lokal';

  @override
  Future<String?> baca() => _s.read(key: _nama);

  @override
  Future<void> simpan(String nilai) => _s.write(key: _nama, value: nilai);
}

class SimpananKunciMemori implements SimpananKunci {
  String? nilai;

  @override
  Future<String?> baca() async => nilai;

  @override
  Future<void> simpan(String n) async => nilai = n;
}

/// Menyegel data milik pengguna sebelum ditulis ke berkas ponsel (AES-256-GCM). Kuncinya acak, dibuat sekali per
/// pemasangan, dan disimpan di Keystore, jadi salinan berkas saja tidak dapat dibaca.
class KotakSandi {
  KotakSandi([SimpananKunci? simpanan])
    : _simpanan = simpanan ?? SimpananKunciAman();

  final SimpananKunci _simpanan;
  static const awalan = 'smartl1:';
  static final _aes = AesGcm.with256bits();

  Future<SecretKey>? _kunci;

  Future<SecretKey> _ambil() => _kunci ??= _muat().onError((e, s) {
    _kunci = null; // penyimpanan aman gagal sekali: coba lagi pada pemakaian berikutnya
    Error.throwWithStackTrace(e!, s);
  });

  Future<SecretKey> _muat() async {
    final ada = await _simpanan.baca();
    if (ada != null) return SecretKey(base64.decode(ada));
    final baru = await _aes.newSecretKey();
    await _simpanan.simpan(base64.encode(await baru.extractBytes()));
    return baru;
  }

  static bool tersegel(String isi) => isi.startsWith(awalan);

  Future<String> segelBiner(List<int> isi) async {
    final k = await _aes.encrypt(isi, secretKey: await _ambil());
    return '$awalan${base64.encode(k.concatenation())}';
  }

  Future<List<int>> bukaBiner(String isi) async {
    final k = SecretBox.fromConcatenation(
      base64.decode(isi.substring(awalan.length)),
      nonceLength: _aes.nonceLength,
      macLength: _aes.macAlgorithm.macLength,
    );
    return _aes.decrypt(k, secretKey: await _ambil());
  }

  Future<String> segel(String teks) => segelBiner(utf8.encode(teks));

  /// Berkas lama yang belum tersegel dikembalikan apa adanya; penulisan berikutnya menyegelnya.
  Future<String> buka(String isi) async =>
      tersegel(isi) ? utf8.decode(await bukaBiner(isi)) : isi;
}
