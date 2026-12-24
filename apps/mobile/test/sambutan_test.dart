// Perkenalan, masuk, dan daftar: alur, mimik Nyala, dan ruang sempit.
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';
import 'package:smart_mobile/features/auth/presentation/laut.dart';

import 'data_tangkap.dart';
import 'helpers.dart';

Future<void> _buka(WidgetTester t, String jalur, {ServerPalsu? s}) async {
  await t.pumpWidget(aplikasi(s ?? ServerPalsu({}), sudahMasuk: false));
  await t.pumpAndSettle();
  GoRouter.of(t.element(find.byType(Scaffold).first)).go(jalur);
  await t.pumpAndSettle();
}

MimikNyala _mimik(WidgetTester t) =>
    t.widget<LautNyala>(find.byType(LautNyala)).mimik;

void main() {
  siapkanGet();

  testWidgets('perkenalan: tiga adegan lalu ke pendaftaran', (t) async {
    await _buka(t, '/mulai');
    expect(find.bySemanticsLabel('Bagian 1 dari 3'), findsOneWidget);
    await t.tap(find.text('Lanjut'));
    await t.pumpAndSettle();
    expect(find.text('Skor IELTS'), findsOneWidget);
    // Menggeser ke kiri membuka adegan berikutnya, dan tombolnya menjadi Buat akun.
    await t.fling(find.byType(CustomPaint).first, const Offset(-250, 0), 900);
    await t.pumpAndSettle();
    expect(find.text('Tutup 3 hari lagi'), findsOneWidget);
    expect(find.text('Lewati'), findsNothing);
    await t.tap(find.widgetWithText(FilledButton, 'Buat akun'));
    await t.pumpAndSettle();
    expect(find.text('Kenalan dulu'), findsOneWidget);
  });

  testWidgets('perkenalan: geser kembali dan langsung masuk', (t) async {
    await _buka(t, '/mulai');
    await t.tap(find.text('Lanjut'));
    await t.pumpAndSettle();
    await t.fling(find.byType(CustomPaint).first, const Offset(250, 0), 900);
    await t.pumpAndSettle();
    expect(find.bySemanticsLabel('Bagian 1 dari 3'), findsOneWidget);
    await t.tap(find.text('Saya sudah punya akun'));
    await t.pumpAndSettle();
    expect(find.text('Halo lagi!'), findsOneWidget);
  });

  testWidgets(
    'Nyala melirik email, memejam pada kata sandi, bingung bila gagal',
    (t) async {
      final s = ServerPalsu({
        'POST /auth/login': (o) =>
            Balasan.galat(401, 'INVALID', 'Email atau kata sandi salah.'),
      });
      await _buka(t, '/masuk', s: s);
      expect(_mimik(t), MimikNyala.senang);
      await t.enterText(
        find.widgetWithText(TextFormField, 'Email'),
        'a@b.ac.id',
      );
      await t.pumpAndSettle();
      expect(_mimik(t), MimikNyala.lirik(9));
      await t.enterText(
        find.widgetWithText(TextFormField, 'Kata sandi'),
        'rahasia-uji',
      );
      await t.pumpAndSettle();
      expect(_mimik(t), MimikNyala.tertutup);
      await t.tap(find.byTooltip('Tampilkan'));
      await t.pumpAndSettle();
      expect(_mimik(t).tutup, 0);
      await t.tap(find.widgetWithText(FilledButton, 'Masuk'));
      await t.pumpAndSettle();
      expect(find.byKey(const Key('galat-form')), findsOneWidget);
      expect(_mimik(t), MimikNyala.heran);
      // Pesan galat hilang begitu isian diperbaiki.
      await t.enterText(
        find.widgetWithText(TextFormField, 'Kata sandi'),
        'rahasia-baru',
      );
      await t.pumpAndSettle();
      expect(find.byKey(const Key('galat-form')), findsNothing);
    },
  );

  testWidgets('daftar: dosen berkacamata dan syarat sandi tercentang', (
    t,
  ) async {
    await _buka(t, '/daftar');
    expect(_mimik(t), MimikNyala.gembira);
    await t.tap(find.byKey(const Key('peran-dosen')));
    await t.pumpAndSettle();
    expect(_mimik(t).kacamata, 1);
    await t.tap(find.text('Lanjut'));
    await t.pumpAndSettle();
    expect(_mimik(t).kacamata, 1);
    final centang = find.byIcon(Icons.check_circle_rounded);
    expect(centang, findsNothing);
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      '12345678',
    );
    await t.pumpAndSettle();
    expect(centang, findsOneWidget);
    await t.tap(find.byTooltip('Ganti peran'));
    await t.pumpAndSettle();
    expect(find.text('Kenalan dulu'), findsOneWidget);
  });

  for (final gelap in [false, true]) {
    for (final (lebar, tinggi, huruf) in [
      (320.0, 568.0, 1.3),
      (390.0, 844.0, 1.0),
      (412.0, 915.0, 2.0),
      (844.0, 390.0, 1.0),
    ]) {
      testWidgets(
        'muat tanpa terpotong ${lebar.toInt()}x${tinggi.toInt()} huruf $huruf '
        '${gelap ? 'gelap' : 'terang'}',
        (t) async {
          t.view.physicalSize = Size(lebar, tinggi);
          t.view.devicePixelRatio = 1;
          t.platformDispatcher.textScaleFactorTestValue = huruf;
          t.platformDispatcher.platformBrightnessTestValue = gelap
              ? Brightness.dark
              : Brightness.light;
          addTearDown(t.view.reset);
          addTearDown(t.platformDispatcher.clearAllTestValues);
          Future<void> foto(String nama) async {
            if (Platform.environment['TANGKAP'] != '1') return;
            await expectLater(
              find.byType(Navigator).first,
              matchesGoldenFile(
                '../build/sambutan/$nama-${lebar.toInt()}-${gelap ? 'g' : 't'}.png',
              ),
            );
          }

          if (Platform.environment['TANGKAP'] == '1') await muatHurufTangkap();
          await _buka(t, '/mulai');
          expect(Warna.gelap, gelap);
          await foto('mulai1');
          await t.tap(find.text('Lanjut').hitTestable());
          await t.pumpAndSettle();
          await foto('mulai2');
          await t.tap(find.text('Lanjut').hitTestable());
          await t.pumpAndSettle();
          await foto('mulai3');
          GoRouter.of(t.element(find.byType(Scaffold).first)).go('/masuk');
          await t.pumpAndSettle();
          await foto('masuk');
          // Papan ketik terbuka: pemandangan menyusut, formulir tetap bisa digulir.
          t.view.viewInsets = const FakeViewPadding(bottom: 260);
          await t.pumpAndSettle();
          await foto('masuk-ketik');
          t.view.resetViewInsets();
          GoRouter.of(t.element(find.byType(Scaffold).first)).go('/daftar');
          await t.pumpAndSettle();
          await foto('daftar1');
          await t.ensureVisible(find.text('Lanjut'));
          await t.tap(find.text('Lanjut'));
          await t.pumpAndSettle();
          await foto('daftar2');
        },
      );
    }
  }
}
