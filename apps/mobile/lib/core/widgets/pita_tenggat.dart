import 'package:flutter/material.dart';

import '../format.dart';
import '../theme/app_theme.dart';

/// Nada pita tenggat, sama dengan versi web.
enum NadaTenggat { kosong, lewat, dekat, normal }

/// Dekat bila sisa tujuh hari atau kurang, lewat bila tanggal sudah lewat.
NadaTenggat nadaTenggat(DateTime? tenggat, {DateTime? sekarang}) {
  if (tenggat == null) return NadaTenggat.kosong;
  final s = sisaHari(tenggat, sekarang: sekarang);
  if (s < 0) return NadaTenggat.lewat;
  if (s <= 7) return NadaTenggat.dekat;
  return NadaTenggat.normal;
}

/// Label sisa waktu di sisi kanan pita.
String labelSisaTenggat(DateTime? tenggat, {DateTime? sekarang}) {
  if (tenggat == null) return 'Cek laman resmi';
  final s = sisaHari(tenggat, sekarang: sekarang);
  if (s < 0) return 'Sudah lewat';
  if (s == 0) return 'Hari ini';
  if (s == 1) return 'Besok';
  return '$s hari lagi';
}

/// Pita tenggat: tanggal lengkap di kiri dan sisa waktu di kanan.
/// Merah bila tujuh hari atau kurang, redup bila sudah lewat.
class PitaTenggat extends StatelessWidget {
  const PitaTenggat({super.key, required this.tenggat, this.sekarang});

  final DateTime? tenggat;
  final DateTime? sekarang;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final nada = nadaTenggat(tenggat, sekarang: sekarang);
    final (latar, warna, ikon) = switch (nada) {
      NadaTenggat.kosong => (
        Warna.container1,
        Warna.muted,
        Icons.event_busy_outlined,
      ),
      NadaTenggat.lewat => (
        Warna.container2,
        Warna.muted,
        Icons.event_busy_outlined,
      ),
      NadaTenggat.dekat => (Warna.errorSoft, Warna.error, Icons.alarm),
      NadaTenggat.normal => (
        Warna.container1,
        Warna.navy,
        Icons.event_outlined,
      ),
    };
    final teks = tenggat == null
        ? 'Tenggat belum diumumkan'
        : 'Tenggat ${formatTanggal(tenggat!)}';
    final sisa = labelSisaTenggat(tenggat, sekarang: sekarang);
    return Semantics(
      label: '$teks, $sisa',
      excludeSemantics: true,
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
        decoration: BoxDecoration(
          color: latar,
          borderRadius: BorderRadius.circular(Jari.kartuDalam),
        ),
        child: Row(
          children: [
            Icon(ikon, size: 16, color: warna),
            const SizedBox(width: 6),
            Expanded(
              child: Text(
                teks,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: t.bodySmall?.copyWith(
                  color: warna,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
            const SizedBox(width: 8),
            Text(
              sisa,
              style: t.bodySmall?.copyWith(
                color: warna,
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
