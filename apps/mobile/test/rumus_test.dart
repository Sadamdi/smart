import 'package:flutter/material.dart';
import 'package:flutter_math_fork/flutter_math.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/widgets/rumus.dart';
import 'package:smart_mobile/core/widgets/teks_markdown.dart';

void main() {
  final pola = RegExp(SintaksRumus.pola);

  test('rumus dikenali, nilai uang dan kurung biasa tidak', () {
    for (final t in [r'$\approx 15%$', r'$$x^2$$', r'\(a\)', r'\[b\]']) {
      expect(pola.hasMatch(t), isTrue, reason: t);
    }
    for (final t in [
      r'US$ 500 sampai US$ 900',
      '( lihat laman )',
      r'$5 dan $10',
    ]) {
      expect(pola.hasMatch(t), isFalse, reason: t);
    }
    expect(siapkanRumus(r'\approx 15%'), r'\approx 15\%');
  });

  testWidgets('rumus dirender, bukan teks mentah, juga di dalam tabel', (
    w,
  ) async {
    await w.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: TeksMarkdown('| a | b |\n|---|---|\n| x | \$\\approx 15%\$ |'),
        ),
      ),
    );
    expect(find.byType(Math), findsOneWidget);
    expect(find.textContaining('approx'), findsNothing);
  });
}
