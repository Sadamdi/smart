import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../theme/app_theme.dart';

/// Isian kode 6 angka. Yang terlihat enam kotak, tetapi kolomnya tetap satu, jadi tempel, isi otomatis, dan pembaca
/// layar bekerja seperti kolom biasa.
class KotakKode extends StatefulWidget {
  const KotakKode({
    super.key,
    required this.kendali,
    this.onUbah,
    this.galat = false,
    this.aktif = true,
    this.fokusAwal = true,
  });

  final TextEditingController kendali;
  final ValueChanged<String>? onUbah;
  final bool galat, aktif, fokusAwal;

  @override
  State<KotakKode> createState() => _KotakKodeState();
}

class _KotakKodeState extends State<KotakKode> {
  final _fokus = FocusNode();

  @override
  void dispose() {
    _fokus.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        ExcludeSemantics(child: Text('Kode 6 angka', style: t.titleSmall)),
        const SizedBox(height: 8),
        SizedBox(
          height: 56,
          child: Stack(
            children: [
              ExcludeSemantics(
                child: ListenableBuilder(
                  listenable: Listenable.merge([widget.kendali, _fokus]),
                  builder: (context, _) => Row(
                    children: [
                      for (var i = 0; i < 6; i++) ...[
                        if (i > 0) SizedBox(width: i == 3 ? 16 : 8),
                        Expanded(child: _kotak(i, t)),
                      ],
                    ],
                  ),
                ),
              ),
              Positioned.fill(
                child: Semantics(
                  label: 'Kode 6 angka',
                  child: TextField(
                    key: const Key('kolom-otp'),
                    controller: widget.kendali,
                    focusNode: _fokus,
                    enabled: widget.aktif,
                    autofocus: widget.fokusAwal,
                    showCursor: false,
                    keyboardType: TextInputType.number,
                    autofillHints: const [AutofillHints.oneTimeCode],
                    inputFormatters: [
                      FilteringTextInputFormatter.digitsOnly,
                      LengthLimitingTextInputFormatter(6),
                    ],
                    style: const TextStyle(color: Colors.transparent),
                    decoration: const InputDecoration(
                      filled: false,
                      border: InputBorder.none,
                      enabledBorder: InputBorder.none,
                      focusedBorder: InputBorder.none,
                      disabledBorder: InputBorder.none,
                    ),
                    onChanged: widget.onUbah,
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _kotak(int i, TextTheme t) {
    final isi = widget.kendali.text;
    final terisi = i < isi.length;
    final giliran = _fokus.hasFocus && i == isi.length.clamp(0, 5);
    return AnimatedContainer(
      duration: const Duration(milliseconds: 150),
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: widget.galat
            ? Warna.errorSoft
            : terisi
            ? Warna.container2
            : Warna.kartu,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          width: 2,
          color: widget.galat
              ? Warna.error
              : giliran
              ? Warna.primary
              : Warna.container4,
        ),
      ),
      child: Text(terisi ? isi[i] : '', style: t.headlineSmall),
    );
  }
}
