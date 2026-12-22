import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/gambar_beasiswa.dart';
import '../../../core/widgets/pita_tenggat.dart';
import '../domain/rekomendasi.dart';

/// Geseran sejauh ini dianggap keputusan.
const _batasGeser = 100.0;

/// Satu beasiswa per kartu: geser kiri untuk melewati, kanan untuk menyimpan, ketuk untuk detail.
class TumpukanKartu extends StatefulWidget {
  const TumpukanKartu({
    super.key,
    required this.daftar,
    required this.tersimpan,
    required this.onSimpan,
    required this.onLewati,
    required this.onBuka,
    required this.onUlang,
  });

  final List<Rekomendasi> daftar;
  final Set<String> tersimpan;
  final Future<bool> Function(String id) onSimpan;
  final Future<bool> Function(String id) onLewati;
  final void Function(String id) onBuka;
  final Future<void> Function() onUlang;

  @override
  State<TumpukanKartu> createState() => _TumpukanKartuState();
}

class _TumpukanKartuState extends State<TumpukanKartu> {
  final _diputus = <String>{};
  var _geser = 0.0;
  var _diseret = false;

  Future<void> _putuskan(String id, {required bool simpan}) async {
    setState(() {
      _diputus.add(id);
      _geser = 0;
    });
    final berhasil = await (simpan ? widget.onSimpan(id) : widget.onLewati(id));
    if (!berhasil && mounted) setState(() => _diputus.remove(id));
  }

  Future<void> _ulang() async {
    await widget.onUlang();
    if (mounted) setState(_diputus.clear);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final antrean = [
      for (final r in widget.daftar)
        if (!_diputus.contains(r.beasiswa.id) &&
            !widget.tersimpan.contains(r.beasiswa.id))
          r,
    ];
    final ulang = TextButton.icon(
      onPressed: _ulang,
      icon: const Icon(Icons.replay_rounded),
      label: const Text('Munculkan lagi yang dilewati'),
    );
    if (antrean.isEmpty) {
      return Column(
        children: [
          const SizedBox(height: 24),
          SvgPicture.asset('assets/nyala-girang.svg', width: 150, height: 150),
          const SizedBox(height: 8),
          Text('Semua kartu sudah dilihat', style: t.titleLarge),
          const SizedBox(height: 4),
          Text('Yang kamu simpan ada di Tersimpan.', style: t.bodyMedium),
          const SizedBox(height: 8),
          ulang,
        ],
      );
    }
    final r = antrean.first;
    final id = r.beasiswa.id;
    final diam = MediaQuery.of(context).disableAnimations || _diseret;
    final kel = r.kelayakan;
    return Column(
      children: [
        GestureDetector(
          onTap: () => widget.onBuka(id),
          onHorizontalDragStart: (_) => setState(() => _diseret = true),
          onHorizontalDragUpdate: (d) => setState(() => _geser += d.delta.dx),
          onHorizontalDragCancel: () => setState(() {
            _diseret = false;
            _geser = 0;
          }),
          onHorizontalDragEnd: (_) {
            final g = _geser;
            setState(() => _diseret = false);
            if (g.abs() > _batasGeser) {
              _putuskan(id, simpan: g > 0);
            } else {
              setState(() => _geser = 0);
            }
          },
          child: AnimatedContainer(
            key: ValueKey(id),
            duration: diam ? Duration.zero : const Duration(milliseconds: 280),
            curve: Curves.easeOutCubic,
            transformAlignment: Alignment.bottomCenter,
            transform: Matrix4.translationValues(_geser, 0, 0)
              ..rotateZ((_geser / 1200).clamp(-0.14, 0.14)),
            width: double.infinity,
            clipBehavior: Clip.antiAlias,
            decoration: BoxDecoration(
              color: Warna.kartu,
              borderRadius: BorderRadius.circular(24),
              border: Border.all(color: Warna.container4),
              boxShadow: bayanganKartu,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Container(
                  height: 104,
                  width: double.infinity,
                  color: Warna.container2,
                  padding: const EdgeInsets.all(8),
                  child: SvgPicture.asset(gambarBeasiswa(r.beasiswa)),
                ),
                Padding(
                  padding: const EdgeInsets.all(18),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(r.beasiswa.nama, style: t.titleLarge),
                      if ((r.beasiswa.penyelenggara ?? '').isNotEmpty)
                        Text(r.beasiswa.penyelenggara!, style: t.bodySmall),
                      const SizedBox(height: 10),
                      Lencana.kategori(r.kategori),
                      if (kel != null) ...[
                        const SizedBox(height: 8),
                        Text(
                          kel.adaSyarat
                              ? 'Syarat terpenuhi ${kel.terpenuhi} dari ${kel.total}'
                              : 'Syarat belum tercatat, cek laman resmi',
                          style: t.bodySmall?.copyWith(
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                      for (final a in r.alasan.take(3)) ...[
                        const SizedBox(height: 6),
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Icon(
                              Icons.check_circle_outline,
                              size: 16,
                              color: Warna.sukses,
                            ),
                            const SizedBox(width: 8),
                            Expanded(child: Text(a, style: t.bodySmall)),
                          ],
                        ),
                      ],
                      for (final c in r.catatanKekurangan.take(2)) ...[
                        const SizedBox(height: 6),
                        Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Icon(
                              Icons.error_outline,
                              size: 16,
                              color: Warna.error,
                            ),
                            const SizedBox(width: 8),
                            Expanded(child: Text(c, style: t.bodySmall)),
                          ],
                        ),
                      ],
                      const SizedBox(height: 12),
                      PitaTenggat(tenggat: r.beasiswa.tenggat),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            Expanded(
              child: OutlinedButton.icon(
                key: const Key('lewati-kartu'),
                onPressed: () => _putuskan(id, simpan: false),
                icon: const Icon(Icons.close_rounded),
                label: const Text('Lewati'),
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: FilledButton.icon(
                key: const Key('simpan-kartu'),
                onPressed: () => _putuskan(id, simpan: true),
                icon: const Icon(Icons.bookmark_add_outlined),
                label: const Text('Simpan'),
              ),
            ),
          ],
        ),
        const SizedBox(height: 4),
        Text('${antrean.length} kartu tersisa', style: t.bodySmall),
        ulang,
      ],
    );
  }
}
