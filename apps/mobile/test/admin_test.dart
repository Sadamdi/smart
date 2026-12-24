import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/features/admin/presentation/admin_page.dart';
import 'package:smart_mobile/features/admin/presentation/kelola_akses.dart';
import 'package:smart_mobile/features/auth/domain/kode_akses.dart';

import 'helpers.dart';

Map<String, dynamic> _kode(
  String id,
  String jenis,
  String email,
  String status, {
  String? kode,
}) => {
  'id': id,
  'jenis': jenis,
  'email': email,
  'status': status,
  'nama': null,
  'nama_instansi': jenis == 'undangan_admin_instansi' ? 'Kampus Uji' : null,
  'dibuat_pada': '2026-12-24T03:00:00Z',
  'kedaluwarsa_pada': '2026-12-31T03:00:00Z',
  'kode': ?kode,
};

const _kodeUji = 'ABCDE-FGHJK-LMNPQ-RSTUV';

Map<String, Penangan> _rute({int menunggu = 2}) => {
  'GET /admin/laporan': (o) => Balasan.ok({
    'beasiswa_per_status': {
      'menunggu_validasi': menunggu,
      'terbit': 10,
      'kedaluwarsa': 0,
      'ditolak': 1,
    },
    'sumber_per_status': {'berhasil': 3, 'gagal': 1, 'belum_pernah': 0},
    'jumlah_sumber': 4,
    'jumlah_mahasiswa': 7,
    'jumlah_dosen': 3,
    'pengajuan_menunggu': 0,
    'lupa_sandi_menunggu': 1,
  }),
  'GET /admin/antrean-validasi': (o) => Balasan.ok([
    {
      ...beasiswaJson('a1', 'Beasiswa Antre Satu'),
      'status': 'menunggu_validasi',
      'nama_sumber': 'Sumber Satu',
      'alasan_ditandai': 'Laman menolak robot (403)',
    },
    {
      ...beasiswaJson('a2', 'Beasiswa Antre Dua'),
      'status': 'menunggu_validasi',
      'nama_sumber': 'Sumber Dua',
    },
  ]),
  'GET /admin/sumber': (o) => Balasan.ok([
    {
      'id': 's1',
      'nama': 'Sumber Satu',
      'url': 'https://contoh.id',
      'jenis': 'pantau_otomatis',
      'status_terakhir': 'gagal',
      'aktif': true,
    },
  ]),
  'GET /admin/instansi': (o) => Balasan.ok([
    {
      'id': 'i1',
      'nama': 'Kampus Uji',
      'jenis': 'perguruan_tinggi',
      'domain_surel': 'uji.ac.id',
      'status': 'terverifikasi',
      'jumlah_dosen': 12,
      'admin': [
        {'id': 'p1', 'nama': 'Rina', 'email': 'rina@uji.ac.id'},
      ],
      'undangan': [
        _kode('k1', 'undangan_admin_instansi', 'budi@uji.ac.id', 'aktif'),
      ],
    },
  ]),
  'POST /admin/instansi/undangan': (o) => Balasan.ok(
    _kode(
      'k2',
      'undangan_admin_instansi',
      'baru@uji.ac.id',
      'aktif',
      kode: _kodeUji,
    ),
  ),
  'POST /admin/instansi/admin/p1/cabut': (o) => Balasan.ok(null),
  'DELETE /admin/kode-akses/k1': (o) => Balasan.ok(null),
  'GET /admin/lupa-sandi': (o) => Balasan.ok([
    _kode('r1', 'atur_ulang_sandi', 'lupa@uji.ac.id', 'diminta'),
  ]),
  'POST /admin/lupa-sandi/r1/terbitkan': (o) => Balasan.ok(
    _kode('r1', 'atur_ulang_sandi', 'lupa@uji.ac.id', 'aktif', kode: _kodeUji),
  ),
  'POST /admin/beasiswa/a2/terbitkan': (o) => Balasan.ok({}),
  'PUT /admin/sumber/s1': (o) => Balasan.ok({}),
  'POST /admin/sumber/s1/pantau': (o) =>
      Balasan.ok({'ditemukan': 12, 'baru': 3}),
};

final _dibuka = <Uri>[];

Future<ServerPalsu> _buka(WidgetTester t) async {
  final s = ServerPalsu(_rute());
  _dibuka.clear();
  pasangGetUji(
    s,
    bukaTautan: (u) async {
      _dibuka.add(u);
      return true;
    },
  );
  t.view.physicalSize = const Size(390 * 2, 1400 * 2);
  t.view.devicePixelRatio = 2;
  addTearDown(t.view.reset);
  t.platformDispatcher.accessibilityFeaturesTestValue =
      const FakeAccessibilityFeatures(disableAnimations: true);
  addTearDown(t.platformDispatcher.clearAccessibilityFeaturesTestValue);
  await t.pumpWidget(const MaterialApp(home: AdminPage()));
  await t.pumpAndSettle();
  return s;
}

