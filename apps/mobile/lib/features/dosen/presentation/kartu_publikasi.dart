import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../domain/profil_dosen.dart';

/// Ringkasan publikasi dari OpenAlex dengan tombol untuk mengambilnya. Tautan Scopus, Scholar, dan SINTA hanya dibuka.
class KartuPublikasi extends StatefulWidget {
  const KartuPublikasi({super.key, required this.profil, required this.ambil});

  final ProfilDosen profil;
  final Future<void> Function() ambil;

  @override
  State<KartuPublikasi> createState() => _KartuPublikasiState();
}

class _KartuPublikasiState extends State<KartuPublikasi> {
  bool _sibuk = false;
  String? _galat;

  Future<void> _tekan() async {
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      await widget.ambil();
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  void _buka(String url) {
    final u = Uri.tryParse(url);
    if (u != null && Get.isRegistered<PembukaTautan>()) {
      Get.find<PembukaTautan>().buka(u);
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final p = widget.profil;
    final pub = p.publikasi;
    Widget angka(String label, String nilai) => Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 10),
        decoration: BoxDecoration(
          color: Warna.container2,
          borderRadius: BorderRadius.circular(10),
        ),
        child: Column(
          children: [
            Text(label, style: t.bodySmall?.copyWith(color: Warna.muted)),
            Text(nilai, style: t.titleLarge),
          ],
        ),
      ),
    );
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(Jari.kartu),
        boxShadow: bayanganKartu,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Publikasi', style: t.titleMedium),
          const SizedBox(height: 8),
          if (!p.terhubungPublikasi)
            Text(
              'Isi ORCID atau ID OpenAlex di profil akademik agar topik riset dan jumlah karya Anda ikut dipakai untuk rekomendasi.',
              style: t.bodyMedium,
            )
          else if (pub == null)
            Text(
              'Belum ada data. Tekan tombol untuk mengambil ringkasan publikasi dari OpenAlex.',
              style: t.bodyMedium,
            )
          else ...[
            Row(
              children: [
                angka('Karya', '${pub.jumlahKarya}'),
                const SizedBox(width: 8),
                angka('Sitasi', '${pub.jumlahSitasi}'),
                const SizedBox(width: 8),
                angka('Indeks h', pub.hIndex?.toString() ?? '-'),
              ],
            ),
            if (pub.topik.isNotEmpty) ...[
              const SizedBox(height: 12),
              Wrap(
                spacing: 6,
                runSpacing: 6,
                children: [for (final x in pub.topik) Lencana(x)],
              ),
            ],
            if (pub.negaraMitra.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text(
                'Kolaborasi dengan peneliti dari ${pub.negaraMitra.join(', ')} pada ${pub.karyaKolaborasiInternasional} karya.',
                style: t.bodyMedium,
              ),
            ],
            if (pub.karyaTerbaru.isNotEmpty) ...[
              const SizedBox(height: 12),
              Text('Karya terbaru', style: t.titleSmall),
              const SizedBox(height: 4),
              for (final k in pub.karyaTerbaru)
                Padding(
                  padding: const EdgeInsets.only(bottom: 4),
                  child: Text(
                    k.tahun == null ? k.judul : '${k.judul} (${k.tahun})',
                    style: t.bodySmall,
                  ),
                ),
            ],
            if (p.publikasiDiperbarui != null) ...[
              const SizedBox(height: 8),
              Text(
                'Sumber OpenAlex, diperbarui ${_tanggal(p.publikasiDiperbarui!.toLocal())}.',
                style: t.bodySmall?.copyWith(color: Warna.muted),
              ),
            ],
          ],
          if (p.tautanRisetTerisi.isNotEmpty) ...[
            const SizedBox(height: 8),
            Wrap(
              spacing: 4,
              children: [
                for (final x in p.tautanRisetTerisi)
                  TextButton.icon(
                    onPressed: () => _buka(x.url),
                    icon: const Icon(Icons.open_in_new, size: 18),
                    label: Text(x.label),
                  ),
              ],
            ),
          ],
          if (_galat != null) ...[
            const SizedBox(height: 8),
            Text(_galat!, style: t.bodyMedium?.copyWith(color: Warna.error)),
          ],
          if (p.terhubungPublikasi) ...[
            const SizedBox(height: 12),
            OutlinedButton(
              key: const Key('ambil-publikasi'),
              onPressed: _sibuk ? null : _tekan,
              child: Text(
                _sibuk
                    ? 'Mengambil'
                    : pub == null
                    ? 'Ambil data publikasi'
                    : 'Perbarui data',
              ),
            ),
          ],
        ],
      ),
    );
  }
}

String _tanggal(DateTime d) {
  const bulan = [
    'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli',
    'Agustus', 'September', 'Oktober', 'November', 'Desember',
  ];
  final jam = '${d.hour.toString().padLeft(2, '0')}.${d.minute.toString().padLeft(2, '0')}';
  return '${d.day} ${bulan[d.month - 1]} ${d.year} pukul $jam';
}
