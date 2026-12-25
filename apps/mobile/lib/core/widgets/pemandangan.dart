import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../features/beasiswa/domain/beasiswa.dart';
import '../format.dart';
import '../theme/app_theme.dart';
import 'gambar_beasiswa.dart';
import 'laut.dart';

/// Laut senja dan Nyala sebagai latar kepala layar utama. Nyala muncul dari balik air sekali, lalu diam.
class LatarSenja extends StatefulWidget {
  const LatarSenja({
    super.key,
    required this.mimik,
    this.lebarNyala = 150,
    this.letak = const Alignment(0.86, 0.3),
    this.air = 78,
  });

  final MimikNyala mimik;
  final double lebarNyala;

  /// Pusat Nyala terhadap kanvas.
  final Alignment letak;

  /// Tinggi permukaan air dari dasar kanvas.
  final double air;

  @override
  State<LatarSenja> createState() => _LatarSenjaState();
}

class _LatarSenjaState extends State<LatarSenja>
    with SingleTickerProviderStateMixin {
  late final _datang = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1600),
  );
  bool _siap = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_siap) return;
    _siap = true;
    if (MediaQuery.disableAnimationsOf(context)) {
      _datang.value = 1;
    } else {
      _datang.forward();
    }
  }

  @override
  void dispose() {
    _datang.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: RepaintBoundary(
      child: ClipRect(
        child: CustomPaint(
          size: Size.infinite,
          painter: _PelukisSenja(_datang, widget),
        ),
      ),
    ),
  );
}

class _PelukisSenja extends CustomPainter {
  _PelukisSenja(this.datang, this.w) : super(repaint: datang);

  final Animation<double> datang;
  final LatarSenja w;

  @override
  void paint(Canvas kanvas, Size u) {
    final t = datang.value;
    final naik = Curves.easeOutBack.transform((t / 0.55).clamp(0.0, 1.0));
    final l = w.lebarNyala;
    final pusat = w.letak.alongSize(Size(u.width - l, u.height - l));
    final asal = Offset(pusat.dx, pusat.dy + (1 - naik) * 70);
    gambarLaut(
      kanvas,
      u,
      pusat: asal + Offset(l / 2, l * 0.55),
      jari: l * 0.56,
      geser: Curves.easeOutCubic.transform(t) * 0.7,
      air: w.air,
    );
    gambarNyala(
      kanvas,
      asal,
      l,
      w.mimik,
      kepak: math.sin(t * math.pi * 10) * 0.3 * (1 - t),
    );
  }

  @override
  bool shouldRepaint(_PelukisSenja lama) =>
      lama.w.mimik != w.mimik || lama.w.lebarNyala != w.lebarNyala;
}

/// Satu angka di kepala layar, misalnya jumlah beasiswa yang memenuhi.
typedef AngkaKepala = ({
  IconData ikon,
  String angka,
  String label,
  VoidCallback? onTap,
});

/// Kepala layar utama: pemandangan, judul besar, dan angka penting. Bagian bawahnya tertutup lembar isi.
class KepalaPemandangan extends StatelessWidget {
  const KepalaPemandangan({
    super.key,
    this.sapaan = '',
    this.tertanam = false,
    required this.judul,
    required this.keterangan,
    this.mimik = MimikNyala.gembira,
    this.angka = const [],
    this.aksi = const [],
  });

  final String sapaan;

  /// Kartu membulat di dalam isi halaman, bukan kepala setinggi bilah status.
  final bool tertanam;
  final String judul;
  final String keterangan;
  final MimikNyala mimik;
  final List<AngkaKepala> angka;
  final List<Widget> aksi;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final isi = Stack(
      children: [
        Positioned.fill(child: LatarSenja(mimik: mimik)),
        Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (tertanam)
              const SizedBox(height: 16)
            else
              Padding(
                padding: EdgeInsets.fromLTRB(
                  20,
                  MediaQuery.paddingOf(context).top + 8,
                  12,
                  10,
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: Text(
                        sapaan,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: t.titleSmall?.copyWith(color: Warna.heroTeks),
                      ),
                    ),
                    ...aksi,
                  ],
                ),
              ),
            Padding(
              padding: const EdgeInsets.only(left: 20),
              child: FractionallySizedBox(
                alignment: Alignment.centerLeft,
                widthFactor: 0.6,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      judul,
                      style: t.headlineMedium?.copyWith(
                        color: Warna.putih,
                        height: 1.2,
                      ),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      keterangan,
                      style: t.bodyMedium?.copyWith(color: Warna.heroTeks),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 22),
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Row(
                children: [
                  for (final (i, a) in angka.indexed)
                    Padding(
                      padding: EdgeInsets.only(left: i == 0 ? 0 : 6),
                      child: _Pil(a, utama: i == 0),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            if (!tertanam) const TepiLembar(),
          ],
        ),
      ],
    );
    if (tertanam) {
      return ClipRRect(borderRadius: BorderRadius.circular(24), child: isi);
    }
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: isi,
    );
  }
}

