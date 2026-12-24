import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../domain/rincian.dart';

/// Isi laman resmi beasiswa, per bagian yang dapat dibuka dan ditutup. Bagian yang kosong tidak ditampilkan.
class RincianResmi extends StatelessWidget {
  const RincianResmi(this.r, {super.key});

  final RincianBeasiswa r;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final kecil = t.bodySmall?.copyWith(color: Warna.muted);
    final dibaca = r.dibacaPada;
    return Theme(
      data: Theme.of(context).copyWith(dividerColor: Colors.transparent),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (r.bahasa != null && r.bahasa != 'id')
            Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Text(
                'Ditampilkan dalam bahasa aslinya agar tidak ada arti yang berubah.',
                style: kecil,
              ),
            ),
          if (r.kuota case final k?) _Teks('Kuota: $k'),
          if (r.manfaat.isNotEmpty)
            _Lipat('Manfaat', r.manfaat.length, [_Daftar(r.manfaat)]),
          if (r.syarat.isNotEmpty)
            _Lipat(
              'Syarat lengkap',
              r.syarat.fold(0, (n, s) => n + s.$2.length),
              [
                for (final (judul, isi) in r.syarat) ...[
                  if (judul.isNotEmpty) _Teks(judul, tebal: true),
                  _Daftar(isi),
                ],
              ],
            ),
          if (r.jadwal.isNotEmpty)
            _Lipat('Jadwal', r.jadwal.length, [
              for (final (waktu, teks) in r.jadwal) ...[
                if (waktu.isNotEmpty && !teks.contains(waktu))
                  _Teks(waktu, tebal: true),
                _Teks(teks),
              ],
            ]),
          if (r.berkas.isNotEmpty)
            _Lipat('Dokumen yang diminta', r.berkas.length, [
              _Daftar(r.berkas),
            ], buka: false),
          if (r.caraDaftar.isNotEmpty)
            _Lipat('Cara mendaftar', r.caraDaftar.length, [
              _Daftar(r.caraDaftar, nomor: true),
            ], buka: false),
          for (final (judul, isi) in r.lainnya)
            _Lipat(judul, 0, [_Daftar(isi)], buka: false),
          if (r.catatan.isNotEmpty)
            _Lipat('Catatan penting', 0, [_Daftar(r.catatan)]),
          if (r.kontak.isNotEmpty)
            _Lipat('Kontak penyelenggara', 0, [
              for (final k in r.kontak) SelectableText(k, style: _gaya(t)),
            ]),
          const SizedBox(height: 8),
          Text(
            '${dibaca == null ? '' : 'Dibaca ${formatTanggal(dibaca)}. '}'
            'Bila ada perbedaan, yang berlaku adalah laman penyelenggara:',
            style: kecil,
          ),
          for (final s in r.sumber)
            if (Uri.tryParse(s) case final u?)
              TextButton.icon(
                style: TextButton.styleFrom(padding: EdgeInsets.zero),
                onPressed: () => Get.find<PembukaTautan>().buka(u),
                icon: const Icon(Icons.open_in_new_rounded, size: 16),
                label: Text(
                  u.host.replaceFirst('www.', ''),
                  overflow: TextOverflow.ellipsis,
                ),
              ),
        ],
      ),
    );
  }
}

TextStyle? _gaya(TextTheme t) =>
    t.bodyMedium?.copyWith(fontSize: 13, height: 1.5);

class _Lipat extends StatelessWidget {
  const _Lipat(this.judul, this.jumlah, this.isi, {this.buka = true});

  final String judul;
  final int jumlah;
  final List<Widget> isi;
  final bool buka;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return ExpansionTile(
      initiallyExpanded: buka,
      tilePadding: EdgeInsets.zero,
      childrenPadding: const EdgeInsets.only(bottom: 12),
      expandedAlignment: Alignment.centerLeft,
      expandedCrossAxisAlignment: CrossAxisAlignment.start,
      title: Text(jumlah > 0 ? '$judul ($jumlah)' : judul, style: t.titleSmall),
      children: isi,
    );
  }
}

class _Teks extends StatelessWidget {
  const _Teks(this.teks, {this.tebal = false});

  final String teks;
  final bool tebal;

  @override
  Widget build(BuildContext context) => Padding(
    padding: EdgeInsets.only(top: tebal ? 6 : 0, bottom: 4),
    child: Text(
      teks,
      style: _gaya(Theme.of(context).textTheme)
          ?.copyWith(fontWeight: tebal ? FontWeight.w700 : null),
    ),
  );
}

class _Daftar extends StatelessWidget {
  const _Daftar(this.isi, {this.nomor = false});

  final List<String> isi;
  final bool nomor;

  @override
  Widget build(BuildContext context) {
    final gaya = _gaya(Theme.of(context).textTheme);
    return Column(
      children: [
        for (final (i, x) in isi.indexed)
          Padding(
            padding: const EdgeInsets.only(bottom: 6),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: nomor ? 26 : 16,
                  child: Text(nomor ? '${i + 1}.' : '•', style: gaya),
                ),
                Expanded(child: Text(x, style: gaya)),
              ],
            ),
          ),
      ],
    );
  }
}
