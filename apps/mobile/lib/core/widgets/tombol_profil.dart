import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/presentation/auth_controller.dart';
import '../../features/profil/presentation/foto_profil.dart';
import '../theme/app_theme.dart';

/// Foto profil pengguna, selalu paling kanan atas di semua tab, untuk membuka halaman Akun.
class TombolProfil extends StatelessWidget {
  const TombolProfil({super.key});

  @override
  Widget build(BuildContext context) => Tooltip(
    message: 'Profil',
    child: Semantics(
      button: true,
      label: 'Profil',
      excludeSemantics: true,
      child: InkResponse(
        onTap: () => context.go('/profil'),
        radius: 24,
        child: SizedBox.square(
          dimension: 48,
          child: Center(
            child: Container(
              padding: const EdgeInsets.all(2),
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: Warna.emas, width: 2),
              ),
              child: Obx(
                () => AvatarSaya(
                  Get.find<AuthController>().pengguna?.nama ?? 'SMART',
                  ukuran: 34,
                ),
              ),
            ),
          ),
        ),
      ),
    ),
  );
}
