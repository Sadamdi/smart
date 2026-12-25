import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../theme/app_theme.dart';
import '../../features/notifikasi/presentation/notifikasi_controller.dart';
import 'logo_smart.dart';
import 'tombol_bulat.dart';

/// Kepala halaman tab: logo SMART dan lonceng notifikasi dalam lingkaran.
class SmartAppBar extends StatefulWidget implements PreferredSizeWidget {
  const SmartAppBar({
    super.key,
    this.judul,
    this.setelahJudul,
    this.profil = true,
  });

  /// Judul layar tab; null menampilkan logo.
  final String? judul;

  /// Tombol tepat di kanan judul, misalnya titik tiga.
  final Widget? setelahJudul;
  final bool profil;

  @override
  Size get preferredSize => const Size.fromHeight(64);

  @override
  State<SmartAppBar> createState() => _SmartAppBarState();
}

class _SmartAppBarState extends State<SmartAppBar> {
  @override
  void initState() {
    super.initState();
    // Lencana notifikasi dimuat sekali saat kepala halaman pertama tampil.
    Get.find<NotifikasiController>().daftar.pastikan();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Obx(() => _bangun(context, t));
  }

  Widget _bangun(BuildContext context, TextTheme t) {
    final belumDibaca = Get.find<NotifikasiController>().belumDibaca;
    return AppBar(
      toolbarHeight: 64,
      titleSpacing: 16,
      title: widget.judul != null
          ? Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Flexible(
                  child: Text(
                    widget.judul!,
                    style: t.titleLarge?.copyWith(fontSize: 22),
                  ),
                ),
                ?widget.setelahJudul,
              ],
            )
          : Row(
              children: [
                const LogoSmart(ukuran: 32),
                const SizedBox(width: 10),
                SvgPicture.asset(
                  Warna.gelap
                      ? 'assets/tulisan-putih.svg'
                      : 'assets/tulisan.svg',
                  height: 24,
                  semanticsLabel: 'SMART',
                ),
              ],
            ),
      actions: [
        if (widget.profil) ...[
          TombolBulat(
            ikon: Icons.person_outline,
            tooltip: 'Profil',
            onTap: () => context.go('/profil'),
          ),
          const SizedBox(width: 8),
        ],
        Padding(
          padding: const EdgeInsets.only(right: 12),
          child: TombolBulat(
            ikon: Icons.notifications_none,
            tooltip: 'Notifikasi',
            onTap: () => context.push('/notifikasi'),
            lencana: belumDibaca,
          ),
        ),
      ],
    );
  }
}
