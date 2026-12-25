import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/format.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/laut.dart';
import '../../../core/widgets/pemandangan.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../profil/presentation/foto_profil.dart';
import '../../beasiswa/presentation/jelajah_controller.dart';
import '../../notifikasi/presentation/notifikasi_controller.dart';
import '../../kalender/domain/kalender.dart';
import '../../beasiswa/presentation/simpan_aksi.dart';
import '../../rekomendasi/domain/rekomendasi.dart';
import '../../rekomendasi/presentation/rekomendasi_controller.dart';
import '../../beasiswa/presentation/tersimpan_controller.dart';
import '../../beasiswa/presentation/tersimpan_page.dart' show urutkanTenggat;
import 'beranda_controller.dart';

/// Isi beranda yang sama untuk mahasiswa dan dosen: pemandangan dengan jumlah beasiswa per kategori, pintasan, kelengkapan
/// profil, pilihan utama, tenggat terdekat, dan beasiswa tersimpan.
/// Server (dan mesin luring) menilai beasiswa dari profil sesuai peran, jadi widget ini tidak perlu tahu perannya. Bagian
/// khusus peran, misalnya profil akademik dan publikasi dosen, dimasukkan lewat [tambahan].
class IsiBeranda extends StatefulWidget {
  const IsiBeranda({
    super.key,
    required this.nama,
    this.mimik = MimikNyala.gembira,
    required this.kosong,
    required this.total,
    required this.pesanLengkapi,
    this.tambahan = const [],
    this.segarkanTambahan,
    this.spanduk,
  });

  final String nama;

  /// Dosen memakai kacamata.
  final MimikNyala mimik;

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
    Get.find<NotifikasiController>().daftar.pastikan();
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
    final notif = Get.find<NotifikasiController>();
    void rekomendasi(Kategori k) {
      _rek.pilih(k);
      context.go('/rekomendasi');
    }

