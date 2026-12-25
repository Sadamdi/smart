import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/widgets/laut.dart';
import '../../../core/widgets/pemandangan.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../notifikasi/presentation/notifikasi_controller.dart';
import '../../profil/presentation/foto_profil.dart';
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
    Get.find<NotifikasiController>().daftar.pastikan();
    _c.ringkasan.pastikan();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: RefreshIndicator(
        onRefresh: _c.ringkasan.muat,
        edgeOffset: MediaQuery.paddingOf(context).top,
        child: Obx(() {
          final nama = Get.find<AuthController>().pengguna?.namaDepan;
          final notif = Get.find<NotifikasiController>();
          final r = _c.ringkasan.state.value.data;
          String n(int? x) => x == null ? '...' : '$x';
          return ListView(
            padding: EdgeInsets.zero,
            children: [
              KepalaPemandangan(
                sapaan: nama == null ? 'Panel Instansi' : 'Halo, $nama',
                judul: 'Data dosen kampusmu, satu tempat',
                keterangan: 'Pantau siapa yang siap studi lanjut.',
                mimik: MimikNyala.senang.berkacamata(true),
                aksi: [
                  TombolLangit(
                    ikon: Icons.notifications_none_rounded,
                    tooltip: 'Notifikasi',
                    onTap: () => context.push('/notifikasi'),
                    lencana: notif.belumDibaca,
                  ),
                ],
                angka: [
                  (
                    ikon: Icons.groups_2_outlined,
                    angka: n(r?.totalDosen),
                    label: 'Dosen',
                    onTap: () => context.push('/instansi/dosen'),
                  ),
                  (
                    ikon: Icons.task_alt_rounded,
                    angka: n(r?.profilLengkap),
                    label: 'Lengkap',
                    onTap: null,
                  ),
                ],
              ),
              DeretPintasan([
                (
                  depan: AvatarSaya(nama ?? 'Admin', ukuran: 30),
                  ikon: null,
                  label: 'Akun',
                  aksi: () => context.go('/profil'),
                ),
                (
                  depan: null,
                  ikon: Icons.list_alt_rounded,
                  label: 'Data dosen',
                  aksi: () => context.push('/instansi/dosen'),
                ),
                (
                  depan: null,
                  ikon: Icons.upload_file_rounded,
                  label: 'Unggah massal',
                  aksi: () => context.push('/instansi/unggah'),
                ),
              ]),
              Padding(
                padding: const EdgeInsets.fromLTRB(16, 18, 16, 24),
                child: _c.ringkasan.state.value.when(
                  loading: () => const MemuatState(baris: 2),
                  error: (e, _) => GalatState(
                    pesan: pesanGalat(e),
                    cobaLagi: _c.ringkasan.muat,
                  ),
                  data: (r) => _Isi(ringkasan: r),
                ),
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
