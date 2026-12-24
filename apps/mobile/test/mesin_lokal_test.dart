import 'dart:convert';
import 'dart:io';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/api_client.dart';
import 'package:smart_mobile/core/lokal/mesin_lokal.dart';
import 'package:smart_mobile/core/lokal/model_ai.dart';
import 'package:smart_mobile/core/token_storage.dart';

import 'helpers.dart';

Map<String, dynamic> _b(
  String id,
  String nama,
  List syarat, {
  bool luar = false,
  String? tenggat,
}) => {
  'id': id,
  'nama': nama,
  'penyelenggara': 'Yayasan Uji',
  'negara': luar ? 'Jepang' : 'Indonesia',
  'jenjang': ['S1'],
  'tenggat': tenggat,
  'tautan_resmi': 'https://contoh.id/$id',
  'manfaat': null,
  'syarat': syarat,
  'luar_negeri': luar,
  'dasar_statistik': null,
  'tingkat': null,
};

Future<MesinLokal> _siap(Directory tmp) async {
  final m = MesinLokal(tmp, false);
  await m.muat(
    teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
  );
  final depan = DateTime.now()
      .add(const Duration(days: 30))
      .toIso8601String()
      .substring(0, 10);
  await m.simpanSinkron(
    beasiswa: [
      _b('a', 'Beasiswa Prestasi', [
        [
          'ipk_minimum',
          {'nilai': 3.0},
        ],
        [
          'jenjang',
          {
            'nilai': ['S1'],
          },
        ],
      ], tenggat: depan),
      _b('b', 'Beasiswa Tinggi', [
        [
          'ipk_minimum',
          {'nilai': 3.9},
        ],
        [
          'jenjang',
          {
            'nilai': ['S1'],
          },
        ],
      ], tenggat: depan),
      _b(
        'c',
        'Beasiswa Jepang',
        [
          [
            'ipk_minimum',
            {'nilai': 3.0},
          ],
        ],
        luar: true,
        tenggat: depan,
      ),
    ],
    profil: {'ipk': '3.50', 'jenjang': 'S1', 'semester': 5},
    tersimpan: {},
    berkas: {},
  );
  return m;
}

