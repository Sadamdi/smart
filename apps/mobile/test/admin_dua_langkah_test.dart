import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/token_storage.dart';
import 'package:smart_mobile/features/admin/data/dua_langkah_repository.dart';
import 'package:smart_mobile/features/admin/presentation/admin_page.dart';
import 'package:smart_mobile/features/admin/presentation/gerbang_dua_langkah.dart';

import 'helpers.dart';

Map<String, dynamic> _status({bool aktif = true, bool terverifikasi = false}) =>
    {'wajib': true, 'aktif': aktif, 'terverifikasi': terverifikasi};

Map<String, dynamic> _pengajuanJson() => {
  'id': 'p1',
  'status': 'menunggu',
  'alasan': 'Staf akademik yang mengelola data dosen',
  'catatan_keputusan': null,
  'instansi': {
    'id': 'i1',
    'nama': 'UIN Malang',
    'jenis': 'perguruan_tinggi',
    'domain_surel': 'uin-malang.ac.id',
    'status': 'menunggu',
  },
  'pemohon': {
    'id': 'u1',
    'nama': 'Rina',
    'email': 'rina@uin-malang.ac.id',
    'peran': 'dosen',
  },
  'domain_surel_cocok': true,
};

Map<String, Penangan> _rute({Map<String, dynamic>? status}) => {
  'GET /auth/dua-langkah/status': (o) => Balasan.ok(status ?? _status()),
  'POST /auth/dua-langkah/mulai': (o) => Balasan.ok({
    'rahasia': 'ABCDEFGHIJKLMNOP',
    'uri': 'otpauth://totp/SMART:admin?secret=ABCDEFGHIJKLMNOP',
  }),
  'POST /auth/dua-langkah/verifikasi': (o) =>
      (o.data as Map)['kode'] == '123456'
      ? Balasan.ok({
          'token_akses': 'akses-baru',
          'token_penyegar': 'penyegar-baru',
          'kedaluwarsa_detik': 900,
        })
      : Balasan.galat(
          422,
          'VALIDATION',
          'Kode verifikasi salah atau sudah dipakai',
        ),
  'GET /admin/laporan': (o) => Balasan.ok({
    'beasiswa_per_status': {'menunggu_validasi': 0},
    'sumber_per_status': {},
    'jumlah_sumber': 0,
    'jumlah_mahasiswa': 0,
  }),
  'GET /admin/antrean-validasi': (o) => Balasan.ok([]),
  'GET /admin/sumber': (o) => Balasan.ok([]),
  'GET /admin/pengajuan-peran': (o) => Balasan.ok([_pengajuanJson()]),
  'POST /admin/pengajuan-peran/p1/putuskan': (o) => Balasan.ok({}),
};

Future<(ServerPalsu, MemoryTokenStorage)> _buka(
  WidgetTester t, {
  Map<String, dynamic>? status,
  bool gerbang = true,
}) async {
  final s = ServerPalsu(_rute(status: status));
  final storage = MemoryTokenStorage(
    const PasanganToken(akses: 'a', penyegar: 'p'),
  );
  pasangGetUji(s, storage: storage);
  t.view.physicalSize = const Size(900 * 2, 1400 * 2);
  t.view.devicePixelRatio = 2;
  addTearDown(t.view.reset);
  t.platformDispatcher.accessibilityFeaturesTestValue =
      const FakeAccessibilityFeatures(disableAnimations: true);
  addTearDown(t.platformDispatcher.clearAccessibilityFeaturesTestValue);
  await t.pumpWidget(
    MaterialApp(
      home: gerbang
          ? const GerbangDuaLangkah(anak: AdminPage())
          : const AdminPage(),
    ),
  );
  await t.pumpAndSettle();
  return (s, storage);
}

void main() {
  siapkanGet();

  test('kode dan kunci dirapikan sebelum dikirim', () {
    expect(bersihkanKode('123 456'), '123456');
    expect(kodeSah('123-456'), isTrue);
    expect(kodeSah('12345'), isFalse);
    expect(kelompokkanRahasia('ABCDEFGHIJ'), 'ABCD EFGH IJ');
  });

  testWidgets('admin memasukkan kode lalu panel terbuka dengan token baru', (
    t,
  ) async {
    final (s, storage) = await _buka(t);
    expect(find.text('Panel admin'), findsNothing);

    await t.enterText(find.byKey(const Key('kode-verifikasi')), '12');
    await t.tap(find.widgetWithText(FilledButton, 'Verifikasi'));
    await t.pumpAndSettle();
    expect(
      find.text('Masukkan 6 digit kode dari aplikasi autentikator.'),
      findsOneWidget,
    );
    expect(s.hitung('POST /auth/dua-langkah/verifikasi'), 0);

    await t.enterText(find.byKey(const Key('kode-verifikasi')), '654 321');
    await t.tap(find.widgetWithText(FilledButton, 'Verifikasi'));
    await t.pumpAndSettle();
    expect(find.text('Kode verifikasi salah atau sudah dipakai'), findsOneWidget);

    await t.enterText(find.byKey(const Key('kode-verifikasi')), '123 456');
    await t.tap(find.widgetWithText(FilledButton, 'Verifikasi'));
    await t.pumpAndSettle();
    expect(s.terakhir('POST /auth/dua-langkah/verifikasi').data, {
      'kode': '123456',
    });
    expect((await storage.baca())?.akses, 'akses-baru');
    expect(find.text('Panel admin'), findsOneWidget);
  });

  testWidgets('admin tanpa dua langkah melihat kunci untuk dipasang', (
    t,
  ) async {
    await _buka(t, status: _status(aktif: false));
    await t.tap(find.text('Mulai pengaturan'));
    await t.pumpAndSettle();
    expect(find.text('ABCD EFGH IJKL MNOP'), findsOneWidget);
    expect(find.widgetWithText(FilledButton, 'Aktifkan'), findsOneWidget);
  });

  testWidgets('sesi yang sudah terverifikasi langsung membuka panel', (
    t,
  ) async {
    await _buka(t, status: _status(terverifikasi: true));
    expect(find.text('Panel admin'), findsOneWidget);
  });

  testWidgets('pengajuan peran: setujui dan tolak dengan alasan', (t) async {
    final (s, _) = await _buka(t, gerbang: false);
    await t.tap(find.text('Pengajuan (1)'));
    await t.pumpAndSettle();
    expect(find.text('UIN Malang'), findsOneWidget);
    expect(
      find.text('Surel pemohon memakai domain uin-malang.ac.id'),
      findsOneWidget,
    );

    await t.tap(find.widgetWithText(FilledButton, 'Setujui'));
    await t.pumpAndSettle();
    expect(s.terakhir('POST /admin/pengajuan-peran/p1/putuskan').data, {
      'setujui': true,
    });

    await t.tap(find.widgetWithText(OutlinedButton, 'Tolak'));
    await t.pumpAndSettle();
    await t.tap(find.text('Kirim penolakan'));
    await t.pumpAndSettle();
    expect(find.text('Alasan penolakan wajib diisi.'), findsOneWidget);
    expect(s.hitung('POST /admin/pengajuan-peran/p1/putuskan'), 1);

    await t.tap(find.widgetWithText(OutlinedButton, 'Tolak'));
    await t.pumpAndSettle();
    await t.enterText(find.byKey(const Key('catatan-tolak')), 'Surel tidak resmi');
    await t.tap(find.text('Kirim penolakan'));
    await t.pumpAndSettle();
    expect(s.terakhir('POST /admin/pengajuan-peran/p1/putuskan').data, {
      'setujui': false,
      'catatan': 'Surel tidak resmi',
    });
  });
}
