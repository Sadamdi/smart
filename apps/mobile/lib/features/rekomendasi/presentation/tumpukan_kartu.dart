import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/gambar_beasiswa.dart';
import '../../../core/widgets/pita_tenggat.dart';
import '../domain/rekomendasi.dart';

/// Geseran sejauh ini dianggap keputusan.
const _batasGeser = 100.0;

/// Tinggi bagian kartu belakang yang terlihat di atas kartu depan.
const _intip = 40.0;

/// Beasiswa bertumpuk: geser kiri untuk melewati, kanan untuk menyimpan, ketuk untuk detail. Dua kartu berikutnya
/// terlihat di belakang supaya jelas bahwa kartunya bisa digeser.
class TumpukanKartu extends StatefulWidget {
  const TumpukanKartu({
    super.key,
    required this.daftar,
    required this.tersimpan,
    required this.onSimpan,
    required this.onLewati,
    required this.onUrungkan,
    required this.onBuka,
    required this.onUlang,
    this.onPanduan,
  });

  final List<Rekomendasi> daftar;
  final Set<String> tersimpan;
  final Future<bool> Function(String id) onSimpan;
  final Future<bool> Function(String id) onLewati;
  final Future<bool> Function(String id, {required bool simpan}) onUrungkan;
  final void Function(String id) onBuka;
  final Future<void> Function() onUlang;
  final VoidCallback? onPanduan;

  @override
  State<TumpukanKartu> createState() => _TumpukanKartuState();
}

