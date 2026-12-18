import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../domain/instansi.dart';

class KartuInstansi extends StatelessWidget {
  const KartuInstansi({super.key, required this.anak});

  final Widget anak;

  @override
  Widget build(BuildContext context) => Container(
    width: double.infinity,
    padding: const EdgeInsets.all(16),
    decoration: BoxDecoration(
      color: Warna.kartu,
      borderRadius: BorderRadius.circular(Jari.kartu),
      boxShadow: bayanganKartu,
    ),
    child: anak,
  );
}

class PintasanInstansi extends StatelessWidget {
  const PintasanInstansi({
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

/// Sebaran satu kolom data dosen sebagai batang mendatar, lima nilai teratas.
class DaftarJumlah extends StatelessWidget {
  const DaftarJumlah({
    super.key,
    required this.judul,
    required this.data,
    required this.total,
  });

  final String judul;
  final List<JumlahPerNilai> data;
  final int total;

  @override
  Widget build(BuildContext context) {
    if (data.isEmpty) return const SizedBox.shrink();
    final t = Theme.of(context).textTheme;
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: KartuInstansi(
        anak: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(judul, style: t.titleSmall),
            const SizedBox(height: 10),
            for (final x in data.take(5)) ...[
              Row(
                children: [
                  Expanded(child: Text(x.nilai, style: t.bodyMedium)),
                  Text('${x.jumlah}', style: t.labelLarge),
                ],
              ),
              const SizedBox(height: 4),
              BarProgres(nilai: total > 0 ? x.jumlah / total : 0),
              const SizedBox(height: 10),
            ],
          ],
        ),
      ),
    );
  }
}
