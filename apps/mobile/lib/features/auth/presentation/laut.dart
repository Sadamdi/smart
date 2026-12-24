import 'dart:math' as math;
import 'dart:ui' show lerpDouble;

import 'package:flutter/material.dart';

import '../../../core/theme/app_theme.dart';

/// Laut malam dan Nyala untuk layar perkenalan, masuk, dan daftar (design/revamp/sambut.py).
/// Digambar langsung supaya mata, sayap, dan ombak bisa bergerak. Semua gerak berhingga, tidak ada yang berputar terus.

// Warna ilustrasi, sama di kedua mode karena lautnya selalu malam.
const _emas = Color(0xFFFFB627);
const _badan = Color(0xFF2F6FE0);
const _antena = Color(0xFF5B8FF0);
const _sayap = Color(0xFFCFDFFF);
const _topi = Color(0xFFA9C3FF);
const _lampu = Color(0xFFFFE7B0);
const _bola = Color(0xFF0B2A66);
const _ombakJauh = Color(0xFF123A86);
const _ombakTengah = Color(0xFF17489F);

/// Mimik Nyala sebagai angka, supaya peralihan antarmimik mulus.
@immutable
class MimikNyala {
  const MimikNyala({
    this.dx = 0,
    this.dy = 0,
    this.tutup = 0,
    this.girang = 0,
    this.bingung = 0,
    this.kacamata = 0,
  });

  /// Pergeseran bola mata pada kanvas 200.
  final double dx, dy;

  /// 0 sampai 1 untuk tiap mimik.
  final double tutup, girang, bingung, kacamata;

  static const senang = MimikNyala();
  static const tertutup = MimikNyala(tutup: 1);
  static const gembira = MimikNyala(girang: 1);
  static const heran = MimikNyala(dx: -3, dy: -5, bingung: 1);

  /// Melirik ke tulisan di bawahnya; makin panjang tulisannya, makin ke kanan.
  factory MimikNyala.lirik(int panjang) =>
      MimikNyala(dx: -5 + 10 * (panjang / 26).clamp(0.0, 1.0), dy: 5);

  MimikNyala berkacamata(bool ya) => MimikNyala(
    dx: dx,
    dy: dy,
    tutup: tutup,
    girang: girang,
    bingung: bingung,
    kacamata: ya ? 1 : 0,
  );

  static MimikNyala lerp(MimikNyala a, MimikNyala b, double t) {
    double l(double x, double y) => lerpDouble(x, y, t)!;
    return MimikNyala(
      dx: l(a.dx, b.dx),
      dy: l(a.dy, b.dy),
      tutup: l(a.tutup, b.tutup).clamp(0, 1),
      girang: l(a.girang, b.girang).clamp(0, 1),
      bingung: l(a.bingung, b.bingung).clamp(0, 1),
      kacamata: l(a.kacamata, b.kacamata).clamp(0, 1),
    );
  }

  @override
  bool operator ==(Object other) =>
      other is MimikNyala &&
      other.dx == dx &&
      other.dy == dy &&
      other.tutup == tutup &&
      other.girang == girang &&
      other.bingung == bingung &&
      other.kacamata == kacamata;

  @override
  int get hashCode => Object.hash(dx, dy, tutup, girang, bingung, kacamata);
}

