import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/router.dart';
import 'package:smart_mobile/features/dosen/domain/profil_dosen.dart';

import 'helpers.dart';

Map<String, dynamic> _dosenJson() => {
  ...penggunaJson(nama: 'Rina Lestari', lengkap: false),
  'peran': 'dosen',
};

Map<String, Penangan> _rute({Map<String, dynamic>? profil}) => {
  'GET /me': (o) => Balasan.ok(_dosenJson()),
  'GET /me/dosen': (o) => Balasan.ok(profil),
  'PUT /me/dosen': (o) => Balasan.ok({
    'id': 'd1',
    'asal': 'manual',
    ...(o.data is String ? jsonDecode(o.data as String) : o.data) as Map,
  }),
  'POST /auth/register': (o) => Balasan.ok({
    'token_akses': 'a',
    'token_penyegar': 'p',
    'kedaluwarsa_detik': 900,
    'pengguna': _dosenJson(),
  }),
  'GET /referensi/wilayah': (o) => Balasan.ok(wilayahJson()),
  'GET /notifikasi': (o) => Balasan.ok([]),
  'GET /me/tersimpan': (o) => Balasan.ok([]),
  'GET /me/checklist': (o) => Balasan.ok([]),
  'GET /me/kalender': (o) => Balasan.ok([]),
  'GET /rekomendasi/ringkasan': (o) =>
      Balasan.ok({'memenuhi': 0, 'hampir_memenuhi': 0, 'belum_memenuhi': 0}),
  'GET /rekomendasi': (o) => Balasan.ok([]),
  'GET /beasiswa': (o) => Balasan.ok([], meta: {'next_cursor': null}),
};

Map<String, dynamic> _badan(ServerPalsu s, String kunci) {
  final d = s.terakhir(kunci).data;
  return Map<String, dynamic>.from(d is String ? jsonDecode(d) as Map : d as Map);
}

void _layarTinggi(WidgetTester t) {
  t.view.physicalSize = const Size(800, 3200);
  t.view.devicePixelRatio = 1;
  addTearDown(t.view.reset);
}

void main() {
  siapkanGet();

  group('profil dosen', () {
    test('memeriksa NIDN, NUPTK, dan ORCID seperti backend', () {
      expect(periksaNomorIdentitas('nidn', '0012345678'), isNull);
      expect(periksaNomorIdentitas('nidn', '12345678'), contains('10 digit'));
      expect(periksaNomorIdentitas('nuptk', '1234 5678 9012 3456'), isNull);
      expect(periksaNomorIdentitas('nuptk', ''), 'Nomor identitas wajib diisi.');
      expect(orcidSah('0000-0002-1825-0097'), isTrue);
      expect(orcidSah('0000-0002-1825-0098'), isFalse);
      expect(orcidSah('0000-0002-1694-233x'), isTrue);
    });

    test('memecah minat riset tanpa butir ganda', () {
      expect(pecahMinat('NLP, sistem  rekomendasi,\nnlp,'), [
        'NLP',
        'sistem rekomendasi',
      ]);
    });

    test('kelengkapan dan muatan simpan', () {
      expect(kelengkapanDosen(null).nilai, 0);
      expect(kelengkapanDosen(null).kurang, hasLength(5));
      const p = ProfilDosen(
        jenisIdentitas: 'nidn',
        nomorIdentitas: '0012 345 678',
        bidangIlmu: ' ',
        minatRiset: ['NLP'],
        jenjangTarget: 'S3',
        orcid: '0000-0002-1694-233x',
      );
      expect(kelengkapanDosen(p).nilai, 60);
      expect(p.toJson(), {
        'jenis_identitas': 'nidn',
        'nomor_identitas': '0012345678',
        'jabatan_fungsional': null,
        'pendidikan_terakhir': null,
        'bidang_ilmu': null,
        'minat_riset': ['NLP'],
        'jenjang_target': 'S3',
        'orcid': '0000-0002-1694-233X',
      });
    });

    test('menu bawah dosen tanpa tab Rekomendasi', () {
      expect(menuUntuk(dosen: false), [0, 1, 2, 3, 4]);
      expect(menuUntuk(dosen: true), [0, 2, 3, 4]);
    });
  });

  testWidgets('daftar sebagai dosen mengirim peran dan membuka beranda dosen', (
    t,
  ) async {
    _layarTinggi(t);
    final s = ServerPalsu(_rute());
    await t.pumpWidget(aplikasi(s, sudahMasuk: false));
    await t.pumpAndSettle();
    await t.tap(find.text('Daftar Akun Baru'));
    await t.pumpAndSettle();
    await t.tap(find.byKey(const Key('peran-dosen')));
    await t.enterText(
      find.widgetWithText(TextFormField, 'Nama lengkap'),
      'Rina Lestari',
    );
    await t.enterText(
      find.widgetWithText(TextFormField, 'Email'),
      'rina@kampus.ac.id',
    );
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kata sandi'),
      'rahasia123',
    );
    await t.tap(find.widgetWithText(FilledButton, 'Daftar'));
    await t.pumpAndSettle();

    expect(_badan(s, 'POST /auth/register')['peran'], 'dosen');
    expect(find.text('Lengkapi profil akademik'), findsOneWidget);
    expect(
      find.descendant(
        of: find.byType(NavigationBar),
        matching: find.text('Rekomendasi'),
      ),
      findsNothing,
    );
  });

  testWidgets('dosen mengisi profil akademik dari tab Profil', (t) async {
    _layarTinggi(t);
    final s = ServerPalsu(_rute());
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    expect(find.text('Profil Akademik'), findsOneWidget);

    await t.enterText(find.byKey(const Key('nomor-identitas')), '12345');
    await t.tap(find.text('Simpan profil'));
    await t.pumpAndSettle();
    expect(find.text('NIDN harus terdiri dari 10 digit angka.'), findsOneWidget);
    expect(s.hitung('PUT /me/dosen'), 0);

    await t.enterText(find.byKey(const Key('nomor-identitas')), '0012345678');
    await t.enterText(find.byKey(const Key('bidang-ilmu')), 'Informatika');
    await t.enterText(
      find.byKey(const Key('minat-riset')),
      'sistem rekomendasi, NLP',
    );
    await t.tap(find.text('Simpan profil'));
    await t.pumpAndSettle();

    final badan = _badan(s, 'PUT /me/dosen');
    expect(badan['nomor_identitas'], '0012345678');
    expect(badan['minat_riset'], ['sistem rekomendasi', 'NLP']);
    expect(find.text('Profil akademik tersimpan.'), findsOneWidget);
  });

  testWidgets('beranda dosen meringkas profil yang sudah terisi', (t) async {
    _layarTinggi(t);
    final s = ServerPalsu(
      _rute(
        profil: {
          'id': 'd1',
          'asal': 'manual',
          'jenis_identitas': 'nuptk',
          'nomor_identitas': '1234567890123456',
          'bidang_ilmu': 'Informatika',
          'minat_riset': ['NLP'],
          'jenjang_target': 'pascadoktoral',
        },
      ),
    );
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    expect(find.text('Halo, Rina'), findsOneWidget);
    expect(find.text('NUPTK'), findsOneWidget);
    expect(find.text('Pascadoktoral'), findsOneWidget);
    expect(find.text('80 dari 100'), findsOneWidget);
  });
}
