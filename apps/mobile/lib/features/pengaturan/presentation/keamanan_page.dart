import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../auth/domain/verifikasi.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../auth/presentation/lembar_verifikasi.dart';

/// Ganti email dan kata sandi. Pemilik akun membuktikan diri lewat email dulu, baru formulirnya terbuka. Kata sandi lama
/// hanya dipakai bila email akunnya belum pernah terbukti.
class KeamananPage extends StatelessWidget {
  const KeamananPage({super.key});

  static String? _sandiBaru(String v) =>
      v.length < 8 ? 'Minimal 8 karakter.' : null;
  static String? _email(String v) =>
      RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(v.trim())
      ? null
      : 'Masukkan alamat email yang valid.';

  Future<bool> _gantiSandi(BuildContext context, AuthController c) =>
      isiSesudahTerbukti(
        context,
        const MintaVerifikasi(TujuanVerifikasi.gantiSandi),
        (bukti, lembar) => FormulirAkun(
          kolom: [
            if (bukti == null)
              const KolomIsian('Kata sandi saat ini', wajibDiisi),
            const KolomIsian(
              'Kata sandi baru',
              _sandiBaru,
              bantuan: 'Minimal 8 karakter',
            ),
            const KolomIsian('Ulangi kata sandi baru', wajibDiisi),
          ],
          periksa: (v) => v[v.length - 2] == v.last
              ? null
              : 'Ulangan kata sandi baru belum sama.',
          tombol: 'Simpan kata sandi baru',
          kirim: (v) async {
            await c.gantiSandi(v.last, bukti ?? BuktiVerifikasi(sandi: v[0]));
            lembar.selesai();
          },
        ),
      );

  Future<bool> _gantiEmail(
    BuildContext context,
    AuthController c,
  ) => isiSesudahTerbukti(
    context,
    const MintaVerifikasi(TujuanVerifikasi.gantiEmail),
    tanpaKode: !c.pengguna!.emailTerverifikasi,
    (bukti, lembar) => FormulirAkun(
      pengantar: bukti != null
          ? null
          : '${c.pengguna?.email} belum pernah diverifikasi, jadi buktikan dengan kata sandi akunmu.',
      kolom: [
        const KolomIsian(
          'Email baru',
          _email,
          rahasia: false,
          bantuan: 'Kode terakhir dikirim ke alamat ini',
        ),
        if (bukti == null) const KolomIsian('Kata sandi akun', wajibDiisi),
      ],
      tombol: 'Lanjut',
      kirim: (v) {
        final baru = v[0].trim(), sandi = bukti == null ? v[1] : null;
        return lembar.lanjut(
          MintaVerifikasi(
            TujuanVerifikasi.gantiEmail,
            emailBaru: baru,
            izin: bukti?.id,
            sandi: sandi,
          ),
          (b) => c.gantiEmail(baru, b),
          sandi: sandi,
        );
      },
    ),
  );

  @override
  Widget build(BuildContext context) {
    final c = Get.find<AuthController>();
    return Scaffold(
      appBar: const KepalaHalaman('Email dan kata sandi'),
      body: Obx(() {
        final p = c.pengguna;
        final terbukti = p?.emailTerverifikasi ?? false;
        return ListView(
          padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
          children: [
            const AjakanEmail(),
            _KartuUbah(
              ikon: Icons.alternate_email_rounded,
              judul: 'Ganti email',
              nilai: p?.email ?? '-',
              terbukti: terbukti,
              ket: terbukti
                  ? 'Kode dikirim ke email ini dulu, lalu kamu menulis email yang baru.'
                  : 'Tulis email yang baru, lalu buktikan dengan kode yang dikirim ke sana.',
              mulai: () => _gantiEmail(context, c),
              berhasil: 'Email diganti. Sesi di perangkat lain berakhir.',
            ),
            const SizedBox(height: 16),
            _KartuUbah(
              ikon: Icons.key_outlined,
              judul: 'Ganti kata sandi',
              ket: 'Kode dikirim ke email akunmu. Sesudah itu kamu membuat kata sandi baru.',
              mulai: () => _gantiSandi(context, c),
              berhasil: 'Kata sandi diganti. Sesi di perangkat lain berakhir.',
            ),
          ],
        );
      }),
    );
  }
}

/// Kartu dengan satu tombol; isiannya baru terbuka di lembar sesudah pemilik akun terbukti.
class _KartuUbah extends StatefulWidget {
  const _KartuUbah({
    required this.ikon,
    required this.judul,
    required this.ket,
    required this.mulai,
    required this.berhasil,
    this.nilai,
    this.terbukti = false,
  });

  final IconData ikon;
  final String judul, ket, berhasil;
  final String? nilai;
  final bool terbukti;

  /// False bila dibatalkan.
  final Future<bool> Function() mulai;

  @override
  State<_KartuUbah> createState() => _KartuUbahState();
}

class _KartuUbahState extends State<_KartuUbah> {
  bool _sibuk = false;
  String? _galat, _info;

  Future<void> _mulai() async {
    setState(() {
      _sibuk = true;
      _galat = _info = null;
    });
    try {
      if (await widget.mulai()) _info = widget.berhasil;
    } catch (e) {
      _galat = pesanGalat(e);
    }
    if (mounted) setState(() => _sibuk = false);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final pesan = _galat ?? _info;
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(Jari.kartu),
        border: Border.all(color: Warna.container4),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              UbinIkon(widget.ikon),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      widget.nilai == null ? 'Kata sandi' : 'Email akun',
                      style: t.titleMedium,
                    ),
                    if (widget.nilai != null)
                      Text(
                        widget.nilai!,
                        style: t.bodyMedium?.copyWith(color: Warna.ink),
                      ),
                    if (widget.terbukti)
                      Row(
                        children: [
                          Icon(
                            Icons.verified_rounded,
                            size: 16,
                            color: Warna.sukses,
                          ),
                          const SizedBox(width: 4),
                          Text(
                            'Terverifikasi',
                            style: t.bodySmall?.copyWith(color: Warna.sukses),
                          ),
                        ],
                      ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Text(widget.ket, style: t.bodyMedium),
          if (pesan != null) ...[
            const SizedBox(height: 12),
            Semantics(
              liveRegion: true,
              child: Text(
                pesan,
                style: t.bodyMedium?.copyWith(
                  color: _galat != null ? Warna.error : Warna.sukses,
                ),
              ),
            ),
          ],
          const SizedBox(height: 16),
          FilledButton(
            onPressed: _sibuk ? null : _mulai,
            child: Text(widget.judul),
          ),
        ],
      ),
    );
  }
}
