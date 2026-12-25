import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/lokal/kelayakan.dart';
import 'package:smart_mobile/core/lokal/wilayah.dart';
import 'package:smart_mobile/core/router.dart';
import 'package:smart_mobile/features/dosen/domain/profil_dosen.dart';

import 'helpers.dart';

const _publikasiJson = {
  'sumber': 'OpenAlex',
  'jumlah_karya': 12,
  'jumlah_sitasi': 85,
  'h_index': 5,
  'topik': [
    {'nama': 'Recommender Systems', 'bidang': 'Computer Science'},
  ],
  'kata_kunci': <String>[],
  'afiliasi_terakhir': <Map<String, dynamic>>[],
  'negara_mitra': ['Malaysia'],
  'karya_kolaborasi_internasional': 2,
  'karya_dibaca': 12,
  'karya_terbaru': [
    {'judul': 'Sistem rekomendasi beasiswa', 'tahun': 2025, 'sitasi': 3},
  ],
};

const _profilDosen = {
  'id': 'd1',
  'asal': 'manual',
  'jenis_identitas': 'nidn',
  'nomor_identitas': '0012345678',
  'bidang_ilmu': 'Informatika',
  'minat_riset': ['NLP'],
  'jenjang_target': 'S3',
};

Map<String, dynamic> _dosenJson() => {
  ...penggunaJson(nama: 'Rina Lestari', lengkap: false),
  'peran': 'dosen',
};

Map<String, Penangan> _rute({
  Map<String, dynamic>? profil,
  Map<String, Penangan> tambahan = const {},
}) => {
  'GET /me': (o) => Balasan.ok(_dosenJson()),
  'GET /me/dosen': (o) => Balasan.ok(profil),
  'POST /me/dosen/publikasi': (o) => Balasan.ok({
    ...?profil,
    'publikasi': _publikasiJson,
    'publikasi_diperbarui': '2026-12-19T10:00:00Z',
  }),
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
  ...tambahan,
};

Map<String, dynamic> _badan(ServerPalsu s, String kunci) {
  final d = s.terakhir(kunci).data;
  return Map<String, dynamic>.from(
    d is String ? jsonDecode(d) as Map : d as Map,
  );
}

