import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/lokal/model_ai.dart';

const _ponsel = PerangkatInfo(
  nama: 'Uji',
  ramMb: 8192,
  arm64: true,
  sdk: 34,
  soc: 'uji',
);

void main() {
  late Directory folder;
  late Set<String> terpasang;
  final pertama = katalogModelAi[0];
  final kedua = katalogModelAi[1];
  final ketiga = katalogModelAi[2];

  setUp(() {
    folder = Directory.systemTemp.createTempSync('smart_model_ai');
    terpasang = {pertama.berkas, kedua.berkas, ketiga.berkas};
  });
  tearDown(() => folder.deleteSync(recursive: true));

  /// Pengelola baru, seperti saat aplikasi dibuka ulang.
  Future<PengelolaModelAi> buka() async {
    final p = PengelolaModelAi(
      folder: folder,
      mulaiMesin: () async {},
      cekTerpasang: (b) async => terpasang.contains(b),
    )..perangkat.value = _ponsel;
    await p.muat();
    return p;
  }

  test('pilihan model tetap dipakai setelah aplikasi dibuka ulang', () async {
    final awal = await buka();
    expect(awal.aktifId.value, pertama.id);
    await awal.pakai(kedua);

    final ulang = await buka();
    expect(ulang.aktifId.value, kedua.id);
    expect(ulang.dipakai, isTrue);
  });

  test(
    'pilihan yang modelnya sudah tidak ada kembali ke model terpasang',
    () async {
      await (await buka()).pakai(kedua);
      terpasang = {ketiga.berkas};
      expect((await buka()).aktifId.value, ketiga.id);
      terpasang = {};
      expect((await buka()).aktifId.value, isNull);
    },
  );

  test('memuat ulang status tidak mengganti pilihan yang sedang dipakai', () async {
    final p = await buka();
    await p.pakai(ketiga);
    await p.muat();
    expect(p.aktifId.value, ketiga.id);
  });

  test('menghapus model aktif memindahkan dan menyimpan pilihan', () async {
    final p = await buka();
    await p.pakai(kedua);
    await p.hapus(kedua);
    expect(p.aktifId.value, pertama.id);
    terpasang.remove(kedua.berkas);
    expect((await buka()).aktifId.value, pertama.id);
  });
}
