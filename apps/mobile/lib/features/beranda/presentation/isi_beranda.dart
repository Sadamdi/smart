import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/format.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/kartu_beasiswa.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/pintasan.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../kalender/domain/kalender.dart';
import '../../beasiswa/domain/beasiswa.dart';
import '../../beasiswa/presentation/simpan_aksi.dart';
import '../../rekomendasi/presentation/rekomendasi_controller.dart';
import '../../beasiswa/presentation/tersimpan_controller.dart';
import '../../beasiswa/presentation/tersimpan_page.dart' show urutkanTenggat;
import 'beranda_controller.dart';

/// Isi beranda yang sama untuk mahasiswa dan dosen: sapaan, jumlah beasiswa yang memenuhi dan hampir memenuhi, kelengkapan
/// profil, pilihan utama, tenggat terdekat, beasiswa tersimpan, serta pintasan Kalender dan Asisten.
/// Server (dan mesin luring) menilai beasiswa dari profil sesuai peran, jadi widget ini tidak perlu tahu perannya. Bagian
/// khusus peran, misalnya profil akademik dan publikasi dosen, dimasukkan lewat [tambahan].
class IsiBeranda extends StatefulWidget {
  const IsiBeranda({
    super.key,
    required this.nama,
    this.info,
    required this.keterangan,
    required this.kosong,
    required this.total,
    required this.pesanLengkapi,
    this.tambahan = const [],
    this.segarkanTambahan,
  });

  final String nama;

  /// Baris kecil di atas sapaan, misalnya semester dan IPK atau bidang ilmu dan jenjang target.
  final String? info;
  final String keterangan;

  /// Data utama profil yang belum diisi, dari [total] data utama.
  final List<String> kosong;
  final int total;

  /// Ajakan saat belum ada rekomendasi.
  final String pesanLengkapi;
  final List<Widget> tambahan;

  /// Dimuat ulang bersama data beranda saat layar ditarik.
  final Future<void> Function()? segarkanTambahan;

  @override
  State<IsiBeranda> createState() => _IsiBerandaState();
}

class _IsiBerandaState extends State<IsiBeranda> {
  final _c = Get.find<BerandaController>();
  final _rek = Get.find<RekomendasiController>();
  final _simpan = Get.find<TersimpanController>();

