import 'package:flutter/material.dart';

import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/bendera.dart';
import '../../../core/widgets/samudra.dart';
import '../domain/beasiswa.dart';

/// Negara tujuan di Jelajah: baris geser berisi negara terbanyak, atau kepala negara bila satu negara sudah dipilih.
class NegaraTujuanStrip extends StatelessWidget {
  const NegaraTujuanStrip({
    super.key,
    required this.daftar,
    required this.terpilih,
    required this.terdekat,
    required this.onPilih,
  });

  final List<NegaraTujuan> daftar;
  final String? terpilih;

  /// Tenggat paling dekat di negara terpilih, bila diketahui.
  final DateTime? terdekat;
  final ValueChanged<String?> onPilih;

  Future<void> _semua(BuildContext context) async {
    final n = await pilihNegaraLembar(context, daftar);
    if (n != null) onPilih(n);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final pilih = terpilih;
    if (pilih != null) {
      final jumlah = daftar.where((x) => x.nama == pilih).firstOrNull?.jumlah;
      final sisa = terdekat == null ? null : sisaHari(terdekat!);
      final info = [
        if (jumlah != null) '$jumlah beasiswa',
        if (sisa != null && sisa >= 0)
          sisa == 0 ? 'terdekat hari ini' : 'terdekat $sisa hari lagi',
      ].join(', ');
      return BarisKartu(
        depan: Bendera(pilih, lebar: 44),
        judul: pilih,
        keterangan: info.isEmpty ? null : info,
        onTap: () => _semua(context),
        ekor: IconButton(
          tooltip: 'Tampilkan semua negara',
          onPressed: () => onPilih(null),
          icon: const Icon(Icons.close_rounded),
        ),
      );
    }
    final total = daftar.fold(0, (a, x) => a + x.jumlah);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          children: [
            Expanded(child: Text('Negara tujuan', style: t.titleMedium)),
            TextButton(
              onPressed: () => _semua(context),
              child: Text('Lihat ${daftar.length} negara'),
            ),
          ],
        ),
        SizedBox(
          height: 104,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            itemCount: daftar.length + 1,
            separatorBuilder: (_, _) => const SizedBox(width: 10),
            itemBuilder: (_, i) => i == 0
                ? _Ubin(nama: null, jumlah: total, aktif: true, onTap: () {})
                : _Ubin(
                    nama: daftar[i - 1].nama,
                    jumlah: daftar[i - 1].jumlah,
                    aktif: false,
                    onTap: () => onPilih(daftar[i - 1].nama),
                  ),
          ),
        ),
      ],
    );
  }
}

class _Ubin extends StatelessWidget {
  const _Ubin({
    required this.nama,
    required this.jumlah,
    required this.aktif,
    required this.onTap,
  });

  final String? nama;
  final int jumlah;
  final bool aktif;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Semantics(
      button: true,
      selected: aktif,
      label: '${nama ?? 'Semua negara'}, $jumlah beasiswa',
      excludeSemantics: true,
      child: Material(
        color: aktif ? Warna.container4 : Warna.kartu,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: onTap,
          child: SizedBox(
            width: 92,
            child: Padding(
              padding: const EdgeInsets.all(8),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Bendera(nama, lebar: 36),
                  const SizedBox(height: 6),
                  Text(
                    nama ?? 'Semua',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: t.bodySmall?.copyWith(
                      color: Warna.ink,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Text('$jumlah', style: t.bodySmall),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Lembar "Pilih negara" dengan pencarian. Mengembalikan nama negara, atau null bila ditutup.
Future<String?> pilihNegaraLembar(
  BuildContext context,
  List<NegaraTujuan> daftar,
) => showModalBottomSheet<String>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (_) => _LembarNegara(daftar),
);

class _LembarNegara extends StatefulWidget {
  const _LembarNegara(this.daftar);

  final List<NegaraTujuan> daftar;

  @override
  State<_LembarNegara> createState() => _LembarNegaraState();
}

class _LembarNegaraState extends State<_LembarNegara> {
  var _q = '';

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final hasil = [
      for (final n in widget.daftar)
        if (n.nama.toLowerCase().contains(_q.trim().toLowerCase())) n,
    ];
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.viewInsetsOf(context).bottom),
      child: FractionallySizedBox(
        heightFactor: 0.8,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text('Pilih negara', style: t.titleLarge),
                  const SizedBox(height: 12),
                  KotakCari(
                    petunjuk: 'Cari negara',
                    onUbah: (v) => setState(() => _q = v),
                  ),
                ],
              ),
            ),
            Expanded(
              child: hasil.isEmpty
                  ? Padding(
                      padding: const EdgeInsets.all(20),
                      child: Text(
                        'Belum ada beasiswa terbit untuk "$_q".',
                        style: t.bodyMedium,
                      ),
                    )
                  : ListView.builder(
                      itemCount: hasil.length,
                      itemBuilder: (_, i) => ListTile(
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 20,
                        ),
                        leading: Bendera(hasil[i].nama, lebar: 36),
                        title: Text(hasil[i].nama, style: t.titleSmall),
                        trailing: Text(
                          '${hasil[i].jumlah} beasiswa',
                          style: t.bodySmall,
                        ),
                        onTap: () => Navigator.pop(context, hasil[i].nama),
                      ),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}
