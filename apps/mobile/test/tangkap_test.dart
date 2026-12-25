// Tangkapan layar untuk tinjauan tampilan terang dan gelap. Tidak ikut uji biasa.
// Jalankan: TANGKAP=1 flutter test test/tangkap_test.dart --update-goldens
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:smart_mobile/features/beasiswa/presentation/bola_dunia.dart';

import 'data_tangkap.dart';
import 'helpers.dart';

void main() {
  siapkanGet();
  final aktif = Platform.environment['TANGKAP'] == '1';
  for (final gelap in [false, true]) {
    final mode = gelap ? 'gelap' : 'terang';
    for (final layar in [
      'masuk',
      'Beranda',
      'Rekomendasi',
      'Jelajah',
      'Kalender',
    ]) {
      testWidgets('tangkap $layar $mode', skip: !aktif, (t) async {
        await muatHurufTangkap();
        // Peta dibaca di isolat lain, jadi butuh waktu nyata.
        await t.runAsync(BolaDuniaState.muatPeta);
        t.view.physicalSize = const Size(390 * 2, 844 * 2);
        t.view.devicePixelRatio = 2;
        t.platformDispatcher.platformBrightnessTestValue = gelap
            ? Brightness.dark
            : Brightness.light;
        addTearDown(t.view.reset);
        addTearDown(t.platformDispatcher.clearAllTestValues);
        await t.pumpWidget(
          aplikasi(ServerPalsu(ruteTangkap()), sudahMasuk: layar != 'masuk'),
        );
        await t.pumpAndSettle();
        if (layar != 'masuk' && layar != 'Beranda') {
          await t.tap(
            find.descendant(
              of: find.byType(NavigationBar),
              matching: find.text(layar),
            ),
          );
          await t.pumpAndSettle();
        }
        // Peta dan gambar SVG selesai dimuat di waktu nyata, bukan waktu tiruan.
        await t.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 400)),
        );
        await t.pumpAndSettle();
        await expectLater(
          find.byType(Navigator).first,
          matchesGoldenFile('../../../design/render/mobile/$layar-$mode.png'),
        );
      });
    }
  }
}
