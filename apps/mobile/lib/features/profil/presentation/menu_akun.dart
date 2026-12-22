import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../auth/presentation/auth_controller.dart';

/// Menu akun di bawah halaman profil (mahasiswa dan dosen): pintasan halaman, Pengaturan, dan tombol Keluar.
class MenuAkun extends StatelessWidget {
  const MenuAkun({super.key, this.dosen = false});

  /// Dosen tidak memakai Profil Lanjutan mahasiswa.
  final bool dosen;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final butir = [
      if (!dosen) (Icons.badge_outlined, 'Profil Lanjutan', '/profil-lanjutan'),
      (Icons.bookmark_border_rounded, 'Beasiswa Tersimpan', '/tersimpan'),
      (Icons.description_outlined, 'Dokumen Saya', '/dokumen'),
      (Icons.chat_bubble_outline, 'Asisten', '/chat'),
      (Icons.psychology_outlined, 'Memori Pintar', '/memori'),
      (Icons.settings_outlined, 'Pengaturan', '/pengaturan'),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Material(
          color: Warna.kartu,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(20),
            side: BorderSide(color: Warna.container4),
          ),
          clipBehavior: Clip.antiAlias,
          child: Column(
            children: [
              for (final m in butir)
                ListTile(
                  dense: true,
                  minTileHeight: 48,
                  leading: Container(
                    width: 32,
                    height: 32,
                    decoration: BoxDecoration(
                      color: Warna.container3,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(m.$1, size: 20, color: Warna.primary),
                  ),
                  title: Text(
                    m.$2,
                    style: t.bodyMedium?.copyWith(fontWeight: FontWeight.w500),
                  ),
                  onTap: () => context.push(m.$3),
                ),
            ],
          ),
        ),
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
