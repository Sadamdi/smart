import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/widgets/samudra.dart';

import '../../../core/theme/app_theme.dart';
import '../../auth/domain/pengguna.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../profil/presentation/isian_profil.dart';
import '../../profil/presentation/profil_controller.dart';

/// Data diri dosen: nama, kampus, kewarganegaraan, dan domisili. Kolomnya sama dengan profil mahasiswa dan ikut dipakai
/// mesin rekomendasi untuk syarat kewarganegaraan, domisili, dan kampus.
class KartuDataDiri extends StatelessWidget {
  const KartuDataDiri({super.key});

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    if (p == null) return const SizedBox.shrink();
    final negara = (p.negaraDomisili ?? '').isEmpty
        ? negaraAsal
        : p.negaraDomisili!;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        KartuDataProfil(
          judul: 'Data diri',
          baris: [
            ('Nama', p.nama),
            ('Kampus', p.kampus),
            ('Kewarganegaraan', p.kewarganegaraan),
            ('Negara domisili', negara),
            if (negara == negaraAsal) ('Provinsi', p.provinsiDomisili),
            ('Kota', p.kotaDomisili),
          ],
        ),
        const SizedBox(height: 10),
        FilledButton.tonalIcon(
          onPressed: () => Navigator.of(context).push(
            MaterialPageRoute<void>(builder: (_) => UbahDataDiriPage(awal: p)),
          ),
          icon: const Icon(Icons.edit_outlined, size: 18),
          label: const Text('Ubah data diri'),
        ),
      ],
    );
  });
}

class UbahDataDiriPage extends StatefulWidget {
  const UbahDataDiriPage({super.key, required this.awal});

  final Pengguna awal;

  @override
  State<UbahDataDiriPage> createState() => _UbahDataDiriPageState();
}

class _UbahDataDiriPageState extends State<UbahDataDiriPage> {
  final _ctrl = Get.find<ProfilController>();
  final _kunci = GlobalKey<FormState>();
  late final _nama = TextEditingController(text: widget.awal.nama);
  late final _kampus = TextEditingController(text: widget.awal.kampus);
  late final _warga = TextEditingController(text: widget.awal.kewarganegaraan);
  late final _kota = TextEditingController(text: widget.awal.kotaDomisili);
  late String _negara = (widget.awal.negaraDomisili ?? '').isEmpty
      ? negaraAsal
      : widget.awal.negaraDomisili!;
  late String? _provinsi = (widget.awal.provinsiDomisili ?? '').isEmpty
      ? null
      : widget.awal.provinsiDomisili;

  @override
  void initState() {
    super.initState();
    _ctrl.wilayah.pastikan();
    WidgetsBinding.instance.addPostFrameCallback((_) => _ctrl.bersihkanGalat());
  }

  @override
  void dispose() {
    for (final c in [_nama, _kampus, _warga, _kota]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _simpan() async {
    if (!_kunci.currentState!.validate()) return;
    String? teks(TextEditingController c) =>
        c.text.trim().isEmpty ? null : c.text.trim();
    final ok = await _ctrl.simpan(
      ProfilMasukan(
        nama: teks(_nama),
        kampus: teks(_kampus),
        kewarganegaraan: teks(_warga),
        kotaDomisili: teks(_kota),
        negaraDomisili: _negara,
        provinsiDomisili: _negara == negaraAsal ? _provinsi : null,
      ),
    );
    if (!ok || !mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(const SnackBar(content: Text('Data diri disimpan.')));
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const KepalaHalaman('Data diri'),
      body: Form(
        key: _kunci,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
          children: [
            Text(
              'Dipakai memeriksa syarat kewarganegaraan, domisili, dan kampus pada beasiswa. Nama tidak dikirim ke layanan AI.',
              style: t.bodyMedium,
            ),
            const SizedBox(height: 16),
            KolomIsian(
              _nama,
              'Nama lengkap (wajib)',
              key: const Key('nama'),
              validator: (v) =>
                  (v ?? '').trim().isEmpty ? 'Nama tidak boleh kosong.' : null,
            ),
            KolomIsian(_kampus, 'Kampus', key: const Key('kampus')),
            KolomIsian(
              _warga,
              'Kewarganegaraan *',
              key: const Key('kewarganegaraan'),
              hint: 'Indonesia',
            ),
            IsianDomisili(
              negara: _negara,
              provinsi: _provinsi,
              kota: _kota,
              onUbah: (negara, provinsi) => setState(() {
                _negara = negara;
                _provinsi = provinsi;
              }),
            ),
            Obx(
              () => Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (_ctrl.galat.value != null)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: Text(
                        _ctrl.galat.value!,
                        style: TextStyle(color: Warna.error),
                      ),
                    ),
                  FilledButton(
                    onPressed: _ctrl.mengirim.value ? null : _simpan,
                    child: Text(
                      _ctrl.mengirim.value ? 'Menyimpan' : 'Simpan data diri',
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
