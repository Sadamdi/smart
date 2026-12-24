import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/format.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';
import 'package:smart_mobile/features/beasiswa/presentation/detail_page.dart';

import 'helpers.dart';

void main() {
  siapkanGet();
  testWidgets(
    'rincian laman resmi tampil per bagian dan sumbernya dapat dibuka',
    (t) async {
      t.view.physicalSize = const Size(360 * 2, 2600 * 2);
      t.view.devicePixelRatio = 2;
      addTearDown(t.view.reset);
      final dibuka = <Uri>[];
      pasangGetUji(
        ServerPalsu({
          'GET /beasiswa/1': (o) => Balasan.ok({
            ...beasiswaJson('1', 'Beasiswa Satu'),
            'manfaat': 'Ringkasan lama',
            'rincian': {
              'bahasa': 'en',
              'manfaat': ['Full tuition fees'],
              'syarat': [
                {'judul': '', 'teks': 'Indonesian citizen'},
                {
                  'judul': 'Applicants are not eligible if they',
                  'teks': 'Hold a US residence permit',
                },
              ],
              'jadwal': [
                {'waktu': 'July to August, 2027', 'teks': 'Results announced'},
              ],
              'lainnya': [
                {
                  'judul': 'Reminder',
                  'butir': ['No other government scholarship'],
                },
              ],
              'sumber': ['https://www.contoh.example/beasiswa'],
              'dibaca_pada': '2026-12-25T00:00:00Z',
            },
          }),
          'GET /me/tersimpan': (o) => Balasan.ok([]),
          'GET /me/checklist': (o) => Balasan.ok([]),
        }),
        bukaTautan: (u) async {
          dibuka.add(u);
          return true;
        },
      );
      await t.pumpWidget(
        MaterialApp(
          theme: buatTema(googleFonts: false),
          home: const DetailPage(id: '1'),
        ),
      );
      await t.pumpAndSettle();
      expect(find.text('Full tuition fees'), findsOneWidget);
      expect(find.text('Ringkasan lama'), findsNothing);
      expect(find.text('Syarat lengkap (2)'), findsOneWidget);
      expect(find.text('Applicants are not eligible if they'), findsOneWidget);
      expect(find.text('July to August, 2027'), findsOneWidget);
      expect(find.text('No other government scholarship'), findsNothing);
      await t.tap(find.text('Reminder'));
      await t.pumpAndSettle();
      expect(find.text('No other government scholarship'), findsOneWidget);
      await t.tap(find.text('contoh.example'));
      await t.pumpAndSettle();
      expect(dibuka.single.path, '/beasiswa');
    },
  );

  testWidgets(
    'detail menampilkan syarat dan berkas, membuka tautan resmi, mencatat klik',
    (t) async {
      t.view.physicalSize = const Size(390 * 2, 1600 * 2);
      t.view.devicePixelRatio = 2;
      addTearDown(t.view.reset);
      final dibuka = <Uri>[];
      final s = ServerPalsu({
        'GET /beasiswa/1': (o) => Balasan.ok({
          ...beasiswaJson(
            '1',
            'Beasiswa Satu',
            tenggat: tanggalApi(DateTime.now().add(const Duration(days: 5))),
          ),
          'manfaat': 'Biaya kuliah penuh',
          'tanggal_diperiksa': '2026-11-01',
          'persyaratan': [
            {
              'jenis': 'jenjang',
              'nilai_batas': {'nilai': 'S1'},
              'dapat_dikejar': false,
            },
          ],
          'berkas_wajib': [
            {'id': 'b1', 'nama_berkas': 'Transkrip nilai'},
          ],
        }),
        'GET /me/tersimpan': (o) => Balasan.ok([]),
        'GET /me/checklist': (o) => Balasan.ok([]),
        'POST /beasiswa/1/interaksi': (o) =>
            Balasan.ok({'id': 'i', 'aksi': 'klik'}),
      });
      pasangGetUji(
        s,
        bukaTautan: (u) async {
          dibuka.add(u);
          return true;
        },
      );
      await t.pumpWidget(
        MaterialApp(
          theme: buatTema(googleFonts: false),
          home: const DetailPage(id: '1'),
        ),
      );
      await t.pumpAndSettle();
      expect(find.text('Beasiswa Satu'), findsOneWidget);
      expect(find.text('Biaya kuliah penuh'), findsOneWidget);
      expect(find.textContaining('Jenjang'), findsOneWidget);
      expect(find.text('Transkrip nilai'), findsOneWidget);

      await t.tap(find.text('Buka Laman Resmi'));
      await t.pumpAndSettle();
      expect(dibuka.single.toString(), 'https://contoh.ac.id/1');
      expect(s.hitung('POST /beasiswa/1/interaksi'), 1);
      expect(s.terakhir('POST /beasiswa/1/interaksi').data, {'aksi': 'klik'});
    },
  );

  testWidgets(
    'detail menampilkan status kelayakan dan data seleksi tanpa angka peluang',
    (t) async {
      t.view.physicalSize = const Size(390 * 2, 2000 * 2);
      t.view.devicePixelRatio = 2;
      addTearDown(t.view.reset);
      t.platformDispatcher.accessibilityFeaturesTestValue =
          const FakeAccessibilityFeatures(disableAnimations: true);
      addTearDown(t.platformDispatcher.clearAccessibilityFeaturesTestValue);
      final s = ServerPalsu({
        'GET /beasiswa/1': (o) => Balasan.ok({
          ...beasiswaJson(
            '1',
            'LPDP Reguler',
            tenggat: tanggalApi(DateTime.now().add(const Duration(days: 9))),
          ),
          'kategori': 'memenuhi',
          'skor_kelayakan': 100,
          'estimasi_peluang': 22,
          'syarat_terpenuhi': 3,
          'syarat_total': 3,
          'luar_negeri': false,
          'alasan_peluang': ['Persaingan program ini umumnya sangat ketat.'],
          'dasar_peluang': 'statistik',
          'statistik_seleksi': [
            {
              'program': 'LPDP (beasiswa S2 dan S3)',
              'periode': '2024',
              'kuota': 10000,
              'pendaftar': 51027,
              'rasio': 0.19,
              'keandalan': 'rendah',
              'sumber': 'GoodStats, 19 Desember 2024',
              'url': 'https://goodstats.id/contoh',
            },
          ],
          'persyaratan': [],
          'berkas_wajib': [],
        }),
        'GET /me/tersimpan': (o) => Balasan.ok([]),
        'GET /me/checklist': (o) => Balasan.ok([]),
      });
      pasangGetUji(s);
      await t.pumpWidget(
        MaterialApp(
          theme: buatTema(googleFonts: false),
          home: const DetailPage(id: '1'),
        ),
      );
      await t.pumpAndSettle();
      expect(find.text('Kesesuaian dengan profil Anda'), findsOneWidget);
      expect(find.text('Syarat terpenuhi 3 dari 3'), findsOneWidget);
      expect(find.text('Estimasi peluang'), findsNothing);
      expect(find.textContaining('22%'), findsNothing);
      expect(find.textContaining('rasio'), findsNothing);
      expect(find.text('Data seleksi sebelumnya'), findsOneWidget);
      expect(find.textContaining('51.027 pendaftar'), findsOneWidget);
      expect(find.textContaining('Sumber: GoodStats'), findsOneWidget);
    },
  );
}
