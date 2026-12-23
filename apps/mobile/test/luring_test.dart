import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/api_client.dart';
import 'package:smart_mobile/core/lokal/gabung.dart';
import 'package:smart_mobile/core/lokal/kotak_sandi.dart';
import 'package:smart_mobile/core/lokal/mesin_lokal.dart';
import 'package:smart_mobile/core/preferensi.dart';
import 'package:smart_mobile/features/chat/data/chat_repository.dart';

Future<MesinLokal> _mesin(Directory d, [KotakSandi? kotak]) async {
  final m = MesinLokal(d, false, kotak);
  await m.muat(
    teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
  );
  return m;
}

Future<void> _isi(MesinLokal m) => m.simpanSinkron(
  beasiswa: [
    for (final id in ['a', 'b'])
      {
        'id': id,
        'nama': 'Beasiswa $id',
        'penyelenggara': 'Yayasan Uji',
        'negara': 'Indonesia',
        'jenjang': ['S1'],
        'tenggat': null,
        'tautan_resmi': 'https://contoh.id/$id',
        'manfaat': null,
        'syarat': <List>[],
        'luar_negeri': false,
        'dasar_statistik': null,
        'tingkat': null,
      },
  ],
  profil: {
    'id': 'p1',
    'nama': 'Nama Rahasia',
    'peran': 'mahasiswa',
    'ipk': '3.50',
    'semester': 5,
    'skor_bahasa': {'toefl': 500},
  },
  tersimpan: {},
  berkas: {},
);

