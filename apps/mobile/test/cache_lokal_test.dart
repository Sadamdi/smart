import 'dart:io';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/api_client.dart';
import 'package:smart_mobile/core/cache_lokal.dart';
import 'package:smart_mobile/core/lokal/mesin_lokal.dart';
import 'package:smart_mobile/core/token_storage.dart';

import 'helpers.dart';

void main() {
  test(
    'detail luring memakai rincian dari salinan yang pernah dibuka',
    () async {
      const id = '11111111-2222-3333-4444-555555555555';
      final tmp = Directory.systemTemp.createTempSync('rincian_uji');
      addTearDown(() {
        if (tmp.existsSync()) tmp.deleteSync(recursive: true);
      });
      final mesin = MesinLokal(tmp, false);
      await mesin.muat(
        teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
      );
      await mesin.simpanSinkron(
        beasiswa: [
          {
            'id': id,
            'nama': 'Beasiswa Uji',
            'jenjang': ['S1'],
            'tautan_resmi': 'https://contoh.example/a',
            'syarat': <List>[],
            'luar_negeri': false,
          },
        ],
        profil: {'id': 'p', 'nama': 'Uji', 'peran': 'mahasiswa'},
        tersimpan: {},
        berkas: {},
      );
      final cache = CacheLokal(tmp);
      final c = ApiClient(
        dio: Dio()..httpClientAdapter = ServerPalsu({}),
        storage: MemoryTokenStorage(),
        cache: cache,
        lokal: mesin,
      );
      mesin.aktif.value = true;
      expect((await c.get('/beasiswa/$id')).data['rincian'], isNull);
      await cache.simpan('/beasiswa/$id?{}', {
        'nama': 'Nama lama',
        'rincian': {
          'manfaat': ['Uang kuliah penuh'],
        },
      }, null);
      final d = (await c.get('/beasiswa/$id')).data as Map;
      expect(d['nama'], 'Beasiswa Uji');
      expect(d['rincian']['manfaat'], ['Uang kuliah penuh']);
    },
  );

  test('GET disimpan lalu dibaca dari cache saat jaringan putus', () async {
    final tmp = Directory.systemTemp.createTempSync('cache_uji');
    addTearDown(() {
      if (tmp.existsSync()) tmp.deleteSync(recursive: true);
    });
    var putus = false;
    final s = ServerPalsu({
      'GET /rekomendasi': (_) => putus
          ? Balasan.putus()
          : Balasan.ok([
              {'id': 'a'},
            ]),
      'POST /tulis': (_) => Balasan.putus(),
    });
    final dio = Dio(
      BaseOptions(baseUrl: 'http://x/api/v1', validateStatus: (_) => true),
    )..httpClientAdapter = s;
    final cache = CacheLokal(tmp);
    final c = ApiClient(
      dio: dio,
      storage: MemoryTokenStorage(
        const PasanganToken(akses: 't', penyegar: 'r'),
      ),
      cache: cache,
    );
    expect((await c.get('/rekomendasi')).data, [
      {'id': 'a'},
    ]);
    expect(cache.luring.value, isFalse);

    putus = true;
    final r = await c.get('/rekomendasi');
    expect(r.data, [
      {'id': 'a'},
    ]);
    expect(cache.luring.value, isTrue);

    // Tulis tidak pernah dilayani dari cache.
    await expectLater(c.post('/tulis'), throwsA(isA<ApiException>()));

    await cache.bersihkan();
    await expectLater(c.get('/rekomendasi'), throwsA(isA<ApiException>()));
  });
}