  @override
  void initState() {
    super.initState();
    _c.buka();
    _simpan.idTersimpan.pastikan();
    _simpan.daftar.pastikan();
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final ringkasan = _c.ringkasan.state.value;
    final utama = _c.utama.state.value;
    final kalender = _c.acara.state.value;
    final tersimpan = _simpan.daftar.state.value;
    Future<void> segarkan() => Future.wait([
      _c.segarkan(),
      _simpan.muatSemua(),
      ?widget.segarkanTambahan?.call(),
    ]);

    return Scaffold(
      appBar: const SmartAppBar(),
      body: RefreshIndicator(
        onRefresh: segarkan,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
          children: [
            _Hero(
              nama: widget.nama,
              info: widget.info,
              keterangan: widget.keterangan,
              kosong: widget.kosong,
              total: widget.total,
              onLengkapi: () => context.go('/profil'),
              ringkasan: ringkasan.when(
                loading: () => const SizedBox(
                  height: 64,
                  child: Center(
                    child: CircularProgressIndicator(
                      strokeWidth: 2,
                      color: Colors.white,
                    ),
                  ),
                ),
                error: (e, _) => Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  child: Row(
                    children: [
                      Expanded(
                        child: Text(
                          pesanGalat(e),
                          style: t.bodySmall?.copyWith(color: Colors.white),
                        ),
                      ),
                      TextButton(
                        style: TextButton.styleFrom(
                          foregroundColor: Colors.white,
                        ),
                        onPressed: () => _c.ringkasan.muat(),
                        child: const Text('Coba lagi'),
                      ),
                    ],
                  ),
                ),
                data: (r) => Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _Angka(
                      '${r.memenuhi}',
                      'Memenuhi',
                      const Color(0xFF7BE0A4),
                    ),
                    _Pemisah(),
                    _Angka(
                      '${r.hampirMemenuhi}',
                      'Hampir memenuhi',
                      const Color(0xFFFFD27A),
                    ),
                    _Pemisah(),
                    _Angka(
                      '${r.belumMemenuhi}',
                      'Belum memenuhi',
                      Warna.heroTeks,
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Obx(
              () => TabWilayah(
                nilai: _rek.wilayah.value,
                onPilih: _rek.pilihWilayah,
              ),
            ),
            const SizedBox(height: 20),
            JudulBagian(
              'Pilihan Utama',
              aksi: 'Lihat semua',
              onAksi: () => context.go('/rekomendasi'),
            ),
            const SizedBox(height: 8),
            utama.when(
              loading: () => const SizedBox(height: 120, child: MemuatState()),
              error: (e, _) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 16),
                child: GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: () => _c.utama.muat(),
                ),
              ),
              data: (daftar) {
                if (daftar.isEmpty) {
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    child: KosongState(
                      ikon: Icons.auto_awesome_outlined,
                      judul: 'Belum ada pilihan utama',
                      pesan: widget.pesanLengkapi,
                      aksi: () => context.go('/profil'),
                      labelAksi: 'Lengkapi profil',
                    ),
                  );
                }
                final r = daftar.first;
                return KartuBeasiswa(
                  beasiswa: r.beasiswa,
                  kategori: r.kategori,
                  kelayakan: r.kelayakan,
                  alasan: r.alasan,
                  catatan: r.catatanKekurangan,
                  varian: VarianKartu.lengkap,
                  tersimpan: _simpan.ids.contains(r.beasiswa.id),
                  onSimpan: () => ubahSimpan(
                    context,
                    r.beasiswa.id,
                    tersimpan: _simpan.ids.contains(r.beasiswa.id),
                  ),
                  onBuka: () => context.push('/beasiswa/${r.beasiswa.id}'),
                );
              },
            ),
            const SizedBox(height: 20),
            const JudulBagian('Tenggat Terdekat'),
            const SizedBox(height: 8),
            kalender.when(
              loading: () => const SizedBox(height: 100, child: MemuatState()),
              error: (e, _) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 16),
                child: GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: () => _c.acara.muat(),
                ),
              ),
              data: (acara) {
                final hariIni = DateTime.now();
                final dekat =
                    acara
                        .where(
                          (a) =>
                              a.tenggat &&
                              sisaHari(a.tanggal, sekarang: hariIni) >= 0,
                        )
                        .toList()
                      ..sort((a, b) => a.tanggal.compareTo(b.tanggal));
                if (dekat.isEmpty) {
                  return const Padding(
                    padding: EdgeInsets.symmetric(vertical: 8),
                    child: Text(
                      'Belum ada tenggat dalam waktu dekat. Simpan beasiswa agar tenggatnya muncul di sini.',
                    ),
                  );
                }
                return Column(
                  children: [
                    for (final a in dekat.take(3)) _BarisTenggat(acara: a),
                  ],
                );
              },
            ),
            const SizedBox(height: 10),
            JudulBagian(
              'Beasiswa Tersimpan',
              aksi: (tersimpan.data ?? const []).isEmpty ? null : 'Lihat semua',
              onAksi: () => context.push('/tersimpan'),
            ),
            const SizedBox(height: 8),
            tersimpan.when(
              loading: () => const SizedBox(height: 100, child: MemuatState()),
              error: (e, _) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 16),
                child: GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: () => _simpan.daftar.muat(),
                ),
              ),
              data: (daftar) => daftar.isEmpty
                  ? const Padding(
                      padding: EdgeInsets.symmetric(vertical: 8),
                      child: Text(
                        'Belum ada beasiswa tersimpan. Ketuk ikon bookmark pada beasiswa untuk menyimpannya.',
                      ),
                    )
                  : Column(
                      children: [
                        for (final b in urutkanTenggat(daftar).take(3))
                          _BarisTersimpan(beasiswa: b),
                      ],
                    ),
            ),
            const SizedBox(height: 10),
            Pintasan(
              ikon: Icons.calendar_today_outlined,
              judul: 'Kalender',
              keterangan: 'Tenggat, tugas, dan checklist berkas.',
              onTap: () => context.go('/kalender'),
            ),
            const SizedBox(height: 12),
            Pintasan(
              ikon: Icons.chat_bubble_outline_rounded,
              judul: 'Asisten',
              keterangan: 'Tanya syarat, tenggat, dan langkah mendaftar.',
              onTap: () => context.go('/chat'),
            ),
            for (final w in widget.tambahan) ...[const SizedBox(height: 16), w],
          ],
        ),
      ),
    );
  }
}

class _Hero extends StatelessWidget {
  const _Hero({
    required this.nama,
    required this.info,
    required this.keterangan,
    required this.kosong,
    required this.total,
    required this.onLengkapi,
    required this.ringkasan,
  });

