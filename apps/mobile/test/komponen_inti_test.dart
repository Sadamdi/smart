import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';
import 'package:smart_mobile/core/widgets/kartu_beasiswa.dart';
import 'package:smart_mobile/core/widgets/pita_tenggat.dart';
import 'package:smart_mobile/core/widgets/tab_segmen.dart';
import 'package:smart_mobile/features/beasiswa/domain/beasiswa.dart';

Widget _bungkus(Widget anak) => MaterialApp(
  theme: buatTema(googleFonts: false),
  home: Scaffold(body: SingleChildScrollView(child: anak)),
);

final _sekarang = DateTime(2027, 1, 10);

BeasiswaRingkas _beasiswa({DateTime? tenggat}) => BeasiswaRingkas(
  id: '1',
  nama: 'Beasiswa Uji',
  penyelenggara: 'Yayasan Uji',
  jenjang: 'S2',
  tenggat: tenggat,
  tautanResmi: 'https://uji.id',
);

void main() {
  for (final (nama, w) in [('terang', Palet.terang), ('gelap', Palet.gelap)]) {
    testWidgets('chip terpilih memakai teks putih di tema $nama', (t) async {
      await t.pumpWidget(
        MaterialApp(
          theme: buatTema(googleFonts: false, w: w),
          home: Scaffold(
            body: Wrap(
              children: [
                for (final p in [true, false])
                  ChoiceChip(
                    label: Text('$p'),
                    selected: p,
                    onSelected: (_) {},
                  ),
              ],
            ),
          ),
        ),
      );
      Color? warna(String s) =>
          DefaultTextStyle.of(t.element(find.text(s))).style.color;
      expect(warna('true'), Warna.putih);
      expect(warna('false'), w.ink);
    });
  }

  group('PitaTenggat', () {
    test('nada mengikuti sisa hari', () {
      expect(nadaTenggat(null), NadaTenggat.kosong);
      expect(
        nadaTenggat(DateTime(2027, 1, 9), sekarang: _sekarang),
        NadaTenggat.lewat,
      );
      expect(
        nadaTenggat(DateTime(2027, 1, 17), sekarang: _sekarang),
        NadaTenggat.dekat,
      );
      expect(
        nadaTenggat(DateTime(2027, 1, 18), sekarang: _sekarang),
        NadaTenggat.normal,
      );
      expect(
        labelSisaTenggat(DateTime(2027, 1, 11), sekarang: _sekarang),
        'Besok',
      );
      expect(labelSisaTenggat(_sekarang, sekarang: _sekarang), 'Hari ini');
    });

    testWidgets('menampilkan tanggal lengkap dan sisa hari', (t) async {
      await t.pumpWidget(
        _bungkus(
          PitaTenggat(tenggat: DateTime(2027, 1, 11), sekarang: _sekarang),
        ),
      );
      expect(find.text('Tenggat 11 Januari 2027'), findsOneWidget);
      expect(find.text('Besok'), findsOneWidget);
    });

    testWidgets('tenggat kosong mengarahkan ke laman resmi', (t) async {
      await t.pumpWidget(_bungkus(const PitaTenggat(tenggat: null)));
      expect(find.text('Tenggat belum diumumkan'), findsOneWidget);
      expect(find.text('Cek laman resmi'), findsOneWidget);
    });
  });

  testWidgets('TabSegmen memanggil onPilih dengan nilai segmen', (t) async {
    String? dipilih;
    await t.pumpWidget(
      _bungkus(
        TabSegmen<String>(
          label: 'Urutkan',
          nilai: 'kecocokan',
          pilihan: const [
            PilihanSegmen('kecocokan', 'Paling sesuai'),
            PilihanSegmen('tenggat', 'Tenggat terdekat', jumlah: 4),
          ],
          onPilih: (v) => dipilih = v,
        ),
      ),
    );
    expect(find.text('Tenggat terdekat (4)'), findsOneWidget);
    await t.tap(find.text('Tenggat terdekat (4)'));
    expect(dipilih, 'tenggat');
  });

  group('KartuBeasiswa varian', () {
    const alasan = ['Jenjang S2 sesuai', 'Bidang sesuai', 'IPK memenuhi'];
    const kurang = ['Skor TOEFL kurang 20', 'Belum ada surat rekomendasi'];

    testWidgets('ringkas membatasi butir dan menyebut sisanya', (t) async {
      await t.pumpWidget(
        _bungkus(
          KartuBeasiswa(
            beasiswa: _beasiswa(tenggat: DateTime(2027, 2, 1)),
            alasan: alasan,
            catatan: kurang,
            sekarang: _sekarang,
            onBuka: () {},
          ),
        ),
      );
      expect(find.text('Kenapa sesuai'), findsOneWidget);
      expect(find.text('Yang masih kurang'), findsOneWidget);
      expect(find.text('Bidang sesuai'), findsOneWidget);
      expect(find.text('IPK memenuhi'), findsNothing);
      expect(find.text('dan 1 lainnya di halaman detail'), findsOneWidget);
    });

    testWidgets('lengkap menampilkan semua butir', (t) async {
      await t.pumpWidget(
        _bungkus(
          KartuBeasiswa(
            beasiswa: _beasiswa(),
            alasan: alasan,
            catatan: kurang,
            varian: VarianKartu.lengkap,
            onBuka: () {},
          ),
        ),
      );
      expect(find.text('IPK memenuhi'), findsOneWidget);
      expect(find.textContaining('lainnya di halaman detail'), findsNothing);
      expect(find.text('Tenggat belum diumumkan'), findsOneWidget);
    });
  });
}
