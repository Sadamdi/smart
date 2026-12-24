import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../data/beasiswa_repository.dart';
import '../domain/beasiswa.dart';

class JelajahState {
  const JelajahState({
    this.items = const [],
    this.kursor,
    this.memuat = true,
    this.memuatLagi = false,
    this.galat,
    this.galatLagi,
    this.q = '',
    this.jenjang,
    this.wilayah = 'dalam',
    this.negara,
    this.daftarNegara = const [],
  });

  final List<BeasiswaRingkas> items;
  final String? kursor;
  final bool memuat;
  final bool memuatLagi;
  final String? galat;
  final String? galatLagi;
  final String q;
  final String? jenjang;
  final String wilayah;

  /// Negara tujuan terpilih pada tab Luar negeri.
  final String? negara;

  /// Semua negara luar negeri yang punya beasiswa terbit, terbanyak dahulu.
  final List<NegaraTujuan> daftarNegara;

  bool get adaLagi => kursor != null;

  JelajahState salin({
    List<BeasiswaRingkas>? items,
    Object? kursor = _tak,
    bool? memuat,
    bool? memuatLagi,
    Object? galat = _tak,
    Object? galatLagi = _tak,
    String? q,
    Object? jenjang = _tak,
    String? wilayah,
    Object? negara = _tak,
    List<NegaraTujuan>? daftarNegara,
  }) => JelajahState(
    items: items ?? this.items,
    kursor: identical(kursor, _tak) ? this.kursor : kursor as String?,
    memuat: memuat ?? this.memuat,
    memuatLagi: memuatLagi ?? this.memuatLagi,
    galat: identical(galat, _tak) ? this.galat : galat as String?,
    galatLagi: identical(galatLagi, _tak)
        ? this.galatLagi
        : galatLagi as String?,
    q: q ?? this.q,
    jenjang: identical(jenjang, _tak) ? this.jenjang : jenjang as String?,
    wilayah: wilayah ?? this.wilayah,
    negara: identical(negara, _tak) ? this.negara : negara as String?,
    daftarNegara: daftarNegara ?? this.daftarNegara,
  );
}

const _tak = Object();

/// Daftar Jelajah dengan pencarian, filter jenjang, dan paginasi kursor.
class JelajahController extends GetxController {
  final state = const JelajahState().obs;

  BeasiswaRepository get _repo => Get.find<BeasiswaRepository>();

  bool _diminta = false;

  Future<void> pastikan() => _diminta ? Future.value() : muat();

  /// Sesudah sinkron: daftar yang sudah digulir panjang dibiarkan agar posisi baca tidak hilang.
  Future<void> segarkan() async {
    if (!_diminta) return;
    await muatNegara();
    if (state.value.items.length <= 10) await muat();
  }

  void bersihkan() {
    _diminta = false;
    state.value = const JelajahState();
  }

  Future<void> muat() async {
    _diminta = true;
    if (state.value.wilayah == 'luar' && state.value.daftarNegara.isEmpty) {
      muatNegara();
    }
    state.value = state.value.salin(memuat: true, galat: null, galatLagi: null);
    final q = state.value.q;
    final jenjang = state.value.jenjang;
    final wilayah = state.value.wilayah;
    final negara = state.value.negara;
    try {
      final h = await _repo.daftar(
        q: q,
        jenjang: jenjang,
        wilayah: wilayah,
        negara: negara,
      );
      if (negara != state.value.negara ||
          q != state.value.q ||
          jenjang != state.value.jenjang ||
          wilayah != state.value.wilayah) {
        return; // sudah kedaluwarsa
      }
      state.value = state.value.salin(
        items: h.items,
        kursor: h.kursorBerikut,
        memuat: false,
      );
    } catch (e) {
      state.value = state.value.salin(memuat: false, galat: pesanGalat(e));
    }
  }

  /// Gagal memuat negara tidak menghalangi daftar beasiswanya.
  Future<void> muatNegara() async {
    try {
      final n = await _repo.negara();
      state.value = state.value.salin(
        daftarNegara: [
          for (final x in n)
            if (x.luarNegeri) x,
        ],
      );
    } catch (_) {}
  }

  Future<void> lagi() async {
    final s = state.value;
    if (s.memuat || s.memuatLagi || !s.adaLagi) return;
    state.value = s.salin(memuatLagi: true, galatLagi: null);
    try {
      final h = await _repo.daftar(
        q: s.q,
        jenjang: s.jenjang,
        wilayah: s.wilayah,
        negara: s.negara,
        kursor: s.kursor,
      );
      state.value = state.value.salin(
        items: [...state.value.items, ...h.items],
        kursor: h.kursorBerikut,
        memuatLagi: false,
      );
    } catch (e) {
      state.value = state.value.salin(
        memuatLagi: false,
        galatLagi: pesanGalat(e),
      );
    }
  }

  Future<void> cari(String q) {
    state.value = state.value.salin(q: q.trim());
    return muat();
  }

  Future<void> pilihWilayah(String wilayah) {
    if (state.value.wilayah == wilayah) return Future.value();
    state.value = state.value.salin(wilayah: wilayah, negara: null);
    return muat();
  }

  /// Dari halaman Cari dan Beranda: buka satu negara tanpa kata kunci dan saringan lama.
  Future<void> bukaNegara(String negara) {
    state.value = state.value.salin(
      wilayah: 'luar',
      negara: negara,
      jenjang: null,
      q: '',
    );
    return muat();
  }

  /// Membuka daftar beasiswa dalam negeri tanpa saringan lama.
  Future<void> bukaDalam() {
    state.value = state.value.salin(
      wilayah: 'dalam',
      negara: null,
      jenjang: null,
      q: '',
    );
    return muat();
  }

  Future<void> pilihNegara(String? negara) {
    state.value = state.value.salin(negara: negara);
    return muat();
  }

  Future<void> pilihJenjang(String? jenjang) {
    state.value = state.value.salin(jenjang: jenjang);
    return muat();
  }
}
