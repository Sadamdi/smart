import 'dart:math' as math;

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';

import '../../../core/bola_dunia.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/bendera.dart';
import '../../../core/widgets/logo.dart';
import '../domain/beasiswa.dart';

const _terbang = Duration(milliseconds: 650);

/// Bola berputar pelan sampai disentuh, paling lama sekian.
const _putarSendiri = Duration(seconds: 30);
const _derajatPerDetik = 4.0;

/// Bola dunia yang bisa diputar. Hanya negara yang punya beasiswa terbit yang berwarna, berangka, dan bisa dipilih.
/// Pembaca layar memakai daftar negara di bawahnya, yang memuat pilihan yang sama.
class BolaDunia extends StatefulWidget {
  const BolaDunia({
    super.key,
    required this.daftar,
    required this.onPilih,
    this.peta,
  });

  final List<NegaraTujuan> daftar;
  final ValueChanged<String> onPilih;

  /// Diisi pada uji; aplikasi memuatnya dari aset.
  final PetaDunia? peta;

  @override
  State<BolaDunia> createState() => BolaDuniaState();
}

class _Gerak {
  _Gerak(this.lama, this.dari, this.ke, {this.tujuan, this.selesai});

  Duration? mulai;
  final Duration lama;
  final Pandangan dari, ke;
  final String? tujuan;
  final VoidCallback? selesai;
}

