// Setiap SVG di assets harus bisa dibaca pelukisnya. Atribut tanpa tanda kutip membuat gambarnya kosong tanpa galat.
import 'dart:io';

import 'package:flutter_svg/flutter_svg.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final berkas = Directory('assets')
      .listSync(recursive: true)
      .whereType<File>()
      .where((f) => f.path.endsWith('.svg'));
  for (final f in berkas) {
    test('${f.uri.pathSegments.last} bisa digambar', () async {
      final data = await SvgStringLoader(f.readAsStringSync()).loadBytes(null);
      expect(data.lengthInBytes, greaterThan(0));
    });
  }
}
