import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../core/api_client.dart';
import '../core/dependensi.dart';
import '../core/format.dart';
import '../core/tema_controller.dart';
import '../core/theme/app_theme.dart';
import '../core/widgets/pemandangan.dart';
import '../core/widgets/samudra.dart';
import '../core/widgets/state_widgets.dart';
import 'portal_app.dart';
import 'portal_data.dart';

const _tepi = EdgeInsets.fromLTRB(16, 12, 16, 24);

LinearGradient _miring(Color a, Color b) => LinearGradient(
  begin: Alignment.topLeft,
  end: Alignment.bottomRight,
  colors: [a, b],
);

/// Enam bidang portal, warnanya bergerak dari malam ke fajar. Urutannya sama dengan portal web.
final bidangPortal = [
  (
    Icons.map_outlined,
    'Pemetaan dosen',
    _miring(TokenTerang.langitB, TokenTerang.gradasiA),
  ),
  (
    Icons.menu_book_rounded,
    'Information hub',
    _miring(TokenTerang.malamB, TokenTerang.malamC),
  ),
  (
    Icons.forum_outlined,
    'Talk dan mentoring',
    _miring(TokenTerang.senjaA, TokenTerang.senjaB),
  ),
  (
    Icons.handshake_outlined,
    'Kemitraan',
    _miring(TokenTerang.senjaB, TokenTerang.senjaC),
  ),
  (
    Icons.school_rounded,
    'Beasiswa S3',
    _miring(TokenTerang.fajarA, TokenTerang.fajarB),
  ),
  (
    Icons.bar_chart_rounded,
    'Dashboard',
    _miring(TokenTerang.plum, TokenTerang.fajarC),
  ),
];

/// Memuat satu data publik, lengkap dengan keadaan memuat dan galat.
class Muat<T> extends StatefulWidget {
  const Muat({
    super.key,
    required this.ambil,
    required this.bangun,
    this.baris = 2,
  });

  final Future<T> Function() ambil;
  final Widget Function(T) bangun;
  final int baris;

  @override
  State<Muat<T>> createState() => _MuatState<T>();
}

class _MuatState<T> extends State<Muat<T>> {
  late Future<T> _f = widget.ambil();

  @override
  Widget build(BuildContext context) => FutureBuilder<T>(
    future: _f,
    builder: (_, s) {
      if (s.hasError) {
        final e = s.error;
        return GalatState(
          pesan: e is ApiException ? e.message : 'Data gagal dimuat.',
          cobaLagi: () => setState(() {
            _f = widget.ambil();
          }),
        );
      }
      return s.hasData
          ? widget.bangun(s.data as T)
          : MemuatState(baris: widget.baris);
    },
  );
}

Widget _konten(Widget Function(KontenPortal) bangun) =>
    Muat(ambil: Get.find<PortalData>().konten, bangun: bangun);

class KartuPortal extends StatelessWidget {
  const KartuPortal({
    super.key,
    required this.judul,
    required this.anak,
    this.ekor,
  });

  final String judul;
  final Widget anak;
  final Widget? ekor;

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.only(bottom: 14),
    padding: const EdgeInsets.all(18),
    decoration: hiasKartu(sudut: 20),
    // Efek sentuh digambar di atas kartu, bukan tertutup warnanya.
    child: Material(
      type: MaterialType.transparency,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  judul,
                  style: Theme.of(context).textTheme.titleMedium,
                ),
              ),
              ?ekor,
            ],
          ),
          const SizedBox(height: 10),
          anak,
        ],
      ),
    ),
  );
}

class KartuAgenda extends StatelessWidget {
  const KartuAgenda({super.key, this.judul = 'Agenda terdekat'});

  final String judul;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return _konten((k) {
      final contoh = k.agenda.any((a) => a.contoh);
      return KartuPortal(
        judul: judul,
        ekor: contoh
            ? Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 4,
                ),
                decoration: BoxDecoration(
                  color: Warna.container3,
                  borderRadius: BorderRadius.circular(Jari.bulat),
                ),
                child: Text('Contoh jadwal', style: t.labelSmall),
              )
            : null,
        anak: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (k.agenda.isEmpty)
              Text('Belum ada kegiatan yang dijadwalkan.', style: t.bodyMedium),
            for (final a in k.agenda)
              Padding(
                padding: const EdgeInsets.symmetric(vertical: 8),
                child: Row(
                  children: [
                    Container(
                      width: 48,
                      height: 50,
                      alignment: Alignment.center,
                      decoration: BoxDecoration(
                        color: Warna.container2,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: FittedBox(
                        child: Column(
                          children: [
                            Text(
                              '${a.tanggal.day}',
                              style: t.titleMedium?.copyWith(height: 1.1),
                            ),
                            Text(
                              bulanPendek(a.tanggal.month),
                              style: t.labelSmall,
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(a.judul, style: t.titleSmall),
                          Text(a.jenis, style: t.bodySmall),
                        ],
                      ),
                    ),
                    if (a.tautan != null)
                      IconButton(
                        tooltip: 'Daftar kegiatan',
                        onPressed: () => Get.find<PembukaTautan>().buka(
                          Uri.parse(a.tautan!),
                        ),
                        icon: Icon(Icons.open_in_new, color: Warna.primary),
                      ),
                  ],
                ),
              ),
            if (contoh) ...[
              const SizedBox(height: 6),
              Text(
                'Jadwal resmi menunggu konfirmasi pengelola.',
                style: t.bodySmall,
              ),
            ],
          ],
        ),
      );
    });
  }
}

