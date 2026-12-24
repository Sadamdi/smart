import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/presentation/auth_controller.dart';
import '../domain/instansi.dart';
import 'instansi_controller.dart';
import 'komponen_instansi.dart';

/// Beranda admin instansi: ringkasan data dosen milik instansinya dan pintasan ke unggah massal.
class BerandaInstansiPage extends StatefulWidget {
  const BerandaInstansiPage({super.key});

  @override
  State<BerandaInstansiPage> createState() => _BerandaInstansiPageState();
}

class _BerandaInstansiPageState extends State<BerandaInstansiPage> {
  final _c = Get.find<InstansiController>();

  @override
  void initState() {
    super.initState();
    _c.ringkasan.pastikan();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const SmartAppBar(),
      body: RefreshIndicator(
        onRefresh: _c.ringkasan.muat,
        child: Obx(() {
          final nama = Get.find<AuthController>().pengguna?.namaDepan;
          return ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
            children: [
              Text(
                nama == null ? 'Panel Instansi' : 'Halo, $nama',
                style: t.headlineMedium?.copyWith(fontSize: 22),
              ),
              const SizedBox(height: 4),
              Text(
                'Kelola data dosen instansi Anda dan pantau kesiapan studi lanjut mereka.',
                style: t.bodyMedium,
              ),
              const SizedBox(height: 16),
              _c.ringkasan.state.value.when(
                loading: () => const MemuatState(baris: 2),
                error: (e, _) => GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: _c.ringkasan.muat,
                ),
                data: (r) => _Isi(ringkasan: r),
              ),
            ],
          );
        }),
      ),
    );
  }
}

class _Isi extends StatelessWidget {
  const _Isi({required this.ringkasan});

  final RingkasanInstansi ringkasan;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final r = ringkasan;
    final lengkap = persen(r.profilLengkap, r.totalDosen);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        KartuInstansi(
          anak: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(r.instansi.nama, style: t.titleMedium),
              const SizedBox(height: 2),
              Text(
                [
                  r.instansi.labelJenis,
                  if (r.instansi.domainSurel != null) r.instansi.domainSurel!,
                ].join(', '),
                style: t.bodySmall,
              ),
            ],
          ),
        ),
        const SizedBox(height: 12),
        IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Expanded(
                child: Metrik(
                  angka: '${r.totalDosen}',
                  label: 'Data dosen',
                  ikon: Icons.groups_2_outlined,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Metrik(
                  angka: '$lengkap%',
                  label: 'Profil lengkap',
                  keterangan: '${r.profilLengkap} dari ${r.totalDosen}',
                  ikon: Icons.task_alt_rounded,
                  warna: Warna.sukses,
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        PintasanInstansi(
          ikon: Icons.upload_file_rounded,
          judul: 'Unggah data dosen',
          keterangan: 'Excel atau CSV, diperiksa dulu sebelum disimpan.',
          onTap: () => context.push('/instansi/unggah'),
        ),
        const SizedBox(height: 8),
        PintasanInstansi(
          ikon: Icons.list_alt_rounded,
          judul: 'Lihat data dosen',
          keterangan: 'Cari, tambah, perbaiki, atau unduh semuanya.',
          onTap: () => context.push('/instansi/dosen'),
        ),
        const SizedBox(height: 16),
        if (r.totalDosen == 0)
          KosongState(
            judul: 'Belum ada data dosen',
            pesan: 'Isi data dosen dulu, satu per satu atau sekaligus lewat Excel. Setelah itu ringkasannya tampil di sini.',
            ikon: Icons.groups_2_outlined,
            labelAksi: 'Mulai isi data',
            aksi: () => context.push('/instansi/dosen'),
          )
        else ...[
          DaftarJumlah(
            judul: 'Jenjang target',
            data: r.perJenjangTarget,
            total: r.totalDosen,
          ),
          DaftarJumlah(
            judul: 'Jabatan fungsional',
            data: r.perJabatanFungsional,
            total: r.totalDosen,
          ),
          DaftarJumlah(
            judul: 'Pendidikan terakhir',
            data: r.perPendidikanTerakhir,
            total: r.totalDosen,
          ),
          DaftarJumlah(
            judul: 'Minat riset terbanyak',
            data: r.minatTeratas,
            total: r.totalDosen,
          ),
        ],
      ],
    );
  }
}
