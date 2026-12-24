import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:get/get.dart';
import 'package:path_provider/path_provider.dart';

import 'lokal/kotak_sandi.dart';

/// Pilihan kecil di perangkat: tampilan Rekomendasi, panduan yang sudah dilihat, dan pencarian terakhir. Pencarian
/// terakhir tersegel seperti data pribadi lain.
class PreferensiLokal extends GetxService {
  PreferensiLokal({this._folder, this.kotak});

  final KotakSandi? kotak;
  Directory? _folder;

  /// Salah bila penyimpanan tidak tersedia; panduan sekali tampil tidak dimunculkan agar tidak berulang terus.
  final siap = false.obs;

  /// Tampilan Rekomendasi: kartu atau daftar.
  final tampilan = 'kartu'.obs;
  final panduanKartuSelesai = false.obs;
  final cariTerakhir = <String>[].obs;

  static const batasCari = 6;

  @override
  void onInit() {
    super.onInit();
    unawaited(muat());
  }

  Future<File?> _berkas() async {
    try {
      final d = _folder ??= await getApplicationSupportDirectory();
      return File('${d.path}/preferensi.json');
    } on Object {
      return null;
    }
  }

  Future<void> muat() async {
    final f = await _berkas();
    if (f == null) return;
    try {
      if (f.existsSync()) {
        final teks = await f.readAsString();
        final m =
            jsonDecode(await (kotak?.buka(teks) ?? Future.value(teks))) as Map;
        if (m['tampilan'] == 'daftar') tampilan.value = 'daftar';
        panduanKartuSelesai.value = m['panduan_kartu'] == true;
        cariTerakhir.assignAll([
          for (final x in (m['cari'] as List? ?? const [])) '$x',
        ]);
      }
    } on Object {
      // Berkas rusak: pakai nilai bawaan.
    }
    siap.value = true;
  }

  Future<void> _simpan() async {
    final f = await _berkas();
    if (f == null) return;
    try {
      final teks = jsonEncode({
        'tampilan': tampilan.value,
        'panduan_kartu': panduanKartuSelesai.value,
        'cari': cariTerakhir.toList(),
      });
      await f.writeAsString(await (kotak?.segel(teks) ?? Future.value(teks)));
    } on Object {
      // Hanya pelengkap.
    }
  }

  Future<void> aturTampilan(String nilai) {
    tampilan.value = nilai;
    return _simpan();
  }

  Future<void> selesaikanPanduanKartu() {
    panduanKartuSelesai.value = true;
    return _simpan();
  }

  Future<void> catatCari(String kata) {
    final k = kata.trim();
    if (k.length < 2) return Future.value();
    cariTerakhir.assignAll(
      [
        k,
        for (final x in cariTerakhir)
          if (x.toLowerCase() != k.toLowerCase()) x,
      ].take(batasCari),
    );
    return _simpan();
  }

  Future<void> hapusCari(String kata) {
    cariTerakhir.remove(kata);
    return _simpan();
  }

  /// Saat keluar: riwayat pencarian milik akun itu dibuang, pilihan tampilan tetap.
  Future<void> bersihkanSesi() {
    cariTerakhir.clear();
    return _simpan();
  }
}
