import 'dart:convert';
import 'dart:io';

import 'package:flutter/painting.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/theme/app_theme.dart';

/// Palet aplikasi harus sama dengan sumber token tunggal yang juga dipakai web.
void main() {
  final token =
      jsonDecode(
            File('../../design/token/smart-token.json').readAsStringSync(),
          )
          as Map<String, dynamic>;
  final warna = token['warna'] as Map<String, dynamic>;

  Color dari(String nama, String mode) {
    final hex = (warna[nama] as Map<String, dynamic>)[mode] as String;
    return Color(int.parse('FF${hex.substring(1)}', radix: 16));
  }

  Map<String, Color> isi(Palet p) => {
    'primary-tunggal': p.primary,
    'primary-soft': p.primarySoft,
    'navy': p.navy,
    'ink': p.ink,
    'muted': p.muted,
    'surface': p.surface,
    'card': p.kartu,
    'c1': p.container1,
    'c2': p.container2,
    'c3': p.container3,
    'c4': p.container4,
    'error': p.error,
    'error-soft': p.errorSoft,
    'outline': p.outline,
    'ok': p.sukses,
    'ok-soft': p.suksesSoft,
  };

  for (final (mode, palet) in [('terang', Palet.terang), ('gelap', Palet.gelap)]) {
    test('Palet $mode sama dengan token', () {
      isi(palet).forEach((nama, c) {
        expect(c, dari(nama, mode), reason: 'token $nama mode $mode');
      });
    });
  }
}
