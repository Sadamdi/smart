import 'dart:convert';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/router.dart';
import 'package:smart_mobile/features/instansi/domain/instansi.dart';
import 'package:smart_mobile/features/instansi/presentation/ajukan_instansi_page.dart';
import 'package:smart_mobile/features/instansi/presentation/dosen_instansi_page.dart';
import 'package:smart_mobile/features/instansi/presentation/unggah_dosen_page.dart';

import 'helpers.dart';

const _instansi = {
  'id': 'i1',
  'nama': 'UIN Malang',
  'jenis': 'perguruan_tinggi',
  'domain_surel': 'uin-malang.ac.id',
  'status': 'aktif',
};

Map<String, dynamic> _adminInstansiJson() => {
  ...penggunaJson(nama: 'Dewi Kartika', lengkap: false),
  'peran': 'admin_instansi',
};

Map<String, dynamic> _dosen(String id, String nama, String nomor) => {
  'id': id,
  'nama': nama,
  'email': null,
  'jenis_identitas': 'nidn',
  'nomor_identitas': nomor,
  'program_studi': 'Teknik Informatika',
  'jabatan_fungsional': 'Lektor',
  'pendidikan_terakhir': 'S2',
  'bidang_ilmu': 'Informatika',
  'minat_riset': ['NLP'],
  'jenjang_target': 'S3',
};

Map<String, dynamic> _ringkasan({int total = 2}) => {
  'instansi': _instansi,
  'total_dosen': total,
  'profil_lengkap': total == 0 ? 0 : 1,
  'per_jenjang_target': [
    if (total > 0) {'nilai': 'S3', 'jumlah': 2},
  ],
  'per_jabatan_fungsional': [
    if (total > 0) {'nilai': 'Lektor', 'jumlah': 2},
  ],
  'per_pendidikan_terakhir': [],
  'per_program_studi': [],
  'minat_teratas': [
    if (total > 0) {'nilai': 'NLP', 'jumlah': 1},
  ],
  'diperbarui_terakhir': null,
};

Map<String, dynamic> _hasil({required bool simpan, bool galat = false}) => {
  'nama_berkas': 'dosen.csv',
  'total_baris': 2,
  'baris_sah': galat ? 1 : 2,
  'baru': galat ? 1 : 2,
  'diperbarui': 0,
  'disimpan': simpan && !galat,
  'galat': [
    if (galat)
      {
        'baris': 3,
        'kolom': 'nidn_atau_nuptk',
        'pesan': 'harus 10 atau 16 digit',
      },
    if (galat) {'baris': 3, 'kolom': null, 'pesan': 'nama kosong'},
  ],
  'peringatan': [],
  'pratinjau': [
    _dosen('x1', 'Dr. Siti Contoh', '0012345678'),
    if (!galat)
      {..._dosen('x2', 'Budi Santoso', '0098765432'), 'sudah_ada': true},
  ],
};