/// Menggambar Nyala selebar [w] dengan sudut kiri atas di [asal]. [kepak] adalah sudut sayap.
void gambarNyala(
  Canvas kanvas,
  Offset asal,
  double w,
  MimikNyala m, {
  double kepak = 0,
}) {
  Paint isi(Color c, [double o = 1]) => Paint()..color = c.withValues(alpha: o);
  Paint garis(Color c, double tebal, [double o = 1]) => Paint()
    ..color = c.withValues(alpha: o)
    ..style = PaintingStyle.stroke
    ..strokeWidth = tebal
    ..strokeCap = StrokeCap.round;

  kanvas.save();
  kanvas.translate(asal.dx, asal.dy);
  kanvas.scale(w / 200);
  kanvas.drawCircle(const Offset(100, 164), 30, isi(_lampu));
  kanvas.drawPath(
    Path()
      ..moveTo(84, 52)
      ..quadraticBezierTo(78, 26, 62, 22)
      ..moveTo(116, 52)
      ..quadraticBezierTo(122, 26, 138, 22),
    garis(_antena, 5),
  );
  kanvas.drawCircle(const Offset(62, 22), 7, isi(_emas));
  kanvas.drawCircle(const Offset(138, 22), 7, isi(_emas));

  for (final arah in const [1.0, -1.0]) {
    kanvas.save();
    // Sayap kanan adalah cermin sayap kiri; porosnya di pangkal dekat badan.
    kanvas.translate(100, 0);
    kanvas.scale(arah, 1);
    kanvas.translate(-30, 104);
    kanvas.rotate(kepak);
    kanvas.translate(-70, -104);
    kanvas.drawPath(
      Path()
        ..moveTo(70, 98)
        ..cubicTo(30, 66, 12, 92, 24, 112)
        ..cubicTo(34, 128, 58, 122, 70, 112)
        ..close(),
      isi(_sayap),
    );
    kanvas.restore();
  }
  kanvas.drawPath(
    Path()
      ..moveTo(78, 138)
      ..quadraticBezierTo(100, 190, 122, 138)
      ..close(),
    isi(_emas),
  );
  kanvas.drawPath(
    Path()
      ..moveTo(58, 104)
      ..cubicTo(58, 76, 76, 62, 100, 62)
      ..cubicTo(124, 62, 142, 76, 142, 104)
      ..cubicTo(142, 134, 124, 150, 100, 150)
      ..cubicTo(76, 150, 58, 134, 58, 104)
      ..close(),
    isi(_badan),
  );

  const putih = Warna.putih;
  // Mata mengatup menjadi garis sebelum lengkung mata terpejam atau mata girang muncul.
  final buka = (1 - math.max(m.tutup, m.girang) * 1.6).clamp(0.0, 1.0);
  for (final x in const [82.0, 118.0]) {
    if (buka <= 0.02) break;
    kanvas.save();
    kanvas.translate(x, 102);
    kanvas.scale(1, buka);
    kanvas.clipPath(
      Path()..addOval(Rect.fromCircle(center: Offset.zero, radius: 13)),
    );
    kanvas.drawCircle(Offset.zero, 13, isi(putih));
    final pupil = Offset(m.dx + (x < 100 ? 2 : -2), 2 + m.dy);
    kanvas.drawCircle(pupil, 7, isi(_bola));
    kanvas.drawCircle(pupil + const Offset(3, -3), 2.5, isi(putih));
    kanvas.restore();
  }
  double lengkung(double v) => ((v - 0.5) * 2).clamp(0.0, 1.0);
  if (m.tutup > 0.5) {
    kanvas.drawPath(
      Path()
        ..moveTo(71, 101)
        ..quadraticBezierTo(82, 112, 93, 101)
        ..moveTo(107, 101)
        ..quadraticBezierTo(118, 112, 129, 101),
      garis(putih, 5, lengkung(m.tutup)),
    );
  }
  if (m.girang > 0.5) {
    kanvas.drawPath(
      Path()
        ..moveTo(72, 104)
        ..quadraticBezierTo(82, 92, 92, 104)
        ..moveTo(108, 104)
        ..quadraticBezierTo(118, 92, 128, 104),
      garis(putih, 5, lengkung(m.girang)),
    );
  }

  // Mulut: senyum menjadi lebar saat girang, bergelombang saat bingung, kecil saat terpejam.
  final senyum = 1.0 - math.max(m.girang, m.bingung);
  if (senyum > 0.02) {
    final l = 10 - 4 * m.tutup;
    kanvas.drawPath(
      Path()
        ..moveTo(100 - l, 122 + 3 * m.tutup)
        ..quadraticBezierTo(
          100,
          131 - 2 * m.tutup,
          100.0 + l,
          122 + 3 * m.tutup,
        ),
      garis(putih, 4, senyum),
    );
  }
  if (m.girang > 0.02) {
    kanvas.drawPath(
      Path()
        ..moveTo(87, 118)
        ..lineTo(113, 118)
        ..quadraticBezierTo(111, 134, 100, 134)
        ..quadraticBezierTo(89, 134, 87, 118)
        ..close(),
      isi(putih, m.girang),
    );
  }
  if (m.bingung > 0.02) {
    kanvas.drawPath(
      Path()
        ..moveTo(90, 127)
        ..quadraticBezierTo(96, 121, 101, 126)
        ..quadraticBezierTo(106, 131, 112, 126),
      garis(putih, 4, m.bingung),
    );
  }
  if (m.kacamata > 0.02) {
    // Kacamata turun dari atas topi ke mata.
    kanvas.save();
    kanvas.translate(0, -26 * (1 - m.kacamata));
    final k = garis(_emas, 4, m.kacamata);
    kanvas.drawCircle(const Offset(82, 102), 17, k);
    kanvas.drawCircle(const Offset(118, 102), 17, k);
    kanvas.drawPath(
      Path()
        ..moveTo(99, 100)
        ..quadraticBezierTo(100, 98, 101, 100),
      k,
    );
    kanvas.restore();
  }

  kanvas.drawPath(
    Path()
      ..moveTo(76, 66)
      ..lineTo(76, 76)
      ..quadraticBezierTo(100, 66, 124, 76)
      ..lineTo(124, 66)
      ..close(),
    isi(_topi),
  );
  kanvas.drawPath(
    Path()
      ..moveTo(100, 34)
      ..lineTo(148, 54)
      ..lineTo(100, 72)
      ..lineTo(52, 54)
      ..close(),
    isi(_topi),
  );
  kanvas.drawLine(
    const Offset(142, 57),
    const Offset(142, 82),
    garis(_emas, 4),
  );
  kanvas.drawCircle(const Offset(142, 86), 6, isi(_emas));
  kanvas.restore();
}