class BolaDuniaState extends State<BolaDunia>
    with SingleTickerProviderStateMixin {
  static Future<PetaDunia>? _muat;

  /// Pandangan terakhir, agar bola tidak kembali ke awal sesudah digulir keluar layar.
  static Pandangan? _terakhir;

  @visibleForTesting
  static void lupakanPandangan() => _terakhir = null;

  late final Ticker _ticker = createTicker(_langkah);
  final _gambar = ValueNotifier(0);
  final _tengah = ValueNotifier<String?>(null);
  final _teks = <(String, Color), TextPainter>{};
  PetaDunia? _peta;
  var _negara = <String, NegaraTujuan>{};
  Pandangan _p = _terakhir ?? const Pandangan(112, 14);
  _Gerak? _gerak;
  Offset _laju = Offset.zero;
  bool _putar = _terakhir == null;
  Duration _lalu = Duration.zero;
  List<KelompokPin> _pin = const [];
  double _skalaAwal = 1;

  Pandangan get pandangan => _p;
  List<KelompokPin> get pin => _pin;
  bool get _diam => MediaQuery.of(context).disableAnimations;
  bool get _dekat => _p.perbesar > 1.05;

  @override
  void initState() {
    super.initState();
    final p = widget.peta;
    if (p != null) {
      _peta = p;
      _susun();
    } else {
      _muat ??= rootBundle
          .loadString('assets/data/dunia.json')
          .then(PetaDunia.dariJson);
      _muat!.then((p) {
        if (!mounted) return;
        setState(() {
          _peta = p;
          _susun();
        });
        _hidupkan();
      }, onError: (_) => _muat = null);
    }
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_diam) _putar = false;
    if (_peta != null) _hidupkan();
  }

  @override
  void didUpdateWidget(BolaDunia oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.daftar != widget.daftar) _susun();
  }

  @override
  void dispose() {
    _ticker.dispose();
    _gambar.dispose();
    _tengah.dispose();
    for (final t in _teks.values) {
      t.dispose();
    }
    super.dispose();
  }

  void _susun() {
    final peta = _peta;
    if (peta == null) return;
    _negara = {};
    for (final n in widget.daftar) {
      final k = kodeNegara(n.nama);
      if (k != null && peta.pusat.containsKey(k)) {
        _negara.putIfAbsent(k, () => n);
      }
    }
    _cariTengah();
  }

  void _hidupkan() {
    if (!_ticker.isActive && (_putar || _gerak != null || _bergeser)) {
      _lalu = Duration.zero;
      _ticker.start();
    }
  }

  bool get _bergeser => _laju.distance > 2;

  void _langkah(Duration kini) {
    final dt = math.min(0.064, (kini - _lalu).inMicroseconds / 1e6);
    _lalu = kini;
    final g = _gerak;
    if (g != null) {
      g.mulai ??= kini;
      final t = Curves.easeInOutCubic.transform(
        ((kini - g.mulai!).inMicroseconds / g.lama.inMicroseconds).clamp(
          0.0,
          1.0,
        ),
      );
      double campur(double a, double b) => a + (b - a) * t;
      _atur(
        Pandangan(
          campur(g.dari.bujur, g.ke.bujur),
          campur(g.dari.lintang, g.ke.lintang),
          campur(g.dari.perbesar, g.ke.perbesar),
        ),
      );
      if (kini - g.mulai! >= g.lama) {
        _gerak = null;
        _ticker.stop();
        g.selesai?.call();
      }
    } else if (_bergeser) {
      _atur(
        _p.salin(
          bujur: _p.bujur + _laju.dx * dt,
          lintang: (_p.lintang + _laju.dy * dt).clamp(-75.0, 75.0),
        ),
      );
      _laju *= math.exp(-4 * dt);
    } else if (_putar && kini < _putarSendiri) {
      _atur(_p.salin(bujur: _p.bujur - _derajatPerDetik * dt));
    } else {
      _putar = false;
      _ticker.stop();
    }
  }

  void _atur(Pandangan p) {
    final dekat = _dekat;
    final ujung = _ujung;
    _p = _terakhir = p;
    _cariTengah();
    _gambar.value++;
    if (dekat != _dekat || ujung != _ujung) setState(() {});
  }

  int get _ujung => _p.perbesar <= 1.01
      ? -1
      : _p.perbesar >= perbesarMaks - 0.01
      ? 1
      : 0;

  void _cariTengah() {
    final s = Sumbu(_p);
    String? dekat = _gerak?.tujuan;
    if (dekat == null) {
      var maks = 0.2;
      for (final k in _negara.keys) {
        final (b, l) = _peta!.pusat[k]!;
        final (x, y, z) = keRuang(b, l);
        final depan = s.proyeksi(x, y, z).$3;
        if (depan > maks) {
          maks = depan;
          dekat = k;
        }
      }
    }
    _tengah.value = dekat;
  }

  void _berhenti() {
    _putar = false;
    _laju = Offset.zero;
    if (_gerak?.tujuan == null) _gerak = null;
  }

  void _gerakkan(
    Pandangan ke, {
    Duration lama = const Duration(milliseconds: 320),
    String? tujuan,
    VoidCallback? selesai,
  }) {
    _berhenti();
    final penuh = ke.salin(bujur: bujurTerdekat(_p.bujur, ke.bujur));
    if (_diam) {
      _atur(penuh);
      selesai?.call();
      return;
    }
    _gerak = _Gerak(lama, _p, penuh, tujuan: tujuan, selesai: selesai);
    if (_ticker.isActive) _ticker.stop();
    _hidupkan();
  }

  void _pergiKe(String kode) {
    final n = _negara[kode];
    if (n == null || _gerak?.tujuan != null) return;
    HapticFeedback.selectionClick();
    final (b, l) = _peta!.pusat[kode]!;
    _gerakkan(
      Pandangan(b, l.clamp(-75.0, 75.0), _p.perbesar.clamp(1.0, 2.5)),
      lama: _terbang,
      tujuan: kode,
      selesai: () {
        if (mounted) widget.onPilih(n.nama);
      },
    );
  }

  /// Negara di titik itu, atau kelompok angka yang perlu diperbesar dulu.
  List<String> kodeDi(Offset o, Size u) {
    final peta = _peta;
    if (peta == null) return const [];
    final urut = [..._pin]
      ..sort((a, b) => a.jarak(o.dx, o.dy).compareTo(b.jarak(o.dx, o.dy)));
    final pin = urut.firstOrNull;
    if (pin != null && pin.jarak(o.dx, o.dy) <= 18) return pin.kode;
    final r0 = _jariJari(u);
    final d = o - u.center(Offset.zero);
    if (d.distance > r0) return const [];
    final r = r0 * _p.perbesar;
    final di = Sumbu(_p).balik(d.dx / r, -d.dy / r);
    final kode = di == null ? null : peta.negaraDi(di.$1, di.$2);
    if (kode != null && _negara.containsKey(kode)) return [kode];
    return pin != null && pin.jarak(o.dx, o.dy) <= 26 ? pin.kode : const [];
  }

  void _ketuk(Offset o, Size u) {
    if (_gerak?.tujuan != null) return;
    _berhenti();
    final kode = kodeDi(o, u);
    if (kode.isEmpty) return;
    if (kode.length == 1 || _p.perbesar >= perbesarMaks - 0.01) {
      return _pergiKe(kode.first);
    }
    var (x, y, z) = (0.0, 0.0, 0.0);
    for (final k in kode) {
      final (b, l) = _peta!.pusat[k]!;
      final (a, c, d) = keRuang(b, l);
      x += a;
      y += c;
      z += d;
    }
    _gerakkan(
      Pandangan(
        math.atan2(y, x) * 180 / math.pi,
        math.atan2(z, math.sqrt(x * x + y * y)) * 180 / math.pi,
        math.min(perbesarMaks, _p.perbesar * 2),
      ),
    );
  }

  void _seret(ScaleUpdateDetails d, Size u) {
    if (_gerak?.tujuan != null) return;
    final perbesar = d.pointerCount > 1
        ? (_skalaAwal * d.scale).clamp(1.0, perbesarMaks)
        : _p.perbesar;
    final skala = 180 / math.pi / (_jariJari(u) * _p.perbesar);
    _atur(
      Pandangan(
        _p.bujur - d.focalPointDelta.dx * skala,
        (_p.lintang + d.focalPointDelta.dy * skala).clamp(-75.0, 75.0),
        perbesar,
      ),
    );
  }

  void _lepas(ScaleEndDetails d, Size u) {
    if (_diam || _gerak?.tujuan != null || d.pointerCount > 0) return;
    final v = d.velocity.pixelsPerSecond;
    final skala = 180 / math.pi / (_jariJari(u) * _p.perbesar);
    _laju = Offset(-v.dx * skala, v.dy * skala);
    if (_laju.distance > 240) _laju = _laju / _laju.distance * 240;
    _hidupkan();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    if (_peta != null && _negara.isEmpty) return const SizedBox.shrink();
    final setelan = MediaQuery.maybeGestureSettingsOf(context);
    return Column(
      children: [
        SizedBox(
          height: 300,
          width: double.infinity,
          child: LayoutBuilder(
            builder: (context, b) {
              final u = b.biggest;
              return ExcludeSemantics(
                child: RawGestureDetector(
                  behavior: HitTestBehavior.opaque,
                  gestures: {
                    TapGestureRecognizer:
                        GestureRecognizerFactoryWithHandlers<
                          TapGestureRecognizer
                        >(
                          TapGestureRecognizer.new,
                          (r) => r
                            ..gestureSettings = setelan
                            ..onTapUp = (d) => _ketuk(d.localPosition, u),
                        ),
                    _GeserBola:
                        GestureRecognizerFactoryWithHandlers<_GeserBola>(
                          _GeserBola.new,
                          (r) => r
                            // Geser tegak tetap menggulir halaman, kecuali bola sedang diperbesar.
                            ..gestureSettings = _dekat
                                ? const DeviceGestureSettings(touchSlop: 3)
                                : setelan
                            ..lepasTegak = !_dekat
                            ..onStart = (_) {
                              _berhenti();
                              _skalaAwal = _p.perbesar;
                            }
                            ..onUpdate = ((d) => _seret(d, u))
                            ..onEnd = ((d) => _lepas(d, u)),
                        ),
                  },
                  child: RepaintBoundary(
                    child: CustomPaint(
                      size: u,
                      painter: _peta == null
                          ? null
                          : _Pelukis(this, t.labelLarge!.fontFamily),
                    ),
                  ),
                ),
              );
            },
          ),
        ),
        const SizedBox(height: 8),
        Row(
          children: [
            Expanded(
              child: ValueListenableBuilder(
                valueListenable: _tengah,
                builder: (_, kode, _) => _KartuTengah(
                  _negara[kode],
                  onTap: kode == null ? null : () => _pergiKe(kode),
                ),
              ),
            ),
            const SizedBox(width: 8),
            _TombolPerbesar(
              Icons.add_rounded,
              'Perbesar bola dunia',
              _ujung == 1
                  ? null
                  : () => _gerakkan(
                      _p.salin(
                        perbesar: math.min(perbesarMaks, _p.perbesar * 1.6),
                      ),
                    ),
            ),
            const SizedBox(width: 8),
            _TombolPerbesar(
              Icons.remove_rounded,
              'Perkecil bola dunia',
              _ujung == -1
                  ? null
                  : () => _gerakkan(
                      _p.salin(perbesar: math.max(1, _p.perbesar / 1.6)),
                    ),
            ),
          ],
        ),
      ],
    );
  }
}