void main() {
  siapkanGet();

  testWidgets('ringkasan menyebut pekerjaan yang menunggu dan cara pakai', (
    t,
  ) async {
    await _buka(t);
    expect(find.text('2 beasiswa menunggu validasi'), findsOneWidget);
    expect(find.text('1 sumber gagal diperiksa'), findsOneWidget);
    expect(find.text('Alur kerja admin'), findsOneWidget);
  });

  testWidgets('antrean: filter ditandai dan terbitkan mengirim POST', (
    t,
  ) async {
    final s = await _buka(t);
    await t.tap(find.textContaining('Antrean ('));
    await t.pumpAndSettle();
    expect(find.text('Beasiswa Antre Satu'), findsOneWidget);
    expect(find.text('Beasiswa Antre Dua'), findsOneWidget);
    await t.tap(find.text('Ditandai (1)'));
    await t.pumpAndSettle();
    expect(find.text('Beasiswa Antre Dua'), findsNothing);
    await t.tap(find.text('Semua (2)'));
    await t.pumpAndSettle();
    await t.tap(find.text('Terbitkan').last);
    await t.pumpAndSettle();
    expect(s.hitung('POST /admin/beasiswa/a2/terbitkan'), 1);
  });

  testWidgets('sumber: saklar dan Pantau sekarang memanggil server', (t) async {
    final s = await _buka(t);
    // Tab dapat digulir; di layar sempit tab Sumber berada di luar layar.
    await t.ensureVisible(find.textContaining('Sumber ('));
    await t.pumpAndSettle();
    await t.tap(find.textContaining('Sumber ('));
    await t.pumpAndSettle();
    await t.tap(find.byType(Switch));
    await t.pumpAndSettle();
    expect(s.terakhir('PUT /admin/sumber/s1').data, {'aktif': false});
    await t.tap(find.text('Pantau sekarang'));
    await t.pumpAndSettle();
    expect(s.hitung('POST /admin/sumber/s1/pantau'), 1);
  });

  Future<void> keTab(WidgetTester t, String nama) async {
    final tab = find.widgetWithText(Tab, nama);
    await t.ensureVisible(tab);
    await t.pumpAndSettle();
    await t.tap(tab);
    await t.pumpAndSettle();
  }

  testWidgets('instansi: undang admin baru lalu kirim kodenya', (t) async {
    final s = await _buka(t);
    await keTab(t, 'Instansi');
    expect(find.text('Rina'), findsOneWidget);
    await t.tap(find.text('Undang admin instansi'));
    await t.pumpAndSettle();
    await t.tap(find.text('Buat undangan'));
    await t.pumpAndSettle();
    expect(find.text('Masukkan alamat email yang valid.'), findsOneWidget);
    expect(s.hitung('POST /admin/instansi/undangan'), 0);

    await t.enterText(find.byKey(const Key('undang-email')), 'baru@uji.ac.id');
    await t.enterText(find.byKey(const Key('undang-instansi')), 'Kampus Uji');
    await t.tap(find.text('Buat undangan'));
    await t.pumpAndSettle();
    expect(s.terakhir('POST /admin/instansi/undangan').data, {
      'email': 'baru@uji.ac.id',
      'nama_instansi': 'Kampus Uji',
      'jenis': 'perguruan_tinggi',
      'domain_surel': null,
    });
    expect(find.text(_kodeUji), findsOneWidget);
    await t.tap(find.text('Tulis email ke penerima'));
    await t.pumpAndSettle();
    final surat = _dibuka.single.toString();
    expect(surat, startsWith('mailto:baru%40uji.ac.id?subject='));
    expect(surat, contains('%2Fkode%23$_kodeUji'));
    expect(surat, isNot(contains('+')));
  });

  testWidgets(
    'instansi: cabut admin wajib beralasan, undangan bisa dibatalkan',
    (t) async {
      final s = await _buka(t);
      await keTab(t, 'Instansi');
      await t.tap(find.text('Cabut'));
      await t.pumpAndSettle();
      await t.tap(find.text('Cabut peran'));
      await t.pumpAndSettle();
      expect(s.hitung('POST /admin/instansi/admin/p1/cabut'), 0);
      await t.enterText(find.byKey(const Key('alasan-cabut')), 'Pindah tugas');
      await t.tap(find.text('Cabut peran'));
      await t.pumpAndSettle();
      expect(s.terakhir('POST /admin/instansi/admin/p1/cabut').data, {
        'alasan': 'Pindah tugas',
        'peran_baru': 'dosen',
      });
      await t.tap(find.text('Batalkan'));
      await t.pumpAndSettle();
      expect(s.hitung('DELETE /admin/kode-akses/k1'), 1);
    },
  );

  testWidgets('lupa sandi: ringkasan mengantar ke tab dan kode dibuat', (
    t,
  ) async {
    final s = await _buka(t);
    await t.tap(find.text('1 permintaan lupa kata sandi'));
    await t.pumpAndSettle();
    expect(find.text('Perlu kode'), findsOneWidget);
    await t.tap(find.text('Buat kode'));
    await t.pumpAndSettle();
    expect(s.hitung('POST /admin/lupa-sandi/r1/terbitkan'), 1);
    expect(find.text('Kode siap dikirim'), findsOneWidget);
    expect(find.text(_kodeUji), findsOneWidget);
  });

  testWidgets(
    'undangan yang sudah terkirim menyimpan kodenya di balik tombol',
    (t) async {
      final k = KodeAkses.fromJson({
        ..._kode(
          'k9',
          undanganAdmin,
          'baru@uji.ac.id',
          'aktif',
          kode: _kodeUji,
        ),
        'terkirim': true,
      });
      await t.pumpWidget(MaterialApp(home: Scaffold(body: LembarKode(k))));
      expect(find.text('Undangan terkirim'), findsOneWidget);
      expect(find.text(_kodeUji), findsNothing);
      await t.tap(find.text('Emailnya tidak sampai? Kirim sendiri'));
      await t.pumpAndSettle();
      expect(find.text(_kodeUji), findsOneWidget);
    },
  );
}
