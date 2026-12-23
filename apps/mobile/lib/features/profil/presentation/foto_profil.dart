import 'dart:async';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:image/image.dart' as img;
import 'package:image_picker/image_picker.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../auth/domain/pengguna.dart';
import 'foto_controller.dart';

const catatanFoto =
    'Disimpan terenkripsi di server SMART. Lokasi dan data kamera dibuang.';

/// Kartu nama di atas halaman Akun: foto dengan lencana kamera, nama, dan surel.
class KepalaAkun extends StatelessWidget {
  const KepalaAkun(this.pengguna, {super.key});

  final Pengguna pengguna;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Row(
      children: [
        Semantics(
          button: true,
          label: 'Ubah foto profil',
          excludeSemantics: true,
          child: InkResponse(
            onTap: () => bukaFotoProfil(context, pengguna.nama),
            radius: 48,
            child: Stack(
              clipBehavior: Clip.none,
              children: [
                AvatarSaya(pengguna.nama, ukuran: 76),
                Positioned(
                  right: -4,
                  bottom: -2,
                  child: Container(
                    width: 30,
                    height: 30,
                    decoration: BoxDecoration(
                      color: Warna.primary,
                      shape: BoxShape.circle,
                      border: Border.all(color: Warna.surface, width: 2),
                    ),
                    child: const Icon(
                      Icons.photo_camera_outlined,
                      size: 15,
                      color: Warna.putih,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(pengguna.nama, style: t.titleLarge),
              Text(pengguna.email, style: t.bodySmall),
            ],
          ),
        ),
      ],
    );
  }
}

/// Avatar akun yang sedang masuk: foto bila ada, inisial bila tidak.
class AvatarSaya extends StatelessWidget {
  const AvatarSaya(this.nama, {super.key, this.ukuran = 44});

  final String nama;
  final double ukuran;

  @override
  Widget build(BuildContext context) => Obx(() {
    final f = Get.find<FotoController>().foto.value;
    if (f == null) return Avatar(nama, ukuran: ukuran);
    return ClipOval(
      child: Image.memory(
        f,
        width: ukuran,
        height: ukuran,
        fit: BoxFit.cover,
        gaplessPlayback: true,
        excludeFromSemantics: true,
        errorBuilder: (_, _, _) => Avatar(nama, ukuran: ukuran),
      ),
    );
  });
}

Future<void> bukaFotoProfil(BuildContext context, String nama) async {
  final c = Get.find<FotoController>();
  final pesan = ScaffoldMessenger.of(context);
  final nav = Navigator.of(context, rootNavigator: true);
  final pilih = await showModalBottomSheet<String>(
    context: context,
    showDragHandle: true,
    useSafeArea: true,
    isScrollControlled: true,
    builder: (ctx) => SingleChildScrollView(
      padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text('Foto profil', style: Theme.of(ctx).textTheme.titleLarge),
          const SizedBox(height: 14),
          Center(child: AvatarSaya(nama, ukuran: 112)),
          const SizedBox(height: 18),
          BarisKartu(
            ikon: Icons.photo_camera_outlined,
            judul: 'Ambil foto',
            onTap: () => Navigator.pop(ctx, 'kamera'),
          ),
          BarisKartu(
            ikon: Icons.photo_library_outlined,
            judul: 'Pilih dari galeri',
            onTap: () => Navigator.pop(ctx, 'galeri'),
          ),
          if (c.foto.value != null)
            BarisKartu(
              ikon: Icons.delete_outline_rounded,
              warnaIkon: Warna.error,
              latarIkon: Warna.errorSoft,
              judul: 'Hapus foto',
              onTap: () => Navigator.pop(ctx, 'hapus'),
              ekor: const SizedBox.shrink(),
            ),
          const SizedBox(height: 4),
          Text(catatanFoto, style: Theme.of(ctx).textTheme.bodySmall),
        ],
      ),
    ),
  );
  if (pilih == null) return;
  try {
    if (pilih == 'hapus') {
      await c.hapus();
      pesan.showSnackBar(const SnackBar(content: Text('Foto profil dihapus')));
      return;
    }
    final x = await ImagePicker().pickImage(
      source: pilih == 'kamera' ? ImageSource.camera : ImageSource.gallery,
      maxWidth: 2048,
      maxHeight: 2048,
      requestFullMetadata: false,
    );
    if (x == null) return;
    final isi = await x.readAsBytes();
    final ok = await nav.push<bool>(
      MaterialPageRoute(builder: (_) => AturFotoPage(isi)),
    );
    if (ok == true) {
      pesan.showSnackBar(const SnackBar(content: Text('Foto profil disimpan')));
    }
  } catch (e) {
    pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
  }
}

/// Memotong persegi lalu mengodekan ulang di isolat lain; metadata kamera tidak ikut.
Uint8List _potong(({Uint8List isi, double x, double y, double sisi}) m) {
  final asal = img.decodeImage(m.isi);
  if (asal == null) throw const FormatException('Gambar tidak dapat dibaca');
  final g = img.bakeOrientation(asal);
  final sisi = m.sisi.round().clamp(1, math.min(g.width, g.height)).toInt();
  final potongan = img.copyCrop(
    g,
    x: m.x.round().clamp(0, g.width - sisi).toInt(),
    y: m.y.round().clamp(0, g.height - sisi).toInt(),
    width: sisi,
    height: sisi,
  );
  final kecil = img.copyResize(
    potongan,
    width: 512,
    height: 512,
    interpolation: img.Interpolation.average,
  )..exif = img.ExifData();
  return img.encodeJpg(kecil, quality: 88);
}

/// Mengatur posisi dan besar foto di dalam lingkaran sebelum dikirim.
class AturFotoPage extends StatefulWidget {
  const AturFotoPage(this.isi, {super.key});