class KartuRingkasan extends StatelessWidget {
  const KartuRingkasan({super.key});

  @override
  Widget build(BuildContext context) => Muat(
    ambil: Get.find<PortalData>().ringkasan,
    bangun: (r) {
      final t = Theme.of(context).textTheme;
      Widget angka(IconData i, int n, String ket) => Expanded(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(i, size: 22, color: Warna.primary),
            const SizedBox(height: 2),
            Text('$n', style: t.headlineSmall),
            Text(ket, style: t.bodySmall),
          ],
        ),
      );
      return KartuPortal(
        judul: 'Ringkasan monitoring',
        anak: Column(
          children: [
            Row(
              children: [
                angka(Icons.school_outlined, r.jumlah, 'Beasiswa S3 terbit'),
                angka(Icons.public, r.negaraLuar, 'Negara tujuan'),
              ],
            ),
            const SizedBox(height: 14),
            Row(
              children: [
                angka(
                  Icons.account_balance_outlined,
                  r.dalamNegeri,
                  'Dalam negeri',
                ),
                angka(
                  Icons.hourglass_bottom_rounded,
                  r.segeraTutup,
                  'Tutup dalam 30 hari',
                ),
              ],
            ),
          ],
        ),
      );
    },
  );
}

class DaftarButir extends StatelessWidget {
  const DaftarButir({
    super.key,
    required this.judul,
    required this.butir,
    this.nomor = false,
    this.kosong = '',
  });

  final String judul, kosong;
  final List<Butir> butir;
  final bool nomor;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return KartuPortal(
      judul: judul,
      anak: butir.isEmpty
          ? Text(kosong, style: t.bodyMedium)
          : Column(
              children: [
                for (final (i, b) in butir.indexed)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 7),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        if (nomor) ...[
                          CircleAvatar(
                            radius: 15,
                            backgroundColor: Warna.container3,
                            child: Text(
                              '${i + 1}',
                              style: t.labelLarge?.copyWith(
                                color: Warna.primary,
                              ),
                            ),
                          ),
                          const SizedBox(width: 12),
                        ],
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(b.judul, style: t.titleSmall),
                              const SizedBox(height: 2),
                              Text(b.isi, style: t.bodyMedium),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
    );
  }
}

/// Baris batang mendatar; panjangnya relatif terhadap nilai terbesar.
class DaftarBatang extends StatelessWidget {
  const DaftarBatang(this.isi, {super.key});

  final List<Batang> isi;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final maks = isi.fold(1, (m, x) => x.jumlah > m ? x.jumlah : m);
    return Column(
      children: [
        for (final x in isi)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(
              children: [
                SizedBox(
                  width: 116,
                  child: Text(
                    x.nilai,
                    style: t.titleSmall,
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: ExcludeSemantics(
                    child: Container(
                      height: 12,
                      alignment: Alignment.centerLeft,
                      decoration: BoxDecoration(
                        color: Warna.container2,
                        borderRadius: BorderRadius.circular(6),
                      ),
                      child: FractionallySizedBox(
                        widthFactor: x.jumlah / maks,
                        child: DecoratedBox(
                          decoration: BoxDecoration(
                            gradient: Gradien.pilihan,
                            borderRadius: BorderRadius.circular(6),
                          ),
                          child: const SizedBox.expand(),
                        ),
                      ),
                    ),
                  ),
                ),
                Container(
                  constraints: const BoxConstraints(minWidth: 38),
                  padding: const EdgeInsets.only(left: 8),
                  child: Text(
                    '${x.jumlah}',
                    textAlign: TextAlign.end,
                    style: t.titleSmall,
                  ),
                ),
              ],
            ),
          ),
      ],
    );
  }
}

