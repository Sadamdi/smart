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
            _Lipat('Yang kamu dapat', r.manfaat.length, [_Daftar(r.manfaat)]),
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
              for (final (i, (waktu, teks)) in r.jadwal.indexed)
                _Tahap(
                  waktu: teks.contains(waktu) ? '' : waktu,
                  teks: teks,
                  pertama: i == 0,
                  akhir: i == r.jadwal.length - 1,
                ),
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
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Material(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(20),
        clipBehavior: Clip.antiAlias,
        child: ExpansionTile(
          initiallyExpanded: buka,
          tilePadding: const EdgeInsets.symmetric(horizontal: 16),
          childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 14),
          expandedAlignment: Alignment.centerLeft,
          expandedCrossAxisAlignment: CrossAxisAlignment.start,
          title: Text(
            jumlah > 0 ? '$judul ($jumlah)' : judul,
            style: t.titleSmall,
          ),
          children: isi,
        ),
      ),
    );
  }
}

/// Satu tahap pada garis waktu; tahap pertama ditandai kuning.
class _Tahap extends StatelessWidget {
  const _Tahap({
    required this.waktu,
    required this.teks,
    required this.pertama,
    required this.akhir,
  });

  final String waktu;
  final String teks;
  final bool pertama;
  final bool akhir;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return IntrinsicHeight(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Column(
            children: [
              Container(
                width: 12,
                height: 12,
                margin: const EdgeInsets.only(top: 4),
                decoration: BoxDecoration(
                  color: pertama ? Warna.aksi : null,
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: pertama ? Warna.aksi : Warna.primary,
                    width: 2.5,
                  ),
                ),
              ),
              if (!akhir)
                Expanded(child: Container(width: 2, color: Warna.container4)),
            ],
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Padding(
              padding: EdgeInsets.only(bottom: akhir ? 0 : 14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (waktu.isNotEmpty) Text(waktu, style: t.titleSmall),
                  Text(teks, style: _gaya(t)),
                ],
              ),
            ),
          ),
        ],
      ),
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
                  child: nomor
                      ? Text('${i + 1}.', style: gaya)
                      : Align(
                          alignment: Alignment.topLeft,
                          child: Container(
                            width: 6,
                            height: 6,
                            margin: const EdgeInsets.only(top: 7),
                            decoration: const BoxDecoration(
                              color: Warna.aksi,
                              shape: BoxShape.circle,
                            ),
                          ),
                        ),
                ),
                Expanded(child: Text(x, style: gaya)),
              ],
            ),
          ),
      ],
    );
  }
}