/// Bintang sebagai pecahan lebar dan tinggi langit, lalu jari-jarinya.
const _bintang = [
  (0.025, 0.36, 1.8),
  (0.82, 0.16, 1.6),
  (0.91, 0.38, 1.3),
  (0.03, 0.62, 1.4),
  (0.94, 0.66, 1.8),
  (0.60, 0.07, 1.3),
];

/// Bintang, cahaya di sekitar Nyala, dua ombak, dan pantulan cahaya. [geser] menggerakkan ombak dalam satuan
/// panjang gelombang; [langitDari] adalah batas atas langit, boleh di luar kanvas.
void gambarLaut(
  Canvas kanvas,
  Size ukuran, {
  required Offset pusat,
  required double jari,
  required double geser,
  double langitDari = 0,
}) {
  final w = ukuran.width, h = ukuran.height;
  Paint isi(Color c, double o) => Paint()..color = c.withValues(alpha: o);
  for (final (x, y, r) in _bintang) {
    kanvas.drawCircle(
      Offset(x * w, langitDari + y * (h - 90 - langitDari)),
      r,
      isi(Warna.heroTeks, 0.55),
    );
  }
  kanvas.drawCircle(pusat, jari * 1.9, isi(_badan, 0.14));
  kanvas.drawCircle(pusat, jari * 1.35, isi(const Color(0xFF4F86EE), 0.16));
  kanvas.drawCircle(pusat, jari * 0.85, isi(const Color(0xFF8FB4FF), 0.2));

  void ombak(double y, double panjang, double fase, Color warna) {
    final p = w * panjang;
    var x = -p * (fase % 1);
    final j = Path()..moveTo(x, y);
    while (x < w) {
      j
        ..quadraticBezierTo(x + p / 4, y - 9, x + p / 2, y)
        ..quadraticBezierTo(x + p * 3 / 4, y + 9, x + p, y);
      x += p;
    }
    j
      ..lineTo(x, h + 2)
      ..lineTo(-p, h + 2)
      ..close();
    kanvas.drawPath(j, Paint()..color = warna);
  }

  ombak(h - 84, 0.55, 0.35 + geser * 0.5, _ombakJauh);
  ombak(h - 56, 0.65, 0.7 + geser * 0.8, _ombakTengah);
  for (final (i, l, o) in const [
    (0, 96.0, 0.5),
    (1, 58.0, 0.35),
    (2, 28.0, 0.22),
  ]) {
    kanvas.drawRRect(
      RRect.fromRectAndRadius(
        Rect.fromCenter(
          center: Offset(
            pusat.dx + math.sin((geser + i) * math.pi) * 3,
            h - 60 + i * 11,
          ),
          width: l * math.min(1, jari / 92),
          height: 4,
        ),
        const Radius.circular(2),
      ),
      isi(_emas, o),
    );
  }
}

/// Pemandangan di atas lembar isian. Nyala muncul dari balik ombak, lalu bereaksi setiap [mimik] berganti:
/// melompat kecil, atau menggeleng bila bingung.
class LautNyala extends StatefulWidget {
  const LautNyala({super.key, required this.mimik, this.geleng = false});

  final MimikNyala mimik;

  /// Reaksi berupa gelengan, bukan lompatan.
  final bool geleng;

  @override
  State<LautNyala> createState() => _LautNyalaState();
}