  final Uint8List isi;

  @override
  State<AturFotoPage> createState() => _AturFotoPageState();
}

class _AturFotoPageState extends State<AturFotoPage> {
  final _posisi = TransformationController();
  ui.Size? _ukuran;
  var _skala = 1.0;
  var _sisi = 0.0;
  var _mengirim = false;
  String? _galat;

  static const _skalaMaks = 4.0;

  @override
  void initState() {
    super.initState();
    _posisi.addListener(_ikuti);
    _baca();
  }

  @override
  void dispose() {
    _posisi.dispose();
    super.dispose();
  }

  Future<void> _baca() async {
    try {
      final kodek = await ui.instantiateImageCodec(widget.isi);
      final g = (await kodek.getNextFrame()).image;
      final u = ui.Size(g.width.toDouble(), g.height.toDouble());
      g.dispose();
      if (mounted) setState(() => _ukuran = u);
    } on Object {
      if (mounted) {
        setState(() => _galat = 'Gambar tidak dapat dibaca. Pilih foto lain.');
      }
    }
  }

  void _ikuti() {
    final s = _posisi.value.getMaxScaleOnAxis();
    if ((s - _skala).abs() > 0.001) setState(() => _skala = s);
  }

  double get _dasar => _sisi / math.min(_ukuran!.width, _ukuran!.height);

  void _letak(double skala, Offset pojok) {
    final lebar = _ukuran!.width * _dasar, tinggi = _ukuran!.height * _dasar;
    final maksX = math.max(0.0, lebar - _sisi / skala);
    final maksY = math.max(0.0, tinggi - _sisi / skala);
    _posisi.value = Matrix4.diagonal3Values(skala, skala, 1)
      ..setTranslationRaw(
        -pojok.dx.clamp(0.0, maksX) * skala,
        -pojok.dy.clamp(0.0, maksY) * skala,
        0,
      );
  }

  /// Memperbesar terhadap titik tengah lingkaran.
  void _perbesar(double skala) {
    final tengah = _posisi.toScene(Offset(_sisi / 2, _sisi / 2));
    _letak(skala, tengah - Offset(_sisi / 2, _sisi / 2) / skala);
  }

