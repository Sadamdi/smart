import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';

/// Layar sambutan sebelum masuk: maskot, janji produk, lalu Mulai (daftar) atau masuk.
class MulaiPage extends StatelessWidget {
  const MulaiPage({super.key});

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final gelap = Theme.of(context).brightness == Brightness.dark;
    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, c) => SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 24, 24, 16),
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: c.maxHeight - 40),
              child: Column(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(
                    children: [
                      const SizedBox(height: 24),
                      SvgPicture.asset('assets/nyala.svg', height: 180),
                      const SizedBox(height: 8),
                      SvgPicture.asset(
                        'assets/tulisan.svg',
                        height: 40,
                        colorFilter: gelap
                            ? ColorFilter.mode(Warna.navy, BlendMode.srcIn)
                            : null,
                      ),
                      const SizedBox(height: 24),
                      Text(
                        'Beasiswa yang cocok, tenggat yang tidak terlewat',
                        textAlign: TextAlign.center,
                        style: t.headlineSmall,
                      ),
                      const SizedBox(height: 10),
                      Text(
                        'Nyala memantau laman resmi penyelenggara dan menjelaskan kenapa sebuah beasiswa sesuai untukmu.',
                        textAlign: TextAlign.center,
                        style: t.bodyMedium,
                      ),
                    ],
                  ),
                  Column(
                    children: [
                      const SizedBox(height: 32),
                      SizedBox(
                        width: double.infinity,
                        child: FilledButton(
                          onPressed: () => context.go('/daftar'),
                          child: const Text('Mulai'),
                        ),
                      ),
                      const SizedBox(height: 8),
                      SizedBox(
                        width: double.infinity,
                        child: OutlinedButton(
                          onPressed: () => context.go('/masuk'),
                          child: const Text('Saya sudah punya akun'),
                        ),
                      ),
                      const SizedBox(height: 12),
                      Text(
                        'Rekomendasi membantu memilih, bukan jaminan diterima.',
                        textAlign: TextAlign.center,
                        style: t.bodySmall,
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
