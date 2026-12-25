import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/kotak_kode.dart';
import '../../../core/widgets/samudra.dart';
import '../data/auth_repository.dart';
import '../domain/verifikasi.dart';
import 'auth_controller.dart';

/// Satu pintu untuk semua perubahan akun yang perlu bukti lewat email. Meminta kode, lalu menampilkan lembar isiannya;
/// [jalankan] dipanggil dengan buktinya, dari kode yang diketik atau dari persetujuan lewat tautan di email.
/// True bila perubahannya selesai, false bila dibatalkan. Galat saat meminta kode diteruskan ke pemanggil.
Future<bool> verifikasiLalu(
  BuildContext context,
  TujuanVerifikasi tujuan, {
  String? sandi,
  String? emailBaru,
  required Future<void> Function(BuktiVerifikasi) jalankan,
}) async {
  Future<PermintaanVerifikasi> minta() => Get.find<AuthRepository>()
      .mintaVerifikasi(tujuan, sandi: sandi, emailBaru: emailBaru);
  final p = await minta();
  if (!p.perlu) {
    await jalankan(const BuktiVerifikasi());
    return true;
  }
  if (!context.mounted) return false;
  return await showModalBottomSheet<bool>(
        context: context,
        showDragHandle: true,
        isScrollControlled: true,
        useSafeArea: true,
        builder: (_) => _LembarVerifikasi(
          tujuan: tujuan,
          awal: p,
          minta: minta,
          jalankan: jalankan,
        ),
      ) ??
      false;
}

class _LembarVerifikasi extends StatefulWidget {
  const _LembarVerifikasi({
    required this.tujuan,
    required this.awal,
    required this.minta,
    required this.jalankan,
  });

  final TujuanVerifikasi tujuan;
  final PermintaanVerifikasi awal;
  final Future<PermintaanVerifikasi> Function() minta;
  final Future<void> Function(BuktiVerifikasi) jalankan;

  @override
  State<_LembarVerifikasi> createState() => _LembarVerifikasiState();
}

class _LembarVerifikasiState extends State<_LembarVerifikasi> {
  final _kode = TextEditingController();
  final _repo = Get.find<AuthRepository>();
  late PermintaanVerifikasi _p = widget.awal;
  late int _jeda = widget.awal.jedaDetik;
  late final AppLifecycleListener _hidup;
  Timer? _detik, _pantau;
  bool _sibuk = false, _memantau = false;
  String? _galat, _info;

  @override
  void initState() {
    super.initState();
    _detik = Timer.periodic(const Duration(seconds: 1), (_) {
      if (_jeda > 0) setState(() => _jeda--);
    });
    // Kembali dari aplikasi email: tautannya mungkin baru saja ditekan.
    _hidup = AppLifecycleListener(onResume: _periksa);
    _mulaiPantau();
  }

  @override
  void dispose() {
    _detik?.cancel();
    _pantau?.cancel();
    _hidup.dispose();
    _kode.dispose();
    super.dispose();
  }

  void _mulaiPantau() {
    _pantau?.cancel();
    _pantau = Timer.periodic(const Duration(seconds: 3), (_) => _periksa());
  }

  Future<void> _periksa() async {
    if (_sibuk || _memantau || !(_pantau?.isActive ?? false)) return;
    _memantau = true;
    final id = _p.id!;
    try {
      final s = await _repo.keadaanVerifikasi(id);
      if (!mounted || id != _p.id) return;
      if (s == 'disetujui' ||
          (s == 'dipakai' && widget.tujuan == TujuanVerifikasi.emailAkun)) {
        _pantau?.cancel();
        await _selesaikan(BuktiVerifikasi(id: id));
      } else if (s == 'ditolak' || s == 'kedaluwarsa') {
        _pantau?.cancel();
        setState(
          () => _galat = s == 'ditolak'
              ? 'Permintaan ini dibatalkan dari email.'
              : 'Kodenya sudah kedaluwarsa. Minta kode baru.',
        );
      }
    } on Object {
      // Sambungan putus sebentar; kode tetap bisa diketik.
    } finally {
      _memantau = false;
    }
  }

