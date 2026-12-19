import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/lokal/kelayakan.dart';
import 'package:smart_mobile/core/lokal/urutan.dart';
import 'package:smart_mobile/core/lokal/wilayah.dart';

void main() {
  final tabel = TabelWilayah.dariJson(
    jsonDecode(File('assets/data/wilayah.json').readAsStringSync())
        as Map<String, dynamic>,
  );
  final hari = DateTime(2026, 12, 19);

  test('faktor kepercayaan sama dengan backend', () {
    expect(kepercayaan(0), 0.5);
    expect(kepercayaan(1), closeTo(0.667, 0.001));
    expect(kepercayaan(3), 1.0);
    expect(kepercayaan(7), 1.0);
  });

  test('program ganda hanya tampil sekali, jenjang berbeda tetap dua', () {
    final daftar = [
      'AWS AI Academy',
      'AWS AI Academy 2026',
      'Beasiswa AWS AI Academy',
      'Chevening Master Programme in UK',
      'Chevening Doctoral Programme in UK',
    ];
    final hasil = buangGanda(daftar, (x) => x);
    expect(hasil, [
      'AWS AI Academy',
      'Chevening Master Programme in UK',
      'Chevening Doctoral Programme in UK',
    ]);
  });

  test('program pascadoktoral bagi pemegang S3 dan menuju pascadoktoral', () {
    HasilSyarat? cek(ProfilKelayakan p) => periksaSyarat(
      tabel,
      'jenjang',
      {
        'nilai': ['pascadoktoral'],
      },
      p,
      hari,
    );
    expect(
      cek(const ProfilKelayakan(jenjang: 'S2', jenjangTuju: ['S3'])).status,
      'gagal',
    );
    expect(cek(const ProfilKelayakan(jenjang: 'S3')).status, 'terpenuhi');
    expect(
      cek(
        const ProfilKelayakan(jenjang: 'S2', jenjangTuju: ['pascadoktoral']),
      ).status,
      'terpenuhi',
    );
  });

  test('kelompok khusus dinilai dalam toleransi dan alasan tidak ganda', () {
    final h = periksaSyarat(
      tabel,
      'lainnya',
      {'teks': 'Ditujukan bagi kelompok khusus pada program: PAUSE'},
      const ProfilKelayakan(jenjang: 'S1', semester: 5),
      hari,
    );
    expect(h!.status, 'dalam_toleransi');
    final k = nilaiKelayakan(
      tabel,
      [
        ('lainnya', {'teks': 'Dosen tetap perguruan tinggi vokasi'}),
        ('lainnya', {'teks': 'Diperuntukkan bagi dosen perguruan tinggi'}),
        (
          'jenjang',
          {
            'nilai': ['S3'],
          },
        ),
      ],
      const ProfilKelayakan(
        jenjang: 'S2',
        jenjangTuju: ['S3'],
        peran: 'dosen',
        statusKepegawaian: 'tetap_pns',
      ),
      hari,
    );
    expect(
      k.alasan.where((a) => a == 'Program ditujukan bagi dosen').length,
      1,
    );
    expect(k.jumlahTerukur, 2);
  });
}