    return Scaffold(
      body: RefreshIndicator(
        onRefresh: segarkan,
        edgeOffset: MediaQuery.paddingOf(context).top,
        child: ListView(
          padding: EdgeInsets.zero,
          children: [
            KepalaPemandangan(
              sapaan: 'Halo, ${widget.nama}',
              judul: 'Temukan beasiswa yang cocok untukmu',
              keterangan: 'Lihat satu per satu beserta alasannya.',
              mimik: widget.mimik,
              aksi: [
                TombolLangit(
                  ikon: Icons.search_rounded,
                  tooltip: 'Cari beasiswa',
                  onTap: () => context.push('/cari'),
                ),
                Obx(
                  () => TombolLangit(
                    ikon: Icons.notifications_none_rounded,
                    tooltip: 'Notifikasi',
                    onTap: () => context.push('/notifikasi'),
                    lencana: notif.belumDibaca,
                  ),
                ),
              ],
              angka: [
                (
                  ikon: Icons.check_rounded,
                  angka: r == null ? '...' : '${r.memenuhi}',
                  label: 'Memenuhi',
                  onTap: () => rekomendasi(Kategori.memenuhi),
                ),
                (
                  ikon: Icons.trending_up_rounded,
                  angka: r == null ? '...' : '${r.hampirMemenuhi}',
                  label: 'Hampir',
                  onTap: () => rekomendasi(Kategori.hampirMemenuhi),
                ),
                (
                  ikon: Icons.lock_outline_rounded,
                  angka: r == null ? '...' : '${r.belumMemenuhi}',
                  label: 'Belum',
                  onTap: () => rekomendasi(Kategori.belumMemenuhi),
                ),
              ],
            ),
            DeretPintasan([
              (
                depan: AvatarSaya(widget.nama, ukuran: 30),
                ikon: null,
                label: 'Akun',
                aksi: () => context.go('/profil'),
              ),
              (
                depan: null,
                ikon: Icons.school_outlined,
                label: 'Jelajah',
                aksi: () => context.go('/jelajah'),
              ),
              (
                depan: null,
                ikon: Icons.public_rounded,
                label: 'Luar negeri',
                aksi: () {
                  Get.find<JelajahController>().pilihWilayah('luar');
                  context.go('/jelajah');
                },
              ),
              (
                depan: null,
                ikon: Icons.bookmark_border_rounded,
                label: 'Tersimpan',
                aksi: () => context.push('/tersimpan'),
              ),
              (
                depan: null,
                ikon: Icons.schedule_rounded,
                label: 'Tenggat',
                aksi: () => context.go('/kalender'),
              ),
            ]),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 18, 16, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (widget.spanduk case final spanduk?) ...[
                    spanduk,
                    const SizedBox(height: 18),
                  ] else if (kurang.isNotEmpty) ...[
                    Spanduk(
                      judul: kurang.length == 1
                          ? 'Satu data lagi'
                          : 'Lengkapi profilmu',
                      isi:
                          '${widget.total - kurang.length} dari ${widget.total} data utama terisi',
                      bawah: Text(
                        'Belum diisi: ${kurang.take(3).join(', ')}${kurang.length > 3 ? ', dan lainnya' : ''}.',
                        style: Theme.of(context).textTheme.bodySmall
                            ?.copyWith(color: Warna.heroTeks),
                      ),
                      gambar: 'buku',
                      label: 'Lengkapi',
                      ikon: Icons.edit_outlined,
                      onTap: () => context.go('/profil'),
                    ),
                    const SizedBox(height: 18),
                  ],
                  if (ringkasan.adaGalat) ...[
                    GalatState(
                      pesan: pesanGalat(ringkasan.galat!),
                      cobaLagi: () => _c.ringkasan.muat(),
                    ),
                    const SizedBox(height: 18),
                  ],
                  JudulBagian(
                    'Pilihan utama',
                    aksi: 'Lihat semua',
                    onAksi: () => context.go('/rekomendasi'),
                  ),
                  const SizedBox(height: 8),
                  Obx(
                    () => TabWilayah(
                      nilai: _rek.wilayah.value,
                      onPilih: _rek.pilihWilayah,
                    ),
                  ),
                  const SizedBox(height: 12),
                  utama.when(
                    loading: () =>
                        const SizedBox(height: 100, child: MemuatState()),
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
                      return Column(
                        children: [
                          for (final (i, u) in daftar.indexed)
                            KartuSorot(
                              beasiswa: u.beasiswa,
                              kelayakan: u.kelayakan,
                              urutan: i,
                              tersimpan: _simpan.ids.contains(u.beasiswa.id),
                              onSimpan: () => ubahSimpan(
                                context,
                                u.beasiswa.id,
                                tersimpan: _simpan.ids.contains(u.beasiswa.id),
                              ),
                              onBuka: () =>
                                  context.push('/beasiswa/${u.beasiswa.id}'),
                            ),
                        ],
                      );
                    },
                  ),
                  const SizedBox(height: 10),
                  const JudulBagian('Tenggat terdekat'),
                  const SizedBox(height: 8),
                  kalender.when(
                    loading: () =>
                        const SizedBox(height: 90, child: MemuatState()),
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
                          for (final a in dekat.take(3))
                            _BarisTenggat(acara: a),
                        ],
                      );
                    },
                  ),
                  const SizedBox(height: 10),
                  JudulBagian(
                    'Beasiswa tersimpan',
                    aksi: (tersimpan.data ?? const []).isEmpty
                        ? null
                        : 'Lihat semua',
                    onAksi: () => context.push('/tersimpan'),
                  ),
                  const SizedBox(height: 8),
                  tersimpan.when(
                    loading: () =>
                        const SizedBox(height: 90, child: MemuatState()),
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
                                  onBuka: () =>
                                      context.push('/beasiswa/${b.id}'),
                                ),
                            ],
                          ),
                  ),
                  for (final w in widget.tambahan) ...[
                    const SizedBox(height: 16),
                    w,
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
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