class _TumpukanKartuState extends State<TumpukanKartu>
    with SingleTickerProviderStateMixin {
  final _diputus = <String>{};
  late final _terbang = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 300),
  );
  ({Rekomendasi r, double mulai, bool simpan})? _keluar;
  var _geser = 0.0;
  var _diseret = false;

  @override
  void dispose() {
    _terbang.dispose();
    super.dispose();
  }

  Future<void> _putuskan(Rekomendasi r, {required bool simpan}) async {
    final id = r.beasiswa.id;
    final pesan = ScaffoldMessenger.of(context);
    unawaited(HapticFeedback.selectionClick());
    setState(() {
      if (!MediaQuery.of(context).disableAnimations) {
        _keluar = (r: r, mulai: _geser, simpan: simpan);
        _terbang.forward(from: 0).whenComplete(() {
          if (mounted) setState(() => _keluar = null);
        });
      }
      _diputus.add(id);
      _geser = 0;
    });
    final berhasil = await (simpan ? widget.onSimpan(id) : widget.onLewati(id));
    if (!mounted) return;
    if (!berhasil) {
      setState(() => _diputus.remove(id));
      return;
    }
    pesan
      ..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(
          content: Text(
            '${r.beasiswa.nama} ${simpan ? 'disimpan' : 'dilewati'}',
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
          ),
          persist: false,
          action: SnackBarAction(
            label: 'Urungkan',
            onPressed: () async {
              if (await widget.onUrungkan(id, simpan: simpan) && mounted) {
                setState(() => _diputus.remove(id));
              }
            },
          ),
        ),
      );
  }

  Future<void> _ulang() async {
    await widget.onUlang();
    if (mounted) setState(_diputus.clear);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final antrean = [
      for (final r in widget.daftar)
        if (!_diputus.contains(r.beasiswa.id) &&
            !widget.tersimpan.contains(r.beasiswa.id))
          r,
    ];
    if (antrean.isEmpty) {
      return Column(
        children: [
          const SizedBox(height: 24),
          SvgPicture.asset('assets/nyala-girang.svg', width: 150, height: 150),
          const SizedBox(height: 8),
          Text('Semua kartu sudah dilihat', style: t.titleLarge),
          const SizedBox(height: 4),
          Text('Yang kamu simpan ada di Tersimpan.', style: t.bodyMedium),
          const SizedBox(height: 8),
          TextButton.icon(
            onPressed: _ulang,
            icon: const Icon(Icons.replay_rounded),
            label: const Text('Munculkan lagi yang dilewati'),
          ),
        ],
      );
    }
    final r = antrean.first;
    final id = r.beasiswa.id;
    final tanpaGerak = MediaQuery.of(context).disableAnimations;
    final belakang = antrean.skip(1).take(2).toList();
    final atas = belakang.length * _intip;
    final total = widget.daftar.length;
    final keluar = _keluar;

    return Column(
      children: [
        Stack(
          clipBehavior: Clip.none,
          children: [
            for (var i = belakang.length - 1; i >= 0; i--)
              Positioned(
                top: (belakang.length - 1 - i) * _intip,
                left: 12.0 * (i + 1),
                right: 12.0 * (i + 1),
                bottom: 12,
                child: _Naik(
                  key: ValueKey('belakang-${belakang[i].beasiswa.id}-$i'),
                  jarak: tanpaGerak ? 0 : _intip,
                  child: _KartuBelakang(belakang[i], lapis: i),
                ),
              ),
            Padding(
              padding: EdgeInsets.only(top: atas),
              child: _Naik(
                key: ValueKey('depan-$id'),
                jarak: tanpaGerak ? 0 : _intip,
                child: GestureDetector(
                  onTap: () => widget.onBuka(id),
                  onHorizontalDragStart: (_) => setState(() => _diseret = true),
                  onHorizontalDragUpdate: (d) =>
                      setState(() => _geser += d.delta.dx),
                  onHorizontalDragCancel: () => setState(() {
                    _diseret = false;
                    _geser = 0;
                  }),
                  onHorizontalDragEnd: (d) {
                    final g = _geser;
                    final laju = d.primaryVelocity ?? 0;
                    setState(() => _diseret = false);
                    // Sentakan cepat searah geseran juga dihitung sebagai keputusan.
                    if (g.abs() > _batasGeser ||
                        (g.abs() > 30 && laju.abs() > 700 && laju * g > 0)) {
                      _putuskan(r, simpan: g > 0);
                    } else {
                      setState(() => _geser = 0);
                    }
                  },
                  child: AnimatedContainer(
                    duration: tanpaGerak || _diseret
                        ? Duration.zero
                        : const Duration(milliseconds: 260),
                    curve: Curves.easeOutCubic,
                    transformAlignment: Alignment.bottomCenter,
                    transform: Matrix4.translationValues(_geser, 0, 0)
                      ..rotateZ((_geser / 1200).clamp(-0.14, 0.14)),
                    child: _KartuDepan(r, cap: _geser / _batasGeser),
                  ),
                ),
              ),
            ),
            if (keluar != null)
              Positioned(
                top: atas,
                left: 0,
                right: 0,
                child: IgnorePointer(
                  child: ExcludeSemantics(
                    child: AnimatedBuilder(
                      animation: _terbang,
                      builder: (context, anak) {
                        final maju = Curves.easeIn.transform(_terbang.value);
                        final jauh =
                            MediaQuery.sizeOf(context).width *
                            1.15 *
                            (keluar.simpan ? 1 : -1);
                        final x = keluar.mulai + (jauh - keluar.mulai) * maju;
                        return Transform.translate(
                          offset: Offset(x, 0),
                          child: Transform.rotate(
                            angle: (x / 1200).clamp(-0.3, 0.3),
                            alignment: Alignment.bottomCenter,
                            child: anak,
                          ),
                        );
                      },
                      child: _KartuDepan(keluar.r, cap: keluar.simpan ? 1 : -1),
                    ),
                  ),
                ),
              ),
          ],
        ),
        const SizedBox(height: 10),
        Wrap(
          alignment: WrapAlignment.center,
          crossAxisAlignment: WrapCrossAlignment.center,
          children: [
            Text(
              'Kartu ${total - antrean.length + 1} dari $total',
              style: t.bodySmall,
            ),
            if (widget.onPanduan != null)
              TextButton(
                onPressed: widget.onPanduan,
                child: const Text('Cara pakai'),
              ),
          ],
        ),
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          spacing: 8,
          children: [
            _Aksi(
              key: const Key('lewati-kartu'),
              ikon: Icons.close_rounded,
              label: 'Lewati',
              onTap: () => _putuskan(r, simpan: false),
            ),
            _Aksi(
              key: const Key('simpan-kartu'),
              ikon: Icons.bookmark_add_outlined,
              label: 'Simpan',
              utama: true,
              onTap: () => _putuskan(r, simpan: true),
            ),
            _Aksi(
              ikon: Icons.arrow_forward_rounded,
              label: 'Detail',
              onTap: () => widget.onBuka(id),
            ),
          ],
        ),
      ],
    );
  }
}

/// Kartu yang baru menempati posisinya bergerak naik dari posisi di belakangnya.
class _Naik extends StatelessWidget {
  const _Naik({super.key, required this.jarak, required this.child});

  final double jarak;
  final Widget child;

  @override
  Widget build(BuildContext context) => jarak == 0
      ? child
      : TweenAnimationBuilder<double>(
          tween: Tween(begin: 1, end: 0),
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOutCubic,
          builder: (_, v, anak) => Transform.translate(
            offset: Offset(0, -jarak * v),
            child: Transform.scale(
              scale: 1 - 0.06 * v,
              alignment: Alignment.topCenter,
              child: anak,
            ),
          ),
          child: child,
        );
}

class _Aksi extends StatelessWidget {
  const _Aksi({
    super.key,
    required this.ikon,
    required this.label,
    required this.onTap,
    this.utama = false,
  });

  final IconData ikon;
  final String label;
  final VoidCallback onTap;
  final bool utama;

