import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/widgets/samudra.dart';
import '../../auth/presentation/auth_controller.dart';
import 'isi_beranda.dart';

/// Beranda mahasiswa atau umum. Admin sistem melihat isi yang sama dengan pintu ke panelnya di paling atas.
class BerandaPage extends StatelessWidget {
  const BerandaPage({super.key});

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    return IsiBeranda(
      nama: p?.namaDepan ?? 'Mahasiswa',
      spanduk: p?.admin == true
          ? Spanduk(
              judul: 'Panel admin',
              isi: 'Antrean beasiswa, sumber, instansi, dan bantuan akun.',
              gambar: 'tas',
              label: 'Buka panel',
              onTap: () => context.push('/admin'),
            )
          : null,
      kosong: p?.dataKosong ?? const [],
      total: p?.kelengkapan.total ?? 0,
      pesanLengkapi: 'Lengkapi profil akademik agar Mesin Rekomendasi dapat menyusun pilihan untukmu.',
    );
  });
}