Map<String, Penangan> _rute({
  bool galatUnggah = false,
  Map<String, dynamic>? pengajuan,
  int totalDosen = 2,
}) => {
  'GET /me': (o) => Balasan.ok(_adminInstansiJson()),
  'GET /instansi/ringkasan': (o) => Balasan.ok(_ringkasan(total: totalDosen)),
  'GET /instansi/dosen': (o) => Balasan.ok({
    'butir': [
      _dosen('d1', 'Dr. Siti Contoh', '0012345678'),
      _dosen('d2', 'Budi Santoso', '0098765432'),
    ],
    'total': 2,
    'halaman': 1,
    'per_halaman': 25,
  }),
  'POST /instansi/dosen': (o) => Balasan.ok({}),
  'DELETE /instansi/dosen/d1': (o) => Balasan.ok({}),
  'POST /instansi/dosen/unggah': (o) => Balasan.ok(
    _hasil(simpan: o.queryParameters['simpan'] == true, galat: galatUnggah),
  ),
  'GET /instansi/pengajuan/saya': (o) => Balasan.ok(pengajuan),
  'POST /instansi/pengajuan': (o) => Balasan.ok({
    'id': 'p1',
    'status': 'menunggu',
    'alasan': _badan(o)['alasan'],
    'catatan_keputusan': null,
    'instansi': {..._instansi, 'status': 'menunggu'},
    'pemohon': {
      'id': 'u1',
      'nama': 'Dewi',
      'email': 'dewi@uin-malang.ac.id',
      'peran': 'dosen',
    },
    'domain_surel_cocok': true,
  }),
  'GET /referensi/wilayah': (o) => Balasan.ok(wilayahJson()),
  'GET /notifikasi': (o) => Balasan.ok([]),
  'GET /me/tersimpan': (o) => Balasan.ok([]),
  'GET /me/checklist': (o) => Balasan.ok([]),
  'GET /me/kalender': (o) => Balasan.ok([]),
  'GET /me/dosen': (o) => Balasan.ok(null),
  'GET /rekomendasi/ringkasan': (o) =>
      Balasan.ok({'memenuhi': 0, 'hampir_memenuhi': 0, 'belum_memenuhi': 0}),
  'GET /rekomendasi': (o) => Balasan.ok([]),
  'GET /beasiswa': (o) => Balasan.ok([], meta: {'next_cursor': null}),
};

Map<String, dynamic> _badan(RequestOptions o) => Map<String, dynamic>.from(
  (o.data is String ? jsonDecode(o.data as String) : o.data) as Map,
);

void _layarTinggi(WidgetTester t) {
  t.view.physicalSize = const Size(800, 3200);
  t.view.devicePixelRatio = 1;
  addTearDown(t.view.reset);
}

Future<ServerPalsu> _bukaLayar(
  WidgetTester t,
  Widget layar, {
  bool galatUnggah = false,
  Map<String, dynamic>? pengajuan,
}) async {
  _layarTinggi(t);
  final s = ServerPalsu(_rute(galatUnggah: galatUnggah, pengajuan: pengajuan));
  pasangGetUji(s);
  await t.pumpWidget(MaterialApp(home: layar));
  await t.pumpAndSettle();
  return s;
}

Future<BerkasTabel?> _berkasCsv() async => (
  nama: 'dosen.csv',
  isi: Uint8List.fromList(
    utf8.encode('nama;nidn_atau_nuptk\nSiti;0012345678\n'),
  ),
);

