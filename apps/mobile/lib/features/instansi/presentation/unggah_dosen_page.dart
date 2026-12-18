import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../data/instansi_repository.dart';
import '../domain/instansi.dart';
import 'dosen_instansi_page.dart';
import 'instansi_controller.dart';
import 'komponen_instansi.dart';

typedef BerkasTabel = ({String nama, Uint8List isi});

/// Membuka pemilih berkas sistem untuk CSV atau XLSX. Bisa diganti saat pengujian.
Future<BerkasTabel?> pilihBerkasTabel() async {
  final hasil = await FilePicker.pickFiles(
    type: FileType.custom,
    allowedExtensions: ekstensiTabel,
  );
  final b = hasil.isEmpty ? null : hasil.first;
  if (b?.path == null) return null;
  return (nama: b!.name, isi: await File(b.path!).readAsBytes());
}

/// Unggah massal data dosen dalam dua langkah: periksa (pratinjau) lalu simpan.
class UnggahDosenPage extends StatefulWidget {
  const UnggahDosenPage({super.key, this.pilihBerkas = pilihBerkasTabel});

  final Future<BerkasTabel?> Function() pilihBerkas;

  @override
  State<UnggahDosenPage> createState() => _UnggahDosenPageState();
}

class _UnggahDosenPageState extends State<UnggahDosenPage> {
  final _repo = Get.find<InstansiRepository>();
  BerkasTabel? _berkas;
  HasilUnggah? _hasil;
  String? _galat;
  bool _sibuk = false;

  Future<void> _pilih() async {
    final b = await widget.pilihBerkas();
    if (b == null || !mounted) return;
    final salah = periksaBerkasTabel(b.nama, b.isi.length);
    setState(() {
      _berkas = salah == null ? b : null;
      _hasil = null;
      _galat = salah;
    });
    if (salah == null) await _kirim(simpan: false);
  }

  Future<void> _kirim({required bool simpan}) async {
    final b = _berkas;
    if (b == null) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      final h = await _repo.unggah(b.nama, b.isi, simpan: simpan);
      if (!mounted) return;
      setState(() => _hasil = h);
      if (h.disimpan) {
        Get.find<InstansiController>().ringkasan.muat();
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              '${h.baru} data baru dan ${h.diperbarui} data diperbarui tersimpan.',
            ),
          ),
        );
      }
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  Future<void> _simpanTemplat() async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      final uri = await FilePicker.saveFile(
        fileName: 'templat-data-dosen.csv',
        bytes: Uint8List.fromList(utf8.encode('\ufeff$templatCsv')),
        mimeType: 'text/csv',
      );
      if (uri != null) {
        pesan.showSnackBar(const SnackBar(content: Text('Templat disimpan.')));
      }
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final h = _hasil;
    return Scaffold(
      appBar: AppBar(
        leadingWidth: 56,
        leading: Padding(
          padding: const EdgeInsets.only(left: 12),
          child: TombolBulat.kembali(context),
        ),
        title: Text('Unggah data dosen', style: t.titleMedium),
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          KartuInstansi(
            anak: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Cara mengunggah', style: t.titleSmall),
                const SizedBox(height: 8),
                for (final (i, s) in const [
                  'Isi templat CSV atau berkas XLSX dengan satu dosen per baris. Kolom wajib: nama dan NIDN atau NUPTK.',
                  'Pilih berkas. Kami memeriksa setiap baris dulu tanpa menyimpan apa pun.',
                  'Bila semua baris sah, tekan Simpan. NIDN atau NUPTK yang sudah ada akan diperbarui.',
                ].indexed)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 6),
                    child: Text('${i + 1}. $s', style: t.bodyMedium),
                  ),
                const SizedBox(height: 4),
                Text(
                  'Ukuran maksimal 2 MB. Data hanya dapat dilihat oleh admin instansi Anda.',
                  style: t.bodySmall?.copyWith(color: Warna.muted),
                ),
                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    FilledButton.icon(
                      onPressed: _sibuk ? null : _pilih,
                      icon: const Icon(Icons.upload_file_rounded),
                      label: Text(
                        _berkas == null ? 'Pilih berkas' : 'Pilih berkas lain',
                      ),
                    ),
                    OutlinedButton.icon(
                      onPressed: _simpanTemplat,
                      icon: const Icon(Icons.download_rounded),
                      label: const Text('Simpan templat CSV'),
                    ),
                  ],
                ),
              ],
            ),
          ),
          if (_sibuk) ...[
            const SizedBox(height: 16),
            const Center(child: CircularProgressIndicator()),
          ],
          if (_galat != null) ...[
            const SizedBox(height: 12),
            Text(
              _galat!,
              key: const Key('galat-unggah'),
              style: TextStyle(color: Warna.error),
            ),
          ],
          if (h != null && !_sibuk) ...[
            const SizedBox(height: 16),
            _Hasil(hasil: h),
            const SizedBox(height: 12),
            if (h.disimpan)
              FilledButton(
                onPressed: () => context.pushReplacement('/instansi/dosen'),
                child: const Text('Lihat data dosen'),
              )
            else if (h.bisaDisimpan)
              FilledButton(
                onPressed: () => _kirim(simpan: true),
                child: Text('Simpan ${h.barisSah} data'),
              )
            else
              Text(
                h.barisSah == 0 && h.galat.isEmpty
                    ? 'Berkas tidak berisi baris data.'
                    : 'Perbaiki baris yang bermasalah lalu pilih berkas lagi. Tidak ada data yang disimpan selama masih ada baris bermasalah.',
                style: t.bodyMedium,
              ),
          ],
        ],
      ),
    );
  }
}

class _Hasil extends StatelessWidget {
  const _Hasil({required this.hasil});

  final HasilUnggah hasil;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final h = hasil;
    final kelompok = galatPerBaris(h.galat);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        KartuInstansi(
          anak: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                h.disimpan ? 'Tersimpan' : 'Hasil pemeriksaan',
                style: t.titleSmall,
              ),
              const SizedBox(height: 2),
              Text(h.namaBerkas, style: t.bodySmall),
              const SizedBox(height: 10),
              Text(
                '${h.barisSah} dari ${h.totalBaris} baris sah. ${h.baru} baru, ${h.diperbarui} memperbarui data lama.',
                style: t.bodyMedium,
              ),
              for (final p in h.peringatan) ...[
                const SizedBox(height: 6),
                Text(p, style: t.bodySmall?.copyWith(color: Warna.muted)),
              ],
            ],
          ),
        ),
        if (kelompok.isNotEmpty) ...[
          const SizedBox(height: 12),
          KartuInstansi(
            anak: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${kelompok.length} baris perlu diperbaiki',
                  style: t.titleSmall?.copyWith(color: Warna.error),
                ),
                const SizedBox(height: 8),
                for (final g in kelompok.take(30))
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Text(
                      'Baris ${g.baris}: ${g.pesan.join('; ')}',
                      style: t.bodyMedium,
                    ),
                  ),
                if (kelompok.length > 30)
                  Text(
                    'Dan ${kelompok.length - 30} baris lain.',
                    style: t.bodySmall,
                  ),
              ],
            ),
          ),
        ],
        if (h.pratinjau.isNotEmpty && !h.disimpan) ...[
          const SizedBox(height: 12),
          Text('Pratinjau', style: t.titleSmall),
          const SizedBox(height: 8),
          for (final d in h.pratinjau.take(5))
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: KartuDosenInstansi(dosen: d),
            ),
        ],
      ],
    );
  }
}
