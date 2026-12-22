import 'package:flutter/material.dart';
import 'package:flutter_markdown_plus/flutter_markdown_plus.dart';
import 'package:flutter_math_fork/flutter_math.dart';
import 'package:markdown/markdown.dart' as md;

/// Rumus LaTeX dalam jawaban AI: `$$...$$`, `\[...\]`, `\(...\)`, dan `$...$`. Satu tanda dolar hanya dianggap rumus
/// bila isinya memuat perintah LaTeX (`\`, `^`, atau `{`), sehingga nilai uang seperti "US$ 500" tetap teks biasa.
class SintaksRumus extends md.InlineSyntax {
  SintaksRumus() : super(pola);

  static const pola =
      r'\$\$([\s\S]+?)\$\$'
      r'|\\\[([\s\S]+?)\\\]'
      r'|\\\(([\s\S]+?)\\\)'
      r'|\$(?!\s)([^$\n]*?[\\^{][^$\n]*?)(?<!\s)\$';

  @override
  bool onMatch(md.InlineParser parser, Match match) {
    final isi = match[1] ?? match[2] ?? match[3] ?? match[4] ?? '';
    parser.addNode(md.Element.text('rumus', siapkanRumus(isi)));
    return true;
  }
}

/// `%` di LaTeX berarti komentar, padahal model menulis "15%".
String siapkanRumus(String isi) =>
    isi.trim().replaceAll(RegExp(r'(?<!\\)%'), r'\%');

class PembangunRumus extends MarkdownElementBuilder {
  @override
  Widget visitElementAfterWithContext(
    BuildContext context,
    md.Element element,
    TextStyle? preferredStyle,
    TextStyle? parentStyle,
  ) {
    final gaya = parentStyle ?? preferredStyle;
    final isi = element.textContent;
    return Text.rich(
      WidgetSpan(
        alignment: PlaceholderAlignment.middle,
        child: SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Math.tex(
            isi,
            textStyle: gaya,
            onErrorFallback: (_) => Text(isi, style: gaya),
          ),
        ),
      ),
    );
  }
}
