// Tangkapan layar verifikasi email (ajakan, lembar kode, lupa kata sandi) terang dan gelap. Tidak ikut uji biasa.
// Jalankan: TANGKAP=1 flutter test test/tangkap3_test.dart --update-goldens
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';
import 'package:smart_mobile/features/auth/domain/verifikasi.dart';
import 'package:smart_mobile/features/auth/presentation/auth_controller.dart';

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
    'POST /auth/verifikasi/v1/kode': (o) => Balasan.ok({'status': 'disetujui'}),
    'POST /auth/lupa-sandi/kode': (o) =>
        Balasan.ok({'kode': 'ABCDE-FGHJK-LMNPQ-RSTUV'}),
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

    Future<void> kode(WidgetTester t, String v) async {
      await t.enterText(find.byKey(const Key('kolom-otp')), v);
      await t.pumpAndSettle();
    }

    Future<void> tekan(WidgetTester t, String teks) async {
      final f = find.widgetWithText(FilledButton, teks);
      await t.ensureVisible(f);
      await t.pumpAndSettle();
      await t.tap(f);
      await t.pumpAndSettle();
    }

    testWidgets('tangkap GantiSandi $mode', skip: !aktif, (t) async {
      await siap(t, '/pengaturan/keamanan', true);
      await potret('Keamanan');
      await tekan(t, 'Ganti kata sandi');
      await kode(t, '48');
      await potret('Verifikasi');
      await kode(t, '482915');
      await potret('SandiBaru');
    });

    testWidgets('tangkap GantiEmail $mode', skip: !aktif, (t) async {
      await siap(t, '/pengaturan/keamanan', true);
      await tekan(t, 'Ganti email');
      await potret('EmailBaru');
    });

    testWidgets('tangkap VerifikasiAwal $mode', skip: !aktif, (t) async {
      await siap(t, '/', true);
      final c = Get.find<AuthController>();
      c.verifikasiAwal = const PermintaanVerifikasi(
        perlu: true,
        id: 'v1',
        dikirimKe: 'na***@kampus.ac.id',
        berlakuDetik: 600,
        jedaDetik: 45,
      );
      c.state.refresh();
      await t.pumpAndSettle();
      await potret('VerifikasiAwal');
    });

    testWidgets('tangkap LupaSandiKode $mode', skip: !aktif, (t) async {
      await siap(t, '/lupa-sandi', false);
      await t.enterText(
        find.byType(TextFormField).first,
        'nabila@kampus.ac.id',
      );
      await t.tap(find.text('Minta kode'));
      await t.pumpAndSettle();
      await kode(t, '48');
      await potret('LupaSandiKode');
      await kode(t, '482915');
      await potret('LupaSandiBaru');
    });
  }
}
