import 'package:flutter/material.dart';

import '../theme/app_theme.dart';

/// Kartu pintasan ke halaman lain: ikon, judul, keterangan singkat, dan panah.
class Pintasan extends StatelessWidget {
  const Pintasan({
    super.key,
    required this.ikon,
    required this.judul,
    required this.keterangan,
    required this.onTap,
  });

  final IconData ikon;
  final String judul;
  final String keterangan;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Material(
      color: Warna.kartu,
      borderRadius: BorderRadius.circular(Jari.kartu),
      child: InkWell(
        borderRadius: BorderRadius.circular(Jari.kartu),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              CircleAvatar(
                radius: 22,
                backgroundColor: Warna.container2,
                child: Icon(ikon, color: Warna.primary),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(judul, style: t.titleSmall),
                    Text(keterangan, style: t.bodySmall),
                  ],
                ),
              ),
              Icon(Icons.chevron_right_rounded, color: Warna.muted),
            ],
          ),
        ),
      ),
    );
  }
}
