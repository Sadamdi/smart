import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../theme/app_theme.dart';

/// Animasi pembuka: Nyala, kunang-kunang bertoga, naik dari bawah, lalu tulisan smart terbuka dari kiri ke kanan.
/// Hanya visual, tidak menahan sentuhan.
class LayarPembuka extends StatefulWidget {
  const LayarPembuka({super.key, required this.child, this.aktif = true});

  final Widget child;
  final bool aktif;

  /// Seluruh urutan, termasuk memudar di akhir.
  static const totalMs = 3000;

  @override
  State<LayarPembuka> createState() => _LayarPembukaState();
}

class _LayarPembukaState extends State<LayarPembuka>
    with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: LayarPembuka.totalMs),
  );
  bool _selesai = false;

  @override
  void initState() {
    super.initState();
    if (!widget.aktif) {
      _selesai = true;
      return;
    }
    _c.forward().whenComplete(() {
      if (mounted) setState(() => _selesai = true);
    });
  }

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_selesai || MediaQuery.of(context).disableAnimations) {
      return widget.child;
    }
    return Stack(
      fit: StackFit.expand,
      children: [
        widget.child,
        IgnorePointer(
          child: AnimatedBuilder(
            animation: _c,
            builder: (context, _) {
              final ms = _c.value * LayarPembuka.totalMs;
              final pudar = _tahap(ms, 2650, 3000, Curves.easeIn);
              return Opacity(
                opacity: 1 - pudar,
                child: _IsiPembuka(ms: ms),
              );
            },
          ),
        ),
      ],
    );
  }
}

double _tahap(double ms, double dari, double sampai, Curve kurva) =>
    kurva.transform(((ms - dari) / (sampai - dari)).clamp(0.0, 1.0));

class _IsiPembuka extends StatelessWidget {
  const _IsiPembuka({required this.ms});

  final double ms;

  @override
  Widget build(BuildContext context) {
    final naik = _tahap(ms, 0, 700, Curves.easeOutBack);
    final muncul = _tahap(ms, 0, 300, Curves.easeOut);
    final tulis = _tahap(ms, 800, 1800, Curves.easeOutCubic);
    final tag = _tahap(ms, 1800, 2400, Curves.easeOutCubic);
    return ColoredBox(
      color: Warna.surface,
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Opacity(
              opacity: muncul,
              child: Transform.translate(
                offset: Offset(0, 60 * (1 - naik)),
                child: SvgPicture.asset(
                  'assets/nyala.svg',
                  width: 180,
                  height: 180,
                ),
              ),
            ),
            const SizedBox(height: 8),
            ClipRect(
              child: Align(
                alignment: Alignment.centerLeft,
                widthFactor: tulis,
                child: SvgPicture.asset(
                  'assets/tulisan.svg',
                  width: 180,
                  semanticsLabel: 'SMART',
                ),
              ),
            ),
            const SizedBox(height: 6),
            Opacity(
              opacity: tag,
              child: Text(
                'Beasiswa yang tepat untukmu',
                style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  fontSize: 13,
                  color: Warna.muted,
                  decoration: TextDecoration.none,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
