import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/lokal/mesin_lokal.dart';
import '../../../core/lokal/model_ai.dart';
import '../../../core/theme/app_theme.dart';

/// Pilihan sumber jawaban Asisten (Otomatis, Di ponsel, Server). Dipakai di lembar pada halaman Asisten dan di
/// halaman pengaturan Asisten.
class PilihanSumberJawaban extends StatelessWidget {
  const PilihanSumberJawaban({super.key, this.onDipilih});

  final VoidCallback? onDipilih;

  @override
  Widget build(BuildContext context) {
    final mesin = Get.find<MesinLokal>();
    final ai = Get.find<PengelolaModelAi>();
    return ListenableBuilder(
      listenable: Listenable.merge([
        mesin.modeAi,
        mesin.aktif,
        ai.status,
        ai.aktifId,
      ]),
      builder: (context, _) {
        final t = Theme.of(context).textTheme;
        final terpasang = ai.dipakai;
        Widget opsi(
          String k,
          IconData ikon,
          String judul,
          String isi, {
          bool aktifkan = true,
        }) {
          final dipilih = mesin.modeAi.value == k && !mesin.aktif.value;
          return ListTile(
            enabled: aktifkan && !mesin.aktif.value,
            leading: Icon(ikon, color: dipilih ? Warna.primary : null),
            title: Text(
              judul,
              style: t.titleSmall?.copyWith(fontWeight: FontWeight.w700),
            ),
            subtitle: Text(isi, style: t.bodySmall),
            trailing: dipilih
                ? Icon(Icons.check_circle, color: Warna.primary)
                : null,
            onTap: () {
              mesin.aturModeAi(k);
              // Model dimuat sekarang agar jawaban pertama tidak menunggu.
              if (k == 'ponsel') ai.siapkanDiLatarBelakang();
              onDipilih?.call();
            },
          );
        }

        return Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 4),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text('Jawaban AI dari mana?', style: t.titleMedium),
              ),
            ),
            if (mesin.aktif.value)
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 4, 20, 8),
                child: Text(
                  'Mode luring sedang aktif, jadi jawaban selalu dari ponsel dan tidak menghubungi server SMART.',
                  style: t.bodySmall,
                ),
              ),
            opsi(
              'otomatis',
              Icons.auto_awesome_rounded,
              'Otomatis (disarankan)',
              'Server saat ada jaringan, otomatis pindah ke model di ponsel saat jaringan putus.',
            ),
            opsi(
              'ponsel',
              Icons.smartphone_rounded,
              'Di ponsel',
              terpasang
                  ? 'Selalu memakai model AI di ponsel walau ada internet. Data tidak keluar dari ponsel.'
                  : 'Butuh model AI terpasang. Unduh di Pengaturan Asisten.',
              aktifkan: terpasang,
            ),
            opsi(
              'server',
              Icons.cloud_outlined,
              'Server',
              'Selalu memakai layanan AI server. Jawaban lebih lengkap, butuh jaringan.',
            ),
          ],
        );
      },
    );
  }
}