  @override
  Widget build(BuildContext context) {
    final sisi = utama ? 66.0 : 54.0;
    // Lebar dibagi rata, tetapi tidak saling menjauh di layar lebar.
    return Flexible(
      child: ConstrainedBox(
        constraints: const BoxConstraints(minWidth: 84),
        child: Semantics(
          button: true,
          label: label,
          excludeSemantics: true,
          child: InkResponse(
            onTap: onTap,
            radius: 44,
            child: Column(
              children: [
                Container(
                  width: sisi,
                  height: sisi,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    color: utama ? null : Warna.kartu,
                    gradient: utama ? Gradien.aksi : null,
                    border: utama ? null : Border.all(color: Warna.outline),
                  ),
                  child: Icon(
                    ikon,
                    size: utama ? 30 : 25,
                    color: utama ? Warna.diAksi : Warna.navy,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  label,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: Theme.of(context).textTheme.bodySmall
                      ?.copyWith(color: Warna.ink, fontWeight: FontWeight.w600),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Kartu di belakang: hanya bagian atasnya yang terlihat, berisi logo, nama, dan sisa hari.
class _KartuBelakang extends StatelessWidget {
  const _KartuBelakang(this.r, {required this.lapis});

  final Rekomendasi r;
  final int lapis;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final b = r.beasiswa;
    final dekat = lapis == 0;
    const warna = Warna.putih;
    final sisa = b.tenggat == null ? null : sisaHari(b.tenggat!);
    final gaya = t.bodySmall?.copyWith(
      color: warna,
      fontWeight: FontWeight.w700,
    );
    return ExcludeSemantics(
      child: Container(
        alignment: Alignment.topCenter,
        padding: const EdgeInsets.fromLTRB(12, 6, 14, 0),
        decoration: BoxDecoration(
          gradient: dekat ? Gradien.senja : Gradien.malam,
          borderRadius: BorderRadius.circular(22),
        ),
        child: Row(
          children: [
            GambarBeasiswa(b, ukuran: 28),
            const SizedBox(width: 10),
            Expanded(
              child: Text(
                b.nama,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: gaya,
              ),
            ),
            if (sisa != null && sisa >= 0) ...[
              const SizedBox(width: 8),
              Text(sisa == 0 ? 'Hari ini' : '$sisa hari', style: gaya),
            ],
          ],
        ),
      ),
    );
  }
}

class _KartuDepan extends StatelessWidget {
  const _KartuDepan(this.r, {this.cap = 0});

  final Rekomendasi r;

  /// Arah geseran: 1 berarti cukup jauh ke kanan (simpan), -1 ke kiri (lewati).
  final double cap;

  Widget _butir(TextTheme t, IconData ikon, Color warna, String teks) =>
      Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(ikon, size: 16, color: warna),
            const SizedBox(width: 8),
            Expanded(child: Text(teks, style: t.bodySmall)),
          ],
        ),
      );

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final b = r.beasiswa;
    final kel = r.kelayakan;
    final simpan = cap > 0;
    final warnaCap = simpan ? Warna.sukses : Warna.muted;
    return Container(
      width: double.infinity,
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: Warna.container4),
        boxShadow: const [
          BoxShadow(
            color: Color(0x240B1F44),
            offset: Offset(0, -2),
            blurRadius: 14,
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            height: 120,
            width: double.infinity,
            color: Warna.container2,
            child: Stack(
              alignment: Alignment.center,
              children: [
                GambarBeasiswa(b, ukuran: 88),
                if (cap.abs() > 0.15)
                  Positioned(
                    left: simpan ? 16 : null,
                    right: simpan ? null : 16,
                    top: 14,
                    child: Opacity(
                      opacity: math.min(cap.abs(), 1),
                      child: Transform.rotate(
                        angle: simpan ? -0.14 : 0.14,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 12,
                            vertical: 5,
                          ),
                          decoration: BoxDecoration(
                            color: Warna.kartu,
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: warnaCap, width: 3),
                          ),
                          child: Text(
                            simpan ? 'Simpan' : 'Lewati',
                            style: t.titleMedium?.copyWith(color: warnaCap),
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(18),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if ((b.penyelenggara ?? '').isNotEmpty)
                  Text(b.penyelenggara!, style: t.bodySmall),
                Text(b.nama, style: t.titleLarge),
                const SizedBox(height: 10),
                Lencana.kategori(r.kategori),
                if (kel != null) ...[
                  const SizedBox(height: 8),
                  Text(
                    kel.adaSyarat
                        ? 'Syarat terpenuhi ${kel.terpenuhi} dari ${kel.total}'
                        : 'Syarat belum tercatat, cek laman resmi',
                    style: t.bodySmall?.copyWith(fontWeight: FontWeight.w600),
                  ),
                ],
                for (final a in r.alasan.take(3))
                  _butir(t, Icons.check_circle_outline, Warna.sukses, a),
                for (final c in r.catatanKekurangan.take(2))
                  _butir(t, Icons.error_outline, Warna.error, c),
                const SizedBox(height: 12),
                PitaTenggat(tenggat: b.tenggat),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
