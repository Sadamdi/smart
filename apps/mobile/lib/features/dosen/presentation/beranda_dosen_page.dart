import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../beranda/presentation/isi_beranda.dart';
import '../domain/profil_dosen.dart';
import 'dosen_controller.dart';
import 'kartu_publikasi.dart';

/// Beranda dosen: isi yang sama dengan beranda mahasiswa, ditambah profil akademik dan publikasi.
class BerandaDosenPage extends StatefulWidget {
  const BerandaDosenPage({super.key});

  @override
  State<BerandaDosenPage> createState() => _BerandaDosenPageState();
}

class _BerandaDosenPageState extends State<BerandaDosenPage> {
  final _c = Get.find<DosenController>();

  @override
  void initState() {
    super.initState();
    _c.profil.pastikan();
  }

  @override
  Widget build(BuildContext context) => Obx(() {
    final profil = _c.profil.state.value;
    final p = profil.data;
    final info = [
      if ((p?.bidangIlmu ?? '').isNotEmpty) p!.bidangIlmu!,
      if (labelJenjangTarget(p?.jenjangTarget) case final j?) 'Menuju $j',
    ];
    return IsiBeranda(
      nama: Get.find<AuthController>().pengguna?.namaDepan ?? 'Dosen',
      info: info.isEmpty ? null : info.join(' · '),
      keterangan: 'Lihat beasiswa studi lanjut yang paling sesuai dengan profil Anda dan tenggat yang perlu dikejar.',
      kosong: kelengkapanDosen(p).kurang,
      total: jumlahKolomPenting,
      pesanLengkapi: 'Lengkapi profil akademik (pendidikan terakhir, jenjang target, bidang ilmu) agar Mesin Rekomendasi dapat menyusun pilihan untuk Anda.',
      segarkanTambahan: _c.profil.muat,
      tambahan: [
        profil.when(
          loading: () => const MemuatState(),
          error: (e, _) =>
              GalatState(pesan: pesanGalat(e), cobaLagi: _c.profil.muat),
          data: (p) => p == null
              ? const _AjakanIsiProfil()
              : _RingkasanProfil(profil: p),
        ),
        if (p != null) KartuPublikasi(profil: p, ambil: _c.ambilPublikasi),
      ],
    );
  });
}

class _Kartu extends StatelessWidget {
  const _Kartu({required this.anak});

  final Widget anak;

  @override
  Widget build(BuildContext context) => Container(
    width: double.infinity,
    padding: const EdgeInsets.all(16),
    decoration: BoxDecoration(
      color: Warna.kartu,
      borderRadius: BorderRadius.circular(Jari.kartu),
      boxShadow: bayanganKartu,
    ),
    child: anak,
  );
}

class _AjakanIsiProfil extends StatelessWidget {
  const _AjakanIsiProfil();

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return _Kartu(
      anak: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          CircleAvatar(
            radius: 22,
            backgroundColor: Warna.container2,
            child: Icon(Icons.badge_outlined, color: Warna.primary),
          ),
          const SizedBox(height: 12),
          Text('Lengkapi profil akademik', style: t.titleMedium),
          const SizedBox(height: 4),
          Text(
            'Isi NIDN atau NUPTK, bidang ilmu, minat riset, dan jenjang target agar beasiswa yang tampil sesuai rencana Anda.',
            style: t.bodyMedium,
          ),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: () => context.go('/profil'),
            child: const Text('Isi profil'),
          ),
        ],
      ),
    );
  }
}

class _RingkasanProfil extends StatelessWidget {
  const _RingkasanProfil({required this.profil});

  final ProfilDosen profil;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    Widget baris(String label, String nilai) => Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: t.bodySmall?.copyWith(color: Warna.muted)),
          Text(nilai, style: t.titleSmall),
        ],
      ),
    );
    return _Kartu(
      anak: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          JudulBagian(
            'Profil akademik',
            aksi: 'Ubah',
            onAksi: () => context.go('/profil'),
          ),
          baris(profil.jenisIdentitas.toUpperCase(), profil.nomorIdentitas),
          baris(
            'Jenjang target',
            labelJenjangTarget(profil.jenjangTarget) ?? 'Belum dipilih',
          ),
          baris('Bidang ilmu', profil.bidangIlmu ?? 'Belum diisi'),
          baris(
            'Jabatan fungsional',
            profil.jabatanFungsional ?? 'Belum diisi',
          ),
          if (profil.minatRiset.isNotEmpty)
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: [for (final m in profil.minatRiset) Lencana(m)],
            ),
        ],
      ),
    );
  }
}
