import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/format.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../../beasiswa/presentation/cari_page.dart';
import '../../profil/presentation/foto_profil.dart';
import '../../beasiswa/presentation/jelajah_controller.dart';
import '../../notifikasi/presentation/notifikasi_controller.dart';
import '../../kalender/domain/kalender.dart';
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
    this.spanduk,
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

  /// Menggantikan ajakan melengkapi profil.
  final Widget? spanduk;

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
    final ringkasan = _c.ringkasan.state.value;
    final utama = _c.utama.state.value;
    final kalender = _c.acara.state.value;
    final tersimpan = _simpan.daftar.state.value;
    Future<void> segarkan() => Future.wait([
      _c.segarkan(),
      _simpan.muatSemua(),
      ?widget.segarkanTambahan?.call(),
    ]);

    final r = ringkasan.data;
    final kurang = widget.kosong;
    return Scaffold(
      appBar: _KepalaBeranda(nama: widget.nama, info: widget.info),
      body: RefreshIndicator(
        onRefresh: segarkan,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
          children: [
            HeroKotakCari(
              child: KotakCari(
                petunjuk: 'Cari nama, kampus, atau negara',
                onTap: () => context.push('/cari'),
              ),
            ),
            const SizedBox(height: 14),
            if (widget.spanduk case final spanduk?)
              spanduk
            else if (kurang.isNotEmpty)
              Spanduk(
                judul: kurang.length == 1
                    ? 'Satu data lagi'
                    : 'Lengkapi profilmu',
                isi:
                    '${widget.total - kurang.length} dari ${widget.total} data utama terisi',
                bawah: Text(
                  'Belum diisi: ${kurang.take(3).join(', ')}${kurang.length > 3 ? ', dan lainnya' : ''}.',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
                gambar: 'buku',
                label: 'Lengkapi',
                ikon: Icons.edit_outlined,
                onTap: () => context.go('/profil'),
              )
            else
              Spanduk(
                judul: r == null
                    ? widget.keterangan
                    : '${r.memenuhi} beasiswa memenuhi syaratmu',
                isi: 'Lihat satu per satu beserta alasannya.',
                gambar: 'bintang',
                label: 'Lihat',
                onTap: () => context.go('/rekomendasi'),
              ),
            const SizedBox(height: 16),
            DeretKategori([
              (Icons.school_outlined, 'Jelajah', () => context.go('/jelajah')),
              (
                Icons.public_rounded,
                'Luar negeri',
                () {
                  Get.find<JelajahController>().pilihWilayah('luar');
                  context.go('/jelajah');
                },
              ),
              (
                Icons.bookmark_border_rounded,
                'Tersimpan',
                () => context.push('/tersimpan'),
              ),
              (
                Icons.schedule_rounded,
                'Tenggat',
                () => context.go('/kalender'),
              ),
            ]),
            const SizedBox(height: 16),
            ringkasan.when(
              loading: () => const SizedBox(height: 90, child: MemuatState()),
              error: (e, _) => GalatState(
                pesan: pesanGalat(e),
                cobaLagi: () => _c.ringkasan.muat(),
              ),
              data: (r) => DeretAngka([
                UbinAngka(
                  Icons.check_rounded,
                  '${r.memenuhi}',
                  'Memenuhi',
                  onTap: () => context.go('/rekomendasi'),
                ),
                UbinAngka(
                  Icons.trending_up_rounded,
                  '${r.hampirMemenuhi}',
                  'Hampir memenuhi',
                  onTap: () => context.go('/rekomendasi'),
                ),
                UbinAngka(
                  Icons.lock_outline_rounded,
                  '${r.belumMemenuhi}',
                  'Belum memenuhi',
                  onTap: () => context.go('/rekomendasi'),
                ),
              ]),
            ),
            const SizedBox(height: 14),
            Obx(
              () => TabWilayah(
                nilai: _rek.wilayah.value,
                onPilih: _rek.pilihWilayah,
              ),
            ),
            const SizedBox(height: 18),
            JudulBagian(
              'Pilihan Utama',
              aksi: 'Lihat semua',
              onAksi: () => context.go('/rekomendasi'),
            ),
            const SizedBox(height: 8),
            utama.when(
              loading: () => const SizedBox(height: 100, child: MemuatState()),
              error: (e, _) => GalatState(
                pesan: pesanGalat(e),
                cobaLagi: () => _c.utama.muat(),
              ),
              data: (daftar) {
                if (daftar.isEmpty) {
                  return KosongState(
                    ikon: Icons.auto_awesome_outlined,
                    judul: 'Belum ada pilihan utama',
                    pesan: widget.pesanLengkapi,
                    aksi: () => context.go('/profil'),
                    labelAksi: 'Lengkapi profil',
                  );
                }
                final u = daftar.first;
                return BarisBeasiswa(
                  beasiswa: u.beasiswa,
                  tersimpan: _simpan.ids.contains(u.beasiswa.id),
                  onSimpan: () => ubahSimpan(
                    context,
                    u.beasiswa.id,
                    tersimpan: _simpan.ids.contains(u.beasiswa.id),
                  ),
                  onBuka: () => context.push('/beasiswa/${u.beasiswa.id}'),
                );
              },
            ),
            const SizedBox(height: 10),
            const JudulBagian('Tenggat Terdekat'),
            const SizedBox(height: 8),
            kalender.when(
              loading: () => const SizedBox(height: 90, child: MemuatState()),
              error: (e, _) => GalatState(
                pesan: pesanGalat(e),
                cobaLagi: () => _c.acara.muat(),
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
              loading: () => const SizedBox(height: 90, child: MemuatState()),
              error: (e, _) => GalatState(
                pesan: pesanGalat(e),
                cobaLagi: () => _simpan.daftar.muat(),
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
                          BarisBeasiswa(
                            beasiswa: b,
                            onBuka: () => context.push('/beasiswa/${b.id}'),
                          ),
                      ],
                    ),
            ),
            for (final w in widget.tambahan) ...[const SizedBox(height: 16), w],
          ],
        ),
      ),
    );
  }
}