  Future<void> _simpan() async {
    setState(() {
      _mengirim = true;
      _galat = null;
    });
    try {
      final pojok = _posisi.toScene(Offset.zero);
      final jpeg = await compute(_potong, (
        isi: widget.isi,
        x: pojok.dx / _dasar,
        y: pojok.dy / _dasar,
        sisi: _sisi / _skala / _dasar,
      ));
      await Get.find<FotoController>().unggah(jpeg);
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _mengirim = false;
        _galat = e is FormatException
            ? 'Gambar tidak dapat dibaca. Pilih foto lain.'
            : pesanGalat(e);
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final u = _ukuran;
    return Scaffold(
      appBar: AppBar(
        toolbarHeight: 64,
        leading: IconButton(
          tooltip: 'Batal',
          onPressed: () => Navigator.pop(context, false),
          icon: const Icon(Icons.close_rounded),
        ),
        title: Text('Atur foto', style: t.titleLarge),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 8, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              LayoutBuilder(
                builder: (context, b) {
                  final sisi = math.min(b.maxWidth, 420.0);
                  if (u != null && sisi != _sisi) {
                    final awal = _sisi == 0;
                    _sisi = sisi;
                    WidgetsBinding.instance.addPostFrameCallback((_) {
                      if (!mounted) return;
                      final w = u.width * _dasar, h = u.height * _dasar;
                      _letak(
                        awal ? 1 : _skala,
                        Offset((w - sisi) / 2, (h - sisi) / 2),
                      );
                    });
                  }
                  return Center(
                    child: SizedBox.square(
                      dimension: sisi,
                      child: u == null
                          ? const Center(child: CircularProgressIndicator())
                          : ClipRRect(
                              borderRadius: BorderRadius.circular(24),
                              child: Stack(
                                fit: StackFit.expand,
                                children: [
                                  InteractiveViewer(
                                    transformationController: _posisi,
                                    constrained: false,
                                    minScale: 1,
                                    maxScale: _skalaMaks,
                                    child: Image.memory(
                                      widget.isi,
                                      width: u.width * _dasar,
                                      height: u.height * _dasar,
                                      fit: BoxFit.fill,
                                      semanticLabel: 'Foto yang dipilih',
                                    ),
                                  ),
                                  const IgnorePointer(
                                    child: CustomPaint(painter: _Lingkaran()),
                                  ),
                                ],
                              ),
                            ),
                    ),
                  );
                },
              ),
              const SizedBox(height: 12),
              Text(
                'Geser foto untuk mengatur posisi.',
                textAlign: TextAlign.center,
                style: t.bodyMedium,
              ),
              Row(
                children: [
                  const Icon(Icons.photo_size_select_small_rounded, size: 20),
                  Expanded(
                    child: Slider(
                      label: 'Perbesar foto',
                      min: 1,
                      max: _skalaMaks,
                      value: _skala.clamp(1, _skalaMaks),
                      onChanged: u == null || _mengirim ? null : _perbesar,
                    ),
                  ),
                  const Icon(Icons.photo_size_select_large_rounded, size: 24),
                ],
              ),
              if (_galat != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Text(
                    _galat!,
                    style: t.bodyMedium?.copyWith(color: Warna.error),
                  ),
                ),
              FilledButton(
                onPressed: u == null || _mengirim ? null : _simpan,
                child: Text(_mengirim ? 'Menyimpan' : 'Simpan foto'),
              ),
              const SizedBox(height: 10),
              Text(catatanFoto, style: t.bodySmall),
            ],
          ),
        ),
      ),
    );
  }
}

/// Bagian di luar lingkaran digelapkan agar terlihat hasil akhirnya.
class _Lingkaran extends CustomPainter {
  const _Lingkaran();

  @override
  void paint(Canvas canvas, Size size) {
    final luar = Path()..addRect(Offset.zero & size);
    final dalam = Path()..addOval((Offset.zero & size).deflate(6));
    canvas
      ..drawPath(
        Path.combine(PathOperation.difference, luar, dalam),
        Paint()..color = const Color(0x99000000),
      )
      ..drawPath(
        dalam,
        Paint()
          ..style = PaintingStyle.stroke
          ..strokeWidth = 2
          ..color = const Color(0xFFFFFFFF),
      );
  }

  @override
  bool shouldRepaint(_Lingkaran oldDelegate) => false;
}