/// Angka studi doktoral dosen dari laporan pengelola. Grafiknya mengikuti kolom yang dipilih pengelola.
class LaporanDosen extends StatelessWidget {
  const LaporanDosen({super.key});

  @override
  Widget build(BuildContext context) => Muat(
    ambil: Get.find<PortalData>().laporan,
    baris: 1,
    bangun: (l) {
      final t = Theme.of(context).textTheme;
      final waktu = l.diperbarui;
      if (l.grafik.isEmpty) {
        return KartuPortal(
          judul: 'Belum ada laporan masuk',
          anak: Text(
            'Kampus, tahap studi, dan progres dosen tampil di sini setelah pengelola mengunggah laporan. Yang ditampilkan hanya jumlah, tanpa nama perorangan.',
            style: t.bodyMedium,
          ),
        );
      }
      return Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('Studi doktoral dosen', style: t.titleLarge),
          Text(
            '${l.jumlahData} dosen dilaporkan${waktu == null ? '' : ', diperbarui ${formatTanggal(waktu)}'}',
            style: t.bodySmall,
          ),
          const SizedBox(height: 10),
          for (final g in l.grafik)
            KartuPortal(judul: g.judul, anak: DaftarBatang(g.isi)),
        ],
      );
    },
  );
}

class BerandaPortal extends StatelessWidget {
  const BerandaPortal({super.key, required this.onPindah});

  /// Indeks menu bawah.
  final ValueChanged<int> onPindah;

  void _buka(BuildContext context, int i) => switch (i) {
    0 => _halaman(context, const PemetaanPortal()),
    1 => onPindah(3),
    2 => onPindah(2),
    3 => _halaman(context, const KemitraanPortal()),
    4 => onPindah(1),
    _ => onPindah(4),
  };