void main() {
  late Directory tmp;
  setUp(() => tmp = Directory.systemTemp.createTempSync('mesin_uji'));
  tearDown(() async {
    await Future<void>.delayed(const Duration(milliseconds: 100));
    try {
      tmp.deleteSync(recursive: true);
    } on Object {
      // berkas masih ditulis; folder sementara dibersihkan sistem
    }
  });

  test(
    'rekomendasi, ringkasan, dan filter wilayah dihitung di perangkat',
    () async {
      final m = await _siap(tmp);
      final r = m.layaniGet('/rekomendasi', {'urut': 'peluang'})!.data as List;
      expect(r, hasLength(3));
      expect((r.first as Map)['kategori'], 'memenuhi');
      const urutan = ['memenuhi', 'hampir_memenuhi', 'belum_memenuhi'];
      for (final u in ['kecocokan', 'tenggat']) {
        final kat = [
          for (final x in m.layaniGet('/rekomendasi', {'urut': u})!.data as List)
            urutan.indexOf((x as Map)['kategori'] as String),
        ];
        expect(kat, [...kat]..sort(), reason: 'urut=$u harus mendahulukan kategori');
      }
      final ring =
          m.layaniGet('/rekomendasi/ringkasan', {'wilayah': 'luar'})!.data
              as Map;
      expect(
        ring['memenuhi'] + ring['hampir_memenuhi'] + ring['belum_memenuhi'],
        1,
      );
      final luar =
          m.layaniGet('/rekomendasi', {'wilayah': 'luar', 'batas': 1})!.data
              as List;
      expect(luar, hasLength(1));
    },
  );

  test(
    'ubah profil saat luring langsung mengubah hasil dan masuk antrean',
    () async {
      final m = await _siap(tmp);
      final sebelum =
          (m.layaniGet('/rekomendasi/ringkasan', null)!.data
              as Map)['memenuhi'];
      m.layaniTulis('PUT', '/me/profil', {'ipk': 2.0});
      m.layaniTulis('PUT', '/me/profil', {'semester': 6});
      final sesudah =
          (m.layaniGet('/rekomendasi/ringkasan', null)!.data
              as Map)['memenuhi'];
      expect(sesudah, lessThan(sebelum));
      expect(m.menunggu.value, 1, reason: 'perubahan profil beruntun digabung');
      expect(m.antrean.first['b'], {'ipk': 2.0, 'semester': 6});
    },
  );

  test(
    'simpan lalu batal simpan saling meniadakan dan chatbot lokal menjawab',
    () async {
      final m = await _siap(tmp);
      m.layaniTulis('POST', '/beasiswa/a/interaksi', {'aksi': 'simpan'});
      expect(
        ((m.layaniGet('/me/tersimpan', null)!.data as List).single
            as Map)['beasiswa']['id'],
        'a',
      );
      m.layaniTulis('DELETE', '/beasiswa/a/interaksi/simpan', null);
      expect(m.layaniGet('/me/tersimpan', null)!.data, isEmpty);
      expect(m.menunggu.value, 1);
      final j =
          m.layaniTulis('POST', '/chat', {
                'pesan': 'kapan tenggat beasiswa?',
              })!.data
              as Map;
      expect(j['jawaban'], contains('bukan jaminan'));
    },
  );

  test(
    'data tersimpan dimuat ulang dan antrean dikirim saat jaringan kembali',
    () async {
      final m = await _siap(tmp);
      m.layaniTulis('POST', '/beasiswa/a/interaksi', {'aksi': 'simpan'});
      await m.penulisanSelesai;
      final m2 = MesinLokal(tmp, false);
      await m2.muat(
        teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
      );
      expect(m2.siap, isTrue);
      expect(m2.menunggu.value, 1);
      final terkirim = <String>[];
      await m2.kosongkanAntrean((met, j, b) async => terkirim.add('$met $j'));
      expect(terkirim, ['POST /beasiswa/a/interaksi']);
      expect(m2.menunggu.value, 0);
    },
  );

  test(
    'ApiClient memakai mesin luring saat jaringan putus dan mengantre tulisan',
    () async {
      final m = await _siap(tmp);
      final s = ServerPalsu({
        'GET /rekomendasi/ringkasan': (_) => Balasan.putus(),
        'POST /beasiswa/a/interaksi': (_) => Balasan.putus(),
      });
      final dio = Dio(
        BaseOptions(baseUrl: 'http://x/api/v1', validateStatus: (_) => true),
      )..httpClientAdapter = s;
      final c = ApiClient(
        dio: dio,
        storage: MemoryTokenStorage(
          const PasanganToken(akses: 't', penyegar: 'r'),
        ),
        lokal: m,
      );
      final r = await c.get('/rekomendasi/ringkasan');
      expect((r.data as Map)['memenuhi'], greaterThan(0));
      await c.post('/beasiswa/a/interaksi', body: {'aksi': 'simpan'});
      expect(m.menunggu.value, 1);
      expect(jsonEncode(m.antrean), contains('simpan'));
      // Dokumen (unggah berkas) tidak bisa dilayani luring: galat jaringan tetap muncul.
      await expectLater(c.get('/me/dokumen'), throwsA(isA<ApiException>()));
    },
  );

  test('Asisten di ponsel mendahulukan negara yang disebut', () async {
    final m = await _siap(tmp);
    final k = m.konteksChat('sebutkan beasiswa di Jepang').split('Beasiswa:\n').last;
    expect(k, startsWith('- Beasiswa Jepang |'));
    expect(k, contains('negara Jepang'));
    final j = m.layaniTulis('POST', '/chat', {'pesan': 'ada beasiswa di jepang?'})!.data as Map;
    expect(j['jawaban'], contains('Beasiswa di Jepang'));
  });

  test('detail dan kalender dilayani dari paket lokal', () async {
    final m = await _siap(tmp);
    final d = m.layaniGet('/beasiswa/a', null)!.data as Map;
    expect(d['nama'], 'Beasiswa Prestasi');
    expect(d['kategori'], isNotNull);
    expect((d['persyaratan'] as List).first['status'], isNotNull);
    expect(d['alasan_peluang'], isNotEmpty);
    expect(m.layaniGet('/beasiswa/tidak-ada', null), isNull);
    m.layaniTulis('POST', '/beasiswa/a/interaksi', {'aksi': 'simpan'});
    final k = m.layaniGet('/me/kalender', null)!.data as List;
    expect(k.where((e) => e['jenis'] == 'tenggat'), hasLength(1));
    expect(k.where((e) => e['jenis'] == 'rekomendasi'), isNotEmpty);
  });

  test('mode luring aktif tidak menghubungi server untuk data yang tidak ada di ponsel', () async {
    final m = await _siap(tmp);
    await m.aturAktif(true);
    var dipanggil = 0;
    final s = ServerPalsu({
      'GET /me/dokumen': (_) {
        dipanggil++;
        return Balasan.ok([]);
      },
      'POST /me/tugas': (_) {
        dipanggil++;
        return Balasan.ok({});
      },
    });
    final dio = Dio(
      BaseOptions(baseUrl: 'http://x/api/v1', validateStatus: (_) => true),
    )..httpClientAdapter = s;
    final c = ApiClient(
      dio: dio,
      storage: MemoryTokenStorage(
        const PasanganToken(akses: 't', penyegar: 'r'),
      ),
      lokal: m,
    );
    await expectLater(
      c.get('/me/dokumen'),
      throwsA(isA<ApiException>().having((e) => e.code, 'code', 'LURING')),
    );
    await expectLater(
      c.post('/me/tugas', body: {'judul': 'x'}),
      throwsA(isA<ApiException>()),
    );
    expect(dipanggil, 0);
    // Yang ada di ponsel tetap dilayani.
    expect((c.get('/rekomendasi/ringkasan')), completes);
  });

  group('profil dosen di ponsel', () {
    Future<MesinLokal> siapDosen(
      Directory tmp, {
      Map<String, dynamic>? akademik,
    }) async {
      final m = MesinLokal(tmp, false);
      await m.muat(
        teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
      );
      await m.simpanSinkron(
        beasiswa: [
          _b('a', 'Beasiswa Doktor', [
            [
              'ipk_minimum',
              {'nilai': 3.0},
            ],
          ]),
        ],
        profil: {
          'nama': 'Rina Lestari',
          'peran': 'dosen',
          'kota_domisili': 'Malang',
          'profil_dosen': akademik,
        },
        tersimpan: {},
        berkas: {},
      );
      return m;
    }

    const akademik = {
      'jenis_identitas': 'nidn',
      'nomor_identitas': '0012345678',
      'tanggal_lahir': '1990-05-17',
      'bidang_ilmu': 'Informatika',
      'minat_riset': ['NLP'],
      'jenjang_target': 'S3',
      'ipk_terakhir': '3.70',
      'orcid': '0000-0002-1825-0097',
      'publikasi': {'jumlah_karya': 12},
    };

    test('Asisten luring membaca profil akademik tanpa data pribadi', () async {
      final tmp = Directory.systemTemp.createTempSync('dosen');
      addTearDown(() => tmp.deleteSync(recursive: true));
      final m = await siapDosen(tmp, akademik: akademik);
      final k = m.konteksChat('beasiswa doktor');
      for (final isi in [
        'peran dosen',
        'bidang ilmu Informatika',
        'minat riset NLP',
        'jenjang target S3',
        'IPK 3.70',
        'jumlah publikasi 12',
        'kota Malang',
      ]) {
        expect(k, contains(isi));
      }
      expect(k, isNot(contains('semester')));
      for (final pribadi in ['0012345678', 'Rina', '1990-05-17']) {
        expect(k, isNot(contains(pribadi)));
      }
      final kosong = await siapDosen(tmp);
      expect(kosong.konteksChat('halo'), contains('belum diisi'));
      expect(
        PengelolaModelAi.instruksiSistem(k),
        contains('mahasiswa dan dosen'),
      );
    });

    test('profil akademik dibuka dan diubah saat luring, lalu diantrekan', () async {
      final tmp = Directory.systemTemp.createTempSync('dosen');
      addTearDown(() => tmp.deleteSync(recursive: true));
      final m = await siapDosen(tmp, akademik: akademik);
      expect((m.layaniGet('/me/dosen', null)!.data as Map)['bidang_ilmu'], 'Informatika');

      Map<String, dynamic> kirim(String bidang, {String? orcid}) => {
        'jenis_identitas': 'nidn',
        'nomor_identitas': '0012345678',
        'bidang_ilmu': bidang,
        'orcid': orcid ?? '0000-0002-1825-0097',
      };
      m.layaniTulis('PUT', '/me/dosen', kirim('Biologi'));
      final r = m.layaniTulis('PUT', '/me/dosen', kirim('Fisika'))!.data as Map;
      expect(r['bidang_ilmu'], 'Fisika');
      expect(r['publikasi'], {'jumlah_karya': 12});
      expect(m.antrean, hasLength(1));
      expect(m.antrean.single['b']['bidang_ilmu'], 'Fisika');
      expect((m.layaniGet('/me/dosen', null)!.data as Map)['bidang_ilmu'], 'Fisika');

      final ganti = m.layaniTulis(
        'PUT',
        '/me/dosen',
        kirim('Fisika', orcid: '0000-0002-1694-233X'),
      )!.data as Map;
      expect(ganti['publikasi'], isNull);
    });

    test('mahasiswa tidak dilayani profil dosen', () async {
      final tmp = Directory.systemTemp.createTempSync('mhs');
      addTearDown(() => tmp.deleteSync(recursive: true));
      final m = await _siap(tmp);
      expect(m.layaniGet('/me/dosen', null), isNull);
      expect(m.layaniTulis('PUT', '/me/dosen', {'bidang_ilmu': 'X'}), isNull);
      expect(m.konteksChat('halo'), contains('peran mahasiswa, jenjang S1, semester 5, IPK 3.50'));
      m.perbaruiProfil({'ipk': '3.95'});
      expect(m.konteksChat('halo'), contains('IPK 3.95'));
    });
  });
}
