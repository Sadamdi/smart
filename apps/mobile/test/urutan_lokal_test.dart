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
    final hasil = buangGanda(
      daftar,
      (x) => (nama: x, penyelenggara: null, tautan: null),
    );
    expect(hasil, [
      'AWS AI Academy',
      'Chevening Master Programme in UK',
      'Chevening Doctoral Programme in UK',
    ]);
  });

  test('program pascadoktoral bagi pemegang S3 dan menuju pascadoktoral', () {
    HasilSyarat cek(ProfilKelayakan p) => periksaSyarat(
      tabel,
      'jenjang',
      {
        'nilai': ['pascadoktoral'],
      },
      p,
      hari,
    )!;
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

  test('kawasan ASEAN dan Asia Tenggara mencakup WNI, Asia Selatan tidak', () {
    String cek(Object nilai) => periksaSyarat(
          tabel,
          'kewarganegaraan',
          {'nilai': nilai},
          const ProfilKelayakan(kewarganegaraan: 'Indonesia'),
          hari,
        )!
            .status;
    expect(cek(['ASEAN']), 'terpenuhi');
    expect(cek('Southeast Asia'), 'terpenuhi');
    expect(cek(['Kolombia']), 'gagal');
    expect(cek(['South Asia']), 'gagal');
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
        ('lainnya', {'teks': 'Dosen tetap perguruan tinggi negeri'}),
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

  test('aturan program sama setara dengan backend', () {
    expect(
      samaProgram(
        'Beasiswa Reguler 75% STMIK Kuwera',
        'Beasiswa Reguler 25% STMIK Kuwera',
      ),
      isFalse,
    );
    expect(samaProgram('Bayan Peduli Batch III', 'Bayan Peduli Batch IV'), isFalse);
    expect(
      samaProgram(
        'Australia Awards Short Courses 2026',
        'Australia Awards Short Courses 2027-2028',
      ),
      isFalse,
    );
    expect(
      samaProgram(
        'Beasiswa Prestasi',
        'Beasiswa Prestasi',
        penyelenggaraA: 'Universitas Brawijaya',
        penyelenggaraB: 'Universitas Airlangga',
      ),
      isFalse,
    );
    expect(
      samaProgram(
        'Türkiye Bursları Research Program',
        'Türkiye Scholarships: Research',
      ),
      isTrue,
    );
    expect(samaProgram('AWS AI Academy', 'AWS AI Academy 2026'), isTrue);
    expect(
      samaProgram('Bolsas de Doctorado CONACYT', 'CONACYT Doctoral Scholarships'),
      isTrue,
    );
    expect(
      samaProgram('Beasiswa Pascadoktoral BRIN', 'BRIN Postdoctoral Scholarship'),
      isTrue,
    );
    expect(
      samaProgram(
        "Vice-Chancellor's Excellence Scholarship",
        'Vice Chancellors Excellence Scholarship',
      ),
      isTrue,
    );
    expect(
      samaProgram('Eiffel Master Scholarship', 'Eiffel Doctoral Scholarship'),
      isFalse,
    );
  });

  test('nama beraksara non-Latin dibandingkan dengan kata aslinya', () {
    expect(ciri('燕京奖学金').kata, {'燕京奖学金'});
    expect(ciri('Стипендия Правительства России').kata, {
      'стипендия',
      'правительства',
      'россии',
    });
    expect(ciri('Chinese Government Scholarship 中国政府奖学金').kata, {
      'chinese',
      'government',
    });
    expect(
      samaProgram(
        '燕京奖学金',
        '燕京奖学金',
        tautanA: 'https://a.edu.cn/x',
        tautanB: 'https://a.edu.cn/y',
      ),
      isTrue,
    );
    expect(
      samaProgram(
        '燕京奖学金',
        '燕京奖学金',
        penyelenggaraA: '北京大学',
        penyelenggaraB: '北京大学',
      ),
      isTrue,
    );
    expect(
      samaProgram(
        '燕京奖学金',
        '燕京奖学金',
        penyelenggaraA: '北京大学',
        penyelenggaraB: '清华大学',
      ),
      isFalse,
    );
    expect(samaProgram('燕京奖学金', '中国政府奖学金'), isFalse);
    expect(
      samaProgram(
        'Chinese Government Scholarship 中国政府奖学金',
        'Chinese Government Scholarship',
      ),
      isTrue,
    );
    expect(ciri('Türkiye Bursları').kata, {'turkiye'});
  });

  test('dosen vokasi dan alasan jenjang tujuan', () {
    const teks = {
      'teks':
          'Khusus mahasiswa kelompok tertentu pada nama program: Beasiswa Pendidikan Dosen Perguruan Tinggi Vokasi',
    };
    const dosen = ProfilKelayakan(
      jenjang: 'S2',
      jenjangTuju: ['S3'],
      peran: 'dosen',
      statusKepegawaian: 'tetap_pns',
    );
    expect(
      periksaSyarat(tabel, 'lainnya', teks, dosen, hari)!.status,
      'tidak_diketahui',
    );
    const poltek = ProfilKelayakan(
      jenjang: 'S2',
      jenjangTuju: ['S3'],
      peran: 'dosen',
      statusKepegawaian: 'tetap_pns',
      kampus: 'Politeknik Negeri Malang',
    );
    expect(periksaSyarat(tabel, 'lainnya', teks, poltek, hari)!.status, 'terpenuhi');
    final j = periksaSyarat(
      tabel,
      'jenjang',
      {
        'nilai': ['S2', 'S3'],
      },
      dosen,
      hari,
    )!;
    expect(j.alasan, 'Jenjang tujuan S3 sesuai');
    expect(
      bedaTarget(dosen, [
        [
          'jenjang',
          {
            'nilai': ['S2'],
          },
        ],
      ]),
      isTrue,
    );
  });
}
