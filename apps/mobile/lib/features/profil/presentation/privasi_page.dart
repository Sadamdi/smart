import 'dart:convert';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api_client.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../auth/domain/verifikasi.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../auth/presentation/lembar_verifikasi.dart';

/// Penjelasan singkat bagaimana data disimpan, beserta unduh data dan hapus akun.
class PrivasiPage extends StatefulWidget {
  const PrivasiPage({super.key});

  @override
  State<PrivasiPage> createState() => _PrivasiPageState();
}

class _PrivasiPageState extends State<PrivasiPage> {
  final _api = Get.find<ApiClient>();
  var _sibuk = false;

  Future<void> _jalankan(Future<String?> Function() aksi) async {
    final pesan = ScaffoldMessenger.of(context);
    setState(() => _sibuk = true);
    try {
      final hasil = await aksi();
      if (hasil != null) pesan.showSnackBar(SnackBar(content: Text(hasil)));
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  Future<String?> _unduh() async {
    final akun = (await _api.get('/me/ekspor')).data;
    final chat = (await _api.get('/chat/ekspor')).data;
    final lokasi = await FilePicker.saveFile(
      dialogTitle: 'Simpan data SMART',
      fileName: 'data-smart.json',
      mimeType: 'application/json',
      bytes: utf8.encode(
        const JsonEncoder.withIndent('  ')
            .convert({'akun': akun, 'percakapan': chat}),
      ),
    );
    return lokasi == null ? null : 'Data tersimpan di ponsel';
  }

  Future<void> _hapus() async {
    final sandi = await showDialog<String>(
      context: context,
      builder: (_) => const _YakinHapusAkun(),
    );
    if (sandi == null || !mounted) return;
    await _jalankan(() async {
      final c = Get.find<AuthController>();
      final selesai = await verifikasiLalu(
        context,
        TujuanVerifikasi.hapusAkun,
        sandi: sandi,
        jalankan: c.hapusAkun,
      );
      if (!selesai) return null;
      await c.akunDihapus();
      return 'Akun dan data sudah dihapus';
    });
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const KepalaHalaman('Privasi dan keamanan'),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
        children: [
          const BarisKartu(
            ikon: Icons.lock_outline_rounded,
            judul: 'Terkunci di server',
            keterangan: 'Profil, percakapan, memori, dokumen, dan foto disimpan terenkripsi. Salinan basis data saja tidak dapat dibaca.',
          ),
          const BarisKartu(
            ikon: Icons.smartphone_rounded,
            judul: 'Terkunci di ponsel ini',
            keterangan: 'Data untuk dipakai tanpa sambungan memakai kunci yang tersimpan di ponsel, dan dihapus saat kamu keluar.',
          ),
          BarisKartu(
            ikon: Icons.psychology_outlined,
            judul: 'Dibaca Asisten seperlunya',
            keterangan: 'Hanya data yang diperlukan untuk menjawab, tanpa nama dan nomor identitas. Atur di Memori Pintar.',
            onTap: () => context.push('/memori'),
          ),
          const SizedBox(height: 14),
          Text('Datamu', style: t.titleMedium),
          const SizedBox(height: 10),
          BarisKartu(
            ikon: Icons.download_rounded,
            judul: 'Unduh semua dataku',
            keterangan: 'Profil dan percakapan dalam satu berkas JSON',
            onTap: _sibuk ? null : () => _jalankan(_unduh),
          ),
          BarisKartu(
            ikon: Icons.delete_outline_rounded,
            warnaIkon: Warna.error,
            latarIkon: Warna.errorSoft,
            judul: 'Hapus akun dan data',
            keterangan: 'Permanen, tidak dapat dikembalikan',
            onTap: _sibuk ? null : _hapus,
          ),
        ],
      ),
    );
  }
}

/// Penghapusan permanen baru dapat ditekan sesudah HAPUS dan kata sandi diketik, sama seperti di web. Mengembalikan kata
/// sandinya untuk meminta kode konfirmasi.
class _YakinHapusAkun extends StatefulWidget {
  const _YakinHapusAkun();

  @override
  State<_YakinHapusAkun> createState() => _YakinHapusAkunState();
}

class _YakinHapusAkunState extends State<_YakinHapusAkun> {
  var _isi = '';
  var _sandi = '';

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      scrollable: true,
      title: const Text('Hapus akun dan data?'),
      content: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Profil, dokumen, percakapan, memori, dan foto dihapus dari server dan ponsel ini. Tidak dapat dikembalikan.',
          ),
          const SizedBox(height: 16),
          TextField(
            key: const Key('ketik-hapus'),
            textCapitalization: TextCapitalization.characters,
            autocorrect: false,
            decoration: const InputDecoration(
              labelText: 'Ketik HAPUS untuk melanjutkan',
            ),
            onChanged: (v) => setState(() => _isi = v.trim()),
          ),
          const SizedBox(height: 12),
          TextField(
            key: const Key('sandi-hapus'),
            obscureText: true,
            autocorrect: false,
            decoration: const InputDecoration(labelText: 'Kata sandi'),
            onChanged: (v) => setState(() => _sandi = v),
          ),
        ],
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Batal'),
        ),
        TextButton(
          style: TextButton.styleFrom(foregroundColor: Warna.error),
          onPressed: _isi == 'HAPUS' && _sandi.isNotEmpty
              ? () => Navigator.pop(context, _sandi)
              : null,
          child: const Text('Hapus akun'),
        ),
      ],
    );
  }
}