class _LautNyalaState extends State<LautNyala> with TickerProviderStateMixin {
  late final _datang = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 900),
  );
  late final _ombak = AnimationController(
    vsync: this,
    duration: const Duration(seconds: 6),
  );
  late final _reaksi = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 620),
    value: 1,
  );
  late final _alih = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 220),
    value: 1,
  );
  late MimikNyala _dari = widget.mimik;
  bool _siap = false;

  bool get _tenang => MediaQuery.disableAnimationsOf(context);

  MimikNyala get _kini => MimikNyala.lerp(
    _dari,
    widget.mimik,
    Curves.easeOutCubic.transform(_alih.value),
  );

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_siap) return;
    _siap = true;
    if (_tenang) {
      _datang.value = 1;
      _ombak.value = 1;
    } else {
      _datang.forward();
      _ombak.forward();
    }
  }

  @override
  void didUpdateWidget(LautNyala lama) {
    super.didUpdateWidget(lama);
    if (lama.mimik == widget.mimik) return;
    _dari = MimikNyala.lerp(
      _dari,
      lama.mimik,
      Curves.easeOutCubic.transform(_alih.value),
    );
    if (_tenang) {
      _alih.value = 1;
      return;
    }
    _alih.forward(from: 0);
    // Bola mata yang mengikuti ketikan tidak perlu lompatan.
    final ganti =
        lama.mimik.tutup != widget.mimik.tutup ||
        lama.mimik.girang != widget.mimik.girang ||
        lama.mimik.bingung != widget.mimik.bingung ||
        lama.mimik.kacamata != widget.mimik.kacamata;
    if (ganti) _reaksi.forward(from: 0);
  }

  @override
  void dispose() {
    _datang.dispose();
    _ombak.dispose();
    _reaksi.dispose();
    _alih.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: RepaintBoundary(
      child: CustomPaint(
        size: Size.infinite,
        painter: _PelukisNyala(this, Warna.surface),
      ),
    ),
  );
}

class _PelukisNyala extends CustomPainter {
  _PelukisNyala(this.s, this.tepi)
    : geleng = s.widget.geleng,
      super(
        repaint: Listenable.merge([s._datang, s._ombak, s._reaksi, s._alih]),
      );

  final _LautNyalaState s;
  final Color tepi;
  final bool geleng;

  @override
  void paint(Canvas kanvas, Size ukuran) {
    final h = ukuran.height;
    // Ruang lapang: Nyala besar di tengah. Ruang sempit (papan ketik terbuka, formulir panjang): kecil di kanan.
    final lapang = ((h - 170) / 110).clamp(0.0, 1.0);
    final w = math.min(208.0, math.max(84.0, h - 44));
    final cx = lerpDouble(ukuran.width - 24 - w / 2, ukuran.width / 2, lapang)!;
    final r = s._reaksi.value, sisa = 1 - r;
    final datang = Curves.easeOutBack.transform(s._datang.value);
    final x = geleng ? math.sin(r * math.pi * 6) * 9 * sisa : 0.0;
    final y =
        (1 - datang) * 90 - (geleng ? 0 : math.sin(r * math.pi) * 12 * sisa);
    final asal = Offset(cx - w / 2 + x, h - 50 - w * 0.97 + y);

    gambarLaut(
      kanvas,
      ukuran,
      pusat: asal + Offset(w / 2, w * 0.55),
      jari: w * 0.56,
      geser: Curves.easeOutCubic.transform(s._ombak.value) * 0.9,
      langitDari: -130,
    );
    final kepak =
        math.sin(r * math.pi * 8) * 0.3 * sisa +
        math.sin(s._datang.value * math.pi * 7) * 0.3 * (1 - s._datang.value);
    gambarNyala(kanvas, asal, w, s._kini, kepak: kepak);
    // Ombak terdekat digambar paling akhir: Nyala muncul dari baliknya dan tepinya menyambung ke lembar isian.
    gambarOmbakTepi(
      kanvas,
      ukuran,
      tepi,
      Curves.easeOutCubic.transform(s._ombak.value) * 0.9,
    );
  }

  @override
  bool shouldRepaint(_PelukisNyala lama) => true;
}

/// Ombak terdekat, sewarna lembar di bawahnya.
void gambarOmbakTepi(Canvas kanvas, Size ukuran, Color warna, double geser) {
  final w = ukuran.width, h = ukuran.height, p = w * 0.78;
  final y = h - 12;
  var x = -p * ((0.2 + geser) % 1);
  final j = Path()..moveTo(x, y);
  while (x < w) {
    j
      ..quadraticBezierTo(x + p / 4, y - 9, x + p / 2, y)
      ..quadraticBezierTo(x + p * 3 / 4, y + 9, x + p, y);
    x += p;
  }
  j
    ..lineTo(x, h + 2)
    ..lineTo(-p, h + 2)
    ..close();
  kanvas.drawPath(j, Paint()..color = warna);
}
