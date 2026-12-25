// Portal studi lanjut: semua halaman terbuka tanpa akun. Tangkapan: TANGKAP=1 flutter test test/portal_test.dart --update-goldens
import 'dart:io';

import 'package:dio/dio.dart' hide ProgressCallback;
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get/get.dart' hide Response;
import 'package:smart_mobile/core/dependensi.dart';
import 'package:smart_mobile/core/tema_controller.dart';
import 'package:smart_mobile/features/beasiswa/presentation/bola_dunia.dart';
import 'package:smart_mobile/portal/portal_app.dart';
import 'package:smart_mobile/portal/portal_data.dart';

import 'data_tangkap.dart';
import 'helpers.dart';

Map<String, dynamic> _b(String id, String nama, String negara) => {
  'id': id,
  'nama': nama,
  'penyelenggara': 'Penyelenggara Contoh',
  'negara': negara,
  'jenjang': ['S3'],
  'tenggat': null,
  'tautan_resmi': 'https://contoh.example/$id',
  'jenis_tautan': 'beasiswa',
};

Map<String, Penangan> _rute() => {
  'GET /publik/ringkasan': (o) => Balasan.ok({
    'jumlah': 247,
    'segera_tutup': 22,
    'negara': [
      {'negara': 'Inggris', 'jumlah': 25, 'luar_negeri': true},
      {'negara': 'Indonesia', 'jumlah': 23, 'luar_negeri': false},
      {'negara': 'Internasional', 'jumlah': 12, 'luar_negeri': true},
    ],
  }),
  'GET /publik/laporan': (o) => Balasan.ok({
    'jumlah_data': 128,
    'jumlah_laporan': 1,
    'diperbarui': '2026-12-25T11:00:00Z',
    'grafik': [
      {
        'judul': 'Tahap studi',
        'isi': [
          {'nilai': 'Penyusunan disertasi dan publikasi', 'jumlah': 71},
          {'nilai': 'Kualifikasi', 'jumlah': 57},
        ],
      },
    ],
  }),
  'GET /publik/konten': (o) => Balasan.ok({
    'agenda': [
      {
        'tanggal': '2027-01-20',
        'judul': 'Strategi Lolos Beasiswa Luar Negeri',
        'jenis': 'Doctoral Talk',
        'contoh': true,
      },
    ],
    'panduan': [
      {'judul': 'Tentukan topik dan tujuan', 'isi': 'Rumuskan masalah riset.'},
      {'judul': 'Cari calon pembimbing', 'isi': 'Baca publikasi terbarunya.'},
    ],
    'tanya': [
      {
        'tanya': 'Apakah perlu membuat akun?',
        'jawab': 'Tidak. Semua informasi bisa langsung dibaca.',
      },
    ],
    'mentoring': [
      {'judul': 'Mentoring proposal', 'isi': 'Pendampingan menulis.'},
    ],
    'skema': [
      {'judul': 'Joint research', 'isi': 'Riset bersama.'},
    ],
    'mitra': <Object>[],
    'arsip': <Object>[],
  }),
  'GET /publik/beasiswa': (o) => Balasan.ok([
    if (o.queryParameters['negara'] != 'Inggris')
      _b('a', 'Beasiswa Doktor Dalam Negeri', 'Indonesia'),
    if (o.queryParameters['wilayah'] != 'dalam')
      _b('b', 'Doctoral Research Scholarship', 'Inggris'),
  ]),
  'GET /publik/beasiswa/b': (o) => Balasan.ok({
    ..._b('b', 'Doctoral Research Scholarship', 'Inggris'),
    'rincian': {
      'manfaat': ['Biaya kuliah penuh'],
    },
    'tanggal_diperiksa': '2026-12-25T03:00:00Z',
  }),
};

