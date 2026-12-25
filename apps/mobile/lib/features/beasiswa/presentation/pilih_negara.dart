import 'package:flutter/material.dart';

import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/bendera.dart';
import '../../../core/widgets/samudra.dart';
import '../domain/beasiswa.dart';

/// Negara atau provinsi tujuan di Jelajah: baris pil berisi yang terbanyak, atau kepala tujuan bila satu sudah dipilih.
class StripTujuan extends StatelessWidget {
  const StripTujuan({
    super.key,
    required this.daftar,
    required this.terpilih,
    required this.terdekat,
    required this.onPilih,
    this.provinsi = false,
  });

  final List<NegaraTujuan> daftar;
  final String? terpilih;

  /// Tenggat paling dekat di tujuan terpilih, bila diketahui.
  final DateTime? terdekat;
  final ValueChanged<String?> onPilih;
  final bool provinsi;

  Future<void> _semua(BuildContext context) async {
    final n = await pilihNegaraLembar(context, daftar, provinsi: provinsi);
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
        depan: provinsi
            ? const UbinIkon(Icons.apartment_rounded)
            : Bendera(pilih, lebar: 44),
        judul: pilih,
        keterangan: info.isEmpty ? null : info,
        onTap: () => _semua(context),
        ekor: IconButton(
          tooltip: provinsi
              ? 'Tampilkan semua provinsi'
              : 'Tampilkan semua negara',
          onPressed: () => onPilih(null),
          icon: const Icon(Icons.close_rounded),
        ),
      );
    }
    return SizedBox(
      height: 46,
      child: ListView.separated(
        scrollDirection: Axis.horizontal,
        clipBehavior: Clip.none,
        itemCount: daftar.length,
        separatorBuilder: (_, _) => const SizedBox(width: 8),
        itemBuilder: (_, i) {
          final n = daftar[i];
          return Semantics(
            button: true,
            label: '${n.nama}, ${n.jumlah} beasiswa',
            excludeSemantics: true,
            child: Material(
              color: Warna.kartu,
              shape: StadiumBorder(
                side: BorderSide(
                  color: Warna.gelap ? Colors.transparent : Warna.container3,
                ),
              ),
              clipBehavior: Clip.antiAlias,
              child: InkWell(
                onTap: () => onPilih(n.nama),
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 14),
                  child: Row(
                    children: [
                      provinsi
                          ? Icon(
                              Icons.apartment_rounded,
                              size: 18,
                              color: Warna.primary,
                            )
                          : Bendera(n.nama, lebar: 26),
                      const SizedBox(width: 8),
                      Text(n.nama, style: t.titleSmall),
                      const SizedBox(width: 6),
                      Text('${n.jumlah}', style: t.bodySmall),
                    ],
                  ),
                ),
              ),
            ),
          );
        },
      ),
    );
  }
}

/// Lembar pilihan negara atau provinsi dengan pencarian. Mengembalikan namanya, atau null bila ditutup.
Future<String?> pilihNegaraLembar(
  BuildContext context,
  List<NegaraTujuan> daftar, {
  bool provinsi = false,
}) => showModalBottomSheet<String>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (_) => _LembarNegara(daftar, provinsi),
);

class _LembarNegara extends StatefulWidget {
  const _LembarNegara(this.daftar, this.provinsi);

  final List<NegaraTujuan> daftar;
  final bool provinsi;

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
                  Text(
                    widget.provinsi ? 'Pilih provinsi' : 'Pilih negara',
                    style: t.titleLarge,
                  ),
                  const SizedBox(height: 12),
                  KotakCari(
                    petunjuk: widget.provinsi ? 'Cari provinsi' : 'Cari negara',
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
                        leading: widget.provinsi
                            ? const UbinIkon(Icons.apartment_rounded)
                            : Bendera(hasil[i].nama, lebar: 36),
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