void main() {
  late Directory tmp;
  setUp(() => tmp = Directory.systemTemp.createTempSync('luring_uji'));
  tearDown(() {
    try {
      tmp.deleteSync(recursive: true);
    } on Object {
      // Windows kadang masih memegang berkas; folder sementara dibersihkan sistem.
    }
  });

  group('KotakSandi', () {
    test('isi tersegel, dapat dibuka, dan setiap segel berbeda', () async {
      final k = KotakSandi(SimpananKunciMemori());
      final a = await k.segel('IPK 3,80');
      expect(KotakSandi.tersegel(a), isTrue);
      expect(a, isNot(contains('3,80')));
      expect(await k.segel('IPK 3,80'), isNot(a));
      expect(await k.buka(a), 'IPK 3,80');
      expect(await k.buka('{"lama":1}'), '{"lama":1}');
    });

    test('kunci perangkat lain atau isi yang diubah ditolak', () async {
      final a = await KotakSandi(SimpananKunciMemori()).segel('rahasia');
      await expectLater(
        KotakSandi(SimpananKunciMemori()).buka(a),
        throwsA(anything),
      );
    });

    test('data profil di ponsel tersegel dan terbaca lagi', () async {
      final simpanan = SimpananKunciMemori();
      await _isi(await _mesin(tmp, KotakSandi(simpanan)));
      final semua = [
        for (final f in tmp.listSync(recursive: true).whereType<File>())
          f.readAsStringSync(),
      ];
      expect(semua, isNotEmpty);
      expect(semua.where((x) => x.contains('Nama Rahasia')), isEmpty);
      final lagi = await _mesin(tmp, KotakSandi(simpanan));
      expect(
        (lagi.layaniGet('/me', null)!.data as Map)['nama'],
        'Nama Rahasia',
      );
    });
  });

  group('gabungTigaArah', () {
    test('perubahan di kolom berbeda digabung', () {
      final g = gabungTigaArah(
        dasar: {'ipk': '3.50', 'semester': 5},
        milikku: {'ipk': 3.6, 'semester': 5},
        server: {'ipk': '3.50', 'semester': 6},
      );
      expect(g.hasil, {'ipk': 3.6, 'semester': 6});
      expect(g.bentrok, isEmpty);
    });

    test('kolom yang sama berubah di dua tempat tidak ditimpa', () {
      final g = gabungTigaArah(
        dasar: {
          'skor_bahasa': {'toefl': 500},
        },
        milikku: {
          'skor_bahasa': {'toefl': 550},
        },
        server: {
          'skor_bahasa': {'toefl': 520, 'ielts': 6},
        },
      );
      expect(g.hasil, {
        'skor_bahasa': {'toefl': 520, 'ielts': 6},
      });
      expect(g.bentrok.single.jalur, 'skor_bahasa.toefl');
    });

    test('3.80 dari server sama dengan 3.8 dari ponsel', () {
      expect(samaNilai('3.80', 3.8), isTrue);
      expect(samaNilai('', null), isTrue);
      expect(samaNilai(0, null), isFalse);
    });
  });

  group('Antrean', () {
    test('bentrok profil ditanyakan, sisanya terkirim', () async {
      final m = await _mesin(tmp);
      await _isi(m);
      m.layaniTulis('PUT', '/me/profil', {'ipk': 3.6, 'semester': 6});
      final kirim = <Object?>[];
      Future<void> kosongkan() => m.kosongkanAntrean(
        (met, j, b) async => kirim.add(b),
        baca: (j) async => {
          'ipk': '3.70',
          'semester': 5,
          'skor_bahasa': {'toefl': 500},
        },
      );
      await kosongkan();
      expect(kirim, [
        {'semester': 6},
      ]);
      final b = m.bentrok.value.single;
      expect((b['kolom'], b['milikku'], b['server']), ('ipk', 3.6, '3.70'));

      await m.putuskanBentrok(b, pakaiMilikku: true);
      expect(m.bentrok.value, isEmpty);
      expect((m.antrean.single['b'] as Map)['ipk'], 3.6);
    });

    test('keputusan terakhir atas satu beasiswa saja yang dikirim, dan dapat dibatalkan', () async {
      final m = await _mesin(tmp);
      await _isi(m);
      m.layaniTulis('POST', '/beasiswa/a/interaksi', {'aksi': 'simpan'});
      m.layaniTulis('DELETE', '/beasiswa/a/interaksi/simpan', null);
      expect(m.antrean, hasLength(1));
      expect(m.antrean.single['m'], 'DELETE');
      m.layaniTulis('POST', '/beasiswa/b/interaksi', {'aksi': 'lewati'});
      expect(m.judulAntrean(m.antrean.last), 'Lewati Beasiswa b');
      await m.batalkan(m.antrean.last);
      expect(m.antrean, hasLength(1));
    });

    test('ditolak server dilewati, server putus tetap menunggu', () async {
      final m = await _mesin(tmp);
      await _isi(m);
      m.layaniTulis('POST', '/beasiswa/a/interaksi', {'aksi': 'simpan'});
      m.layaniTulis('POST', '/beasiswa/b/interaksi', {'aksi': 'simpan'});
      await m.kosongkanAntrean((met, j, b) async {
        if (j.contains('/a/')) {
          throw ApiException('NOT_FOUND', 'tidak ada', 404);
        }
        throw ApiException('NETWORK', 'putus', 0);
      });
      expect(m.ditolak, ['Simpan Beasiswa a']);
      expect(m.antrean, hasLength(1));
    });
  });

  test(
    'pilihan tampilan bertahan, pencarian terakhir hilang saat keluar',
    () async {
      final p = PreferensiLokal(folder: tmp);
      await p.muat();
      await p.aturTampilan('daftar');
      await p.catatCari('jepang');
      await p.catatCari('Jepang');
      expect(p.cariTerakhir, ['Jepang']);
      await p.bersihkanSesi();
      final isi = jsonDecode(
        File('${tmp.path}/preferensi.json').readAsStringSync(),
      );
      expect(isi['cari'], isEmpty);
      final lagi = PreferensiLokal(folder: tmp);
      await lagi.muat();
      expect(lagi.tampilan.value, 'daftar');
    },
  );

  test('daftar sumber di akhir jawaban dibuang, catatan ponsel tetap', () {
    expect(
      tanpaBlokSumber(
        'Coba LPDP.\n\n**Sumber:**\n- [LPDP](https://lpdp.go.id)\n- https://contoh.id',
      ),
      'Coba LPDP.',
    );
    expect(
      tanpaBlokSumber('Isi.\n\nSumber: A\n\n(Dijawab model AI di ponsel.)'),
      'Isi.\n\n(Dijawab model AI di ponsel.)',
    );
    expect(
      tanpaBlokSumber('Sumber dana dari negara.\n\nSiapkan berkas.'),
      'Sumber dana dari negara.\n\nSiapkan berkas.',
    );
  });
}