void main() {
  siapkanGet();
  final dibuka = <Uri>[];

  Future<ServerPalsu> buka(
    WidgetTester t, {
    Map<String, Penangan>? rute,
    Size ukuran = const Size(390, 844),
    double huruf = 1,
    bool gelap = false,
  }) async {
    t.view.physicalSize = ukuran * 2;
    t.view.devicePixelRatio = 2;
    t.platformDispatcher.textScaleFactorTestValue = huruf;
    t.platformDispatcher.platformBrightnessTestValue = gelap
        ? Brightness.dark
        : Brightness.light;
    addTearDown(t.view.reset);
    addTearDown(t.platformDispatcher.clearAllTestValues);
    await t.runAsync(BolaDuniaState.muatPeta);
    final s = ServerPalsu(rute ?? _rute());
    dibuka.clear();
    Get
      ..put(TemaController())
      ..put(
        PembukaTautan((u) async {
          dibuka.add(u);
          return true;
        }),
      )
      ..put(
        PortalData(
          Dio(
            BaseOptions(
              baseUrl: 'http://x/api/v1',
              validateStatus: (_) => true,
            ),
          )..httpClientAdapter = s,
        ),
      );
    await t.pumpWidget(const PortalApp(googleFonts: false, pembuka: false));
    await t.pumpAndSettle();
    return s;
  }

  Future<void> menu(WidgetTester t, String label) async {
    await t.tap(
      find.descendant(
        of: find.byType(NavigationBar),
        matching: find.text(label),
      ),
    );
    await t.pumpAndSettle();
  }

  testWidgets('beranda terbuka tanpa akun dan jadwal contoh ditandai', (
    t,
  ) async {
    final s = await buka(t);
    expect(find.text(merekPortal), findsOneWidget);
    expect(find.text('Pemetaan dosen'), findsOneWidget);
    await t.scrollUntilVisible(
      find.text('Contoh jadwal'),
      200,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('247'), findsOneWidget);
    expect(find.text('Masuk'), findsNothing);
    expect(
      s.permintaan.every(
        (o) =>
            o.path.startsWith('/publik') &&
            !o.headers.containsKey('Authorization'),
      ),
      isTrue,
    );
    // Internasional bukan negara, jadi tidak ikut dihitung.
    expect(
      await Get.find<PortalData>().ringkasan().then((r) => r.negaraLuar),
      1,
    );
  });

  testWidgets('beasiswa disaring, dibuka, lalu ke laman resminya', (t) async {
    final s = await buka(t);
    await menu(t, 'Beasiswa');
    expect(s.terakhir('GET /publik/beasiswa').queryParameters['jenjang'], 'S3');
    await t.tap(find.text('Luar negeri'));
    await t.pumpAndSettle();
    expect(
      s.terakhir('GET /publik/beasiswa').queryParameters['wilayah'],
      'luar',
    );
    final baris = find.text('Doctoral Research Scholarship');
    await t.scrollUntilVisible(
      baris,
      200,
      scrollable: find.byType(Scrollable).last,
    );
    await t.pumpAndSettle();
    await t.tap(baris);
    await t.pumpAndSettle();
    expect(find.text('Biaya kuliah penuh'), findsOneWidget);
    await t.tap(find.text('Buka Laman Resmi'));
    expect(dibuka.single.toString(), 'https://contoh.example/b');
  });

  testWidgets('dashboard mengikuti laporan yang baru masuk', (t) async {
    final rute = _rute();
    final isi = rute['GET /publik/laporan']!;
    rute['GET /publik/laporan'] = (o) => Balasan.ok({
      'jumlah_data': 0,
      'jumlah_laporan': 0,
      'diperbarui': null,
      'grafik': <Object>[],
    });
    await buka(t, rute: rute);
    await menu(t, 'Dashboard');
    expect(find.text('Belum ada laporan masuk'), findsOneWidget);
    rute['GET /publik/laporan'] = isi;
    await menu(t, 'Beranda');
    await menu(t, 'Dashboard');
    expect(find.text('Tahap studi'), findsOneWidget);
    expect(find.text('71'), findsOneWidget);
    expect(find.textContaining('128 dosen dilaporkan'), findsOneWidget);
  });

  testWidgets('server putus menampilkan galat dan bisa dicoba lagi', (t) async {
    var putus = true;
    final rute = _rute();
    final asli = rute['GET /publik/konten']!;
    rute['GET /publik/konten'] = (o) =>
        putus ? Balasan.galat(500, 'INTERNAL', 'Server sibuk') : asli(o);
    await buka(t, rute: rute);
    await menu(t, 'Panduan');
    expect(find.text('Server sibuk'), findsOneWidget);
    putus = false;
    await t.tap(find.text('Coba lagi'));
    await t.pumpAndSettle();
    expect(find.text('Cari calon pembimbing'), findsOneWidget);
  });

  for (final gelap in [false, true]) {
    testWidgets('semua halaman muat di 320 dp, huruf 130%, gelap=$gelap', (
      t,
    ) async {
      await buka(t, ukuran: const Size(320, 640), huruf: 1.3, gelap: gelap);
      for (final m in ['Beasiswa', 'Kegiatan', 'Panduan', 'Dashboard']) {
        await menu(t, m);
        expect(t.takeException(), isNull, reason: m);
      }
    });
  }

  final tangkap = Platform.environment['TANGKAP'] == '1';
  for (final gelap in [false, true]) {
    testWidgets('tangkap portal gelap=$gelap', skip: !tangkap, (t) async {
      await muatHurufTangkap();
      await buka(t, gelap: gelap);
      Future<void> potret(String n) => expectLater(
        find.byType(Navigator).first,
        matchesGoldenFile(
          '../../../design/render/mobile/Portal$n-${gelap ? 'gelap' : 'terang'}.png',
        ),
      );
      await potret('Beranda');
      for (final m in ['Beasiswa', 'Kegiatan', 'Panduan', 'Dashboard']) {
        await menu(t, m);
        await t.runAsync(
          () => Future<void>.delayed(const Duration(milliseconds: 300)),
        );
        await t.pumpAndSettle();
        await potret(m);
      }
    });
  }
}
