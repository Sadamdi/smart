// Lupa kata sandi dan kode dari admin: undangan admin instansi atau atur ulang kata sandi.
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:smart_mobile/features/dokumen/domain/hasil_baca.dart';

import 'helpers.dart';

const _kode = 'ABCDE-FGHJK-LMNPQ-RSTUV';

Map<String, Penangan> _rute({
  required String jenis,
  bool punyaAkun = false,
}) => {
  'POST /auth/kode/periksa': (o) => Balasan.ok({
    'jenis': jenis,
    'email': 'rina@uji.ac.id',
    'nama_instansi': jenis == 'undangan_admin_instansi' ? 'Kampus Uji' : null,
    'sudah_punya_akun': punyaAkun,
    'kedaluwarsa_pada': '2026-12-31T03:00:00Z',
  }),
};

Balasan _sesi(Object _) => Balasan.ok({
  'token_akses': 'a',
  'token_penyegar': 'r',
  'pengguna': penggunaJson(),
});

Future<void> _buka(WidgetTester t, ServerPalsu s, String jalur) async {
  await t.pumpWidget(aplikasi(s, sudahMasuk: false));
  await t.pumpAndSettle();
  GoRouter.of(t.element(find.byType(Scaffold).first)).go(jalur);
  await t.pumpAndSettle();
}

Future<void> _tekan(WidgetTester t, String teks) async {
  final f = find.text(teks);
  await t.ensureVisible(f);
  await t.pumpAndSettle();
  await t.tap(f);
  await t.pumpAndSettle();
}

Future<void> _masukkanKode(WidgetTester t) async {
  await t.enterText(find.byKey(const Key('kolom-kode')), _kode);
  await _tekan(t, 'Lanjut');
}

