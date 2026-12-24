import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../dosen/domain/profil_dosen.dart' show angkaIsian;
import '../domain/dokumen.dart';
import '../domain/hasil_baca.dart';
import 'dokumen_controller.dart';

/// Membetulkan hasil baca, atau mengisinya sendiri bila berkas tidak terbaca. Mengembalikan true bila tersimpan.
class KoreksiPage extends StatefulWidget {
  const KoreksiPage({super.key, required this.dokumen, required this.dosen});

  final Dokumen dokumen;
  final bool dosen;

  @override
  State<KoreksiPage> createState() => _KoreksiPageState();
}

class _KoreksiPageState extends State<KoreksiPage> {
  final _kunci = GlobalKey<FormState>();
  late final _hasil = widget.dokumen.hasilBaca ?? const <String, dynamic>{};
  late final _kolom = kolomKoreksi(dosen: widget.dosen);
  late final _isian = {
    for (final k in _kolom)
      k.kunci: TextEditingController(text: isianKoreksi(_hasil, k.kunci)),
  };
  bool _sibuk = false;
  String? _galat;

  @override
  void dispose() {
    for (final c in _isian.values) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _simpan() async {
    if (_sibuk || !_kunci.currentState!.validate()) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      await Get.find<DokumenController>().koreksi(
        widget.dokumen.id,
        susunHasil(_hasil, {
          for (final e in _isian.entries) e.key: e.value.text,
        }, dosen: widget.dosen),
      );
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (mounted) {
        setState(() {
          _galat = pesanGalat(e);
          _sibuk = false;
        });
      }
    }
  }

  Widget _satu(KolomKoreksi k) {
    final c = _isian[k.kunci]!;
    final pilihan = k.pilihan;
    if (pilihan != null) {
      return DropdownButtonFormField<String?>(
        key: Key('koreksi-${k.kunci}'),
        initialValue: pilihan.contains(c.text) ? c.text : null,
        decoration: InputDecoration(labelText: k.label),
        items: [
          const DropdownMenuItem(child: Text('Belum diisi')),
          for (final p in pilihan) DropdownMenuItem(value: p, child: Text(p)),
        ],
        onChanged: (v) => c.text = v ?? '',
      );
    }
    final angka = k.jenis == JenisIsian.angka;
    return TextFormField(
      key: Key('koreksi-${k.kunci}'),
      controller: c,
      keyboardType: angka
          ? const TextInputType.numberWithOptions(decimal: true)
          : null,
      textInputAction: TextInputAction.next,
      decoration: InputDecoration(labelText: k.label),
      validator: angka
          ? (v) => (v ?? '').trim().isNotEmpty && angkaIsian(v) == null
                ? 'Isi dengan angka, contoh 3,75.'
                : null
          : null,
    );
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: const KepalaHalaman('Periksa hasil baca'),
    body: Form(
      key: _kunci,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
        children: [
          Text(
            'Bandingkan dengan ${widget.dokumen.namaBerkas}. Kolom yang kosong dilewati saat diterapkan ke profil.',
            style: Theme.of(context).textTheme.bodyMedium,
          ),
          const SizedBox(height: 18),
          for (final k in _kolom) ...[_satu(k), const SizedBox(height: 14)],
          if (_galat != null)
            Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Text(_galat!, style: TextStyle(color: Warna.error)),
            ),
          FilledButton(
            onPressed: _sibuk ? null : _simpan,
            child: Text(_sibuk ? 'Menyimpan' : 'Simpan'),
          ),
        ],
      ),
    ),
  );
}
