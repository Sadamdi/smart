import 'dart:async';
import 'dart:io';
import 'dart:typed_data';

import 'package:dio/dio.dart' show FormData, MultipartFile;
import 'package:get/get.dart' hide FormData, MultipartFile;
import 'package:path_provider/path_provider.dart';

import '../../../core/api_client.dart';
import '../../../core/lokal/kotak_sandi.dart';
import '../../auth/domain/pengguna.dart';
import '../../auth/presentation/auth_controller.dart';

/// Foto profil pengguna yang masuk. Salinannya di ponsel tersegel, jadi tetap tampil saat luring.
class FotoController extends GetxService {
  FotoController({this.kotak, this._folder});

  final KotakSandi? kotak;
  Directory? _folder;
  final foto = Rxn<Uint8List>();
  String? _versi;
  Worker? _pantau;

  ApiClient get _api => Get.find<ApiClient>();
  AuthController get _auth => Get.find<AuthController>();

  @override
  void onInit() {
    super.onInit();
    _pantau = ever(_auth.state, (s) => unawaited(_selaraskan(s.pengguna)));
  }

  @override
  void onClose() {
    _pantau?.dispose();
    super.onClose();
  }

  Future<File?> _berkas() async {
    try {
      final d = _folder ??= await getApplicationSupportDirectory();
      return File('${d.path}/foto_profil.bin');
    } on Object {
      return null;
    }
  }

  Future<void> _selaraskan(Pengguna? p) async {
    if (p == null) return;
    final versi = p.fotoPada;
    if (versi == null) {
      if (_versi != null || foto.value != null) await bersihkan();
      return;
    }
    if (versi == _versi) return;
    final kunci = '${p.id}|$versi';
    final lama = await _bacaLokal(kunci);
    if (lama != null) {
      foto.value = lama;
      _versi = versi;
      return;
    }
    try {
      final isi = await _api.biner('/me/foto');
      if (isi == null || _auth.pengguna?.id != p.id) return;
      foto.value = isi;
      _versi = versi;
      await _tulisLokal(kunci, isi);
    } on Object {
      // Belum tersambung: inisial nama dipakai dulu, dicoba lagi saat data akun dimuat ulang.
    }
  }

  Future<Uint8List?> _bacaLokal(String kunci) async {
    final f = await _berkas();
    final k = kotak;
    if (f == null || k == null || !f.existsSync()) return null;
    try {
      final baris = (await f.readAsString()).split('\n');
      if (baris.first != kunci) return null;
      return Uint8List.fromList(await k.bukaBiner(baris[1]));
    } on Object {
      return null;
    }
  }

  Future<void> _tulisLokal(String kunci, Uint8List isi) async {
    final f = await _berkas();
    final k = kotak;
    if (f == null || k == null) return;
    try {
      await f.writeAsString('$kunci\n${await k.segelBiner(isi)}');
    } on Object {
      // Salinan ponsel hanya pelengkap.
    }
  }

  /// Mengirim foto yang sudah dipotong. Butuh sambungan ke server.
  Future<void> unggah(Uint8List jpeg) async {
    final r = await _api.post(
      '/me/foto',
      body: FormData.fromMap({
        'berkas': MultipartFile.fromBytes(jpeg, filename: 'foto.jpg'),
      }),
    );
    final p = Pengguna.fromJson(r.data as Map<String, dynamic>);
    foto.value = jpeg;
    _versi = p.fotoPada;
    await _tulisLokal('${p.id}|${p.fotoPada}', jpeg);
    _auth.perbaruiPengguna(p);
  }

  Future<void> hapus() async {
    final r = await _api.delete('/me/foto');
    await bersihkan();
    _auth.perbaruiPengguna(Pengguna.fromJson(r.data as Map<String, dynamic>));
  }

  Future<void> bersihkan() async {
    foto.value = null;
    _versi = null;
    final f = await _berkas();
    try {
      if (f != null && f.existsSync()) f.deleteSync();
    } on Object {
      // abaikan
    }
  }
}