  static void _halaman(BuildContext context, Widget h) =>
      Navigator.push(context, MaterialPageRoute<void>(builder: (_) => h));

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final gelap = Theme.of(context).brightness == Brightness.dark;
    return RefreshIndicator(
      onRefresh: () async {
        Get.find<PortalData>().segarkan();
        await Navigator.pushReplacement(
          context,
          PageRouteBuilder<void>(
            pageBuilder: (_, _, _) => const KerangkaPortal(),
          ),
        );
      },
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          KepalaPemandangan(
            sapaan: merekPortal,
            judul: namaPortal,
            keterangan: 'Roadmap, informasi, dan mentoring dosen infokom',
            aksi: [
              TombolLangit(
                ikon: gelap
                    ? Icons.light_mode_outlined
                    : Icons.dark_mode_outlined,
                tooltip: gelap
                    ? 'Pakai tampilan terang'
                    : 'Pakai tampilan gelap',
                onTap: () => Get.find<TemaController>().atur(
                  gelap ? ThemeMode.light : ThemeMode.dark,
                ),
              ),
            ],
            angka: [
              (
                ikon: Icons.school_rounded,
                angka: 'S3',
                label: 'Cari beasiswa',
                onTap: () => onPindah(1),
              ),
              (
                ikon: Icons.event_rounded,
                angka: '',
                label: 'Lihat agenda',
                onTap: () => onPindah(2),
              ),
            ],
          ),
          Padding(
            padding: _tepi.copyWith(top: 4),
            child: Column(
              children: [
                for (var i = 0; i < 6; i += 2)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: IntrinsicHeight(
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          for (final j in [i, i + 1]) ...[
                            if (j.isOdd) const SizedBox(width: 10),
                            Expanded(
                              child: Material(
                                borderRadius: BorderRadius.circular(20),
                                clipBehavior: Clip.antiAlias,
                                child: Ink(
                                  decoration: BoxDecoration(
                                    gradient: bidangPortal[j].$3,
                                  ),
                                  child: InkWell(
                                    onTap: () => _buka(context, j),
                                    child: Container(
                                      constraints: const BoxConstraints(
                                        minHeight: 100,
                                      ),
                                      padding: const EdgeInsets.all(14),
                                      child: Column(
                                        crossAxisAlignment:
                                            CrossAxisAlignment.start,
                                        mainAxisAlignment:
                                            MainAxisAlignment.spaceBetween,
                                        children: [
                                          Icon(
                                            bidangPortal[j].$1,
                                            color: Warna.putih,
                                            size: 27,
                                          ),
                                          const SizedBox(height: 10),
                                          Text(
                                            bidangPortal[j].$2,
                                            style: t.titleSmall?.copyWith(
                                              color: Warna.putih,
                                            ),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ),
                const SizedBox(height: 6),
                const KartuRingkasan(),
                const KartuAgenda(),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Kerangka halaman bidang yang dibuka dari menu bawah atau dari Beranda.
class HalamanPortal extends StatelessWidget {
  const HalamanPortal({
    super.key,
    required this.judul,
    required this.ket,
    required this.anak,
  });

  final String judul, ket;
  final List<Widget> anak;

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: Navigator.canPop(context)
        ? KepalaHalaman(judul)
        : AppBar(
            toolbarHeight: 64,
            title: Text(judul, style: Theme.of(context).textTheme.titleLarge),
          ),
    body: ListView(
      padding: _tepi.copyWith(top: 0),
      children: [
        Text(ket, style: Theme.of(context).textTheme.bodyMedium),
        const SizedBox(height: 14),
        ...anak,
      ],
    ),
  );
}

class KegiatanPortal extends StatelessWidget {
  const KegiatanPortal({super.key});

  @override
  Widget build(BuildContext context) => HalamanPortal(
    judul: 'Talk dan mentoring',
    ket: 'Jadwal talkshow, mentoring, dan boot camp, beserta arsip materinya.',
    anak: [
      const KartuAgenda(judul: 'Jadwal kegiatan'),
      _konten(
        (k) => Column(
          children: [
            DaftarButir(judul: 'Bentuk kegiatan', butir: k.mentoring),
            DaftarButir(
              judul: 'Arsip rekaman dan materi',
              butir: k.arsip,
              kosong: 'Rekaman dan materi tampil di sini setelah kegiatan berlangsung.',
            ),
          ],
        ),
      ),
    ],
  );
}

class PanduanPortal extends StatelessWidget {
  const PanduanPortal({super.key});

  @override
  Widget build(BuildContext context) => HalamanPortal(
    judul: 'Information hub',
    ket: 'Panduan pendaftaran dan jawaban untuk pertanyaan yang sering muncul.',
    anak: [
      _konten(
        (k) => Column(
          children: [
            DaftarButir(
              judul: 'Panduan dan prosedur',
              butir: k.panduan,
              nomor: true,
            ),
            KartuPortal(
              judul: 'Tanya jawab',
              anak: Theme(
                data: Theme.of(context)
                    .copyWith(dividerColor: Colors.transparent),
                child: Column(
                  children: [
                    for (final t in k.tanya)
                      ExpansionTile(
                        tilePadding: EdgeInsets.zero,
                        childrenPadding: const EdgeInsets.only(bottom: 12),
                        expandedCrossAxisAlignment: CrossAxisAlignment.start,
                        title: Text(
                          t.judul,
                          style: Theme.of(context).textTheme.titleSmall,
                        ),
                        children: [
                          Text(
                            t.isi,
                            style: Theme.of(context).textTheme.bodyMedium,
                          ),
                        ],
                      ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    ],
  );
}

class PemetaanPortal extends StatelessWidget {
  const PemetaanPortal({super.key});

  @override
  Widget build(BuildContext context) => HalamanPortal(
    judul: 'Pemetaan dosen',
    ket: 'Gambaran kualifikasi, minat riset, dan rencana studi lanjut.',
    anak: [
      const LaporanDosen(),
      _konten(
        (k) => DaftarButir(
          judul: 'Roadmap studi lanjut',
          butir: k.panduan,
          nomor: true,
        ),
      ),
    ],
  );
}

class KemitraanPortal extends StatelessWidget {
  const KemitraanPortal({super.key});

  @override
  Widget build(BuildContext context) => HalamanPortal(
    judul: 'Kemitraan',
    ket: 'Skema kerja sama dan universitas mitra dalam dan luar negeri.',
    anak: [
      _konten(
        (k) => Column(
          children: [
            DaftarButir(judul: 'Skema kerja sama', butir: k.skema),
            DaftarButir(
              judul: 'Universitas mitra',
              butir: k.mitra,
              kosong: 'Daftar universitas mitra dan prosedur pengajuannya menunggu data dari pengelola.',
            ),
          ],
        ),
      ),
    ],
  );
}

class StatistikPortal extends StatelessWidget {
  const StatistikPortal({super.key});

  @override
  Widget build(BuildContext context) => HalamanPortal(
    judul: 'Dashboard',
    ket: 'Perkembangan studi dosen dan statistik beasiswa S3.',
    anak: [
      const LaporanDosen(),
      const KartuRingkasan(),
      Muat(
        ambil: Get.find<PortalData>().ringkasan,
        bangun: (r) => KartuPortal(
          judul: 'Beasiswa S3 menurut negara',
          anak: DaftarBatang([
            for (final n in r.negara.take(10))
              (nilai: n.nama, jumlah: n.jumlah),
          ]),
        ),
      ),
    ],
  );
}