double _jariJari(Size u) => u.shortestSide / 2 - 8;

/// Dua jari langsung merebut gerakan dari daftar yang bisa digulir, supaya mencubit tidak menggulir halaman.
class _GeserBola extends ScaleGestureRecognizer {
  /// Geser tegak satu jari diserahkan ke halaman, secepat apa pun geserannya.
  bool lepasTegak = true;
  Offset? _mulai;
  bool _menang = false;

  @override
  void addAllowedPointer(PointerDownEvent event) {
    super.addAllowedPointer(event);
    if (pointerCount > 1) {
      resolve(GestureDisposition.accepted);
    } else {
      _mulai = event.position;
    }
  }

  @override
  void handleEvent(PointerEvent event) {
    final mulai = _mulai;
    if (lepasTegak &&
        !_menang &&
        pointerCount == 1 &&
        mulai != null &&
        event is PointerMoveEvent) {
      final d = event.position - mulai;
      final batas = gestureSettings?.touchSlop ?? kTouchSlop;
      if (d.dy.abs() > batas && d.dy.abs() > d.dx.abs()) {
        resolve(GestureDisposition.rejected);
        return;
      }
    }
    super.handleEvent(event);
  }

  @override
  void acceptGesture(int pointer) {
    _menang = true;
    super.acceptGesture(pointer);
  }