/// Tepi atas lembar isi yang membulat, menyambung ke latar halaman di bawahnya.
class TepiLembar extends StatelessWidget {
  const TepiLembar({super.key});

  @override
  Widget build(BuildContext context) => Container(
    height: 26,
    decoration: BoxDecoration(
      color: Warna.surface,
      borderRadius: const BorderRadius.vertical(top: Radius.circular(26)),
    ),
  );
}

class _Pil extends StatelessWidget {
  const _Pil(this.a, {required this.utama});

  final AngkaKepala a;
  final bool utama;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final warna = utama ? Warna.diAksi : Warna.putih;
    return Semantics(
      button: a.onTap != null,
      label: '${a.angka} ${a.label}',
      excludeSemantics: true,
      child: Material(
        type: MaterialType.transparency,
        child: Ink(
          decoration: BoxDecoration(
            gradient: utama ? Gradien.aksi : null,
            color: utama ? null : TokenTerang.nila,
            borderRadius: BorderRadius.circular(20),
          ),
          child: InkWell(
            borderRadius: BorderRadius.circular(20),
            onTap: a.onTap,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 9),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(a.ikon, size: 16, color: warna),
                  const SizedBox(width: 5),
                  Text(a.angka, style: t.titleMedium?.copyWith(color: warna)),
                  const SizedBox(width: 4),
                  Text(a.label, style: t.bodySmall?.copyWith(color: warna)),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Tombol bulat di atas pemandangan gelap.
class TombolLangit extends StatelessWidget {
  const TombolLangit({
    super.key,
    required this.ikon,
    required this.tooltip,
    required this.onTap,
    this.lencana = 0,
  });

  final IconData ikon;
  final String tooltip;
  final VoidCallback? onTap;
  final int lencana;

  @override
  Widget build(BuildContext context) => IconButton(
    tooltip: tooltip,
    onPressed: onTap,
    style: IconButton.styleFrom(
      fixedSize: const Size(44, 44),
      backgroundColor: TokenTerang.nila,
      foregroundColor: Warna.putih,
      disabledForegroundColor: Warna.heroTeks.withValues(alpha: 0.5),
    ),
    icon: Badge(
      isLabelVisible: lencana > 0,
      label: Text(lencana > 99 ? '99+' : '$lencana'),
      backgroundColor: Warna.aksi,
      textColor: Warna.diAksi,
      child: Icon(ikon, size: 22),
    ),
  );
}

/// Pintasan berbentuk pil yang digeser mendatar di bawah kepala layar utama.
class DeretPintasan extends StatelessWidget {
  const DeretPintasan(this.butir, {super.key});

  final List<({Widget? depan, IconData? ikon, String label, VoidCallback aksi})>
  butir;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Row(
        children: [
          for (final (i, b) in butir.indexed)
            Padding(
              padding: EdgeInsets.only(left: i == 0 ? 0 : 8),
              child: Material(
                color: Warna.kartu,
                shape: StadiumBorder(
                  side: BorderSide(
                    color: Warna.gelap ? Colors.transparent : Warna.container3,
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: InkWell(
                  onTap: b.aksi,
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(8, 7, 16, 7),
                    child: Row(
                      children: [
                        b.depan ??
                            Container(
                              width: 30,
                              height: 30,
                              decoration: BoxDecoration(
                                gradient: Gradien.kartu(i),
                                shape: BoxShape.circle,
                              ),
                              child: Icon(b.ikon, size: 17, color: Warna.putih),
                            ),
                        const SizedBox(width: 8),
                        Text(b.label, style: t.titleSmall),
                      ],
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

/// Kartu besar bergradien untuk pilihan utama: penyelenggara, nama, tenggat, dan syarat yang sudah terpenuhi.
class KartuSorot extends StatelessWidget {
  const KartuSorot({
    super.key,
    required this.beasiswa,
    required this.onBuka,
    this.kelayakan,
    this.urutan = 0,
    this.tersimpan = false,
    this.onSimpan,
  });

  final BeasiswaRingkas beasiswa;
  final Kelayakan? kelayakan;
  final VoidCallback onBuka;
  final int urutan;
  final bool tersimpan;
  final VoidCallback? onSimpan;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final b = beasiswa;
    final sisa = b.tenggat == null ? null : sisaHari(b.tenggat!);
    final k = kelayakan ?? b.kelayakan;
    final ada = k != null && k.adaSyarat;
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Material(
        type: MaterialType.transparency,
        child: Ink(
          decoration: BoxDecoration(
            gradient: Gradien.kartu(urutan),
            borderRadius: BorderRadius.circular(24),
          ),
          child: InkWell(
            borderRadius: BorderRadius.circular(24),
            onTap: onBuka,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 14, 14, 16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      GambarBeasiswa(b, ukuran: 40),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          b.penyelenggara ?? 'Penyelenggara belum tercatat',
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: t.bodySmall?.copyWith(color: Warna.heroTeks),
                        ),
                      ),
                      if (onSimpan != null)
                        IconButton(
                          tooltip: tersimpan
                              ? 'Hapus dari tersimpan'
                              : 'Simpan beasiswa',
                          onPressed: onSimpan,
                          style: IconButton.styleFrom(
                            backgroundColor: const Color(0x29FFFFFF),
                          ),
                          icon: Icon(
                            tersimpan
                                ? Icons.bookmark_rounded
                                : Icons.bookmark_border_rounded,
                            size: 21,
                            color: tersimpan ? Warna.aksi : Warna.putih,
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  Text(
                    b.nama,
                    maxLines: 3,
                    overflow: TextOverflow.ellipsis,
                    style: t.titleLarge?.copyWith(color: Warna.putih),
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                const Icon(
                                  Icons.schedule_rounded,
                                  size: 16,
                                  color: Warna.tenggat,
                                ),
                                const SizedBox(width: 5),
                                Flexible(
                                  child: Text(
                                    sisa == null
                                        ? 'Tenggat belum diumumkan'
                                        : sisa <= 0
                                        ? 'Hari ini'
                                        : '$sisa hari lagi',
                                    style: t.titleSmall?.copyWith(
                                      color: Warna.tenggat,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                            if (ada) ...[
                              const SizedBox(height: 2),
                              Text(
                                '${k.terpenuhi} dari ${k.total} syarat terpenuhi',
                                style: t.bodySmall?.copyWith(
                                  color: Warna.putih,
                                ),
                              ),
                            ],
                          ],
                        ),
                      ),
                      const SizedBox(width: 12),
                      ExcludeSemantics(
                        child: _Cincin(ada ? k.terpenuhi / k.total : 0),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Panah buka dengan cincin syarat: bagian kuning adalah syarat yang sudah terpenuhi.
class _Cincin extends StatelessWidget {
  const _Cincin(this.bagian);

  final double bagian;

  @override
  Widget build(BuildContext context) => SizedBox.square(
    dimension: 52,
    child: Stack(
      alignment: Alignment.center,
      children: [
        SizedBox.square(
          dimension: 50,
          child: CircularProgressIndicator(
            value: bagian,
            strokeWidth: 3,
            color: Warna.aksi,
            backgroundColor: const Color(0x40FFFFFF),
            strokeCap: StrokeCap.round,
          ),
        ),
        Container(
          width: 38,
          height: 38,
          decoration: const BoxDecoration(
            gradient: Gradien.aksi,
            shape: BoxShape.circle,
          ),
          child: const Icon(
            Icons.arrow_forward_rounded,
            size: 21,
            color: Warna.diAksi,
          ),
        ),
      ],
    ),
  );
}

/// Pilihan lingkup di atas latar gelap: yang aktif kuning. Dipakai Jelajah.
class TabLingkup extends StatelessWidget {
  const TabLingkup({
    super.key,
    required this.nilai,
    required this.pilihan,
    required this.onPilih,
  });

  final String nilai;
  final List<({String kode, String label, int? jumlah})> pilihan;
  final ValueChanged<String> onPilih;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Semantics(
      container: true,
      label: 'Lingkup beasiswa',
      child: DecoratedBox(
        decoration: BoxDecoration(
          color: TokenTerang.langitA.withValues(alpha: 0.55),
          borderRadius: BorderRadius.circular(18),
        ),
        child: Row(
          children: [
            for (final p in pilihan)
              Expanded(
                child: Semantics(
                  button: true,
                  selected: p.kode == nilai,
                  child: InkWell(
                    borderRadius: BorderRadius.circular(18),
                    onTap: () => onPilih(p.kode),
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 180),
                      constraints: const BoxConstraints(minHeight: 48),
                      padding: const EdgeInsets.symmetric(
                        horizontal: 6,
                        vertical: 5,
                      ),
                      decoration: BoxDecoration(
                        gradient: p.kode == nilai ? Gradien.aksi : null,
                        borderRadius: BorderRadius.circular(18),
                      ),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          FittedBox(
                            fit: BoxFit.scaleDown,
                            child: Text(
                              p.label,
                              maxLines: 1,
                              style: t.titleSmall?.copyWith(
                                color: p.kode == nilai
                                    ? Warna.diAksi
                                    : Warna.putih,
                              ),
                            ),
                          ),
                          if (p.jumlah != null)
                            Text(
                              '${p.jumlah}',
                              style: t.bodySmall?.copyWith(
                                color: p.kode == nilai
                                    ? Warna.diAksi
                                    : Warna.heroTeks,
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