void main() {
  siapkanGet();

  group('aturan instansi', () {
    test('galat dikelompokkan per baris dengan label kolom', () {
      final g = galatPerBaris(const [
        GalatBaris(5, null, 'nama kosong'),
        GalatBaris(3, 'nidn_atau_nuptk', 'harus 10 atau 16 digit'),
        GalatBaris(5, 'jenjang_target', 'tidak dikenal'),
      ]);
      expect(g.map((x) => x.baris), [3, 5]);
      expect(g.first.pesan, ['NIDN atau NUPTK: harus 10 atau 16 digit']);
      expect(g.last.pesan, ['nama kosong', 'Jenjang target: tidak dikenal']);
    });

    test('berkas diperiksa sebelum diunggah', () {
      expect(periksaBerkasTabel('data.CSV', 100), isNull);
      expect(periksaBerkasTabel('data.xlsx', 100), isNull);
      expect(periksaBerkasTabel('data.pdf', 100), contains('CSV atau XLSX'));
      expect(periksaBerkasTabel('data.csv', 0), 'Berkas kosong.');
      expect(
        periksaBerkasTabel('data.csv', batasTabelByte + 1),
        contains('2 MB'),
      );
    });

    test('isian pengajuan sama dengan aturan backend', () {
      expect(periksaNamaInstansi('UI'), isNotNull);
      expect(periksaDomainSurel(''), isNull);
      expect(periksaDomainSurel('@uin-malang.ac.id'), isNull);
      expect(periksaDomainSurel('bukan domain'), isNotNull);
      expect(periksaAlasan('singkat'), isNotNull);
      expect(
        muatanPengajuan(
          namaInstansi: '  UIN   Malang ',
          jenis: 'perguruan_tinggi',
          domainSurel: '@UIN-Malang.ac.id',
          alasan: ' Staf kepegawaian ',
        ),
        {
          'nama_instansi': 'UIN Malang',
          'jenis': 'perguruan_tinggi',
          'domain_surel': 'uin-malang.ac.id',
          'alasan': 'Staf kepegawaian',
        },
      );
    });

    test('menu bawah admin instansi tanpa Rekomendasi dan Kalender', () {
      expect(menuUntuk(instansi: true), [0, 2, 4]);
    });
  });

  testWidgets('beranda admin instansi menampilkan ringkasan data dosen', (
    t,
  ) async {
    _layarTinggi(t);
    final s = ServerPalsu(_rute());
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    expect(find.text('Halo, Dewi'), findsOneWidget);
    expect(find.text('UIN Malang'), findsOneWidget);
    // Angka di kepala: jumlah dosen dan yang profilnya lengkap.
    expect(find.text('Lengkap'), findsOneWidget);
    expect(find.text('Jenjang target'), findsOneWidget);
    expect(find.text('Unggah data dosen'), findsOneWidget);
    for (final label in ['Rekomendasi', 'Kalender']) {
      expect(
        find.descendant(
          of: find.byType(NavigationBar),
          matching: find.text(label),
        ),
        findsNothing,
      );
    }
  });

  testWidgets('unggah massal: periksa dulu lalu simpan', (t) async {
    final s = await _bukaLayar(
      t,
      const UnggahDosenPage(pilihBerkas: _berkasCsv),
    );
    await t.tap(find.text('Pilih berkas'));
    await t.pumpAndSettle();
    expect(
      s.terakhir('POST /instansi/dosen/unggah').queryParameters['simpan'],
      false,
    );
    expect(
      find.text('2 dari 2 baris sah. 2 baru, 0 memperbarui data lama.'),
      findsOneWidget,
    );
    expect(find.text('Pratinjau'), findsOneWidget);
    expect(find.text('Baru'), findsOneWidget);
    expect(find.text('Diperbarui'), findsOneWidget);

    await t.tap(find.text('Simpan 2 data'));
    await t.pumpAndSettle();
    expect(
      s.terakhir('POST /instansi/dosen/unggah').queryParameters['simpan'],
      true,
    );
    expect(find.text('Tersimpan'), findsOneWidget);
    expect(find.text('Lihat data dosen'), findsOneWidget);
  });

  testWidgets('unggah massal dengan baris bermasalah tidak bisa disimpan', (
    t,
  ) async {
    final s = await _bukaLayar(
      t,
      const UnggahDosenPage(pilihBerkas: _berkasCsv),
      galatUnggah: true,
    );
    await t.tap(find.text('Pilih berkas'));
    await t.pumpAndSettle();
    expect(find.text('1 baris perlu diperbaiki'), findsOneWidget);
    expect(
      find.text(
        'Baris 3: NIDN atau NUPTK: harus 10 atau 16 digit; nama kosong',
      ),
      findsOneWidget,
    );
    expect(find.textContaining(RegExp(r'^Simpan \d')), findsNothing);
    expect(s.hitung('POST /instansi/dosen/unggah'), 1);
  });

  testWidgets('berkas selain CSV atau XLSX ditolak sebelum dikirim', (t) async {
    final s = await _bukaLayar(
      t,
      UnggahDosenPage(
        pilihBerkas: () async =>
            (nama: 'dosen.pdf', isi: Uint8List.fromList([1, 2, 3])),
      ),
    );
    await t.tap(find.text('Pilih berkas'));
    await t.pumpAndSettle();
    expect(find.text('Tipe berkas harus CSV atau XLSX.'), findsOneWidget);
    expect(s.hitung('POST /instansi/dosen/unggah'), 0);
  });

  testWidgets('Akun admin instansi tanpa data akademik dan bisa ganti nama', (
    t,
  ) async {
    _layarTinggi(t);
    Map<String, dynamic>? kirim;
    final s = ServerPalsu({
      ..._rute(),
      'PUT /me/profil': (o) {
        kirim = _badan(o);
        return Balasan.ok({..._adminInstansiJson(), 'nama': 'Rina Baru'});
      },
    });
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    expect(find.text('IPK'), findsNothing);
    expect(find.textContaining('Kelengkapan'), findsNothing);
    expect(find.text('Keluar'), findsOneWidget);
    await t.tap(find.text('Ubah nama'));
    await t.pumpAndSettle();
    await t.enterText(find.byType(TextField).last, 'Rina Baru');
    await t.pump();
    await t.tap(find.text('Simpan'));
    await t.pumpAndSettle();
    expect(kirim, {'nama': 'Rina Baru'});
    expect(find.text('Nama disimpan.'), findsOneWidget);
    expect(find.text('Rina Baru'), findsOneWidget);
  });

  testWidgets('keluar tidak meminta data mahasiswa tanpa sesi', (t) async {
    _layarTinggi(t);
    var diminta = 0;
    final s = ServerPalsu({
      ..._rute(),
      'POST /auth/keluar': (o) => Balasan.ok({}),
      'GET /rekomendasi/ringkasan': (o) {
        diminta++;
        return Balasan.ok({
          'memenuhi': 0,
          'hampir_memenuhi': 0,
          'belum_memenuhi': 0,
        });
      },
    });
    await t.pumpWidget(aplikasi(s));
    await t.pumpAndSettle();
    await t.tap(find.byTooltip('Profil'));
    await t.pumpAndSettle();
    await t.tap(find.text('Keluar'));
    await t.pumpAndSettle();
    expect(find.text('Lupa kata sandi'), findsOneWidget);
    expect(diminta, 0);
  });

  testWidgets('daftar dosen instansi dan hapus satu data', (t) async {
    final s = await _bukaLayar(t, const DosenInstansiPage());
    expect(find.text('2 data'), findsOneWidget);
    expect(find.text('Dr. Siti Contoh'), findsOneWidget);

    await t.tap(find.byTooltip('Hapus Dr. Siti Contoh'));
    await t.pumpAndSettle();
    await t.tap(find.widgetWithText(FilledButton, 'Hapus'));
    await t.pumpAndSettle();
    expect(s.hitung('DELETE /instansi/dosen/d1'), 1);
    expect(find.text('Dr. Siti Contoh'), findsNothing);
    expect(find.text('1 data'), findsOneWidget);
  });

  testWidgets('tambah satu dosen: diperiksa dulu, kolom kosong jadi null', (
    t,
  ) async {
    final s = await _bukaLayar(t, const DosenInstansiPage());
    await t.tap(find.text('Tambah dosen'));
    await t.pumpAndSettle();
    await t.enterText(find.byKey(const Key('dosen-nomor')), '123');
    await t.tap(find.text('Simpan'));
    await t.pumpAndSettle();
    expect(find.text('Nama wajib diisi.'), findsOneWidget);
    expect(
      find.text('NIDN harus 10 digit atau NUPTK 16 digit.'),
      findsOneWidget,
    );
    expect(s.hitung('POST /instansi/dosen'), 0);

    await t.enterText(find.byKey(const Key('dosen-nama')), ' Rina Uji ');
    await t.enterText(find.byKey(const Key('dosen-nomor')), '0011223344');
    await t.enterText(find.byKey(const Key('dosen-minat')), 'NLP, , IoT');
    await t.tap(find.text('Simpan'));
    await t.pumpAndSettle();
    expect(_badan(s.terakhir('POST /instansi/dosen')), {
      'nama': 'Rina Uji',
      'nidn_atau_nuptk': '0011223344',
      'email': null,
      'program_studi': null,
      'jabatan_fungsional': null,
      'pendidikan_terakhir': null,
      'bidang_ilmu': null,
      'minat_riset': ['NLP', 'IoT'],
      'jenjang_target': null,
    });
    expect(find.text('Dosen ditambahkan.'), findsOneWidget);
    expect(s.hitung('GET /instansi/dosen'), 2);
  });

  testWidgets('ubah dosen memuat data lama dan menampilkan galat server', (
    t,
  ) async {
    final s = await _bukaLayar(t, const DosenInstansiPage());
    await t.tap(find.byTooltip('Ubah Dr. Siti Contoh'));
    await t.pumpAndSettle();
    expect(find.text('Lektor'), findsOneWidget);
    s.rute['PUT /instansi/dosen/d1'] = (o) =>
        Balasan.galat(409, 'CONFLICT', 'Nomor ini sudah dipakai dosen lain.');
    await t.tap(find.text('Simpan'));
    await t.pumpAndSettle();
    expect(find.text('Nomor ini sudah dipakai dosen lain.'), findsOneWidget);
    s.rute['PUT /instansi/dosen/d1'] = (o) => Balasan.ok({});
    await t.tap(find.text('Simpan'));
    await t.pumpAndSettle();
    expect(find.text('Data dosen diperbarui.'), findsOneWidget);
    final b = _badan(s.terakhir('PUT /instansi/dosen/d1'));
    expect(b['jabatan_fungsional'], 'Lektor');
    expect(b['minat_riset'], ['NLP']);
  });

  testWidgets('mengajukan diri sebagai admin instansi', (t) async {
    final s = await _bukaLayar(t, const AjukanInstansiPage());
    await t.tap(find.text('Kirim pengajuan'));
    await t.pumpAndSettle();
    expect(find.text('Nama instansi minimal 3 karakter'), findsOneWidget);
    expect(s.hitung('POST /instansi/pengajuan'), 0);

    await t.enterText(find.byKey(const Key('nama-instansi')), 'UIN Malang');
    await t.tap(find.byKey(const Key('jenis-lembaga')));
    await t.enterText(
      find.byKey(const Key('domain-surel')),
      'uin-malang.ac.id',
    );
    await t.enterText(
      find.byKey(const Key('alasan-pengajuan')),
      'Staf kepegawaian yang mengelola data dosen',
    );
    await t.tap(find.text('Kirim pengajuan'));
    await t.pumpAndSettle();

    expect(_badan(s.terakhir('POST /instansi/pengajuan')), {
      'nama_instansi': 'UIN Malang',
      'jenis': 'lembaga',
      'domain_surel': 'uin-malang.ac.id',
      'alasan': 'Staf kepegawaian yang mengelola data dosen',
    });
    expect(find.text('Menunggu keputusan'), findsOneWidget);
    expect(find.text('Kirim pengajuan'), findsNothing);
  });

  testWidgets('pengajuan ditolak menampilkan catatan dan bisa diajukan lagi', (
    t,
  ) async {
    await _bukaLayar(
      t,
      const AjukanInstansiPage(),
      pengajuan: {
        'id': 'p1',
        'status': 'ditolak',
        'alasan': 'Staf kepegawaian',
        'catatan_keputusan': 'Gunakan surel kampus',
        'instansi': _instansi,
        'pemohon': {
          'id': 'u1',
          'nama': 'Dewi',
          'email': 'dewi@gmail.com',
          'peran': 'dosen',
        },
        'domain_surel_cocok': false,
      },
    );
    expect(find.text('Ditolak'), findsOneWidget);
    expect(find.text('Catatan admin: Gunakan surel kampus'), findsOneWidget);
    await t.tap(find.text('Ajukan lagi'));
    await t.pumpAndSettle();
    expect(find.text('Kirim pengajuan'), findsOneWidget);
    expect(
      t
          .widget<TextFormField>(find.byKey(const Key('nama-instansi')))
          .controller
          ?.text,
      'UIN Malang',
    );
  });
}