  @override
  void didStopTrackingLastPointer(int pointer) {
    _menang = false;
    _mulai = null;
    super.didStopTrackingLastPointer(pointer);
  }
}

class _Pelukis extends CustomPainter {
  _Pelukis(this.s, this.huruf) : super(repaint: s._gambar);

  final BolaDuniaState s;
  final String? huruf;

  @override
  void paint(Canvas c, Size u) {
    final peta = s._peta!;
    final p = s._p;
    final tengah = u.center(Offset.zero);
    final r0 = _jariJari(u);
    if (r0 <= 0) return;
    final r = r0 * p.perbesar;
    final sumbu = Sumbu(p);
    final piringan = Rect.fromCircle(center: tengah, radius: r0);
    final tujuan = s._gerak?.tujuan;
    Offset layar(double x, double y) =>
        Offset(tengah.dx + x * r, tengah.dy - y * r);

    c.drawCircle(
      tengah,
      r0 + 6,
      Paint()..color = Warna.primary.withValues(alpha: 0.12),
    );
    c.save();
    c.clipPath(Path()..addOval(piringan));
    c.drawRect(piringan, Paint()..color = Warna.laut);

    final kosong = Path(), ada = Path(), sorot = Path();
    for (final e in peta.negara.entries) {
      final jalur = e.key == tujuan
          ? sorot
          : s._negara.containsKey(e.key)
          ? ada
          : kosong;
      for (final cincin in e.value) {
        final v = cincin.ruang;
        final titik = <Offset>[];
        var depan = false;
        for (var i = 0; i < v.length; i += 3) {
          var (x, y, z) = sumbu.proyeksi(v[i], v[i + 1], v[i + 2]);
          if (z >= 0) {
            depan = true;
          } else {
            // Titik di balik bola ditarik ke tepi supaya bentuk negara terpotong rapi oleh cakrawala.
            final d = math.sqrt(x * x + y * y);
            if (d > 0) {
              x /= d;
              y /= d;
            }
          }
          titik.add(layar(x, y));
        }
        if (depan) jalur.addPolygon(titik, true);
      }
    }
    final batas = Paint()
      ..color = Warna.laut
      ..style = PaintingStyle.stroke
      ..strokeWidth = 0.6;
    c.drawPath(kosong, Paint()..color = Warna.darat);
    c.drawPath(ada, Paint()..color = Warna.primary);
    c.drawPath(kosong, batas);
    c.drawPath(ada, batas);
    c.drawPath(sorot, Paint()..color = Warna.emas);
    // Bayangan di tepi memberi kesan bulat.
    c.drawRect(
      piringan,
      Paint()
        ..shader = const RadialGradient(
          center: Alignment(-0.35, -0.4),
          radius: 0.75,
          colors: [Color(0x29FFFFFF), Color(0x00FFFFFF), Color(0x42051438)],
          stops: [0.1, 0.55, 1],
        ).createShader(piringan),
    );
    c.restore();

    final pin = <PinNegara>[];
    for (final e in s._negara.entries) {
      final (b, l) = peta.pusat[e.key]!;
      final (a, d, f) = keRuang(b, l);
      final (x, y, z) = sumbu.proyeksi(a, d, f);
      if (z > 0.12 && math.sqrt(x * x + y * y) * r < r0 - 6) {
        final o = layar(x, y);
        pin.add(PinNegara(e.key, e.value.jumlah, o.dx, o.dy));
      }
    }
    s._pin = kelompokkanPin(pin, 30);

    if (tujuan != null) _busur(c, peta, sumbu, tujuan, layar, tengah, r0);
    for (final k in s._pin) {
      final gabungan = k.kode.length > 1;
      final o = Offset(k.x, k.y);
      c.drawCircle(
        o,
        14,
        Paint()..color = gabungan ? Warna.primary : Warna.kartu,
      );
      c.drawCircle(
        o,
        14,
        Paint()
          ..color = gabungan ? Warna.kartu : Warna.primary
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2,
      );
      final warna = gabungan
          ? (Warna.gelap ? const Color(0xFF061230) : Warna.putih)
          : Warna.navy;
      final t = s._teks.putIfAbsent(
        ('${k.jumlah}', warna),
        () => TextPainter(
          text: TextSpan(
            text: '${k.jumlah}',
            style: TextStyle(
              fontFamily: huruf,
              fontSize: 12,
              fontWeight: FontWeight.w700,
              color: warna,
            ),
          ),
          textDirection: TextDirection.ltr,
        )..layout(),
      );
      t.paint(c, o - Offset(t.width / 2, t.height / 2));
    }
  }

