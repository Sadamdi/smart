import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../features/beasiswa/domain/beasiswa.dart';
import '../theme/app_theme.dart';
import 'logo.dart';

/// Cadangan ketika logo penyelenggara tidak ada: ilustrasi SMART menurut nama bila dikenali, selain itu tetap untuk
/// beasiswa yang sama. Aturannya sama dengan versi web (lib/gambar.ts).
String gambarBeasiswa(BeasiswaRingkas b) {
  final angka = b.id.codeUnits.fold(0, (n, c) => n + c);
  const luar = ['pesawat', 'globe'];
  const cadangan = ['buku', 'tunas', 'bintang', 'medali', 'amplop'];
  if (b.kelayakan?.luarNegeri ?? false) {
    return 'assets/gambar/${luar[angka % luar.length]}.svg';
  }
  final menurutKata = <(String, String)>[
    (r'riset|research|doktor|ph\.?d|s3\b', 'gunung'),
    (r'prestasi|unggul|teladan|merit', 'medali'),
    (r'tahfiz|santri|sekolah|kuliah|kip', 'buku'),
    (r'magang|intern|karier|bakti', 'tas'),
  ];
  for (final (pola, nama) in menurutKata) {
    if (RegExp(pola, caseSensitive: false).hasMatch(b.nama)) {
      return 'assets/gambar/$nama.svg';
    }
  }
  return 'assets/gambar/${cadangan[angka % cadangan.length]}.svg';
}

/// Thumbnail kotak berisi logo penyelenggara. Hiasan saja; nama ada di teks sebelahnya.
class GambarBeasiswa extends StatelessWidget {
  const GambarBeasiswa(this.beasiswa, {super.key, this.ukuran = 52});

  final BeasiswaRingkas beasiswa;
  final double ukuran;

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: Container(
      width: ukuran,
      height: ukuran,
      padding: const EdgeInsets.all(3),
      decoration: BoxDecoration(
        color: Warna.container2,
        borderRadius: BorderRadius.circular(14),
      ),
      child: _isi(),
    ),
  );

  Widget _isi() {
    final cadangan = SvgPicture.asset(gambarBeasiswa(beasiswa));
    final url = urlLogoBeasiswa(
      situs: beasiswa.situsPenyelenggara,
      tautan: beasiswa.tautanResmi,
    );
    if (url == null) return cadangan;
    return Image.network(
      url,
      fit: BoxFit.contain,
      errorBuilder: (_, _, _) => cadangan,
      // Ilustrasi tetap tampil sampai logo selesai dimuat.
      frameBuilder: (_, anak, frame, sinkron) => frame == null && !sinkron
          ? cadangan
          : Container(
              width: double.infinity,
              height: double.infinity,
              padding: EdgeInsets.all(ukuran * 0.1),
              decoration: BoxDecoration(
                color: Colors.white,
                borderRadius: BorderRadius.circular(11),
              ),
              child: anak,
            ),
    );
  }
}
