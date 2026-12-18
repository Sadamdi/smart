import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

/// Satu pilihan pada [TabSegmen].
class PilihanSegmen<T> {
  const PilihanSegmen(this.nilai, this.label, {this.jumlah});

  final T nilai;
  final String label;
  final int? jumlah;
}

/// Tab bersegmen untuk dua sampai empat pilihan yang saling meniadakan,
/// misalnya urutan rekomendasi. Setiap segmen setinggi 44 agar mudah diketuk.
class TabSegmen<T> extends StatelessWidget {
  const TabSegmen({
    super.key,
    required this.label,
    required this.nilai,
    required this.pilihan,
    required this.onPilih,
  });

  /// Label grup untuk pembaca layar.
  final String label;
  final T nilai;
  final List<PilihanSegmen<T>> pilihan;
  final ValueChanged<T> onPilih;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Semantics(
      label: label,
      container: true,
      child: Container(
        padding: const EdgeInsets.all(4),
        decoration: BoxDecoration(
          color: Warna.container2,
          borderRadius: BorderRadius.circular(Jari.kartuDalam),
        ),
        child: Row(
          children: [
            for (final p in pilihan)
              Expanded(
                child: Semantics(
                  button: true,
                  selected: p.nilai == nilai,
                  child: InkWell(
                    borderRadius: BorderRadius.circular(Jari.kontrol),
                    onTap: () => onPilih(p.nilai),
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 150),
                      constraints: const BoxConstraints(minHeight: 44),
                      alignment: Alignment.center,
                      padding: const EdgeInsets.symmetric(horizontal: 8),
                      decoration: BoxDecoration(
                        color: p.nilai == nilai ? Warna.kartu : null,
                        borderRadius: BorderRadius.circular(Jari.kontrol),
                        boxShadow: p.nilai == nilai ? bayanganKartu : null,
                      ),
                      child: Text(
                        p.jumlah == null ? p.label : '${p.label} (${p.jumlah})',
                        textAlign: TextAlign.center,
                        maxLines: 2,
                        style: t.labelLarge?.copyWith(
                          fontSize: 13,
                          color: p.nilai == nilai ? Warna.primary : Warna.ink,
                          fontWeight: p.nilai == nilai
                              ? FontWeight.w700
                              : FontWeight.w500,
                        ),
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
