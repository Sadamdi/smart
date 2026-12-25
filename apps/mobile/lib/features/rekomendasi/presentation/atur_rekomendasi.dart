import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/preferensi.dart';
import '../../../core/theme/app_theme.dart';
import 'rekomendasi_controller.dart';

/// Lembar di balik titik tiga Untukmu: wilayah, urutan, tampilan, dan hitung ulang. Pilihan baru berlaku saat Terapkan ditekan.
Future<void> aturRekomendasi(
  BuildContext context, {
  required VoidCallback onHitungUlang,
}) => showModalBottomSheet<void>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (_) => _Atur(onHitungUlang: onHitungUlang),
);

class _Atur extends StatefulWidget {
  const _Atur({required this.onHitungUlang});

  final VoidCallback onHitungUlang;

  @override
  State<_Atur> createState() => _AturState();
}

class _AturState extends State<_Atur> {
  final _c = Get.find<RekomendasiController>();
  late String _wilayah = _c.wilayah.value;
  late String _urut = _c.urut.value;
  final _pref = Get.find<PreferensiLokal>();
  late String _tampilan = _pref.tampilan.value;

  Future<void> _terapkan() async {
    Navigator.pop(context);
    _pref.aturTampilan(_tampilan);
    // Urutan diganti lebih dulu tanpa menunggu, supaya daftar wilayah baru langsung diminta dengan urutan yang benar.
    _c.urut.value = _urut;
    await _c.pilihWilayah(_wilayah);
    await _c.pastikan();
  }

  void _tutupLalu(VoidCallback aksi) {
    Navigator.pop(context);
    aksi();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    Widget judul(String s) => Padding(
      padding: const EdgeInsets.only(top: 16, bottom: 8),
      child: Text(s, style: t.titleSmall?.copyWith(color: Warna.muted)),
    );
    return SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('Atur rekomendasi', style: t.titleLarge),
          judul('Wilayah'),
          _Baris([
            _Opsi(
              Icons.apartment_rounded,
              'Dalam negeri',
              aktif: _wilayah == 'dalam',
              onTap: () => setState(() => _wilayah = 'dalam'),
            ),
            _Opsi(
              Icons.public_rounded,
              'Luar negeri',
              aktif: _wilayah == 'luar',
              onTap: () => setState(() => _wilayah = 'luar'),
            ),
          ]),
          judul('Urutkan'),
          _Baris([
            _Opsi(
              Icons.star_outline_rounded,
              'Paling sesuai',
              aktif: _urut == 'kecocokan',
              onTap: () => setState(() => _urut = 'kecocokan'),
            ),
            _Opsi(
              Icons.schedule_rounded,
              'Tenggat terdekat',
              aktif: _urut == 'tenggat',
              onTap: () => setState(() => _urut = 'tenggat'),
            ),
          ]),
          judul('Tampilan'),
          _Baris([
            _Opsi(
              Icons.style_outlined,
              'Kartu',
              aktif: _tampilan == 'kartu',
              onTap: () => setState(() => _tampilan = 'kartu'),
            ),
            _Opsi(
              Icons.view_agenda_outlined,
              'Daftar',
              aktif: _tampilan == 'daftar',
              onTap: () => setState(() => _tampilan = 'daftar'),
            ),
          ]),
          const SizedBox(height: 12),
          ListTile(
            contentPadding: EdgeInsets.zero,
            leading: Icon(Icons.refresh_rounded, color: Warna.primary),
            title: Text('Hitung ulang rekomendasi', style: t.titleSmall),
            onTap: _c.menghitung.value
                ? null
                : () => _tutupLalu(widget.onHitungUlang),
          ),
          const SizedBox(height: 12),
          FilledButton(onPressed: _terapkan, child: const Text('Terapkan')),
        ],
      ),
    );
  }
}

class _Baris extends StatelessWidget {
  const _Baris(this.opsi);

  final List<Widget> opsi;

  @override
  Widget build(BuildContext context) => IntrinsicHeight(
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final (i, o) in opsi.indexed) ...[
          if (i > 0) const SizedBox(width: 10),
          Expanded(child: o),
        ],
      ],
    ),
  );
}

class _Opsi extends StatelessWidget {
  const _Opsi(
    this.ikon,
    this.label, {
    required this.aktif,
    required this.onTap,
  });

  final IconData ikon;
  final String label;
  final bool aktif;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Semantics(
      button: true,
      selected: aktif,
      child: Material(
        color: aktif ? Warna.container3 : Warna.kartu,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(16),
          side: BorderSide(
            color: aktif ? Warna.primary : Warna.outline,
            width: aktif ? 2 : 1,
          ),
        ),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
            child: Row(
              children: [
                Icon(ikon, size: 20, color: Warna.primary),
                const SizedBox(width: 8),
                Expanded(child: Text(label, style: t.titleSmall)),
                if (aktif)
                  Icon(Icons.check_rounded, size: 18, color: Warna.primary),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
