import 'dart:io';
import 'dart:typed_data';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/widgets/samudra.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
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

  Future<void> _simpanTemplat(String bentuk) async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      if (await _repo.simpanTemplat(bentuk)) {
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
      appBar: const KepalaHalaman('Unggah data dosen'),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          _Langkah(
            nomor: 1,
            judul: 'Isi templat',
            anak: [
              Text(
                'Satu baris untuk satu dosen. Hanya nama dan NIDN atau NUPTK yang wajib. Contoh isian dan petunjuk ada di dalam berkasnya.',
                style: t.bodyMedium,
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  OutlinedButton.icon(
                    onPressed: () => _simpanTemplat('xlsx'),
                    icon: const Icon(Icons.download_rounded),
                    label: const Text('Templat Excel'),
                  ),
                  TextButton(
                    onPressed: () => _simpanTemplat('csv'),
                    child: const Text('Templat CSV'),
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 12),
          _Langkah(
            nomor: 2,
            judul: 'Unggah dan periksa',
            anak: [
              Text(
                'Setiap baris diperiksa dulu. Belum ada yang disimpan sampai Anda menekan Simpan.',
                style: t.bodyMedium,
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                onPressed: _sibuk ? null : _pilih,
                icon: const Icon(Icons.upload_file_rounded),
                label: Text(
                  _berkas == null ? 'Pilih berkas' : 'Pilih berkas lain',
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Excel (XLSX) atau CSV, paling besar 2 MB dan 5.000 baris. Data hanya terlihat oleh admin instansi Anda.',
                style: t.bodySmall?.copyWith(color: Warna.muted),
              ),
            ],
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

/// Satu langkah bernomor. Urutannya memang harus diikuti: isi dulu, baru unggah.
class _Langkah extends StatelessWidget {
  const _Langkah({
    required this.nomor,
    required this.judul,
    required this.anak,
  });

  final int nomor;
  final String judul;
  final List<Widget> anak;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return KartuInstansi(
      anak: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 14,
                backgroundColor: Warna.container3,
                child: Text(
                  '$nomor',
                  style: t.labelLarge?.copyWith(color: Warna.primary),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(child: Text(judul, style: t.titleSmall)),
            ],
          ),
          const SizedBox(height: 10),
          ...anak,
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
              child: KartuDosenInstansi(dosen: d, pratinjau: true),
            ),
        ],
      ],
    );
  }
}