  void _busur(
    Canvas c,
    PetaDunia peta,
    Sumbu sumbu,
    String tujuan,
    Offset Function(double, double) layar,
    Offset tengah,
    double r0,
  ) {
    final g = s._gerak!;
    final lewat = g.mulai == null ? 0 : (s._lalu - g.mulai!).inMicroseconds;
    final t = (lewat / (_terbang.inMicroseconds * 0.85)).clamp(0.0, 1.0);
    final (ab, al) = peta.pusat['id']!;
    final (bb, bl) = peta.pusat[tujuan]!;
    final a = keRuang(ab, al), b = keRuang(bb, bl);
    final jalur = Path();
    var sambung = false;
    for (var i = 0; i <= 40; i++) {
      final v = i / 40 * t;
      final (p, q, w) = antara(a, b, v);
      final (x, y, z) = sumbu.proyeksi(p, q, w);
      final tinggi = 1 + 0.12 * math.sin(math.pi * v);
      if (z > 0) {
        final o = layar(x * tinggi, y * tinggi);
        sambung ? jalur.lineTo(o.dx, o.dy) : jalur.moveTo(o.dx, o.dy);
      }
      sambung = z > 0;
    }
    c.save();
    c.clipPath(
      Path()..addOval(Rect.fromCircle(center: tengah, radius: r0 + 6)),
    );
    c.drawPath(
      jalur,
      Paint()
        ..color = Warna.emas
        ..style = PaintingStyle.stroke
        ..strokeCap = StrokeCap.round
        ..strokeWidth = 3,
    );
    c.restore();
  }

  @override
  bool shouldRepaint(_Pelukis lama) => true;
}

class _KartuTengah extends StatelessWidget {
  const _KartuTengah(this.negara, {this.onTap});

  final NegaraTujuan? negara;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final n = negara;
    return Material(
      color: Warna.kartu,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(color: Warna.outline),
      ),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: n == null ? null : onTap,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 56),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
            child: Row(
              children: n == null
                  ? [
                      Expanded(
                        child: Text(
                          'Putar bola dunia, lalu pilih negara berwarna biru',
                          style: t.bodySmall,
                        ),
                      ),
                    ]
                  : [
                      Bendera(n.nama, lebar: 34),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(
                              n.nama,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: t.titleSmall,
                            ),
                            Text('${n.jumlah} beasiswa', style: t.bodySmall),
                          ],
                        ),
                      ),
                      Icon(
                        Icons.arrow_forward_rounded,
                        size: 20,
                        color: Warna.primary,
                      ),
                    ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TombolPerbesar extends StatelessWidget {
  const _TombolPerbesar(this.ikon, this.label, this.onTap);

  final IconData ikon;
  final String label;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) => IconButton(
    tooltip: label,
    onPressed: onTap,
    icon: Icon(ikon),
    style: IconButton.styleFrom(
      fixedSize: const Size(48, 48),
      backgroundColor: Warna.kartu,
      foregroundColor: Warna.primary,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: BorderSide(color: Warna.outline),
      ),
    ),
  );
}
