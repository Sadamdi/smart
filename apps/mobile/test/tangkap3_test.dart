// Tangkapan layar verifikasi email (ajakan, lembar kode, lupa kata sandi) terang dan gelap. Tidak ikut uji biasa.
// Jalankan: TANGKAP=1 flutter test test/tangkap3_test.dart --update-goldens
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';

import 'data_tangkap.dart';
import 'helpers.dart';

void main() {
  siapkanGet();
  final aktif = Platform.environment['TANGKAP'] == '1';
  final rute = {
    ...ruteTangkap(),
    'GET /me': (o) =>
        Balasan.ok({...penggunaJson(), 'email_terverifikasi_pada': null}),
    'POST /auth/lupa-sandi': (o) => Balasan.ok({'otomatis': true}),
    'POST /auth/verifikasi': (o) => Balasan.ok({
      'perlu': true,
      'id': 'v1',
      'dikirim_ke': 'na***@kampus.ac.id',
      'berlaku_detik': 600,
      'jeda_detik': 45,
    }),
    'GET /auth/verifikasi/v1': (o) => Balasan.ok({'status': 'menunggu'}),
  };

  for (final gelap in [false, true]) {
    final mode = gelap ? 'gelap' : 'terang';
    Future<void> siap(WidgetTester t, String jalur, bool masuk) async {
      await muatHurufTangkap();
      t.view.physicalSize = const Size(390 * 2, 844 * 2);
      t.view.devicePixelRatio = 2;
      t.platformDispatcher.platformBrightnessTestValue = gelap
          ? Brightness.dark
          : Brightness.light;
      addTearDown(t.view.reset);
      addTearDown(t.platformDispatcher.clearAllTestValues);
      await t.pumpWidget(aplikasi(ServerPalsu(rute), sudahMasuk: masuk));
      await t.pumpAndSettle();
      GoRouter.of(t.element(find.byType(Scaffold).first)).go(jalur);
      await t.pumpAndSettle();
      await t.runAsync(
        () => Future<void>.delayed(const Duration(milliseconds: 400)),
      );
      await t.pumpAndSettle();
    }

    Future<void> potret(String nama) => expectLater(
      find.byType(Navigator).first,
      matchesGoldenFile('../../../design/render/mobile/$nama-$mode.png'),
    );

    testWidgets('tangkap Verifikasi $mode', skip: !aktif, (t) async {
      await siap(t, '/pengaturan/keamanan', true);
      await potret('Keamanan');
      await t.tap(find.text('Verifikasi emailmu'));
      await t.pumpAndSettle();
      await t.enterText(find.byKey(const Key('kolom-otp')), '48');
      await t.pumpAndSettle();
      await potret('Verifikasi');
    });

    testWidgets('tangkap LupaSandiKode $mode', skip: !aktif, (t) async {
      await siap(t, '/lupa-sandi', false);
      await t.enterText(
        find.byType(TextFormField).first,
        'nabila@kampus.ac.id',
      );
      await t.tap(find.text('Minta kode'));
      await t.pumpAndSettle();
      await t.enterText(find.byKey(const Key('kolom-otp')), '482915');
      await t.pumpAndSettle();
      await potret('LupaSandiKode');
    });
  }
}
