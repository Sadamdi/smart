import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';
import 'package:smart_mobile/core/format.dart';
import 'package:smart_mobile/core/preferensi.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';
import 'package:smart_mobile/core/widgets/cincin_skor.dart';
import 'package:smart_mobile/core/widgets/kartu_beasiswa.dart';
import 'package:smart_mobile/features/beasiswa/domain/beasiswa.dart';
import 'package:smart_mobile/features/rekomendasi/domain/rekomendasi.dart';
import 'package:smart_mobile/features/rekomendasi/presentation/panduan_kartu.dart';

import 'helpers.dart';

final _larangan = RegExp(
  r'pencocokan|\d+\s?%|peluang|pasti diterima',
  caseSensitive: false,
);

String _hariKe(int n) => tanggalApi(DateTime.now().add(Duration(days: n)));

Map<String, Penangan> _rutePokok({
  Map<String, Penangan> tambahan = const {},
}) => {
  'GET /me': (o) => Balasan.ok(penggunaJson()),
  'GET /referensi/wilayah': (o) => Balasan.ok(wilayahJson()),
  'GET /notifikasi': (o) => Balasan.ok([]),
  'GET /me/tersimpan': (o) => Balasan.ok([]),
  'GET /me/checklist': (o) => Balasan.ok([]),
  'GET /me/kalender': (o) => Balasan.ok([]),
  'GET /rekomendasi/ringkasan': (o) =>
      Balasan.ok({'memenuhi': 2, 'hampir_memenuhi': 1, 'belum_memenuhi': 4}),
  'GET /rekomendasi': (o) => Balasan.ok([]),
  'POST /rekomendasi/hitung-ulang': (o) => Balasan.ok([]),
  'GET /beasiswa': (o) => Balasan.ok([]),
  'GET /beasiswa/negara': (o) => Balasan.ok([]),
  ...tambahan,
};

Future<void> _bukaUbahProfil(WidgetTester t) async {
  await t.scrollUntilVisible(
    find.text('Ubah profil'),
    300,
    scrollable: find.byType(Scrollable).first,
  );
  // Digulir sampai tengah: di tepi bawah tombolnya tertutup menu.
  await Scrollable.ensureVisible(
    t.element(find.text('Ubah profil')),
    alignment: 0.5,
  );
  await t.pumpAndSettle();
  await t.tap(find.text('Ubah profil'));
  await t.pumpAndSettle();
}

Future<void> _pasang(
  WidgetTester t,
  ServerPalsu s, {
  bool masuk = true,
  bool panduan = false,
}) async {
  t.view.physicalSize = const Size(390 * 2, 1400 * 2);
  t.view.devicePixelRatio = 2;
  addTearDown(t.view.reset);
  // Ilustrasi keadaan kosong berulang tanpa henti; dimatikan agar pumpAndSettle bisa selesai.
  t.platformDispatcher.accessibilityFeaturesTestValue =
      const FakeAccessibilityFeatures(disableAnimations: true);
  addTearDown(t.platformDispatcher.clearAccessibilityFeaturesTestValue);
  await t.pumpWidget(aplikasi(s, sudahMasuk: masuk, panduan: panduan));
  await t.pumpAndSettle();
}

Future<void> _tab(WidgetTester t, String label) async {
  await t.tap(
    label == 'Profil'
        ? find.byTooltip('Profil')
        : find.descendant(
            of: find.byType(NavigationBar),
            matching: find.text(label),
          ),
  );
  await t.pumpAndSettle();
}