/// Kepala Beranda: inisial (membuka Akun), salam, nama, dan lonceng.
class _KepalaBeranda extends StatelessWidget implements PreferredSizeWidget {
  const _KepalaBeranda({required this.nama, this.info});

  final String nama;
  final String? info;

  @override
  Size get preferredSize => const Size.fromHeight(76);

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final notif = Get.find<NotifikasiController>();
    notif.daftar.pastikan();
    return AppBar(
      toolbarHeight: 76,
      titleSpacing: 12,
      title: Row(
        children: [
          Tooltip(
            message: 'Profil',
            child: InkResponse(
              onTap: () => context.go('/profil'),
              radius: 28,
              child: AvatarSaya(nama),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(salam(), style: t.bodySmall),
                Text(
                  'Halo, $nama',
                  style: t.titleMedium?.copyWith(fontSize: 17),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                if (info != null)
                  Text(
                    info!,
                    style: t.bodySmall,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
              ],
            ),
          ),
        ],
      ),
      actions: [
        Padding(
          padding: const EdgeInsets.only(right: 12),
          child: Obx(
            () => TombolBulat(
              ikon: Icons.notifications_none,
              tooltip: 'Notifikasi',
              onTap: () => context.push('/notifikasi'),
              lencana: notif.belumDibaca,
            ),
          ),
        ),
      ],
    );
  }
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

class _Baris extends StatelessWidget {
  const _Baris({
    required this.ikon,
    required this.judul,
    required this.keterangan,
    this.mendesak = false,
  });

  final IconData ikon;
  final String judul;
  final String keterangan;
  final bool mendesak;

  @override
  Widget build(BuildContext context) => BarisKartu(
    ikon: ikon,
    judul: judul,
    keterangan: keterangan,
    warnaIkon: mendesak ? Warna.error : null,
    latarIkon: mendesak ? Warna.errorSoft : null,
  );
}