void main() {
  siapkanGet();

  testWidgets('layar masuk mengantar ke lupa kata sandi lalu minta kode', (
    t,
  ) async {
    final s = ServerPalsu({'POST /auth/lupa-sandi': (o) => Balasan.ok(null)});
    await _buka(t, s, '/masuk');
    await _tekan(t, 'Lupa kata sandi');
    await _tekan(t, 'Minta kode');
    expect(find.text('Masukkan alamat email yang valid.'), findsOneWidget);
    await t.enterText(
      find.widgetWithText(TextFormField, 'Email'),
      'rina@uji.ac.id',
    );
    await _tekan(t, 'Minta kode');
    expect(s.terakhir('POST /auth/lupa-sandi').data, {
      'email': 'rina@uji.ac.id',
    });
    expect(find.text('Permintaan tercatat'), findsOneWidget);
    await _tekan(t, 'Kembali ke halaman masuk');
    expect(find.text('Halo lagi!'), findsOneWidget);
  });

  testWidgets('kode yang dikirim otomatis menyuruh memeriksa email', (t) async {
    final s = ServerPalsu({
      'POST /auth/lupa-sandi': (o) => Balasan.ok({'otomatis': true}),
    });
    await _buka(t, s, '/lupa-sandi');
    await t.enterText(
      find.widgetWithText(TextFormField, 'Email'),
      'rina@uji.ac.id',
    );
    await _tekan(t, 'Minta kode');
    expect(find.text('Periksa emailmu'), findsOneWidget);
    expect(find.textContaining('admin SMART mengirim'), findsNothing);
  });

  testWidgets('kode atur ulang membuat kata sandi baru', (t) async {
    final s = ServerPalsu({
      ..._rute(jenis: 'atur_ulang_sandi', punyaAkun: true),
      'POST /auth/atur-ulang-sandi': _sesi,
    });
    await _buka(t, s, '/kode');
    await _masukkanKode(t);
    expect(find.text('rina@uji.ac.id'), findsOneWidget);
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      'pendek',
    );
    await _tekan(t, 'Simpan kata sandi');
    expect(s.hitung('POST /auth/atur-ulang-sandi'), 0);
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      'contoh-uji-baru',
    );
    await _tekan(t, 'Simpan kata sandi');
    expect(s.terakhir('POST /auth/atur-ulang-sandi').data, {
      'kode': _kode,
      'kata_sandi_baru': 'contoh-uji-baru',
    });
    expect(find.text('Satu langkah lagi'), findsNothing);
  });

  testWidgets('undangan untuk email baru meminta nama dan kata sandi', (
    t,
  ) async {
    final s = ServerPalsu({
      ..._rute(jenis: 'undangan_admin_instansi'),
      'POST /auth/undangan/daftar': _sesi,
    });
    await _buka(t, s, '/kode');
    await _masukkanKode(t);
    expect(find.text('Admin Kampus Uji'), findsOneWidget);
    await t.enterText(find.byKey(const Key('kolom-nama')), 'Rina');
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      'contoh-uji-baru',
    );
    await _tekan(t, 'Terima undangan');
    expect(s.terakhir('POST /auth/undangan/daftar').data, {
      'kode': _kode,
      'nama': 'Rina',
      'kata_sandi': 'contoh-uji-baru',
    });
  });

  testWidgets('undangan akun lama: gagal diterima tidak meninggalkan sesi', (
    t,
  ) async {
    final s = ServerPalsu({
      ..._rute(jenis: 'undangan_admin_instansi', punyaAkun: true),
      'POST /auth/login': _sesi,
      'POST /auth/undangan/terima': (o) =>
          Balasan.galat(409, 'CONFLICT', 'Undangan sudah dibatalkan.'),
    });
    await _buka(t, s, '/kode');
    await _masukkanKode(t);
    expect(find.byKey(const Key('kolom-nama')), findsNothing);
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      'contoh-uji',
    );
    await _tekan(t, 'Masuk dan terima undangan');
    expect(s.hitung('POST /auth/undangan/terima'), 1);
    expect(find.text('Undangan sudah dibatalkan.'), findsOneWidget);
    expect(find.text('Satu langkah lagi'), findsOneWidget);
  });

  testWidgets('kode salah menampilkan pesan server', (t) async {
    final s = ServerPalsu({
      'POST /auth/kode/periksa': (o) =>
          Balasan.galat(404, 'NOT_FOUND', 'Kode tidak dikenal.'),
    });
    await _buka(t, s, '/kode');
    await _masukkanKode(t);
    expect(find.text('Kode tidak dikenal.'), findsOneWidget);
  });

  for (final gelap in [false, true]) {
    testWidgets('muat pada 320 dp, huruf 130%, gelap=$gelap', (t) async {
      t.view.physicalSize = const Size(320 * 2, 640 * 2);
      t.view.devicePixelRatio = 2;
      addTearDown(t.view.reset);
      t.platformDispatcher.textScaleFactorTestValue = 1.3;
      t.platformDispatcher.platformBrightnessTestValue = gelap
          ? Brightness.dark
          : Brightness.light;
      addTearDown(t.platformDispatcher.clearAllTestValues);
      final s = ServerPalsu(_rute(jenis: 'undangan_admin_instansi'));
      await _buka(t, s, '/masuk');
      await _buka(t, s, '/lupa-sandi');
      await _buka(t, s, '/kode');
      await _masukkanKode(t);
      expect(find.text('Admin Kampus Uji'), findsOneWidget);
      expect(t.takeException(), isNull);
    });
  }

  testWidgets('hapus akun menunggu HAPUS diketik', (t) async {
    final s = ServerPalsu({
      'GET /me': (o) => Balasan.ok(penggunaJson()),
      'DELETE /me': (o) => Balasan.ok(null),
    });
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    GoRouter.of(t.element(find.byType(Scaffold).first)).go('/privasi');
    await t.pumpAndSettle();
    await _tekan(t, 'Hapus akun dan data');
    TextButton tombol() =>
        t.widget(find.widgetWithText(TextButton, 'Hapus akun'));
    expect(tombol().onPressed, isNull);
    await t.enterText(find.byKey(const Key('ketik-hapus')), 'hapus');
    await t.pump();
    expect(tombol().onPressed, isNull);
    await t.enterText(find.byKey(const Key('ketik-hapus')), 'HAPUS');
    await t.pump();
    await _tekan(t, 'Hapus akun');
    expect(s.hitung('DELETE /me'), 1);
    expect(find.text('Halo lagi!'), findsOneWidget);
  });

  testWidgets('ganti kata sandi dan email dari pengaturan', (t) async {
    final s = ServerPalsu({
      'GET /me': (o) => Balasan.ok(penggunaJson()),
      'POST /auth/ganti-kata-sandi': _sesi,
      'POST /auth/ganti-email': (o) =>
          Balasan.galat(403, 'FORBIDDEN', 'Kata sandi salah'),
    });
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    GoRouter.of(t.element(find.byType(Scaffold).first))
        .go('/pengaturan/keamanan');
    await t.pumpAndSettle();

    Future<void> isi(String label, String nilai) async {
      final f = find.widgetWithText(TextFormField, label);
      await t.ensureVisible(f);
      await t.pumpAndSettle();
      await t.enterText(f, nilai);
    }

    Future<void> tekan(Finder f) async {
      await t.ensureVisible(f);
      await t.pumpAndSettle();
      await t.tap(f);
      await t.pumpAndSettle();
    }

    final tombolSandi = find.widgetWithText(FilledButton, 'Ganti kata sandi');
    await isi('Kata sandi lama', 'contoh-lama');
    await isi('Kata sandi baru', 'contoh-uji-baru');
    await isi('Ulangi kata sandi baru', 'beda');
    await tekan(tombolSandi);
    expect(find.text('Ulangan kata sandi baru belum sama.'), findsOneWidget);
    expect(s.hitung('POST /auth/ganti-kata-sandi'), 0);
    await isi('Ulangi kata sandi baru', 'contoh-uji-baru');
    await tekan(tombolSandi);
    expect(s.terakhir('POST /auth/ganti-kata-sandi').data, {
      'kata_sandi_lama': 'contoh-lama',
      'kata_sandi_baru': 'contoh-uji-baru',
    });
    expect(find.textContaining('Kata sandi diganti.'), findsOneWidget);

    await isi('Email baru', 'baru@uji.ac.id');
    await isi('Kata sandi saat ini', 'salah');
    final tombolEmail = find.widgetWithText(FilledButton, 'Ganti email');
    await tekan(tombolEmail);
    expect(s.terakhir('POST /auth/ganti-email').data, {
      'email_baru': 'baru@uji.ac.id',
      'kata_sandi': 'salah',
    });
    expect(find.text('Kata sandi salah'), findsOneWidget);
  });

  group('hasil baca', () {
    test('koreksi mempertahankan kolom lain dan menghapus yang kosong', () {
      expect(
        susunHasil(
          {
            'kampus': 'Lama',
            'keahlian': ['Dart'],
            'alasan_gagal': 'x',
            'skor_bahasa': {'toefl': 500},
          },
          {'kampus': '', 'ipk': '3,5', 'ielts': '6.5'},
          dosen: false,
        ),
        {
          'keahlian': ['Dart'],
          'ipk': 3.5,
          'skor_bahasa': {'ielts': 6.5},
        },
      );
    });

    test('rincian memberi label dan menyembunyikan yang kosong', () {
      expect(
        rincianHasil({
          'ipk': 3.8,
          'kampus': '',
          'jenis_identitas': 'nuptk',
          'nomor_identitas': '1',
          'organisasi': [
            {'nama': 'BEM'},
          ],
        }),
        [('IPK', '3.8'), ('NUPTK', '1'), ('Organisasi', 'BEM')],
      );
    });
  });
}
