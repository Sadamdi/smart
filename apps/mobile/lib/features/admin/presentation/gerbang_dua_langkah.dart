import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../data/dua_langkah_repository.dart';

enum _Tahap { memeriksa, galat, mulai, aktifkan, verifikasi, siap }

/// Menahan panel admin sampai sesi lolos verifikasi dua langkah.
class GerbangDuaLangkah extends StatefulWidget {
  const GerbangDuaLangkah({super.key, required this.anak});

  final Widget anak;

  @override
  State<GerbangDuaLangkah> createState() => _GerbangDuaLangkahState();
}

class _GerbangDuaLangkahState extends State<GerbangDuaLangkah> {
  DuaLangkahRepository get _repo => Get.find<DuaLangkahRepository>();
  final _kode = TextEditingController();
  _Tahap _tahap = _Tahap.memeriksa;
  Object? _galatMuat;
  String? _galat;
  bool _sibuk = false;
  ({String rahasia, String uri})? _kunci;

  @override
  void initState() {
    super.initState();
    _periksa();
  }

  @override
  void dispose() {
    _kode.dispose();
    super.dispose();
  }

  Future<void> _periksa() async {
    setState(() => _tahap = _Tahap.memeriksa);
    try {
      final s = await _repo.status();
      if (!mounted) return;
      setState(() {
        _tahap = !s.wajib || s.terverifikasi
            ? _Tahap.siap
            : s.aktif
            ? _Tahap.verifikasi
            : _Tahap.mulai;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _galatMuat = e;
        _tahap = _Tahap.galat;
      });
    }
  }

  Future<void> _mulai() async {
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      final k = await _repo.mulai();
      if (!mounted) return;
      setState(() {
        _kunci = k;
        _tahap = _Tahap.aktifkan;
      });
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  Future<void> _kirimKode() async {
    if (!kodeSah(_kode.text)) {
      setState(
        () => _galat = 'Masukkan 6 digit kode dari aplikasi autentikator.',
      );
      return;
    }
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      if (_tahap == _Tahap.aktifkan) {
        await _repo.aktifkan(_kode.text);
      } else {
        await _repo.verifikasi(_kode.text);
      }
      if (!mounted) return;
      setState(() => _tahap = _Tahap.siap);
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_tahap == _Tahap.siap) return widget.anak;
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(
        leadingWidth: 56,
        leading: Padding(
          padding: const EdgeInsets.only(left: 12),
          child: TombolBulat.kembali(context),
        ),
        title: Text('Verifikasi dua langkah', style: t.titleMedium),
      ),
      body: switch (_tahap) {
        _Tahap.memeriksa => const MemuatState(baris: 2),
        _Tahap.galat => GalatState(
          pesan: pesanGalat(_galatMuat ?? 'galat'),
          cobaLagi: _periksa,
        ),
        _ => ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
          children: [
            Text(
              _tahap == _Tahap.verifikasi
                  ? 'Masukkan kode dari aplikasi autentikator untuk membuka panel admin.'
                  : 'Panel admin memakai verifikasi dua langkah. Pasang kunci di aplikasi autentikator, misalnya Google Authenticator atau Aegis.',
              style: t.bodyMedium,
            ),
            const SizedBox(height: 16),
            if (_tahap == _Tahap.mulai)
              FilledButton(
                onPressed: _sibuk ? null : _mulai,
                child: const Text('Mulai pengaturan'),
              ),
            if (_tahap == _Tahap.aktifkan && _kunci != null) ...[
              Text('Kunci rahasia', style: t.labelLarge),
              const SizedBox(height: 6),
              Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: Warna.container1,
                  borderRadius: BorderRadius.circular(Jari.kartuDalam),
                  border: Border.all(color: Warna.container4),
                ),
                child: SelectableText(
                  kelompokkanRahasia(_kunci!.rahasia),
                  key: const Key('kunci-rahasia'),
                  style: t.titleMedium?.copyWith(letterSpacing: 1.5),
                ),
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                children: [
                  OutlinedButton.icon(
                    onPressed: () => Clipboard.setData(
                      ClipboardData(text: _kunci!.rahasia),
                    ),
                    icon: const Icon(Icons.copy_rounded),
                    label: const Text('Salin kunci'),
                  ),
                  OutlinedButton.icon(
                    onPressed: () =>
                        Get.find<PembukaTautan>().buka(Uri.parse(_kunci!.uri)),
                    icon: const Icon(Icons.open_in_new_rounded),
                    label: const Text('Buka di aplikasi autentikator'),
                  ),
                ],
              ),
              const SizedBox(height: 16),
            ],
            if (_tahap == _Tahap.aktifkan || _tahap == _Tahap.verifikasi) ...[
              TextField(
                key: const Key('kode-verifikasi'),
                controller: _kode,
                keyboardType: TextInputType.number,
                autofillHints: const [AutofillHints.oneTimeCode],
                decoration: const InputDecoration(
                  labelText: 'Kode verifikasi',
                  hintText: '123 456',
                ),
                onSubmitted: (_) => _kirimKode(),
              ),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: _sibuk ? null : _kirimKode,
                child: Text(
                  _tahap == _Tahap.aktifkan ? 'Aktifkan' : 'Verifikasi',
                ),
              ),
            ],
            if (_galat != null) ...[
              const SizedBox(height: 12),
              Text(
                _galat!,
                key: const Key('galat-dua-langkah'),
                style: TextStyle(color: Warna.error),
              ),
            ],
          ],
        ),
      },
    );
  }
}
