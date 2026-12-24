import 'dart:async';

import 'package:flutter/widgets.dart';
import 'package:get/get.dart';

import '../features/auth/presentation/auth_controller.dart';
import '../features/dokumen/data/dokumen_repository.dart';
import 'api_client.dart';
import 'cache_lokal.dart';
import 'dependensi.dart';
import 'format.dart';
import 'lokal/mesin_lokal.dart';

enum StatusSinkron { diam, luring, mengirim, selesai, bentrok }

/// Mengawasi sambungan ke server. Saat terputus, aplikasi memakai data di ponsel dan mencoba menyambung lagi berkala;
/// begitu tersambung, perubahan yang tertunda dikirim lebih dulu, lalu data terbaru (termasuk beasiswa hasil pemantauan
/// baru) diunduh dan layar disegarkan.
class SinkronController extends GetxService with WidgetsBindingObserver {
  final _m = Get.find<MesinLokal>();
  final _cache = Get.find<CacheLokal>();
  ApiClient get _api => Get.find<ApiClient>();

  final status = StatusSinkron.diam.obs;
  final teks = ''.obs;
  final menunggu = 0.obs;

  Timer? _coba;
  Timer? _sembunyi;
  int _ke = 0;
  int _dikirim = 0;
  bool _pernahLuring = false;
  bool _sibuk = false;

  static const _jeda = [5, 10, 20, 40, 60];
  static const _kedaluwarsa = Duration(minutes: 30);

  @override
  void onInit() {
    super.onInit();
    WidgetsBinding.instance.addObserver(this);
    for (final l in _pendengar) {
      l.addListener(_hitung);
    }
    _m.sedangSinkron.addListener(_sinkronBerubah);
    _hitung();
    // Data disegarkan begitu sesi dikenali, baik saat aplikasi dibuka maupun sesudah masuk.
    ever(Get.find<AuthController>().state, (s) {
      if (s.status == StatusAuth.masuk) mulai();
    });
  }

  @override
  void onClose() {
    WidgetsBinding.instance.removeObserver(this);
    for (final l in _pendengar) {
      l.removeListener(_hitung);
    }
    _m.sedangSinkron.removeListener(_sinkronBerubah);
    _coba?.cancel();
    _sembunyi?.cancel();
    super.onClose();
  }

  List<ValueNotifier<Object?>> get _pendengar => [
    _cache.luring,
    _m.aktif,
    _m.menunggu,
    _m.bentrok,
    _m.terakhirSinkron,
  ];

  bool get _luring => _m.aktif.value || _cache.luring.value;

  static String waktuData(DateTime? w) => w == null
      ? 'Belum ada data tersimpan'
      : 'Data per ${w.day} ${bulanPendek(w.month)}, ${w.hour.toString().padLeft(2, '0')}.${w.minute.toString().padLeft(2, '0')}';

  void _hitung() {
    menunggu.value = _m.menunggu.value;
    if (_m.sedangSinkron.value) return;
    if (_luring) {
      _pernahLuring = true;
      _sembunyi?.cancel();
      teks.value = _m.aktif.value
          ? 'Mode luring. ${waktuData(_m.terakhirSinkron.value)}'
          : 'Tidak tersambung. ${waktuData(_m.terakhirSinkron.value)}';
      status.value = StatusSinkron.luring;
      if (!_m.aktif.value) _jadwalkan();
      return;
    }
    _coba?.cancel();
    _coba = null;
    if (_m.bentrok.value.isNotEmpty) {
      final n = _m.bentrok.value.length;
      teks.value = n == 1
          ? '1 data berbeda dengan yang di server'
          : '$n data berbeda dengan yang di server';
      status.value = StatusSinkron.bentrok;
    } else if (status.value != StatusSinkron.selesai) {
      status.value = StatusSinkron.diam;
    }
  }

  void _sinkronBerubah() {
    if (_m.sedangSinkron.value) {
      _dikirim = _m.menunggu.value;
      // Sinkron berkala tanpa perubahan tertunda tidak perlu diumumkan.
      if (_dikirim == 0 && !_pernahLuring) return;
      _sembunyi?.cancel();
      teks.value = _dikirim > 0
          ? 'Tersambung lagi. Mengirim $_dikirim perubahan'
          : 'Tersambung lagi. Memuat data terbaru';
      status.value = StatusSinkron.mengirim;
      return;
    }
    final diumumkan = status.value == StatusSinkron.mengirim;
    status.value = StatusSinkron.diam;
    _hitung();
    if (!diumumkan || status.value != StatusSinkron.diam) return;
    if (_m.menunggu.value > 0) return;
    _pernahLuring = false;
    final tolak = _m.ditolak;
    final baru = _m.beasiswaBaru;
    teks.value = tolak.isNotEmpty
        ? 'Tidak diterima server: ${tolak.first}${tolak.length > 1 ? ' dan ${tolak.length - 1} lainnya' : ''}'
        : baru > 0
        ? 'Semua tersimpan. $baru beasiswa baru'
        : 'Semua tersimpan';
    status.value = StatusSinkron.selesai;
    _sembunyi?.cancel();
    _sembunyi = Timer(Duration(seconds: tolak.isEmpty ? 4 : 8), () {
      status.value = StatusSinkron.diam;
      _hitung();
    });
  }

  void _jadwalkan() {
    if (!_m.otomatis || (_coba?.isActive ?? false)) return;
    final detik = _jeda[_ke.clamp(0, _jeda.length - 1)];
    _coba = Timer(Duration(seconds: detik), () async {
      _ke++;
      _coba = null;
      if (!await sambungkan() && _luring && !_m.aktif.value) _jadwalkan();
    });
  }

  /// Memeriksa server lalu mengirim dan mengunduh. Benar bila berhasil. Saat mode luring dipilih, tidak menghubungi server.
  Future<bool> sambungkan() async {
    if (_sibuk || _m.aktif.value) return false;
    if (Get.find<AuthController>().status != StatusAuth.masuk) return false;
    _sibuk = true;
    try {
      if (!await _api.tersambung()) {
        _cache.luring.value = true;
        return false;
      }
      _cache.luring.value = false;
      _ke = 0;
      final lama = _m.terakhirSinkron.value;
      final ok = await _api.sinkronkan();
      if (Get.isRegistered<DokumenRepository>()) {
        unawaited(Get.find<DokumenRepository>().kirimTertunda());
      }
      // Hanya bila sebelumnya memakai data lama; menyegarkan saat semuanya baru akan mengganggu yang sedang dibaca.
      if (ok && lama != null) segarkanSesudahSinkron();
      return ok;
    } finally {
      _sibuk = false;
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused) {
      _coba?.cancel();
      _coba = null;
      return;
    }
    if (state == AppLifecycleState.resumed) mulai();
  }

  /// Dipanggil saat aplikasi dibuka: menyambung bila luring, ada perubahan tertunda, atau data sudah lama.
  void mulai() {
    if (!_m.otomatis || _m.aktif.value) return;
    final t = _m.terakhirSinkron.value;
    final lama = t == null || DateTime.now().difference(t) > _kedaluwarsa;
    if (_cache.luring.value || _m.menunggu.value > 0 || lama) {
      _ke = 0;
      unawaited(sambungkan());
    }
  }
}
