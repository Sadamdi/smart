import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';

/// Panduan sekali tampil untuk tumpukan kartu. Dapat dibuka lagi dari "Cara pakai".
Future<void> tampilkanPanduanKartu(BuildContext context) => showDialog<void>(
  context: context,
  barrierDismissible: false,
  builder: (_) => const PanduanKartu(),
);

class PanduanKartu extends StatefulWidget {
  const PanduanKartu({super.key});

  @override
  State<PanduanKartu> createState() => _PanduanKartuState();
}

class _PanduanKartuState extends State<PanduanKartu>
    with SingleTickerProviderStateMixin {
  late final _gerak = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1300),
  );
  var _langkah = 0;

  static const _isi = [
    (
      judul: 'Geser ke kanan untuk menyimpan',
      teks: 'Kartu di belakangnya langsung naik. Yang disimpan masuk ke Tersimpan dan tenggatnya masuk Kalender.',
    ),
    (
      judul: 'Geser ke kiri untuk melewati',
      teks: 'Yang dilewati tidak hilang. Kamu bisa memunculkannya lagi di akhir tumpukan.',
    ),
    (
      judul: 'Lebih suka membaca daftar?',
      teks: 'Tekan Daftar di bagian atas untuk membandingkan banyak beasiswa sekaligus. Pilihanmu diingat.',
    ),
  ];

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _putar();
  }

  /// Contoh gerak diputar dua kali lalu diam, bukan berulang terus.
  Future<void> _putar() async {
    if (MediaQuery.of(context).disableAnimations) {
      _gerak.value = 0.6;
      return;
    }
    final l = _langkah;
    try {
      for (var i = 0; i < 2 && mounted && l == _langkah; i++) {
        await _gerak.forward(from: 0).orCancel;
      }
      if (mounted && l == _langkah) _gerak.value = 0.6;
    } on TickerCanceled {
      // Panduan ditutup atau berganti langkah.
    }
  }

  @override
  void dispose() {
    _gerak.dispose();
    super.dispose();
  }

  void _lanjut() {
    if (_langkah == _isi.length - 1) {
      Navigator.pop(context);
      return;
    }
    setState(() => _langkah++);
    _putar();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final s = _isi[_langkah];
    return Dialog(
      insetPadding: const EdgeInsets.symmetric(horizontal: 24),
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SizedBox(
              height: 170,
              child: _langkah < 2
                  ? AnimatedBuilder(
                      animation: _gerak,
                      builder: (_, _) => _ContohGeser(
                        maju: Curves.easeInOutCubic.transform(
                          (_gerak.value / 0.8).clamp(0, 1),
                        ),
                        kanan: _langkah == 0,
                      ),
                    )
                  : const _ContohTampilan(),
            ),
            const SizedBox(height: 16),
            Text(s.judul, style: t.titleLarge),
            const SizedBox(height: 6),
            Text(s.teks, style: t.bodyMedium),
            const SizedBox(height: 16),
            Wrap(
              alignment: WrapAlignment.end,
              crossAxisAlignment: WrapCrossAlignment.center,
              spacing: 6,
              runSpacing: 4,
              children: [
                Text('${_langkah + 1} dari ${_isi.length}', style: t.bodySmall),
                if (_langkah < _isi.length - 1)
                  TextButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Lewati panduan'),
                  ),
                FilledButton(
                  style: FilledButton.styleFrom(
                    minimumSize: const Size(88, 48),
                  ),
                  onPressed: _lanjut,
                  child: Text(_langkah < _isi.length - 1 ? 'Lanjut' : 'Mulai'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class _ContohGeser extends StatelessWidget {
  const _ContohGeser({required this.maju, required this.kanan});

  final double maju;
  final bool kanan;

  @override
  Widget build(BuildContext context) {
    final arah = kanan ? 1.0 : -1.0;
    final warna = kanan ? Warna.sukses : Warna.muted;
    Widget lapis(double lebar, double atas, Color c) => Positioned(
      top: atas,
      child: Container(
        width: lebar,
        height: 118,
        decoration: BoxDecoration(
          color: c,
          borderRadius: BorderRadius.circular(16),
        ),
      ),
    );
    return ExcludeSemantics(
      child: Stack(
        alignment: Alignment.topCenter,
        children: [
          lapis(120, 6, Warna.container4),
          lapis(140, 18, Warna.primary),
          Positioned(
            top: 30,
            child: Transform.translate(
              offset: Offset(arah * 70 * maju, 0),
              child: Transform.rotate(
                angle: arah * 0.12 * maju,
                child: Container(
                  width: 160,
                  height: 122,
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    color: Warna.kartu,
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(color: Warna.outline),
                  ),
                  child: Opacity(
                    opacity: maju.clamp(0.0, 1.0),
                    child: Text(
                      kanan ? 'Simpan' : 'Lewati',
                      style: Theme.of(context).textTheme.titleMedium
                          ?.copyWith(color: warna),
                    ),
                  ),
                ),
              ),
            ),
          ),
          Positioned(
            top: 112,
            child: Transform.translate(
              offset: Offset(arah * 90 * maju, 0),
              child: Icon(Icons.touch_app_rounded, size: 44, color: Warna.navy),
            ),
          ),
        ],
      ),
    );
  }
}

class _ContohTampilan extends StatelessWidget {
  const _ContohTampilan();

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    Widget sisi(IconData i, String teks, bool aktif) => Expanded(
      child: Container(
        height: 48,
        decoration: BoxDecoration(
          color: aktif ? Warna.kartu : null,
          borderRadius: BorderRadius.circular(12),
          border: aktif ? Border.all(color: Warna.primary, width: 2) : null,
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(i, size: 18, color: aktif ? Warna.primary : Warna.muted),
            const SizedBox(width: 8),
            Text(teks, style: t.titleSmall),
          ],
        ),
      ),
    );
    return ExcludeSemantics(
      child: Center(
        child: Container(
          padding: const EdgeInsets.all(4),
          decoration: BoxDecoration(
            color: Warna.container2,
            borderRadius: BorderRadius.circular(16),
          ),
          child: Row(
            children: [
              sisi(Icons.style_outlined, 'Kartu', false),
              sisi(Icons.view_agenda_outlined, 'Daftar', true),
            ],
          ),
        ),
      ),
    );
  }
}
