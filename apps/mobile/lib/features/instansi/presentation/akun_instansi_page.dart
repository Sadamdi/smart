import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../auth/domain/pengguna.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../profil/presentation/foto_profil.dart';
import '../../profil/presentation/isian_profil.dart';
import '../../profil/presentation/menu_akun.dart';
import '../../profil/presentation/profil_controller.dart';

/// Akun admin instansi: tanpa data akademik, karena rekomendasi tidak disusun untuk peran ini.
class AkunInstansiPage extends StatelessWidget {
  const AkunInstansiPage({super.key});

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    if (p == null) return const Scaffold(body: SizedBox.shrink());
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const SmartAppBar(judul: 'Akun'),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
        children: [
          Container(
            padding: const EdgeInsets.all(16),
            decoration: hiasanKartuProfil(),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                KepalaAkun(p),
                const SizedBox(height: 14),
                Text(
                  'Admin instansi. Akun ini mengelola data dosen, jadi tidak memerlukan profil akademik.',
                  style: t.bodySmall,
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          BarisKartu(
            ikon: Icons.edit_outlined,
            judul: 'Ubah nama',
            onTap: () => _ubahNama(context, p),
          ),
          const MenuAkun(instansi: true),
        ],
      ),
    );
  });

  Future<void> _ubahNama(BuildContext context, Pengguna p) async {
    final pesan = ScaffoldMessenger.of(context);
    final nama = await showDialog<String>(
      context: context,
      builder: (_) => _DialogNama(p.nama),
    );
    if (nama == null || nama == p.nama) return;
    final c = Get.find<ProfilController>();
    final ok = await c.simpan(ProfilMasukan(nama: nama));
    pesan.showSnackBar(
      SnackBar(
        content: Text(ok ? 'Nama disimpan.' : c.galat.value ?? 'Gagal.'),
      ),
    );
  }
}

class _DialogNama extends StatefulWidget {
  const _DialogNama(this.awal);

  final String awal;

  @override
  State<_DialogNama> createState() => _DialogNamaState();
}

class _DialogNamaState extends State<_DialogNama> {
  late final _nama = TextEditingController(text: widget.awal);

  @override
  void dispose() {
    _nama.dispose();
    super.dispose();
  }

  void _simpan() {
    final v = _nama.text.trim();
    if (v.isNotEmpty) Navigator.of(context).pop(v);
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Ubah nama'),
    content: TextField(
      controller: _nama,
      autofocus: true,
      maxLength: 120,
      textInputAction: TextInputAction.done,
      onSubmitted: (_) => _simpan(),
      decoration: const InputDecoration(labelText: 'Nama lengkap'),
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.of(context).pop(),
        child: const Text('Batal'),
      ),
      ValueListenableBuilder(
        valueListenable: _nama,
        builder: (_, v, _) => FilledButton(
          onPressed: v.text.trim().isEmpty ? null : _simpan,
          child: const Text('Simpan'),
        ),
      ),
    ],
  );
}