void _layarTinggi(WidgetTester t) {
  t.view.physicalSize = const Size(800, 4400);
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
      expect(
        periksaNomorIdentitas('nuptk', ''),
        'Nomor identitas wajib diisi.',
      );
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
      expect(kelengkapanDosen(null).kurang, hasLength(8));
      const p = ProfilDosen(
        jenisIdentitas: 'nidn',
        nomorIdentitas: '0012 345 678',
        bidangIlmu: ' ',
        minatRiset: ['NLP'],
        jenjangTarget: 'S3',
        orcid: '0000-0002-1694-233x',
      );
      expect(kelengkapanDosen(p).nilai, 38);
      expect(p.toJson(), {
        'jenis_identitas': 'nidn',
        'nomor_identitas': '0012345678',
        'jabatan_fungsional': null,
        'pendidikan_terakhir': null,
        'bidang_ilmu': null,
        'minat_riset': ['NLP'],
        'jenjang_target': 'S3',
        'orcid': '0000-0002-1694-233X',
        'tanggal_lahir': null,
        'status_kepegawaian': null,
        'jenis_kampus': null,
        'ipk_terakhir': null,
        'skor_bahasa': null,
        'tujuan_studi': null,
        'negara_tujuan': null,
        'tahun_mulai_mengabdi': null,
        'openalex_id': null,
        'tautan_scopus': null,
        'tautan_scholar': null,
        'tautan_sinta': null,
      });
    });

    test('ID OpenAlex dan tautan profil riset diperiksa seperti backend', () {
      expect(openalexBaku('A5023888391'), 'A5023888391');
      expect(
        openalexBaku('https://openalex.org/authors/a5023888391'),
        'A5023888391',
      );
      expect(openalexBaku('bukan id'), isNull);
      expect(
        periksaTautan('scopus', 'https://www.scopus.com/authid/detail.uri'),
        isNull,
      );
      expect(periksaTautan('scholar', ''), isNull);
      expect(
        periksaTautan('scholar', 'https://scholar.google.com.evil.example/x'),
        isNotNull,
      );
      expect(
        periksaTautan('sinta', 'http://sinta.kemdiktisaintek.go.id/x'),
        isNotNull,
      );
      const p = ProfilDosen(
        jenisIdentitas: 'nidn',
        nomorIdentitas: '0012345678',
        openalexId: 'https://openalex.org/A5023888391',
        tautanSinta: 'https://sinta.kemdiktisaintek.go.id/authors/profile/1',
      );
      expect(p.toJson()['openalex_id'], 'A5023888391');
      expect(p.tautanRisetTerisi.single.label, 'SINTA');
      expect(p.terhubungPublikasi, isTrue);
    });

    test('ringkasan publikasi terbaca dari JSON', () {
      final p = ProfilDosen.fromJson({
        'jenis_identitas': 'nidn',
        'nomor_identitas': '0012345678',
        'orcid': '0000-0002-1825-0097',
        'publikasi': _publikasiJson,
        'publikasi_diperbarui': '2026-12-19T10:00:00Z',
      });
      expect(p.publikasi!.jumlahKarya, 12);
      expect(p.publikasi!.topik, ['Recommender Systems']);
      expect(p.publikasi!.karyaTerbaru.first.tahun, 2025);
      expect(p.publikasiDiperbarui, isNotNull);
    });

    test('syarat publikasi pada mesin luring sama dengan backend', () {
      final tabel = TabelWilayah.dariJson(
        jsonDecode(File('assets/data/wilayah.json').readAsStringSync())
            as Map<String, dynamic>,
      );
      final hari = DateTime(2026, 12, 19);
      HasilSyarat? cek(int? n) => periksaSyarat(
        tabel,
        'lainnya',
        {'teks': 'Dosen tetap dengan publikasi di jurnal internasional'},
        ProfilKelayakan(
          peran: 'dosen',
          statusKepegawaian: 'tetap_pns',
          jumlahPublikasi: n,
        ),
        hari,
      );
      expect(cek(12)!.status, 'terpenuhi');
      expect(cek(0)!.status, 'dalam_toleransi');
      expect(cek(0)!.nilai, 0.4);
      expect(cek(null)!.status, 'tidak_diketahui');
      expect(cek(null)!.kekurangan, contains('ORCID'));
    });

    test('syarat beasiswa dosen masuk muatan simpan', () {
      final p = ProfilDosen(
        jenisIdentitas: 'nidn',
        nomorIdentitas: '0012345678',
        tanggalLahir: DateTime(1990, 5, 7),
        statusKepegawaian: 'tetap_pns',
        ipkTerakhir: 3.7,
        skorBahasa: const {'toefl': 550},
        tujuanStudi: 'dalam_negeri',
        negaraTujuan: const ['Jepang'],
        tahunMulaiMengabdi: 2016,
      );
      final j = p.toJson();
      expect(j['tanggal_lahir'], '1990-05-07');
      expect(j['skor_bahasa'], {'toefl': 550});
      expect(j['negara_tujuan'], isNull);
      expect(j['tahun_mulai_mengabdi'], 2016);
      final balik = ProfilDosen.fromJson({...j, 'ipk_terakhir': '3.70'});
      expect(balik.ipkTerakhir, 3.7);
      expect(balik.tanggalLahir, DateTime(1990, 5, 7));
      expect(kelengkapanDosen(p).kurang, isNot(contains('Status kepegawaian')));
    });

    test('periksa tahun mengabdi dan rentang angka', () {
      final kini = DateTime(2026, 12, 19);
      expect(periksaTahunMengabdi('', sekarang: kini), isNull);
      expect(periksaTahunMengabdi('2018', sekarang: kini), isNull);
      expect(periksaTahunMengabdi('2030', sekarang: kini), isNotNull);
      expect(periksaRentang('3,5', 0, 4, 'IPK'), isNull);
      expect(periksaRentang('4,5', 0, 4, 'IPK'), 'IPK antara 0 dan 4.');
      expect(angkaIsian('6,5'), 6.5);
    });

    test('menu bawah dosen memuat tab Rekomendasi', () {
      expect(menuUntuk(dosen: false), [0, 1, 2, 3, 4]);
      expect(menuUntuk(dosen: true), [0, 1, 2, 3, 4]);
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
    await t.pumpAndSettle();
    await t.tap(find.text('Lanjut'));
    await t.pumpAndSettle();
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
    await t.tap(find.widgetWithText(FilledButton, 'Buat akun'));
    await t.pumpAndSettle();

    expect(_badan(s, 'POST /auth/register')['peran'], 'dosen');
    expect(find.text('Lengkapi profil akademik'), findsOneWidget);
    expect(
      find.descendant(
        of: find.byType(NavigationBar),
        matching: find.text('Rekomendasi'),
      ),
      findsOneWidget,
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
    expect(
      find.text('NIDN harus terdiri dari 10 digit angka.'),
      findsOneWidget,
    );
    expect(s.hitung('PUT /me/dosen'), 0);

    await t.enterText(find.byKey(const Key('nomor-identitas')), '0012345678');
    await t.enterText(find.byKey(const Key('bidang-ilmu')), 'Informatika');
    await t.enterText(
      find.byKey(const Key('minat-riset')),
      'sistem rekomendasi, NLP',
    );
    await t.enterText(find.byKey(const Key('tahun-mengabdi')), '2016');
    await t.enterText(find.byKey(const Key('ipk-terakhir')), '3,6');
    await t.enterText(find.byKey(const Key('toefl')), '560');
    await t.tap(find.text('Simpan profil'));
    await t.pumpAndSettle();

    final badan = _badan(s, 'PUT /me/dosen');
    expect(badan['nomor_identitas'], '0012345678');
    expect(badan['minat_riset'], ['sistem rekomendasi', 'NLP']);
    expect(badan['tahun_mulai_mengabdi'], 2016);
    expect(badan['ipk_terakhir'], 3.6);
    expect(badan['skor_bahasa'], {'toefl': 560});
    expect(find.text('Profil akademik tersimpan.'), findsOneWidget);
  });

  testWidgets('tab Profil dosen memuat menu akun: Pengaturan dan Keluar', (
    t,
  ) async {
    _layarTinggi(t);
    await t.pumpWidget(aplikasi(ServerPalsu(_rute())));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    await t.scrollUntilVisible(
      find.text('Keluar'),
      400,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('Pengaturan'), findsOneWidget);
    expect(find.text('Dokumen Saya'), findsOneWidget);
    expect(find.text('Profil Lanjutan'), findsNothing);
  });

  testWidgets('tab Profil tetap terbuka bila data lama di luar pilihan', (
    t,
  ) async {
    final s = ServerPalsu(
      _rute(
        profil: {
          ..._profilDosen,
          'pendidikan_terakhir': 'S2 Informatika',
          'jabatan_fungsional': 'Staf',
        },
      ),
    );
    _layarTinggi(t);
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    expect(t.takeException(), isNull);
    expect(find.byKey(const Key('jenjang-target')), findsOneWidget);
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
    expect(find.text('4 dari 8 data utama terisi'), findsOneWidget);
  });

  for (final peran in ['mahasiswa', 'dosen']) {
    testWidgets('beranda $peran memuat bagian beasiswa yang sama', (t) async {
      _layarTinggi(t);
      final lusa = DateTime.now().add(const Duration(days: 2));
      final tanggal = lusa.toIso8601String().substring(0, 10);
      final s = ServerPalsu({
        ..._rute(profil: _profilDosen),
        'GET /me': (o) => Balasan.ok({..._dosenJson(), 'peran': peran}),
        'GET /rekomendasi/ringkasan': (o) => Balasan.ok({
          'memenuhi': 7,
          'hampir_memenuhi': 4,
          'belum_memenuhi': 2,
        }),
        'GET /rekomendasi': (o) => Balasan.ok([
          {
            'beasiswa': beasiswaJson('b1', 'Beasiswa Teratas'),
            'kategori': 'memenuhi',
            'skor': 0.9,
            'alasan': ['Jenjang sesuai'],
            'catatan_kekurangan': <String>[],
          },
        ]),
        'GET /me/tersimpan': (o) => Balasan.ok([
          {
            'beasiswa': beasiswaJson('b2', 'Beasiswa Simpanan'),
            'status_rencana': null,
          },
        ]),
        'GET /me/kalender': (o) => Balasan.ok([
          {
            'jenis': 'tenggat',
            'tanggal': tanggal,
            'judul': 'Beasiswa Bertenggat',
            'ref_id': 'b3',
            'selesai': false,
          },
        ]),
      });
      await t.pumpWidget(aplikasi(s));
      await t.pumpAndSettle();
      expect(find.text('Halo, Rina'), findsOneWidget);
      expect(find.text('7'), findsOneWidget);
      expect(find.text('Hampir'), findsOneWidget);
      expect(find.text('Beasiswa Teratas'), findsOneWidget);
      expect(find.text('Beasiswa Bertenggat'), findsOneWidget);
      expect(find.text('Beasiswa Simpanan'), findsOneWidget);
      expect(
        find.text('Profil akademik'),
        peran == 'dosen' ? findsOneWidget : findsNothing,
      );
      expect(
        find.text('Publikasi'),
        peran == 'dosen' ? findsOneWidget : findsNothing,
      );

      await t.ensureVisible(find.text('Tenggat'));
      await t.pump(const Duration(milliseconds: 300));
      await t.tap(find.text('Tenggat'));
      // ilustrasi checklist kosong bergerak terus, jadi cukup beberapa bingkai
      await t.pump();
      await t.pump(const Duration(seconds: 1));
      final menu = t.widget<NavigationBar>(find.byType(NavigationBar));
      expect(menu.selectedIndex, 3);
    });
  }

  testWidgets('beranda dosen mengambil dan menampilkan publikasi', (t) async {
    _layarTinggi(t);
    final s = ServerPalsu(
      _rute(
        profil: {
          'id': 'd1',
          'asal': 'manual',
          'jenis_identitas': 'nidn',
          'nomor_identitas': '0012345678',
          'orcid': '0000-0002-1825-0097',
          'tautan_scholar': 'https://scholar.google.com/citations?user=abc',
        },
      ),
    );
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    expect(find.text('Publikasi'), findsOneWidget);
    expect(find.text('Google Scholar'), findsOneWidget);
    await t.tap(find.byKey(const Key('ambil-publikasi')));
    await t.pumpAndSettle();
    expect(s.hitung('POST /me/dosen/publikasi'), 1);
    expect(find.text('12'), findsOneWidget);
    expect(find.text('Recommender Systems'), findsOneWidget);
    expect(find.text('Perbarui data'), findsOneWidget);
  });

  testWidgets('dosen mengisi data diri dan domisili dari tab Profil', (
    t,
  ) async {
    _layarTinggi(t);
    var akun = _dosenJson();
    final s = ServerPalsu(
      _rute(
        tambahan: {
          'GET /me': (o) => Balasan.ok(akun),
          'PUT /me/profil': (o) {
            akun = {
              ...akun,
              ...(o.data is String ? jsonDecode(o.data as String) : o.data)
                  as Map<String, dynamic>,
            };
            return Balasan.ok(akun);
          },
        },
      ),
    );
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    await t.tap(find.text('Ubah data diri'));
    await t.pumpAndSettle();
    await t.enterText(find.byKey(const Key('kampus')), 'Universitas Contoh');
    await t.enterText(find.byKey(const Key('kewarganegaraan')), 'Indonesia');
    await t.enterText(
      find.widgetWithText(TextFormField, 'Kota atau kabupaten *'),
      'Malang',
    );
    await t.tap(find.text('Simpan data diri'));
    await t.pumpAndSettle();

    expect(_badan(s, 'PUT /me/profil'), {
      'nama': 'Rina Lestari',
      'kampus': 'Universitas Contoh',
      'kewarganegaraan': 'Indonesia',
      'kota_domisili': 'Malang',
      'negara_domisili': 'Indonesia',
    });
    expect(find.text('Profil Akademik'), findsOneWidget);
    expect(find.text('Universitas Contoh'), findsOneWidget);
    expect(find.text('Malang'), findsOneWidget);
  });

  testWidgets('dokumen diterapkan ke profil akademik yang sedang terbuka', (
    t,
  ) async {
    _layarTinggi(t);
    var profil = <String, dynamic>{
      'jenis_identitas': 'nidn',
      'nomor_identitas': '0012345678',
    };
    final s = ServerPalsu(
      _rute(
        tambahan: {
          'GET /me/dosen': (o) => Balasan.ok(profil),
          'GET /me/dokumen/penyimpanan': (o) => Balasan.ok({}),
          'GET /me/dokumen': (o) => Balasan.ok([
            {
              'id': 'k1',
              'jenis': 'cv',
              'nama_berkas': 'cv.pdf',
              'status_baca': 'selesai',
              'hasil_baca': {'ipk': 3.8},
            },
          ]),
          'POST /me/dokumen/k1/terapkan-ke-profil': (o) {
            profil = {...profil, 'ipk_terakhir': '3.80'};
            return Balasan.ok({
              'kolom_terisi': ['ipk_terakhir'],
              'catatan': null,
            });
          },
        },
      ),
    );
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    String ipk() => t
        .widget<TextFormField>(
          find.byKey(const Key('ipk-terakhir'), skipOffstage: false),
        )
        .controller!
        .text;
    expect(ipk(), '');
    await t.tap(find.text('Dokumen Saya'));
    await t.pumpAndSettle();
    await t.tap(find.text('Terapkan ke profil'));
    await t.pumpAndSettle();
    expect(find.text('Terisi di profil: IPK terakhir.'), findsOneWidget);
    expect(ipk(), '3.8');
  });
}
