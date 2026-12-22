import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../auth/presentation/auth_controller.dart';
import 'isi_beranda.dart';

/// Beranda mahasiswa atau umum.
class BerandaPage extends StatelessWidget {
  const BerandaPage({super.key});

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    return IsiBeranda(
      nama: p?.namaDepan ?? 'Mahasiswa',
      info: p != null && (p.jenjang ?? '').isNotEmpty
          ? [
              if (p.semester != null) 'Semester ${p.semester}',
              p.jenjang!,
              if ((p.ipk ?? '').isNotEmpty) 'IPK ${p.ipk}',
            ].join(' · ')
          : null,
      keterangan: 'Lihat beasiswa yang paling sesuai dengan profilmu dan tenggat yang perlu dikejar.',
      kosong: p?.dataKosong ?? const [],
      total: p?.kelengkapan.total ?? 0,
      pesanLengkapi: 'Lengkapi profil akademik agar Mesin Rekomendasi dapat menyusun pilihan untukmu.',
    );
  });
}