  Future<void> _selesaikan(BuktiVerifikasi bukti) async {
    if (_sibuk) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      await widget.jalankan(bukti);
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (!mounted) return;
      _kode.clear();
      setState(() {
        _sibuk = false;
        _galat = pesanGalat(e);
      });
    }
  }

  void _ketik(String v) {
    if (_galat != null) setState(() => _galat = null);
    if (v.length == 6) _selesaikan(BuktiVerifikasi(id: _p.id, kode: v));
  }

  Future<void> _kirimUlang() async {
    _kode.clear();
    setState(() {
      _galat = null;
      _info = null;
      _jeda = widget.awal.jedaDetik;
    });
    try {
      final baru = await widget.minta();
      if (!mounted) return;
      setState(() {
        _p = baru;
        _jeda = baru.jedaDetik;
        _info = 'Kode baru dikirim. Kode sebelumnya tidak berlaku lagi.';
      });
      _mulaiPantau();
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final tebal = t.bodyMedium?.copyWith(
      fontWeight: FontWeight.w700,
      color: Warna.ink,
    );
    return SingleChildScrollView(
      padding: EdgeInsets.fromLTRB(
        20,
        0,
        20,
        20 + MediaQuery.viewInsetsOf(context).bottom,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(widget.tujuan.judul, style: t.titleLarge),
          const SizedBox(height: 14),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const UbinIkon(Icons.mark_email_read_outlined),
              const SizedBox(width: 12),
              Expanded(
                child: Text.rich(
                  TextSpan(
                    style: t.bodyMedium,
                    children: [
                      const TextSpan(text: 'Kami mengirim email ke '),
                      TextSpan(text: _p.dikirimKe, style: tebal),
                      const TextSpan(
                        text: '. Ketik kodenya di sini, atau tekan tombol di email itu dan layar ini lanjut sendiri.',
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          KotakKode(
            kendali: _kode,
            onUbah: _ketik,
            galat: _galat != null,
            aktif: !_sibuk,
          ),
          const SizedBox(height: 12),
          Semantics(
            liveRegion: true,
            child: Text(
              _galat ??
                  (_sibuk
                      ? 'Memeriksa'
                      : _info ??
                            'Berlaku ${_p.berlakuDetik ~/ 60} menit. Tidak ada di kotak masuk? Periksa folder spam.'),
              style: t.bodyMedium?.copyWith(
                color: _galat != null ? Warna.error : Warna.muted,
              ),
            ),
          ),
          const SizedBox(height: 16),
          OutlinedButton(
            onPressed: _jeda > 0 || _sibuk ? null : _kirimUlang,
            child: Text(
              _jeda > 0 ? 'Kirim ulang dalam $_jeda detik' : 'Kirim ulang kode',
            ),
          ),
          TextButton(
            onPressed: _sibuk ? null : () => Navigator.pop(context, false),
            child: const Text('Batal'),
          ),
        ],
      ),
    );
  }
}

/// Membuktikan email akun, misalnya sebelum pengingat email dinyalakan. True bila sudah terbukti.
Future<bool> verifikasiEmailAkun(BuildContext context) => verifikasiLalu(
  context,
  TujuanVerifikasi.emailAkun,
  jalankan: Get.find<AuthController>().verifikasiEmail,
);

/// Ajakan yang hanya tampil selama email akun belum terbukti.
class AjakanEmail extends StatefulWidget {
  const AjakanEmail({super.key, this.jarakBawah = 16});

  final double jarakBawah;

  @override
  State<AjakanEmail> createState() => _AjakanEmailState();
}

class _AjakanEmailState extends State<AjakanEmail> {
  bool _sibuk = false;

  Future<void> _mulai() async {
    final pesan = ScaffoldMessenger.of(context);
    setState(() => _sibuk = true);
    try {
      if (await verifikasiEmailAkun(context)) {
        pesan.showSnackBar(
          const SnackBar(content: Text('Email terverifikasi')),
        );
      }
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    if (p == null || p.emailTerverifikasi) return const SizedBox.shrink();
    return Padding(
      padding: EdgeInsets.only(bottom: widget.jarakBawah),
      child: BarisKartu(
        ikon: Icons.mark_email_unread_outlined,
        judul: 'Verifikasi emailmu',
        keterangan:
            'Pastikan ${p.email} benar, supaya akunmu bisa dipulihkan bila lupa kata sandi.',
        onTap: _sibuk ? null : _mulai,
      ),
    );
  });
}
