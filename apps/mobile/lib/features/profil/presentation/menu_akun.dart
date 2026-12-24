import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../auth/presentation/auth_controller.dart';

/// Menu akun di bawah halaman profil (mahasiswa dan dosen): pintasan halaman, Pengaturan, dan tombol Keluar.
class MenuAkun extends StatelessWidget {
  const MenuAkun({super.key, this.dosen = false, this.instansi = false});

  /// Dosen tidak memakai Profil Lanjutan mahasiswa.
  final bool dosen;

  /// Admin instansi tidak punya profil dan dokumen beasiswa.
  final bool instansi;

  @override
  Widget build(BuildContext context) {
    final butir = [
      if (!dosen && !instansi)
        (Icons.badge_outlined, 'Profil Lanjutan', '/profil-lanjutan'),
      (Icons.bookmark_border_rounded, 'Beasiswa Tersimpan', '/tersimpan'),
      if (!instansi) ...[
        (Icons.description_outlined, 'Dokumen Saya', '/dokumen'),
        (Icons.chat_bubble_outline, 'Asisten', '/chat'),
      ],
      (Icons.psychology_outlined, 'Memori Pintar', '/memori'),
      (Icons.lock_outline_rounded, 'Privasi dan keamanan', '/privasi'),
      (Icons.settings_outlined, 'Pengaturan', '/pengaturan'),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final m in butir)
          BarisKartu(ikon: m.$1, judul: m.$2, onTap: () => context.push(m.$3)),
        const SizedBox(height: 16),
        OutlinedButton.icon(
          style: OutlinedButton.styleFrom(
            foregroundColor: Warna.error,
            side: BorderSide(color: Warna.error.withValues(alpha: 0.5)),
          ),
          onPressed: () => Get.find<AuthController>().keluar(),
          icon: const Icon(Icons.logout, size: 18),
          label: const Text('Keluar'),
        ),
      ],
    );
  }
}