  final String nama;
  final String? info;
  final String keterangan;
  final List<String> kosong;
  final int total;
  final VoidCallback onLengkapi;
  final Widget ringkasan;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final terisi = total - kosong.length;
    final lengkap = total > 0 && kosong.isEmpty;
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Warna.hero,
        borderRadius: BorderRadius.circular(24),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (info != null)
            Container(
              margin: const EdgeInsets.only(bottom: 10),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
              decoration: BoxDecoration(
                color: Colors.white.withValues(alpha: 0.16),
                borderRadius: BorderRadius.circular(Jari.bulat),
              ),
              child: Text(
                info!,
                style: t.labelMedium?.copyWith(
                  color: Colors.white,
                  fontSize: 12,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ),
          Text(
            'Halo, $nama',
            style: t.headlineMedium?.copyWith(
              color: Colors.white,
              fontSize: 28,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            keterangan,
            style: t.bodyMedium?.copyWith(
              color: Warna.heroTeks,
              fontSize: 13,
              height: 1.45,
            ),
          ),
          const SizedBox(height: 16),
          ringkasan,
          const SizedBox(height: 12),
          Container(
            padding: const EdgeInsets.fromLTRB(14, 10, 6, 10),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.12),
              borderRadius: BorderRadius.circular(16),
            ),
            child: Row(
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Kelengkapan Profil',
                        style: t.labelLarge?.copyWith(
                          color: Colors.white,
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 6),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(Jari.bulat),
                        child: LinearProgressIndicator(
                          value: total == 0 ? 0 : terisi / total,
                          minHeight: 6,
                          backgroundColor: Colors.white.withValues(alpha: 0.25),
                          valueColor: const AlwaysStoppedAnimation(
                            Color(0xFFF5B73B),
                          ),
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        '$terisi dari $total data utama terisi',
                        style: t.bodySmall?.copyWith(
                          color: Warna.heroTeks,
                          fontSize: 11,
                        ),
                      ),
                      if (kosong.isNotEmpty)
                        Text(
                          'Belum diisi: ${kosong.take(3).join(', ')}${kosong.length > 3 ? ', dan lainnya' : ''}.',
                          style: t.bodySmall?.copyWith(
                            color: Warna.heroTeks,
                            fontSize: 11,
                          ),
                        ),
                    ],
                  ),
                ),
                TextButton(
                  style: TextButton.styleFrom(
                    foregroundColor: Colors.white,
                    textStyle: t.labelLarge?.copyWith(
                      fontSize: 13,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  onPressed: onLengkapi,
                  child: Text(lengkap ? 'Lihat' : 'Lengkapi'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _Angka extends StatelessWidget {
  const _Angka(this.angka, this.label, this.warna);

  final String angka;
  final String label;
  final Color warna;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Expanded(
      child: Column(
        children: [
          Text(
            angka,
            style: t.headlineMedium?.copyWith(color: warna, fontSize: 30),
          ),
          const SizedBox(height: 2),
          SizedBox(
            height: 40,
            child: Text(
              label,
              textAlign: TextAlign.center,
              maxLines: 2,
              style: t.bodySmall?.copyWith(
                color: Colors.white,
                fontWeight: FontWeight.w500,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Pemisah extends StatelessWidget {
  @override
  Widget build(BuildContext context) => Container(
    width: 1,
    height: 40,
    color: Colors.white.withValues(alpha: 0.2),
  );
}

class _BarisTenggat extends StatelessWidget {
  const _BarisTenggat({required this.acara});

  final Acara acara;

  @override
  Widget build(BuildContext context) {
    final sisa = sisaHari(acara.tanggal);
    return _Baris(
      ikon: Icons.calendar_today_outlined,
      judul: acara.judul,
      keterangan: sisa == 0 ? 'Tenggat hari ini' : 'Tenggat $sisa hari lagi',
      mendesak: sisa <= 7,
    );
  }
}

class _BarisTersimpan extends StatelessWidget {
  const _BarisTersimpan({required this.beasiswa});

  final BeasiswaRingkas beasiswa;

  @override
  Widget build(BuildContext context) => _Baris(
    ikon: Icons.bookmark_rounded,
    judul: beasiswa.nama,
    keterangan: beasiswa.penyelenggara ?? 'Penyelenggara belum tercatat',
    onTap: () => context.push('/beasiswa/${beasiswa.id}'),
  );
}

/// Baris berikon untuk daftar pendek di Beranda.
class _Baris extends StatelessWidget {
  const _Baris({
    required this.ikon,
    required this.judul,
    required this.keterangan,
    this.mendesak = false,
    this.onTap,
  });

  final IconData ikon;
  final String judul;
  final String keterangan;
  final bool mendesak;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final sudut = BorderRadius.circular(Jari.kartu);
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: sudut,
        border: Border.all(color: Warna.container4),
        boxShadow: bayanganKartu,
      ),
      child: Material(
        type: MaterialType.transparency,
        child: InkWell(
          borderRadius: sudut,
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Container(
                  width: 38,
                  height: 38,
                  decoration: BoxDecoration(
                    color: mendesak ? Warna.errorSoft : Warna.container3,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Icon(
                    ikon,
                    size: 20,
                    color: mendesak ? Warna.error : Warna.primary,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        judul,
                        style: t.titleSmall?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        keterangan,
                        style: t.bodySmall?.copyWith(
                          color: mendesak ? Warna.error : Warna.ink,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