void main() {
  siapkanGet();
  group('KartuBeasiswa', () {
    testWidgets(
      'menampilkan kategori, alasan, catatan; tanpa persen atau peluang',
      (t) async {
        var dibuka = false;
        await t.pumpWidget(
          MaterialApp(
            theme: buatTema(googleFonts: false),
            home: Scaffold(
              body: SingleChildScrollView(
                child: KartuBeasiswa(
                  beasiswa: BeasiswaRingkas(
                    id: '1',
                    nama: 'Beasiswa Uji',
                    penyelenggara: 'Yayasan Uji',
                    jenjang: 'S1',
                    tenggat: DateTime(2026, 11, 18),
                    tautanResmi: 'https://uji.id',
                  ),
                  kategori: Kategori.hampirMemenuhi,
                  alasan: const ['Jenjang S1 sesuai'],
                  catatan: const ['IPK kurang 0,10 dari syarat 3,50'],
                  sekarang: DateTime(2026, 11, 12),
                  tersimpan: false,
                  onSimpan: () {},
                  onBuka: () => dibuka = true,
                ),
              ),
            ),
          ),
        );
        expect(find.text('Beasiswa Uji'), findsOneWidget);
        expect(find.text('Hampir memenuhi'), findsOneWidget);
        expect(find.text('Jenjang S1 sesuai'), findsOneWidget);
        expect(find.text('IPK kurang 0,10 dari syarat 3,50'), findsOneWidget);
        expect(find.text('Tenggat 18 November 2026'), findsOneWidget);
        expect(find.text('6 hari lagi'), findsOneWidget);
        for (final w in t.widgetList<Text>(find.byType(Text))) {
          expect(w.data ?? '', isNot(matches(_larangan)));
        }
        // Kartu seluruhnya dapat diketuk; tidak ada tombol "Lihat detail" terpisah.
        expect(find.text('Lihat detail'), findsNothing);
        await t.tap(find.text('Beasiswa Uji'));
        expect(dibuka, isTrue);
      },
    );
  });

  group('Masuk', () {
    testWidgets('validasi form sebelum mengirim', (t) async {
      final s = ServerPalsu(_rutePokok());
      await _pasang(t, s, masuk: false);
      expect(find.text('Halo lagi!'), findsOneWidget);
      await t.tap(find.widgetWithText(FilledButton, 'Masuk'));
      await t.pump();
      expect(find.text('Masukkan alamat email yang valid.'), findsOneWidget);
      expect(find.text('Kata sandi wajib diisi.'), findsOneWidget);
      expect(s.hitung('POST /auth/login'), 0);
    });

    testWidgets('kredensial salah menampilkan pesan server', (t) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'POST /auth/login': (o) => Balasan.galat(
              401,
              'INVALID_CREDENTIALS',
              'Email atau kata sandi salah.',
            ),
          },
        ),
      );
      await _pasang(t, s, masuk: false);
      await t.enterText(find.widgetWithText(TextFormField, 'Email'), 'a@b.id');
      await t.enterText(
        find.widgetWithText(TextFormField, 'Kata sandi'),
        'salahsekali',
      );
      await t.tap(find.widgetWithText(FilledButton, 'Masuk'));
      await t.pumpAndSettle();
      expect(find.text('Email atau kata sandi salah.'), findsOneWidget);
    });

    testWidgets('masuk berhasil membuka Beranda', (t) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'POST /auth/login': (o) => Balasan.ok({
              'token_akses': 'a',
              'token_penyegar': 'p',
              'kedaluwarsa_detik': 900,
            }),
          },
        ),
      );
      await _pasang(t, s, masuk: false);
      await t.enterText(find.widgetWithText(TextFormField, 'Email'), 'a@b.id');
      await t.enterText(
        find.widgetWithText(TextFormField, 'Kata sandi'),
        'rahasia123',
      );
      await t.tap(find.widgetWithText(FilledButton, 'Masuk'));
      await t.pumpAndSettle();
      expect(find.text('Halo, Nabila'), findsOneWidget);
    });
  });

  group('Beranda', () {
    testWidgets('menampilkan sapaan, metrik, pilihan utama, dan tenggat', (
      t,
    ) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /rekomendasi': (o) => Balasan.ok([
              {
                'beasiswa': beasiswaJson(
                  '1',
                  'Beasiswa Unggulan',
                  tenggat: _hariKe(6),
                ),
                'kategori': 'memenuhi',
                'alasan': ['IPK memenuhi batas minimum'],
                'catatan_kekurangan': <String>[],
                'tenggat': _hariKe(6),
              },
            ]),
            'GET /me/kalender': (o) => Balasan.ok([
              {
                'jenis': 'tenggat',
                'tanggal': _hariKe(6),
                'judul': 'Beasiswa Unggulan',
                'ref_id': '1',
                'selesai': false,
              },
            ]),
          },
        ),
      );
      await _pasang(t, s);
      expect(find.text('Halo, Nabila'), findsOneWidget);
      expect(find.text('Memenuhi'), findsOneWidget);
      expect(find.text('Hampir'), findsOneWidget);
      expect(find.text('4'), findsOneWidget);
      await t.scrollUntilVisible(
        find.text('Tenggat terdekat'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      expect(find.text('Beasiswa Unggulan'), findsWidgets);
      for (final w in t.widgetList<Text>(find.byType(Text))) {
        expect(w.data ?? '', isNot(matches(_larangan)));
      }
    });

    testWidgets('galat jaringan menampilkan coba lagi dan pulih', (t) async {
      var gagal = true;
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /rekomendasi/ringkasan': (o) => gagal
                ? Balasan.putus()
                : Balasan.ok({
                    'memenuhi': 1,
                    'hampir_memenuhi': 0,
                    'belum_memenuhi': 0,
                  }),
          },
        ),
      );
      await _pasang(t, s);
      expect(find.text('Coba lagi'), findsWidgets);
      gagal = false;
      await t.ensureVisible(find.text('Coba lagi').first);
      await t.tap(find.text('Coba lagi').first);
      await t.pumpAndSettle();
      expect(find.text('Memenuhi'), findsOneWidget);
    });
  });

  group('Jelajah', () {
    testWidgets('daftar, kosong, dan galat dengan coba lagi', (t) async {
      var mode = 'galat';
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /beasiswa': (o) {
              if (mode == 'galat') return Balasan.putus();
              if (mode == 'kosong') return Balasan.ok([]);
              return Balasan.ok(
                [
                  beasiswaJson('1', 'Beasiswa Satu', tenggat: _hariKe(10)),
                  beasiswaJson('2', 'Beasiswa Dua', tenggat: _hariKe(20)),
                ],
                meta: {'kursor_berikut': null},
              );
            },
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Jelajah');
      expect(find.textContaining('Tidak dapat terhubung'), findsOneWidget);
      mode = 'ok';
      await t.tap(find.text('Coba lagi'));
      await t.pumpAndSettle();
      expect(find.text('Beasiswa Satu'), findsOneWidget);
      expect(find.text('Beasiswa Dua'), findsOneWidget);
      expect(find.text('Menampilkan 2 beasiswa'), findsOneWidget);
    });

    testWidgets(
      'filter jenjang memanggil API dengan parameter dan paginasi kursor',
      (t) async {
        final s = ServerPalsu(
          _rutePokok(
            tambahan: {
              'GET /beasiswa': (o) {
                final kursor = o.queryParameters['kursor'];
                if (kursor == 'k1') {
                  return Balasan.ok(
                    [beasiswaJson('3', 'Beasiswa Tiga')],
                    meta: {'kursor_berikut': null},
                  );
                }
                return Balasan.ok(
                  [beasiswaJson('1', 'Beasiswa Satu')],
                  meta: {'kursor_berikut': 'k1'},
                );
              },
            },
          ),
        );
        await _pasang(t, s);
        await _tab(t, 'Jelajah');
        expect(find.text('Beasiswa Satu'), findsOneWidget);

        await t.ensureVisible(find.text('S2'));
        await t.tap(find.text('S2'));
        await t.pumpAndSettle();
        expect(s.terakhir('GET /beasiswa').queryParameters['jenjang'], 'S2');

        await t.scrollUntilVisible(
          find.text('Muat beasiswa lainnya'),
          300,
          scrollable: find.byType(Scrollable).first,
        );
        await t.tap(find.text('Muat beasiswa lainnya'));
        await t.pumpAndSettle();
        expect(find.text('Beasiswa Tiga'), findsOneWidget);
        expect(find.text('Muat beasiswa lainnya'), findsNothing);
      },
    );

    testWidgets('keadaan kosong menjelaskan langkah berikutnya', (t) async {
      final s = ServerPalsu(_rutePokok());
      await _pasang(t, s);
      await _tab(t, 'Jelajah');
      expect(find.text('Belum ada beasiswa yang sesuai'), findsOneWidget);
    });
  });

  group('Rekomendasi', () {
    testWidgets('kartu memuat kategori, alasan, dan catatan kekurangan', (
      t,
    ) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /rekomendasi': (o) => Balasan.ok([
              {
                'beasiswa': beasiswaJson(
                  '2',
                  'Beasiswa Hampir',
                  tenggat: _hariKe(12),
                ),
                'kategori': 'hampir_memenuhi',
                'alasan': ['Jenjang S1 sesuai'],
                'catatan_kekurangan': [
                  'Perlu skor TOEFL 500, skor saat ini 470',
                ],
                'tenggat': _hariKe(12),
              },
            ]),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      expect(find.text('Beasiswa Hampir'), findsOneWidget);
      expect(
        find.text('Perlu skor TOEFL 500, skor saat ini 470'),
        findsOneWidget,
      );
      expect(find.text('Semua 7'), findsOneWidget);
      await t.ensureVisible(find.text('Hampir 1'));
      await t.tap(find.text('Hampir 1'));
      await t.pumpAndSettle();
      expect(
        s.terakhir('GET /rekomendasi').queryParameters['kategori'],
        'hampir_memenuhi',
      );
    });
  });

  group('Skor kelayakan dan wilayah', () {
    Map<String, dynamic> item(
      String id,
      String nama, {
      required Map<String, dynamic> kelayakan,
    }) => {
      'beasiswa': beasiswaJson(id, nama, tenggat: _hariKe(12)),
      'kategori': 'memenuhi',
      'alasan': ['Jenjang S1 sesuai'],
      'catatan_kekurangan': <String>[],
      'tenggat': _hariKe(12),
      ...kelayakan,
    };

    testWidgets('kartu menampilkan syarat terpenuhi X dari Y', (t) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /rekomendasi': (o) => Balasan.ok([
              item(
                '2',
                'Beasiswa Skor',
                kelayakan: {
                  'skor_kelayakan': 82,
                  'syarat_terpenuhi': 5,
                  'syarat_total': 6,
                  'luar_negeri': false,
                },
              ),
            ]),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      expect(find.text('Beasiswa Skor'), findsOneWidget);
      expect(find.text('Syarat terpenuhi 5 dari 6'), findsOneWidget);
    });

    testWidgets('tanpa syarat terukur tidak diberi angka', (t) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /rekomendasi': (o) => Balasan.ok([
              item(
                '3',
                'Beasiswa Tanpa Angka',
                kelayakan: {
                  'skor_kelayakan': null,
                  'syarat_terpenuhi': 0,
                  'syarat_total': 0,
                  'luar_negeri': false,
                },
              ),
            ]),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      expect(
        find.text('Syarat belum tercatat, cek laman resmi'),
        findsOneWidget,
      );
      expect(find.textContaining('Syarat terpenuhi'), findsNothing);
    });

    testWidgets('tab Luar negeri meminta wilayah luar ke server', (t) async {
      final s = ServerPalsu(_rutePokok());
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      expect(
        s.terakhir('GET /rekomendasi').queryParameters['wilayah'],
        'dalam',
      );
      await t.tap(find.byTooltip('Atur rekomendasi'));
      await t.pumpAndSettle();
      await t.tap(find.text('Luar negeri'));
      await t.pumpAndSettle();
      // Belum berlaku sebelum Terapkan ditekan.
      expect(
        s.terakhir('GET /rekomendasi').queryParameters['wilayah'],
        'dalam',
      );
      await t.tap(find.text('Terapkan'));
      await t.pumpAndSettle();
      expect(find.text('Luar negeri, paling sesuai'), findsOneWidget);
      expect(s.terakhir('GET /rekomendasi').queryParameters['wilayah'], 'luar');
      expect(
        s.terakhir('GET /rekomendasi/ringkasan').queryParameters['wilayah'],
        'luar',
      );
    });

    testWidgets(
      'Beranda: berganti ke Luar negeri memuat pilihan utama wilayah itu',
      (t) async {
        final s = ServerPalsu(_rutePokok());
        await _pasang(t, s);
        final luar = find.descendant(
          of: find.byType(TabWilayah),
          matching: find.text('Luar negeri'),
        );
        await t.ensureVisible(luar);
        await t.pumpAndSettle();
        await t.tap(luar);
        await t.pumpAndSettle();
        final minta = s.permintaan.where(
          (o) => o.path.endsWith('/rekomendasi') && o.method == 'GET',
        );
        expect(
          minta.any(
            (o) =>
                o.queryParameters['wilayah'] == 'luar' &&
                o.queryParameters['batas'] == 2,
          ),
          isTrue,
          reason: 'Pilihan utama Beranda harus diminta ulang untuk wilayah luar (bug: memuat terus)',
        );
      },
    );

    testWidgets('Rekomendasi: urut bawaan Paling sesuai dan dapat diganti', (
      t,
    ) async {
      final s = ServerPalsu(_rutePokok());
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      expect(
        s.terakhir('GET /rekomendasi').queryParameters['urut'],
        'kecocokan',
      );
      await t.tap(find.byTooltip('Atur rekomendasi'));
      await t.pumpAndSettle();
      await t.tap(find.text('Tenggat terdekat'));
      await t.tap(find.text('Terapkan'));
      await t.pumpAndSettle();
      expect(s.terakhir('GET /rekomendasi').queryParameters['urut'], 'tenggat');
      expect(find.textContaining('Peluang'), findsNothing);

      // Bentuk kartu atau daftar juga dipilih di lembar yang sama, dan baru berlaku setelah Terapkan.
      final pref = Get.find<PreferensiLokal>();
      expect(pref.tampilan.value, 'kartu');
      await t.tap(find.byTooltip('Atur rekomendasi'));
      await t.pumpAndSettle();
      await t.tap(find.text('Daftar'));
      await t.pumpAndSettle();
      expect(pref.tampilan.value, 'kartu');
      await t.tap(find.text('Terapkan'));
      await t.pumpAndSettle();
      expect(pref.tampilan.value, 'daftar');
    });

    testWidgets('tombol profil ada di pojok kanan atas setiap tab', (t) async {
      final s = ServerPalsu(_rutePokok());
      await _pasang(t, s);
      final letak = <Offset>{};
      for (final tab in [null, 'Rekomendasi', 'Jelajah', 'Kalender', 'Asisten']) {
        if (tab != null) await _tab(t, tab);
        letak.add(t.getCenter(find.byTooltip('Profil').hitTestable()));
      }
      expect(letak.map((o) => o.dx.round()).toSet(), hasLength(1));
      await t.tap(find.byTooltip('Profil').hitTestable());
      await t.pumpAndSettle();
      expect(s.hitung('GET /me'), greaterThan(0));
    });

    testWidgets('Jelajah: lingkup, provinsi, dan Indonesia dari bola dunia', (
      t,
    ) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /beasiswa/negara': (o) => Balasan.ok([
              {'negara': 'Indonesia', 'jumlah': 9, 'luar_negeri': false},
              {'negara': 'Jepang', 'jumlah': 4, 'luar_negeri': true},
            ]),
            'GET /beasiswa/provinsi': (o) => Balasan.ok([
              {'provinsi': 'Jawa Timur', 'jumlah': 5},
            ]),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Jelajah');
      Map<String, dynamic> q() => s.terakhir('GET /beasiswa').queryParameters;
      expect(q()['wilayah'], isNull);
      expect(find.text('13 beasiswa'), findsOneWidget);
      await t.tap(find.text('Luar negeri'));
      await t.pumpAndSettle();
      expect(q()['wilayah'], 'luar');
      expect(find.text('4 beasiswa luar negeri'), findsOneWidget);
      await t.tap(find.text('Dalam negeri'));
      await t.pumpAndSettle();
      expect(q()['wilayah'], 'dalam');
      await t.tap(find.text('Jawa Timur'));
      await t.pumpAndSettle();
      expect(q()['provinsi'], 'Jawa Timur');
      await t.tap(find.byTooltip('Tampilkan semua provinsi'));
      await t.pumpAndSettle();
      expect(q()['provinsi'], isNull);
      await t.tap(find.text('Semua').first);
      await t.pumpAndSettle();
      await t.tap(find.text('Indonesia'));
      await t.pumpAndSettle();
      expect(q()['wilayah'], 'dalam');
    });
  });

  group('Tumpukan kartu', () {
    Map<String, Penangan> rute(List<String> nama) => _rutePokok(
      tambahan: {
        'GET /rekomendasi': (o) => Balasan.ok([
          for (final (i, n) in nama.indexed)
            {
              'beasiswa': beasiswaJson('k$i', n, tenggat: _hariKe(12)),
              'kategori': 'memenuhi',
              'alasan': ['Jenjang S1 sesuai'],
              'catatan_kekurangan': <String>[],
              'tenggat': _hariKe(12),
            },
        ]),
        for (var i = 0; i < nama.length; i++) ...{
          'POST /beasiswa/k$i/interaksi': (o) => Balasan.ok(null),
          'DELETE /beasiswa/k$i/interaksi/simpan': (o) => Balasan.ok(null),
          'DELETE /beasiswa/k$i/interaksi/lewati': (o) => Balasan.ok(null),
        },
      },
    );

    testWidgets(
      'kartu berikutnya terlihat di belakang dan simpan dapat diurungkan',
      (t) async {
        final s = ServerPalsu(rute(['Satu', 'Dua', 'Tiga', 'Empat']));
        await _pasang(t, s);
        await _tab(t, 'Rekomendasi');
        expect(find.text('Satu'), findsOneWidget);
        expect(find.text('Dua'), findsOneWidget);
        expect(find.text('Empat'), findsNothing);
        expect(find.textContaining('1 dari 4'), findsOneWidget);

        await t.ensureVisible(find.text('Simpan'));
        await t.tap(find.text('Simpan'));
        await t.pumpAndSettle();
        expect(
          (s.terakhir('POST /beasiswa/k0/interaksi').data as Map)['aksi'],
          'simpan',
        );
        expect(find.textContaining('2 dari 4'), findsOneWidget);

        await t.tap(find.text('Urungkan'));
        await t.pumpAndSettle();
        expect(s.hitung('DELETE /beasiswa/k0/interaksi/simpan'), 1);
        expect(find.textContaining('1 dari 4'), findsOneWidget);
      },
    );

    testWidgets('pemberitahuan urungkan hilang sendiri dan saat pindah tab', (
      t,
    ) async {
      final s = ServerPalsu(rute(['Satu', 'Dua', 'Tiga', 'Empat']));
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      await t.ensureVisible(find.text('Simpan'));
      await t.tap(find.text('Simpan'));
      await t.pumpAndSettle();
      expect(find.text('Urungkan'), findsOneWidget);
      await t.pump(const Duration(seconds: 5));
      await t.pumpAndSettle();
      expect(find.text('Urungkan'), findsNothing);

      await t.tap(find.text('Simpan'));
      await t.pumpAndSettle();
      expect(find.text('Urungkan'), findsOneWidget);
      await _tab(t, 'Jelajah');
      expect(find.text('Urungkan'), findsNothing);
    });

    testWidgets('menggeser ke kiri melewati kartu', (t) async {
      final s = ServerPalsu(rute(['Satu', 'Dua']));
      await _pasang(t, s);
      await _tab(t, 'Rekomendasi');
      await t.drag(find.text('Satu'), const Offset(-300, 0));
      await t.pumpAndSettle();
      expect(
        (s.terakhir('POST /beasiswa/k0/interaksi').data as Map)['aksi'],
        'lewati',
      );
    });

    testWidgets('panduan hanya muncul sekali', (t) async {
      final s = ServerPalsu(rute(['Satu', 'Dua']));
      await _pasang(t, s, panduan: true);
      await _tab(t, 'Rekomendasi');
      expect(find.byType(PanduanKartu), findsOneWidget);
      for (final l in ['Lanjut', 'Lanjut', 'Mulai']) {
        await t.tap(find.text(l));
        await t.pumpAndSettle();
      }
      expect(find.byType(PanduanKartu), findsNothing);
      await _tab(t, 'Beranda');
      await _tab(t, 'Rekomendasi');
      expect(find.byType(PanduanKartu), findsNothing);
    });
  });

  group('Jelajah negara', () {
    testWidgets('semua negara di basis data tampil dan memilihnya menyaring', (
      t,
    ) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /beasiswa/negara': (o) => Balasan.ok([
              {'negara': 'Indonesia', 'jumlah': 20, 'luar_negeri': false},
              {'negara': 'Jepang', 'jumlah': 9, 'luar_negeri': true},
              {'negara': 'Jerman', 'jumlah': 4, 'luar_negeri': true},
            ]),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Jelajah');
      await t.tap(find.text('Luar negeri'));
      await t.pumpAndSettle();
      expect(find.text('Jerman'), findsOneWidget);
      expect(find.text('Indonesia'), findsNothing);
      await t.tap(find.text('Jepang'));
      await t.pumpAndSettle();
      expect(s.terakhir('GET /beasiswa').queryParameters['negara'], 'Jepang');
    });
  });

  group('Kalender dan checklist', () {
    testWidgets('mencentang berkas mengirim PUT dan memuat ulang', (t) async {
      var selesai = false;
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /me/checklist': (o) => Balasan.ok([
              {
                'beasiswa': beasiswaJson(
                  '1',
                  'Beasiswa Satu',
                  tenggat: _hariKe(9),
                ),
                'berkas': [
                  {
                    'id': 'b1',
                    'nama_berkas': 'Transkrip nilai',
                    'selesai': selesai,
                  },
                ],
              },
            ]),
            'PUT /me/checklist/b1': (o) {
              selesai = (o.data as Map)['selesai'] as bool;
              return Balasan.ok({'selesai': selesai});
            },
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Kalender');
      await t.scrollUntilVisible(
        find.text('Transkrip nilai'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      await t.tap(find.text('Transkrip nilai'));
      await t.pumpAndSettle();
      expect(s.hitung('PUT /me/checklist/b1'), 1);
      expect(selesai, isTrue);
      expect(find.text('1/1 siap'), findsOneWidget);
    });

    testWidgets('ringkasan tampil dan tugas pribadi tersimpan lewat dialog', (
      t,
    ) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /me/kalender': (o) => Balasan.ok([
              {
                'jenis': 'tenggat',
                'tanggal': _hariKe(3),
                'judul': 'Beasiswa Unggulan',
                'ref_id': '1',
                'selesai': false,
              },
              {
                'jenis': 'tugas',
                'tanggal': _hariKe(1),
                'judul': 'Minta surat rekomendasi',
                'ref_id': 't1',
                'selesai': false,
              },
            ]),
            'POST /me/tugas': (o) => Balasan.ok({
              'id': 't2',
              'judul': 'Kirim esai',
              'tanggal': _hariKe(0),
              'selesai': false,
            }),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Kalender');
      expect(find.text('Tenggat 7 hari'), findsOneWidget);
      expect(find.text('Tugas aktif'), findsOneWidget);

      // Batal lalu buka lagi: dialog harus menutup tanpa galat pengendali teks.
      await t.tap(find.text('+ Tugas'));
      await t.pumpAndSettle();
      await t.tap(find.text('Batal'));
      await t.pumpAndSettle();
      expect(s.hitung('POST /me/tugas'), 0);

      await t.tap(find.text('+ Tugas'));
      await t.pumpAndSettle();
      await t.enterText(find.byKey(const Key('judul-tugas')), '  Kirim esai ');
      await t.tap(find.text('Simpan'));
      await t.pumpAndSettle();
      expect(s.hitung('POST /me/tugas'), 1);
      expect(s.terakhir('POST /me/tugas').data['judul'], 'Kirim esai');
    });
  });

  group('Dokumen', () {
    Map<String, Penangan> ruteDokumen() => _rutePokok(
      tambahan: {
        'GET /me/dokumen': (o) => Balasan.ok([
          {
            'id': 'd1',
            'jenis': 'cv',
            'nama_berkas': 'CV Nabila.pdf',
            'status_baca': 'selesai',
            'hasil_baca': {'ipk': '3.80'},
          },
          {
            'id': 'd2',
            'jenis': 'sertifikat',
            'nama_berkas': 'Sertifikat TOEFL.pdf',
            'status_baca': 'selesai',
            'hasil_baca': null,
          },
        ]),
        'DELETE /me/dokumen/d1': (o) => Balasan.ok(null),
      },
    );

    Future<void> buka(WidgetTester t, ServerPalsu s) async {
      await _pasang(t, s);
      GoRouter.of(t.element(find.byType(Scaffold).first)).go('/dokumen');
      await t.pumpAndSettle();
    }

    testWidgets('saringan jenis menampilkan berkas yang sesuai', (t) async {
      await buka(t, ServerPalsu(ruteDokumen()));
      expect(find.text('Berkas tersimpan'), findsOneWidget);
      await t.tap(find.text('Sertifikat (1)'));
      await t.pumpAndSettle();
      expect(find.text('CV Nabila.pdf'), findsNothing);
      expect(find.text('Sertifikat TOEFL.pdf'), findsOneWidget);
      await t.tap(find.text('Semua (2)'));
      await t.pumpAndSettle();
      expect(find.text('CV Nabila.pdf'), findsOneWidget);
    });

    testWidgets('hapus berkas meminta konfirmasi lebih dulu', (t) async {
      final s = ServerPalsu(ruteDokumen());
      await buka(t, s);
      await t.ensureVisible(find.byTooltip('Hapus').first);
      await t.tap(find.byTooltip('Hapus').first);
      await t.pumpAndSettle();
      expect(find.text('Hapus CV Nabila.pdf?'), findsOneWidget);
      await t.tap(find.text('Batal'));
      await t.pumpAndSettle();
      expect(s.hitung('DELETE /me/dokumen/d1'), 0);

      await t.tap(find.byTooltip('Hapus').first);
      await t.pumpAndSettle();
      await t.tap(find.widgetWithText(FilledButton, 'Hapus'));
      await t.pumpAndSettle();
      expect(s.hitung('DELETE /me/dokumen/d1'), 1);
    });

    testWidgets('gagal terbaca: alasan, baca ulang, lalu isi manual', (
      t,
    ) async {
      Map<String, dynamic> dok(String status, Map<String, dynamic>? hasil) => {
        'id': 'd3',
        'jenis': 'transkrip',
        'nama_berkas': 'Transkrip.pdf',
        'status_baca': status,
        'ada_berkas': true,
        'hasil_baca': hasil,
      };
      var isi = dok('gagal', {'alasan_gagal': 'Berkas dikunci kata sandi.'});
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /me/dokumen': (o) => Balasan.ok([isi]),
            'POST /me/dokumen/d3/baca-ulang': (o) => Balasan.ok(isi),
            'PUT /me/dokumen/d3/hasil-baca': (o) {
              isi = dok('selesai', {'ipk': 3.75, 'kampus': 'Kampus Uji'});
              return Balasan.ok(isi);
            },
          },
        ),
      );
      await buka(t, s);
      expect(find.text('Berkas dikunci kata sandi.'), findsOneWidget);
      expect(find.text('Terapkan ke profil'), findsNothing);

      await t.ensureVisible(find.text('Baca ulang'));
      await t.tap(find.text('Baca ulang'));
      await t.pumpAndSettle();
      expect(s.hitung('POST /me/dokumen/d3/baca-ulang'), 1);

      await t.ensureVisible(find.text('Isi manual'));
      await t.tap(find.text('Isi manual'));
      await t.pumpAndSettle();
      await t.enterText(find.byKey(const Key('koreksi-ipk')), 'tiga');
      await t.ensureVisible(find.text('Simpan'));
      await t.tap(find.text('Simpan'));
      await t.pumpAndSettle();
      expect(find.text('Isi dengan angka, contoh 3,75.'), findsOneWidget);
      await t.enterText(find.byKey(const Key('koreksi-ipk')), '3,75');
      await t.enterText(find.byKey(const Key('koreksi-kampus')), 'Kampus Uji');
      await t.ensureVisible(find.text('Simpan'));
      await t.tap(find.text('Simpan'));
      await t.pumpAndSettle();
      expect(s.terakhir('PUT /me/dokumen/d3/hasil-baca').data, {
        'hasil_baca': {'kampus': 'Kampus Uji', 'ipk': 3.75},
      });
      expect(find.text('Kampus Uji, IPK 3.75'), findsOneWidget);
      expect(find.text('Terapkan ke profil'), findsOneWidget);
    });
  });

  group('Profil dan notifikasi', () {
    testWidgets('profil menampilkan data dan menyimpan perubahan', (t) async {
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'PUT /me/profil': (o) =>
                Balasan.ok({...penggunaJson(), 'kampus': 'Kampus Baru'}),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Profil');
      await t.scrollUntilVisible(
        find.text('Universitas Contoh'),
        200,
        scrollable: find.byType(Scrollable).first,
      );
      expect(find.text('Universitas Contoh'), findsOneWidget);
      await _bukaUbahProfil(t);
      await t.enterText(
        find.widgetWithText(TextFormField, 'Kampus (opsional)'),
        'Kampus Baru',
      );
      await t.enterText(find.widgetWithText(TextFormField, 'IPK *'), '5');
      await t.ensureVisible(find.text('Simpan perubahan'));
      await t.pumpAndSettle();
      await t.tap(find.text('Simpan perubahan'));
      await t.pumpAndSettle();
      await t.ensureVisible(find.widgetWithText(TextFormField, 'IPK *'));
      await t.pumpAndSettle();
      expect(find.textContaining('IPK harus berupa angka'), findsOneWidget);
      expect(s.hitung('PUT /me/profil'), 0);
      await t.enterText(find.widgetWithText(TextFormField, 'IPK *'), '3,8');
      final ringkasanSebelum = s.hitung('GET /rekomendasi/ringkasan');
      await t.ensureVisible(find.text('Simpan perubahan'));
      await t.pumpAndSettle();
      await t.tap(find.text('Simpan perubahan'));
      await t.pumpAndSettle();
      expect(s.terakhir('PUT /me/profil').data['ipk'], 3.8);
      expect(
        s.hitung('GET /rekomendasi/ringkasan'),
        greaterThan(ringkasanSebelum),
      );
      expect(find.text('Kampus Baru'), findsOneWidget);
      // Menyimpan profil memicu hitung ulang rekomendasi di latar belakang (spanduk Memperbarui rekomendasi).
      expect(s.hitung('POST /rekomendasi/hitung-ulang'), 1);
    });

    testWidgets(
      'profil: domisili tampil, referensi dimuat sekali, provinsi mengikuti negara',
      (t) async {
        final s = ServerPalsu(
          _rutePokok(
            tambahan: {
              'PUT /me/profil': (o) => Balasan.ok({
                ...penggunaJson(),
                'negara_domisili': 'Malaysia',
                'provinsi_domisili': null,
              }),
            },
          ),
        );
        await _pasang(t, s);
        await _tab(t, 'Profil');
        expect(find.text('Provinsi', skipOffstage: false), findsOneWidget);
        expect(find.text('Jawa Timur', skipOffstage: false), findsOneWidget);
        expect(s.hitung('GET /referensi/wilayah'), 0);
        await _bukaUbahProfil(t);
        expect(s.hitung('GET /referensi/wilayah'), 1);
        expect(find.text('Domisili'), findsWidgets);
        await t.scrollUntilVisible(
          find.text('Provinsi (opsional)'),
          300,
          scrollable: find.byType(Scrollable).first,
        );
        expect(find.text('Provinsi (opsional)'), findsOneWidget);
        await t.tap(find.text('Negara domisili *'));
        await t.pumpAndSettle();
        await t.tap(find.text('Malaysia').last);
        await t.pumpAndSettle();
        expect(find.text('Provinsi (opsional)'), findsNothing);
        await t.ensureVisible(find.text('Simpan perubahan'));
        await t.pumpAndSettle();
        await t.tap(find.text('Simpan perubahan'));
        await t.pumpAndSettle();
        final body = s.terakhir('PUT /me/profil').data as Map;
        expect(body['negara_domisili'], 'Malaysia');
        expect(body.containsKey('provinsi_domisili'), isFalse);
        expect(find.text('Malaysia', skipOffstage: false), findsOneWidget);
        expect(find.text('Provinsi', skipOffstage: false), findsNothing);
      },
    );

    testWidgets('profil: referensi gagal memberi tombol Coba lagi', (t) async {
      var gagal = true;
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /referensi/wilayah': (o) =>
                gagal ? Balasan.putus() : Balasan.ok(wilayahJson()),
          },
        ),
      );
      await _pasang(t, s);
      await _tab(t, 'Profil');
      await _bukaUbahProfil(t);
      await t.scrollUntilVisible(
        find.text('Coba lagi'),
        300,
        scrollable: find.byType(Scrollable).first,
      );
      gagal = false;
      await t.tap(find.text('Coba lagi'));
      await t.pumpAndSettle();
      expect(find.text('Coba lagi'), findsNothing);
      expect(s.hitung('GET /referensi/wilayah'), 2);
    });

    testWidgets('notifikasi: daftar dan tandai semua dibaca', (t) async {
      var dibaca = false;
      final s = ServerPalsu(
        _rutePokok(
          tambahan: {
            'GET /notifikasi': (o) => Balasan.ok([
              {
                'id': 'n1',
                'jenis': 'tenggat',
                'dibaca': dibaca,
                'tanggal_acuan': _hariKe(3),
                'judul': 'Tenggat 3 hari lagi',
                'pesan': 'Beasiswa Satu ditutup segera.',
                'beasiswa_id': '1',
              },
            ]),
            'PUT /notifikasi/baca-semua': (o) {
              dibaca = true;
              return Balasan.ok({});
            },
          },
        ),
      );
      await _pasang(t, s);
      await t.tap(find.byTooltip('Notifikasi'));
      await t.pumpAndSettle();
      expect(find.text('Tenggat 3 hari lagi'), findsOneWidget);
      await t.tap(find.text('Tandai semua dibaca'));
      await t.pumpAndSettle();
      expect(s.hitung('PUT /notifikasi/baca-semua'), 1);
      expect(find.text('Tandai semua dibaca'), findsNothing);
    });
  });

  group('Asisten', () {
    Map<String, Penangan> rute(List<Map<String, dynamic>> sesi) => _rutePokok(
      tambahan: {
        'GET /chat/status': (o) => Balasan.ok({'tersedia': true}),
        'GET /chat/sesi': (o) => Balasan.ok(sesi),
        'GET /chat/riwayat': (o) => Balasan.ok([
          {
            'id': 'c1',
            'sesi_id': 's1',
            'pesan': 'Cari beasiswa Jepang',
            'jawaban': 'Ini daftarnya',
            'waktu': '2026-12-22T10:00:00Z',
            'rujukan': <Object>[],
          },
        ]),
      },
    );

    testWidgets('mulai kosong walau ada riwayat, lalu dapat dilanjutkan', (
      t,
    ) async {
      final s = ServerPalsu(
        rute([
          {
            'id': 's1',
            'judul': 'Beasiswa Jepang',
            'diubah_pada': '2026-12-22T10:00:00Z',
            'jumlah': 1,
          },
        ]),
      );
      await _pasang(t, s);
      await _tab(t, 'Asisten');
      expect(find.text('Mau tanya apa?'), findsOneWidget);
      expect(find.byTooltip('Riwayat percakapan'), findsOneWidget);
      expect(find.text('Ini daftarnya'), findsNothing);
      expect(s.hitung('GET /chat/riwayat'), 0);

      await t.ensureVisible(find.text('Lanjutkan: Beasiswa Jepang'));
      await t.pumpAndSettle();
      await t.tap(find.text('Lanjutkan: Beasiswa Jepang'));
      await t.pumpAndSettle();
      expect(find.text('Cari beasiswa Jepang'), findsOneWidget);
      expect(find.text('Mau tanya apa?'), findsNothing);
    });

    testWidgets('tanpa riwayat tidak menawarkan melanjutkan', (t) async {
      await _pasang(t, ServerPalsu(rute([])));
      await _tab(t, 'Asisten');
      expect(find.text('Mau tanya apa?'), findsOneWidget);
      expect(find.textContaining('Lanjutkan:'), findsNothing);
      expect(find.textContaining('Lanjutkan:'), findsNothing);
    });
  });
}
