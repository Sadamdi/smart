import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/bola_dunia.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';
import 'package:smart_mobile/features/beasiswa/domain/beasiswa.dart';
import 'package:smart_mobile/features/beasiswa/presentation/bola_dunia.dart';

final _peta = PetaDunia.dariJson(
  File('assets/data/dunia.json').readAsStringSync(),
);

const _daftar = [
  NegaraTujuan('Australia', 30),
  NegaraTujuan('Belanda', 24),
  NegaraTujuan('Belgia', 28),
  NegaraTujuan('Jepang', 21),
  NegaraTujuan('Uni Eropa', 27),
];

Future<List<String>> _pasang(
  WidgetTester t, {
  bool diam = false,
  LingkupBola lingkup = LingkupBola.semua,
  String? terpilih,
  List<NegaraTujuan> daftar = _daftar,
}) async {
  final dipilih = <String>[];
  await t.pumpWidget(
    MaterialApp(
      theme: buatTema(googleFonts: false),
      home: MediaQuery(
        data: MediaQueryData(disableAnimations: diam),
        child: Scaffold(
          body: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              BolaDunia(
                daftar: daftar,
                onPilih: dipilih.add,
                peta: _peta,
                lingkup: lingkup,
                terpilih: terpilih,
              ),
              const SizedBox(height: 1200),
            ],
          ),
        ),
      ),
    ),
  );
  await t.pump();
  return dipilih;
}

BolaDuniaState _s(WidgetTester t) => t.state(find.byType(BolaDunia));

Rect _kotak(WidgetTester t) => t.getRect(
  find
      .descendant(
        of: find.byType(BolaDunia),
        matching: find.byType(RawGestureDetector),
      )
      .first,
);

void main() {
  setUp(BolaDuniaState.lupakanPandangan);

  test('mengenali negara, termasuk yang menyeberangi garis tanggal', () {
    expect(_peta.negaraDi(10, 51), 'de');
    expect(_peta.negaraDi(134, -25), 'au');
    expect(_peta.negaraDi(-172, 66), 'ru');
    expect(_peta.negaraDi(-30, 30), isNull);
  });

  test('proyeksi bisa dibalik dan berputar lewat arah terdekat', () {
    final s = Sumbu(const Pandangan(139, 36));
    final (x, y, z) = keRuang(112, -7);
    final (a, b, _) = s.proyeksi(x, y, z);
    final (bujur, lintang) = s.balik(a, b)!;
    expect(bujur, closeTo(112, 1e-6));
    expect(lintang, closeTo(-7, 1e-6));
    expect(s.balik(0.9, 0.9), isNull);
    expect(bujurTerdekat(170, -170), 190);
    expect(bujurTerdekat(500, 130), 490);
  });

  test('angka berdekatan digabung tanpa kehilangan jumlah', () {
    final k = kelompokkanPin(const [
      PinNegara('nl', 24, 100, 100),
      PinNegara('be', 28, 105, 108),
      PinNegara('jp', 21, 300, 90),
    ], 30);
    expect(k.map((x) => (x.kode.join(','), x.jumlah)), [
      ('be,nl', 52),
      ('jp', 21),
    ]);
  });

  testWidgets('mengetuk negara menerbangkan bola lalu memilihnya', (t) async {
    final dipilih = await _pasang(t);
    final pin = _s(t).pin.firstWhere((k) => k.kode.contains('au'));
    await t.tapAt(_kotak(t).topLeft + Offset(pin.x, pin.y));
    await t.pump();
    await t.pump(const Duration(milliseconds: 300));
    expect(dipilih, isEmpty);
    for (var i = 0; i < 8; i++) {
      await t.pump(const Duration(milliseconds: 100));
    }
    expect(dipilih, ['Australia']);
    expect(_s(t).pandangan.lintang, closeTo(-25, 3));
  });

  testWidgets('lingkup dalam negeri menampilkan titik per provinsi', (t) async {
    final dipilih = await _pasang(
      t,
      diam: true,
      lingkup: LingkupBola.dalam,
      daftar: const [
        NegaraTujuan('DKI Jakarta', 71, luarNegeri: false),
        NegaraTujuan('Sulawesi Utara', 2, luarNegeri: false),
      ],
    );
    expect(_s(t).pandangan.perbesar, LingkupBola.dalam.awal.perbesar);
    expect(_s(t).pin.map((k) => k.kode.single), {
      'DKI Jakarta',
      'Sulawesi Utara',
    });
    final pin = _s(t).pin.firstWhere((k) => k.kode.contains('DKI Jakarta'));
    await t.tapAt(_kotak(t).topLeft + Offset(pin.x, pin.y));
    await t.pump(const Duration(seconds: 1));
    expect(dipilih, ['DKI Jakarta']);
  });

  testWidgets('tujuan yang dipilih membuat bola mendekat, lalu kembali', (
    t,
  ) async {
    await _pasang(t, diam: true);
    await _pasang(t, diam: true, terpilih: 'Jepang');
    expect(_s(t).pandangan.perbesar, greaterThan(1.5));
    expect(_s(t).pandangan.bujur, closeTo(138, 6));
    await _pasang(t, diam: true);
    expect(_s(t).pandangan.perbesar, 1);
  });

  testWidgets('laut dan negara tanpa beasiswa tidak bisa dipilih', (t) async {
    final dipilih = await _pasang(t, diam: true);
    final k = _kotak(t);
    expect(_s(t).kodeDi(Offset(k.width / 2, 4), k.size), isEmpty);
    await t.tapAt(k.center);
    await t.pump(const Duration(seconds: 1));
    expect(dipilih, isEmpty);
  });

  testWidgets('geser mendatar memutar bola, geser tegak menggulir halaman', (
    t,
  ) async {
    await _pasang(t, diam: true);
    final awal = _s(t).pandangan.bujur;
    await t.drag(find.byType(BolaDunia), const Offset(-120, 0));
    await t.pump();
    expect(_s(t).pandangan.bujur, greaterThan(awal + 10));
    final posisi = _kotak(t).top;
    final bujur = _s(t).pandangan.bujur;
    await t.dragFrom(_kotak(t).center, const Offset(0, -100));
    await t.pump();
    expect(_kotak(t).top, lessThan(posisi));
    expect(_s(t).pandangan.bujur, closeTo(bujur, 0.5));
  });

  testWidgets('geser tegak yang cepat tetap menggulir halaman', (t) async {
    await _pasang(t, diam: true);
    final awal = _s(t).pandangan;
    final posisi = _kotak(t).top;
    // Satu lompatan jauh, seperti geseran cepat di ponsel yang sedang sibuk.
    final jari = await t.startGesture(_kotak(t).center);
    await jari.moveBy(const Offset(4, -90));
    await jari.moveBy(const Offset(0, -40));
    await jari.up();
    await t.pumpAndSettle();
    expect(_kotak(t).top, lessThan(posisi));
    expect(_s(t).pandangan.lintang, awal.lintang);
    expect(_s(t).pandangan.bujur, awal.bujur);
  });

  testWidgets('tombol perbesar bekerja dan putaran sendiri berhenti', (
    t,
  ) async {
    await _pasang(t);
    await t.tap(find.byTooltip('Perbesar bola dunia'));
    await t.pumpAndSettle();
    expect(_s(t).pandangan.perbesar, closeTo(1.6, 0.01));
    await t.tap(find.byTooltip('Perkecil bola dunia'));
    await t.pumpAndSettle();
    expect(_s(t).pandangan.perbesar, 1);
  });
}
