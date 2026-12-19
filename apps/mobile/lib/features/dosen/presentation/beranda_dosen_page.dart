import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../rekomendasi/presentation/rekomendasi_controller.dart';
import '../domain/profil_dosen.dart';
import 'dosen_controller.dart';
import 'kartu_publikasi.dart';

/// Beranda untuk akun dosen: ringkasan profil akademik, kelengkapan, dan pintasan ke rekomendasi dan jelajah beasiswa.
class BerandaDosenPage extends StatefulWidget {
  const BerandaDosenPage({super.key});

  @override
  State<BerandaDosenPage> createState() => _BerandaDosenPageState();
}

class _BerandaDosenPageState extends State<BerandaDosenPage> {
  final _c = Get.find<DosenController>();
  final _rek = Get.find<RekomendasiController>();

  @override
  void initState() {
    super.initState();
    _c.profil.pastikan();
    _rek.ringkasan.pastikan();
  }

  String _ketRekomendasi() {
    final r = _rek.ringkasan.state.value.value;
    if (r == null) return 'Disusun dari profil akademik dan syarat beasiswa Anda.';
    return '${r.memenuhi} memenuhi syarat, ${r.hampirMemenuhi} hampir memenuhi.';
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const SmartAppBar(),
      body: RefreshIndicator(
        onRefresh: _c.profil.muat,
        child: Obx(() {
          final nama = Get.find<AuthController>().pengguna?.namaDepan;
          return ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
            children: [
              Text(
                nama == null ? 'Beranda Dosen' : 'Halo, $nama',
                style: t.headlineMedium?.copyWith(fontSize: 22),
              ),
              const SizedBox(height: 4),
              Text(
                'Pantau profil akademik dan persiapan beasiswa studi lanjut Anda.',
                style: t.bodyMedium,
              ),
              const SizedBox(height: 16),
              _c.profil.state.value.when(
                loading: () => const MemuatState(),
                error: (e, _) => GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: _c.profil.muat,
                ),
                data: (p) => p == null
                    ? const _AjakanIsiProfil()
                    : _RingkasanProfil(profil: p),
              ),
              if (_c.profil.value != null) ...[
                const SizedBox(height: 12),
                KartuPublikasi(
                  profil: _c.profil.value!,
                  ambil: _c.ambilPublikasi,
                ),
              ],
              const SizedBox(height: 16),
              _Pintasan(
                ikon: Icons.star_rounded,
                judul: 'Rekomendasi beasiswa',
                keterangan: _ketRekomendasi(),
                onTap: () => context.go('/rekomendasi'),
              ),
              const SizedBox(height: 12),
              _Pintasan(
                ikon: Icons.search_rounded,
                judul: 'Jelajah beasiswa',
                keterangan: 'Saring menurut jenjang dan negara tujuan.',
                onTap: () => context.go('/jelajah'),
              ),
            ],
          );
        }),
      ),
    );
  }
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
    final k = kelengkapanDosen(profil);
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
    return Column(
      children: [
        _Kartu(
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
        ),
        const SizedBox(height: 12),
        _Kartu(
          anak: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('Kelengkapan profil', style: t.titleMedium),
              const SizedBox(height: 8),
              Text('${k.nilai} dari 100', style: t.headlineSmall),
              const SizedBox(height: 8),
              BarProgres(nilai: k.nilai / 100),
              const SizedBox(height: 8),
              Text(
                k.kurang.isEmpty
                    ? 'Semua kolom penting sudah terisi.'
                    : 'Masih kosong: ${k.kurang.join(', ')}.',
                style: t.bodyMedium?.copyWith(
                  color: k.kurang.isEmpty ? Warna.sukses : null,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _Pintasan extends StatelessWidget {
  const _Pintasan({
    required this.ikon,
    required this.judul,
    required this.keterangan,
    required this.onTap,
  });

  final IconData ikon;
  final String judul;
  final String keterangan;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Material(
      color: Warna.kartu,
      borderRadius: BorderRadius.circular(Jari.kartu),
      child: InkWell(
        borderRadius: BorderRadius.circular(Jari.kartu),
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              CircleAvatar(
                radius: 22,
                backgroundColor: Warna.container2,
                child: Icon(ikon, color: Warna.primary),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(judul, style: t.titleSmall),
                    Text(keterangan, style: t.bodySmall),
                  ],
                ),
              ),
              Icon(Icons.chevron_right_rounded, color: Warna.muted),
            ],
          ),
        ),
      ),
    );
  }
}
