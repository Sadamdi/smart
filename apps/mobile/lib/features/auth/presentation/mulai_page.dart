import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/laut.dart';

const _adegan = [
  (
    judul: 'Beasiswa resmi dari banyak negara',
    ket: 'Nyala memantau laman penyelenggara, jadi kamu tidak perlu membukanya satu per satu.',
  ),
  (
    judul: 'Jelas kenapa sesuai untukmu',
    ket: 'Setiap syarat diperiksa dengan profilmu. Yang masih kurang juga ditunjukkan.',
  ),
  (
    judul: 'Ingat tenggat sebelum terlewat',
    ket: 'Simpan beasiswa, lalu SMART mengingatkan berkas dan batas waktunya.',
  ),
];

/// Kanvas peraga. Mengecil utuh di layar pendek, jadi susunannya tidak pernah saling menutup.
const _kanvas = Size(390, 292);

/// Tempat Nyala pada kanvas (kiri, atas, lebar) di tiap adegan.
const _tempat = [
  (111.0, 72.0, 168.0),
  (222.0, 118.0, 150.0),
  (14.0, 130.0, 150.0),
];
const _mimik = [
  MimikNyala.senang,
  MimikNyala(dx: -5, dy: 0),
  MimikNyala.gembira,
];

/// Perkenalan tiga adegan sebelum masuk. Lautnya satu dan menerus: menggeser halaman menggeser ombak dan
/// memindahkan Nyala, sementara tiap adegan memperagakan satu manfaat.
class MulaiPage extends StatefulWidget {
  const MulaiPage({super.key});

  @override
  State<MulaiPage> createState() => _MulaiPageState();
}

class _MulaiPageState extends State<MulaiPage> with TickerProviderStateMixin {
  /// Halaman sebagai angka 0 sampai 2; pecahan berarti sedang digeser.
  late final _hal = AnimationController(vsync: this, upperBound: 2);

  /// Urutan munculnya isi tiap adegan, berjalan sekali saat adegannya pertama dibuka.
  late final _muncul = [
    for (var i = 0; i < 3; i++)
      AnimationController(
        vsync: this,
        duration: const Duration(milliseconds: 1500),
      ),
  ];
  int _kini = 0;
  bool _siap = false;

