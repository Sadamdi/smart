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
    this.wilayah = 'semua',
    this.negara,
    this.provinsi,
    this.daftarNegara = const [],
    this.daftarProvinsi = const [],
  });

  final List<BeasiswaRingkas> items;
  final String? kursor;
  final bool memuat;
  final bool memuatLagi;
  final String? galat;
  final String? galatLagi;
  final String q;
  final String? jenjang;

  /// 'semua', 'dalam', atau 'luar' negeri.
  final String wilayah;

  /// Negara tujuan terpilih.
  final String? negara;

  /// Provinsi kantor penyelenggara terpilih, hanya untuk dalam negeri.
  final String? provinsi;

  /// Semua negara yang punya beasiswa terbit, terbanyak dahulu.
  final List<NegaraTujuan> daftarNegara;
  final List<NegaraTujuan> daftarProvinsi;

  List<NegaraTujuan> get negaraLuar => [
    for (final n in daftarNegara)
      if (n.luarNegeri) n,
  ];

  /// Titik di bola dunia dan pilihan di bawahnya menurut lingkup.
  List<NegaraTujuan> get tujuan => switch (wilayah) {
    'dalam' => daftarProvinsi,
    'luar' => negaraLuar,
    _ => daftarNegara,
  };

  String? get terpilih => wilayah == 'dalam' ? provinsi : negara;

  static int _jumlah(Iterable<NegaraTujuan> d) =>
      d.fold(0, (a, x) => a + x.jumlah);
  int get jumlahSemua => _jumlah(daftarNegara);
  int get jumlahLuar => _jumlah(negaraLuar);
  int get jumlahDalam => jumlahSemua - jumlahLuar;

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
    Object? provinsi = _tak,
    List<NegaraTujuan>? daftarNegara,
    List<NegaraTujuan>? daftarProvinsi,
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
    provinsi: identical(provinsi, _tak) ? this.provinsi : provinsi as String?,
    daftarNegara: daftarNegara ?? this.daftarNegara,
    daftarProvinsi: daftarProvinsi ?? this.daftarProvinsi,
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
    if (state.value.wilayah == 'dalam') await muatProvinsi();
    if (state.value.items.length <= 10) await muat();
  }

  void bersihkan() {
    _diminta = false;
    state.value = const JelajahState();
  }

  Future<void> muat() async {
    _diminta = true;
    if (state.value.daftarNegara.isEmpty) muatNegara();
    if (state.value.wilayah == 'dalam' && state.value.daftarProvinsi.isEmpty) {
      muatProvinsi();
    }
    state.value = state.value.salin(memuat: true, galat: null, galatLagi: null);
    final q = state.value.q;
    final jenjang = state.value.jenjang;
    final wilayah = state.value.wilayah;
    final negara = state.value.negara;
    final provinsi = state.value.provinsi;
    try {
      final h = await _repo.daftar(
        q: q,
        jenjang: jenjang,
        wilayah: wilayah == 'semua' ? null : wilayah,
        negara: negara,
        provinsi: provinsi,
      );
      if (provinsi != state.value.provinsi ||
          negara != state.value.negara ||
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
      state.value = state.value.salin(daftarNegara: n);
    } catch (_) {}
  }

  Future<void> muatProvinsi() async {
    try {
      final p = await _repo.provinsi();
      state.value = state.value.salin(daftarProvinsi: p);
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
        wilayah: s.wilayah == 'semua' ? null : s.wilayah,
        negara: s.negara,
        provinsi: s.provinsi,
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
    state.value = state.value.salin(
      wilayah: wilayah,
      negara: null,
      provinsi: null,
    );
    return muat();
  }

  /// Dari halaman Cari dan Beranda: buka satu negara tanpa kata kunci dan saringan lama.
  Future<void> bukaNegara(String negara) {
    if (negara == 'Indonesia') return bukaDalam();
    state.value = state.value.salin(
      wilayah: 'luar',
      negara: negara,
      provinsi: null,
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
      provinsi: null,
      jenjang: null,
      q: '',
    );
    return muat();
  }

  /// Memilih titik di bola dunia atau di daftar: provinsi bila lingkupnya dalam negeri, selain itu negara. Memilih
  /// Indonesia membuka lingkup dalam negeri; null kembali ke seluruh lingkup.
  Future<void> pilihTujuan(String? nama) {
    final s = state.value;
    if (nama == 'Indonesia' && s.wilayah != 'dalam') {
      return pilihWilayah('dalam');
    }
    state.value = s.wilayah == 'dalam'
        ? s.salin(provinsi: nama)
        : s.salin(negara: nama);
    return muat();
  }

  Future<void> pilihJenjang(String? jenjang) {
    state.value = state.value.salin(jenjang: jenjang);
    return muat();
  }
}
