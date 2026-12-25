import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../auth/domain/verifikasi.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../auth/presentation/lembar_verifikasi.dart';

/// Ganti kata sandi dan ganti email. Keduanya meminta kata sandi saat ini dan kode dari email, lalu mengakhiri sesi di
/// perangkat lain.
class KeamananPage extends StatelessWidget {
  const KeamananPage({super.key});

  @override
  Widget build(BuildContext context) {
    final c = Get.find<AuthController>();
    return Scaffold(
      appBar: const KepalaHalaman('Email dan kata sandi'),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
        children: [
          const AjakanEmail(),
          _Formulir(
            judul: 'Ganti kata sandi',
            ket: 'Kode konfirmasi dikirim ke email akunmu.',
            kolom: const [
              _Kolom('Kata sandi lama', _wajib),
              _Kolom('Kata sandi baru', _sandiBaru),
              _Kolom('Ulangi kata sandi baru', _wajib),
            ],
            periksa: (v) =>
                v[1] == v[2] ? null : 'Ulangan kata sandi baru belum sama.',
            kirim: (v) => verifikasiLalu(
              context,
              TujuanVerifikasi.gantiSandi,
              sandi: v[0],
              jalankan: (b) => c.gantiSandi(v[0], v[1], b),
            ),
            berhasil: 'Kata sandi diganti. Sesi di perangkat lain berakhir.',
          ),
          const SizedBox(height: 16),
          Obx(
            () => _Formulir(
              judul: 'Ganti email',
              ket:
                  'Email saat ini: ${c.pengguna?.email ?? '-'}. Kode konfirmasi dikirim ke alamat yang baru.',
              kolom: const [
                _Kolom('Email baru', _email, rahasia: false),
                _Kolom('Kata sandi saat ini', _wajib),
              ],
              kirim: (v) => verifikasiLalu(
                context,
                TujuanVerifikasi.gantiEmail,
                sandi: v[1],
                emailBaru: v[0].trim(),
                jalankan: (b) => c.gantiEmail(v[0].trim(), v[1], b),
              ),
              berhasil: 'Email diganti. Sesi di perangkat lain berakhir.',
            ),
          ),
        ],
      ),
    );
  }

  static String? _wajib(String v) => v.isEmpty ? 'Wajib diisi.' : null;
  static String? _sandiBaru(String v) =>
      v.length < 8 ? 'Minimal 8 karakter.' : null;
  static String? _email(String v) =>
      RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(v.trim())
      ? null
      : 'Masukkan alamat email yang valid.';
}

class _Kolom {
  const _Kolom(this.label, this.periksa, {this.rahasia = true});

  final String label;
  final String? Function(String) periksa;
  final bool rahasia;
}

class _Formulir extends StatefulWidget {
  const _Formulir({
    required this.judul,
    required this.kolom,
    required this.kirim,
    required this.berhasil,
    this.ket,
    this.periksa,
  });

  final String judul, berhasil;
  final String? ket;
  final List<_Kolom> kolom;
  final String? Function(List<String>)? periksa;

  /// False bila pengguna membatalkan verifikasinya; isiannya dibiarkan.
  final Future<bool> Function(List<String>) kirim;

  @override
  State<_Formulir> createState() => _FormulirState();
}

class _FormulirState extends State<_Formulir> {
  final _kunci = GlobalKey<FormState>();
  late final _isi = [for (final _ in widget.kolom) TextEditingController()];
  bool _lihat = false, _sibuk = false;
  String? _galat, _info;

  @override
  void dispose() {
    for (final c in _isi) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _kirim() async {
    if (!_kunci.currentState!.validate()) return;
    final v = [for (final c in _isi) c.text];
    final salah = widget.periksa?.call(v);
    setState(() {
      _galat = salah;
      _info = null;
      _sibuk = salah == null;
    });
    if (salah != null) return;
    FocusScope.of(context).unfocus();
    try {
      if (await widget.kirim(v)) {
        for (final c in _isi) {
          c.clear();
        }
        _info = widget.berhasil;
      }
    } catch (e) {
      _galat = pesanGalat(e);
    }
    if (mounted) setState(() => _sibuk = false);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(Jari.kartu),
        border: Border.all(color: Warna.container4),
      ),
      child: Form(
        key: _kunci,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Expanded(child: Text(widget.judul, style: t.titleMedium)),
                IconButton(
                  tooltip: _lihat
                      ? 'Sembunyikan kata sandi'
                      : 'Tampilkan kata sandi',
                  icon: Icon(
                    _lihat ? Icons.visibility_off : Icons.visibility_outlined,
                  ),
                  onPressed: () => setState(() => _lihat = !_lihat),
                ),
              ],
            ),
            if (widget.ket != null) Text(widget.ket!, style: t.bodySmall),
            for (final (i, k) in widget.kolom.indexed) ...[
              const SizedBox(height: 12),
              TextFormField(
                controller: _isi[i],
                obscureText: k.rahasia && !_lihat,
                keyboardType: k.rahasia ? null : TextInputType.emailAddress,
                autocorrect: false,
                textInputAction: i == widget.kolom.length - 1
                    ? TextInputAction.done
                    : TextInputAction.next,
                decoration: InputDecoration(labelText: k.label),
                validator: (v) => k.periksa(v ?? ''),
              ),
            ],
            if (_galat != null || _info != null) ...[
              const SizedBox(height: 12),
              Semantics(
                liveRegion: true,
                child: Text(
                  _galat ?? _info!,
                  style: t.bodyMedium?.copyWith(
                    color: _galat != null ? Warna.error : Warna.sukses,
                  ),
                ),
              ),
            ],
            const SizedBox(height: 16),
            FilledButton(
              onPressed: _sibuk ? null : _kirim,
              child: Text(_sibuk ? 'Menyimpan' : widget.judul),
            ),
          ],
        ),
      ),
    );
  }
}