  bool get _tenang => MediaQuery.disableAnimationsOf(context);

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_siap) return;
    _siap = true;
    _peragakan(0);
  }

  @override
  void dispose() {
    _hal.dispose();
    for (final c in _muncul) {
      c.dispose();
    }
    super.dispose();
  }

  void _peragakan(int i) {
    if (_tenang) {
      _muncul[i].value = 1;
    } else if (_muncul[i].value == 0) {
      _muncul[i].forward();
    }
  }

  void _ke(int i) {
    final tuju = i.clamp(0, 2);
    if (tuju != _kini) setState(() => _kini = tuju);
    if (_tenang) {
      _hal.value = tuju.toDouble();
    } else {
      _hal.animateTo(
        tuju.toDouble(),
        duration: const Duration(milliseconds: 420),
        curve: Curves.easeOutCubic,
      );
    }
    _peragakan(tuju);
  }

  void _lepas(DragEndDetails d) {
    final v = d.primaryVelocity ?? 0;
    _ke(
      v.abs() > 300
          ? (v < 0 ? _hal.value.ceil() : _hal.value.floor())
          : _hal.value.round(),
    );
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final akhir = _kini == 2;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: PopScope(
        canPop: _kini == 0,
        onPopInvokedWithResult: (keluar, _) {
          if (!keluar) _ke(_kini - 1);
        },
        child: Scaffold(
          body: LayoutBuilder(
            builder: (context, layar) => GestureDetector(
              behavior: HitTestBehavior.opaque,
              onHorizontalDragUpdate: (d) =>
                  _hal.value -= d.primaryDelta! / layar.maxWidth,
              onHorizontalDragEnd: _lepas,
              onHorizontalDragCancel: () => _ke(_hal.value.round()),
              child: Column(
                children: [
                  Expanded(
                    child: LayoutBuilder(
                      builder: (context, c) => SingleChildScrollView(
                        child: ConstrainedBox(
                          constraints: BoxConstraints(minHeight: c.maxHeight),
                          child: IntrinsicHeight(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.stretch,
                              children: [
                                Expanded(child: _langit(context, akhir)),
                                Padding(
                                  padding: const EdgeInsets.fromLTRB(
                                    24,
                                    8,
                                    24,
                                    4,
                                  ),
                                  child: _teks(t),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                  // Di luar gulungan: tombolnya selalu terlihat, juga di layar pendek dan huruf besar.
                  Padding(
                    padding: EdgeInsets.fromLTRB(
                      24,
                      12,
                      24,
                      20 + MediaQuery.paddingOf(context).bottom,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        _titik(),
                        const SizedBox(height: 16),
                        _tombol(akhir, sebaris: layar.maxWidth >= 600),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _tombol(bool akhir, {required bool sebaris}) {
    final utama = FilledButton(
      onPressed: () => akhir ? context.go('/daftar') : _ke(_kini + 1),
      child: Text(akhir ? 'Buat akun' : 'Lanjut'),
    );
    final kedua = OutlinedButton(
      style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(52)),
      onPressed: () => context.go('/masuk'),
      child: const Text('Saya sudah punya akun'),
    );
    return sebaris
        ? Row(
            children: [
              Expanded(child: utama),
              const SizedBox(width: 12),
              Expanded(child: kedua),
            ],
          )
        : Column(children: [utama, const SizedBox(height: 10), kedua]);
  }

  Widget _langit(BuildContext context, bool akhir) {
    final atas = MediaQuery.paddingOf(context).top + 14;
    return ConstrainedBox(
      constraints: BoxConstraints(minHeight: atas + 250),
      child: ColoredBox(
        color: Warna.hero,
        child: ClipRect(
          child: Stack(
            children: [
              Positioned.fill(
                child: RepaintBoundary(
                  child: CustomPaint(
                    painter: _PelukisMulai(
                      _hal,
                      _muncul,
                      Warna.surface,
                      atas + 48,
                    ),
                  ),
                ),
              ),
              Positioned.fill(
                top: atas + 48,
                bottom: _dasar,
                child: ExcludeSemantics(
                  child: FittedBox(
                    child: SizedBox.fromSize(
                      size: _kanvas,
                      // Tulisan di peraga adalah gambar; ukurannya mengikuti kanvas, bukan setelan huruf.
                      child: MediaQuery.withNoTextScaling(
                        child: Stack(
                          clipBehavior: Clip.none,
                          children: [
                            for (var i = 0; i < 3; i++)
                              Positioned.fill(child: _peraga(i)),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              Positioned(
                left: 24,
                right: 12,
                top: atas,
                child: SizedBox(
                  height: 48,
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      SvgPicture.asset(
                        'assets/tulisan-putih.svg',
                        height: 32,
                        semanticsLabel: 'SMART',
                      ),
                      if (!akhir)
                        TextButton(
                          style: TextButton.styleFrom(
                            foregroundColor: Warna.putih,
                          ),
                          onPressed: () => context.go('/daftar'),
                          child: const Text('Lewati'),
                        ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  /// Isi adegan [i] ikut bergeser bersama jari dan memudar saat menjauh.
  Widget _peraga(int i) => AnimatedBuilder(
    animation: Listenable.merge([_hal, _muncul[i]]),
    builder: (context, _) {
      final jauh = i - _hal.value;
      if (jauh.abs() >= 1) return const SizedBox.shrink();
      final m = _muncul[i].value;
      return Opacity(
        opacity: (1 - jauh.abs() * 1.4).clamp(0.0, 1.0),
        child: Transform.translate(
          offset: Offset(jauh * _kanvas.width, 0),
          child: switch (i) {
            0 => _Negara(m),
            1 => _Syarat(m),
            _ => _Tenggat(m),
          },
        ),
      );
    },
  );

  /// Ketiga teks ditumpuk supaya tinggi ruangnya sama dan tombol di bawahnya tidak bergeser.
  Widget _teks(TextTheme t) => AnimatedBuilder(
    animation: _hal,
    builder: (context, _) => Stack(
      children: [
        for (final (i, a) in _adegan.indexed)
          ExcludeSemantics(
            excluding: i != _kini,
            child: Opacity(
              opacity: (1 - (i - _hal.value).abs() * 2).clamp(0.0, 1.0),
              child: Transform.translate(
                offset: Offset((i - _hal.value) * 60, 0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Semantics(
                      header: true,
                      child: Text(
                        a.judul,
                        style: t.headlineMedium?.copyWith(
                          fontSize: MediaQuery.sizeOf(context).width < 360
                              ? 21
                              : 25,
                          height: 1.25,
                        ),
                      ),
                    ),
                    const SizedBox(height: 8),
                    Text(a.ket, style: t.bodyMedium?.copyWith(height: 1.5)),
                  ],
                ),
              ),
            ),
          ),
      ],
    ),
  );

  Widget _titik() => Semantics(
    label: 'Bagian ${_kini + 1} dari 3',
    child: AnimatedBuilder(
      animation: _hal,
      builder: (context, _) => Row(
        children: [
          for (var i = 0; i < 3; i++)
            () {
              final dekat = (1 - (i - _hal.value).abs()).clamp(0.0, 1.0);
              return Container(
                width: 8 + 18 * dekat,
                height: 8,
                margin: const EdgeInsets.only(right: 7),
                decoration: BoxDecoration(
                  color: Color.lerp(Warna.outline, Warna.primary, dekat),
                  borderRadius: BorderRadius.circular(4),
                ),
              );
            }(),
        ],
      ),
    ),
  );
}

/// Tinggi laut di bawah kanvas peraga.
const _dasar = 70.0;

class _PelukisMulai extends CustomPainter {
  _PelukisMulai(this.hal, this.muncul, this.tepi, this.atas)
    : super(repaint: Listenable.merge([hal, ...muncul]));

  final Animation<double> hal;
  final List<Animation<double>> muncul;
  final Color tepi;
  final double atas;

  @override
  void paint(Canvas kanvas, Size u) {
    final i = hal.value.floor().clamp(0, 1);
    final f = Curves.easeInOut.transform((hal.value - i).clamp(0.0, 1.0));
    final (ax, ay, aw) = _tempat[i];
    final (bx, by, bw) = _tempat[i + 1];
    double l(double a, double b) => a + (b - a) * f;
    // Rumus yang sama dengan FittedBox pada kanvas peraga.
    final ruang = u.height - atas - _dasar;
    final s = math.min(u.width / _kanvas.width, ruang / _kanvas.height);
    final asalKanvas = Offset(
      (u.width - _kanvas.width * s) / 2,
      atas + (ruang - _kanvas.height * s) / 2,
    );
    final datang = Curves.easeOutBack.transform(
      (muncul[0].value * 2).clamp(0.0, 1.0),
    );
    // Di antara dua adegan Nyala terbang melengkung.
    final naik = math.sin(f * math.pi) * 34 - (1 - datang) * 150;
    final w = l(aw, bw) * s;
    final asal = asalKanvas + Offset(l(ax, bx), l(ay, by) - naik) * s;
    final awal = Curves.easeOutCubic.transform(muncul[0].value) * 0.4;
    final geser = awal + hal.value * 0.6;
    gambarLaut(
      kanvas,
      u,
      pusat: asal + Offset(w / 2, w * 0.68),
      jari: 92 * s,
      geser: geser,
      langitDari: 40,
    );
    gambarNyala(
      kanvas,
      asal,
      w,
      MimikNyala.lerp(_mimik[i], _mimik[i + 1], f),
      kepak:
          math.sin(f * math.pi * 6) * 0.3 +
          math.sin(muncul[0].value * math.pi * 9) * 0.3 * (1 - muncul[0].value),
    );
    gambarOmbakTepi(kanvas, u, tepi, geser);
  }

  @override
  bool shouldRepaint(_PelukisMulai lama) =>
      lama.tepi != tepi || lama.atas != atas;
}

/// Bagian [dari] sampai [sampai] dari urutan, dengan [kurva].
double _tahap(
  double v,
  double dari,
  double sampai, [
  Curve kurva = Curves.easeOutCubic,
]) => kurva.transform(((v - dari) / (sampai - dari)).clamp(0.0, 1.0));

BoxDecoration _putih([Color warna = Warna.putih]) =>
    BoxDecoration(color: warna, borderRadius: BorderRadius.circular(18));

// Kartu peraga selalu terang karena berada di atas laut malam.
const _tinta = Color(0xFF0B1F44);
const _tintaDua = Color(0xFF54637F);
const _hijau = Color(0xFF14744A);
const _jingga = Color(0xFF8A5A00);
const _kuning = Color(0xFFFFB627);

Text _tulis(
  String s, {
  double ukuran = 14,
  Color warna = _tinta,
  FontWeight tebal = FontWeight.w700,
}) => Text(
  s,
  maxLines: 1,
  style: TextStyle(fontSize: ukuran, color: warna, fontWeight: tebal),
);

/// Adegan 1: ubin negara keluar dari cahaya Nyala ke tempatnya masing-masing.
class _Negara extends StatelessWidget {
  const _Negara(this.v);

  final double v;

  static const _ubin = [
    ('Jepang', 26.0, 24.0, -0.087),
    ('Prancis', 246.0, 2.0, 0.087),
    ('Jerman', 268.0, 142.0, -0.07),
    ('Indonesia', 8.0, 160.0, 0.07),
  ];

  @override
  Widget build(BuildContext context) => Stack(
    clipBehavior: Clip.none,
    children: [
      for (final (i, (nama, x, y, putar)) in _ubin.indexed)
        () {
          final p = _tahap(
            v,
            0.3 + i * 0.1,
            0.65 + i * 0.1,
            Curves.easeOutBack,
          );
          return Positioned(
            left: 140 + (x - 140) * p,
            top: 150 + (y - 150) * p,
            child: Opacity(
              opacity: _tahap(v, 0.3 + i * 0.1, 0.45 + i * 0.1),
              child: Transform.scale(
                scale: 0.4 + 0.6 * p,
                child: Transform.rotate(
                  angle: putar * p,
                  child: Container(
                    height: 44,
                    padding: const EdgeInsets.symmetric(horizontal: 12),
                    decoration: _putih(),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        CustomPaint(
                          size: const Size(27, 18),
                          painter: _PelukisBendera(nama),
                        ),
                        const SizedBox(width: 9),
                        _tulis(nama, ukuran: 13),
                      ],
                    ),
                  ),
                ),
              ),
            ),
          );
        }(),
    ],
  );
}

/// Bendera digambar sendiri supaya perkenalan tetap lengkap tanpa jaringan.
class _PelukisBendera extends CustomPainter {
  const _PelukisBendera(this.nama);

  final String nama;

  @override
  void paint(Canvas kanvas, Size u) {
    void kotak(Rect r, int warna) =>
        kanvas.drawRect(r, Paint()..color = Color(warna));
    kanvas.clipRRect(
      RRect.fromRectAndRadius(Offset.zero & u, const Radius.circular(3)),
    );
    kotak(Offset.zero & u, 0xFFFFFFFF);
    switch (nama) {
      case 'Jepang':
        kanvas.drawCircle(
          u.center(Offset.zero),
          u.height * 0.3,
          Paint()..color = const Color(0xFFBC002D),
        );
      case 'Indonesia':
        kotak(Rect.fromLTWH(0, 0, u.width, u.height / 2), 0xFFE70011);
      case 'Prancis':
        kotak(Rect.fromLTWH(0, 0, u.width / 3, u.height), 0xFF0055A4);
        kotak(
          Rect.fromLTWH(u.width * 2 / 3, 0, u.width / 3, u.height),
          0xFFEF4135,
        );
      case 'Jerman':
        for (final (i, w) in const [
          0xFF111111,
          0xFFDD0000,
          0xFFFFCE00,
        ].indexed) {
          kotak(Rect.fromLTWH(0, i * u.height / 3, u.width, u.height / 3), w);
        }
    }
    kanvas.drawRRect(
      RRect.fromRectAndRadius(Offset.zero & u, const Radius.circular(3)),
      Paint()
        ..color = const Color(0x260B1F44)
        ..style = PaintingStyle.stroke,
    );
  }

  @override
  bool shouldRepaint(_PelukisBendera lama) => lama.nama != nama;
}

/// Adegan 2: syarat diperiksa satu per satu, yang kurang tetap ditunjukkan.
class _Syarat extends StatelessWidget {
  const _Syarat(this.v);

  final double v;

  static const _baris = [
    ('IPK 3,62', 'minimal 3,25', true),
    ('Semester 5', 'batas 7', true),
    ('Skor IELTS', 'belum ada', false),
  ];

  @override
  Widget build(BuildContext context) {
    final naik = _tahap(v, 0, 0.3);
    return Stack(
      clipBehavior: Clip.none,
      children: [
        Positioned(
          left: 28,
          top: 10 + 24 * (1 - naik),
          width: 230,
          child: Opacity(
            opacity: naik,
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: _putih(),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  _tulis(
                    'Contoh pemeriksaan',
                    ukuran: 12,
                    warna: _tintaDua,
                    tebal: FontWeight.w500,
                  ),
                  for (final (i, (nama, batas, penuh)) in _baris.indexed)
                    Padding(
                      padding: const EdgeInsets.only(top: 11),
                      child: Row(
                        children: [
                          Transform.scale(
                            scale: _tahap(
                              v,
                              0.3 + i * 0.2,
                              0.5 + i * 0.2,
                              Curves.easeOutBack,
                            ),
                            child: Icon(
                              penuh
                                  ? Icons.check_circle_rounded
                                  : Icons.error_rounded,
                              size: 19,
                              color: penuh ? _hijau : _jingga,
                            ),
                          ),
                          const SizedBox(width: 9),
                          Expanded(child: _tulis(nama)),
                          _tulis(
                            batas,
                            ukuran: 12,
                            warna: penuh ? _tintaDua : _jingga,
                            tebal: FontWeight.w500,
                          ),
                        ],
                      ),
                    ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }
}

/// Adegan 3: tenggat ditandai di kalender, lalu pengingatnya turun.
class _Tenggat extends StatelessWidget {
  const _Tenggat(this.v);

  final double v;

  @override
  Widget build(BuildContext context) {
    final naik = _tahap(v, 0, 0.3);
    final tanda = _tahap(v, 0.3, 0.55, Curves.easeOutBack);
    final ingat = _tahap(v, 0.55, 0.85, Curves.easeOutBack);
    return Stack(
      clipBehavior: Clip.none,
      children: [
        Positioned(
          left: 98,
          top: 4 + 24 * (1 - naik),
          width: 264,
          child: Opacity(
            opacity: naik,
            child: Container(
              padding: const EdgeInsets.all(12),
              decoration: _putih(),
              child: Row(
                children: [
                  for (final (i, h) in 'SSRKJSM'.split('').indexed)
                    Expanded(
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          if (i == 4)
                            Transform.scale(
                              scale: tanda,
                              child: Container(
                                height: 48,
                                decoration: _putih(_kuning),
                              ),
                            ),
                          SizedBox(
                            height: 48,
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                _tulis(
                                  h,
                                  ukuran: 12,
                                  warna: i == 4 ? _tinta : _tintaDua,
                                  tebal: FontWeight.w500,
                                ),
                                _tulis('${14 + i}'),
                              ],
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
        Positioned(
          left: 122,
          top: 60 + 32 * ingat,
          width: 256,
          child: Opacity(
            opacity: _tahap(v, 0.55, 0.7),
            child: Container(
              padding: const EdgeInsets.all(14),
              decoration: _putih(_kuning),
              child: Row(
                children: [
                  const Icon(Icons.alarm_rounded, size: 22, color: _tinta),
                  const SizedBox(width: 11),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        _tulis('Tutup 3 hari lagi'),
                        _tulis(
                          'Transkrip belum diunggah',
                          ukuran: 12,
                          tebal: FontWeight.w500,
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }
}
