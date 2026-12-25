// Tangkapan layar halaman lanjutan (Detail, Dokumen, Chat, Pengaturan, Daftar) untuk tinjauan tampilan terang dan gelap. Tidak ikut uji biasa.
// Jalankan: TANGKAP=1 flutter test test/tangkap2_test.dart --update-goldens
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';

import 'data_tangkap.dart';
import 'helpers.dart';

void main() {
  siapkanGet();
  final aktif = Platform.environment['TANGKAP'] == '1';
  const jalur = {
    'Detail': '/beasiswa/1',
    'Dokumen': '/dokumen',
    'Chat': '/chat',
    'Pengaturan': '/pengaturan',
    'Daftar': '/daftar',
    'Tersimpan': '/tersimpan',
    'Profil': '/profil',
    'Dosen': '/',
    'Instansi': '/',
    'Admin': '/admin',
  };
  Map<String, Penangan> rute(String layar) => {
    ...ruteTangkap(),
    if (layar == 'Dosen' || layar == 'Instansi')
      'GET /me': (o) => Balasan.ok({
        ...penggunaJson(nama: 'Rina Lestari'),
        'peran': layar == 'Dosen' ? 'dosen' : 'admin_instansi',
      }),
    'GET /me/dosen': (o) => Balasan.ok({
      'id': 'd1',
      'asal': 'manual',
      'bidang_ilmu': 'Informatika',
      'minat_riset': ['NLP'],
      'jenjang_target': 'S3',
    }),
    'GET /instansi/ringkasan': (o) => Balasan.ok({
      'instansi': {
        'id': 'i1',
        'nama': 'Universitas Contoh',
        'jenis': 'perguruan_tinggi',
        'status': 'aktif',
      },
      'total_dosen': 24,
      'profil_lengkap': 9,
      'per_jenjang_target': [
        {'nilai': 'S3', 'jumlah': 14},
        {'nilai': 'pascadoktoral', 'jumlah': 3},
      ],
      'per_jabatan_fungsional': [
        {'nilai': 'Lektor', 'jumlah': 13},
      ],
      'per_pendidikan_terakhir': [],
      'per_program_studi': [],
      'minat_teratas': [
        {'nilai': 'NLP', 'jumlah': 6},
      ],
      'diperbarui_terakhir': null,
    }),
    'GET /auth/dua-langkah/status': (o) =>
        Balasan.ok({'wajib': true, 'aktif': true, 'terverifikasi': true}),
    'GET /admin/laporan': (o) => Balasan.ok({
      'beasiswa_per_status': {
        'menunggu_validasi': 12,
        'terbit': 569,
        'kedaluwarsa': 40,
        'ditolak': 9,
      },
      'sumber_per_status': {'berhasil': 40, 'gagal': 3, 'belum_pernah': 0},
      'jumlah_sumber': 43,
      'jumlah_mahasiswa': 52,
      'jumlah_dosen': 12,
      'pengajuan_menunggu': 2,
      'lupa_sandi_menunggu': 1,
    }),
    'GET /admin/antrean-validasi': (o) => Balasan.ok([]),
    'GET /admin/sumber': (o) => Balasan.ok([]),
    'GET /admin/pengajuan-peran': (o) => Balasan.ok([]),
    'GET /admin/instansi': (o) => Balasan.ok([]),
    'GET /admin/lupa-sandi': (o) => Balasan.ok([]),
  };
  for (final gelap in [false, true]) {
    final mode = gelap ? 'gelap' : 'terang';
    for (final e in jalur.entries) {
      testWidgets('tangkap ${e.key} $mode', skip: !aktif, (t) async {
        await muatHurufTangkap();
        t.view.physicalSize = const Size(390 * 2, 844 * 2);
        t.view.devicePixelRatio = 2;
        t.platformDispatcher.platformBrightnessTestValue = gelap
            ? Brightness.dark
            : Brightness.light;
        addTearDown(t.view.reset);
        addTearDown(t.platformDispatcher.clearAllTestValues);
        await t.pumpWidget(
          aplikasi(ServerPalsu(rute(e.key)), sudahMasuk: e.key != 'Daftar'),
        );
        await t.pumpAndSettle();
        GoRouter.of(t.element(find.byType(Scaffold).first)).go(e.value);
        await t.pumpAndSettle();
        // Peta dan gambar SVG selesai dimuat di waktu nyata, bukan waktu tiruan.
        // Asisten membuka berkas perangkat yang tidak ada saat tes, jadi dilewati.
        if (e.key != 'Chat') {
          await t.runAsync(
            () => Future<void>.delayed(const Duration(milliseconds: 400)),
          );
        }
        await t.pumpAndSettle();
        await expectLater(
          find.byType(Navigator).first,
          matchesGoldenFile('../../../design/render/mobile/${e.key}-$mode.png'),
        );
      });
    }
  }
  for (final gelap in [false, true]) {
    final mode = gelap ? 'gelap' : 'terang';
    testWidgets('tangkap Pembuka $mode', skip: !aktif, (t) async {
      await muatHurufTangkap();
      t.view.physicalSize = const Size(390 * 2, 844 * 2);
      t.view.devicePixelRatio = 2;
      t.platformDispatcher.platformBrightnessTestValue = gelap
          ? Brightness.dark
          : Brightness.light;
      addTearDown(t.view.reset);
      addTearDown(t.platformDispatcher.clearAllTestValues);
      await t.pumpWidget(
        aplikasi(ServerPalsu(ruteTangkap()), sudahMasuk: false, pembuka: true),
      );
      // Akhir urutan huruf dan tagline, sebelum memudar (2650 ms).
      await t.pump(const Duration(milliseconds: 2600));
      await expectLater(
        find.byType(Navigator).first,
        matchesGoldenFile('../../../design/render/mobile/Pembuka-$mode.png'),
      );
      await t.pumpAndSettle(const Duration(seconds: 1));
    });
  }
}
