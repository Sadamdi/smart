import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../domain/kode_akses.dart';
import '../domain/verifikasi.dart';
import 'auth_controller.dart';
import 'lembar_verifikasi.dart';
import '../../../core/widgets/kotak_kode.dart';
import '../../../core/widgets/laut.dart';

part 'akses_pages.dart';

final _pola = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

const _alih = Duration(milliseconds: 260);

/// Laut malam dengan Nyala di atas, lembar isian menempel di bawah setinggi isinya. Ruang yang tersisa menjadi
/// pemandangan, jadi tidak ada bidang kosong di layar tinggi; saat papan ketik terbuka pemandangannya menyusut.
class _Kerangka extends StatelessWidget {
  const _Kerangka({
    required this.judul,
    required this.subjudul,
    required this.mimik,
    required this.anak,
    required this.kaki,
    this.geleng = false,
    this.kembali,
  });

  final String judul;
  final String subjudul;
  final MimikNyala mimik;
  final bool geleng;
  final Widget anak;
  final Widget kaki;

  /// Tombol kembali di kanan atas beserta keterangannya.
  final ({String label, VoidCallback aksi})? kembali;

  @override
  Widget build(BuildContext context) {
    // Langit selalu biru tua, jadi ikon status dibuat terang di kedua mode.
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: Scaffold(
        backgroundColor: Warna.surface,
        body: LayoutBuilder(
          builder: (context, c) => SingleChildScrollView(
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: c.maxHeight),
              child: IntrinsicHeight(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Expanded(child: _langit(context)),
                    Padding(
                      padding: EdgeInsets.fromLTRB(
                        24,
                        10,
                        24,
                        12 + MediaQuery.paddingOf(context).bottom,
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          anak,
                          const SizedBox(height: 6),
                          Center(child: kaki),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _langit(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final k = kembali;
    return ColoredBox(
      color: Warna.hero,
      child: ClipRect(
        // Urutan dibalik supaya cahaya Nyala digambar lebih dulu dan tidak menutupi judul.
        child: Column(
          verticalDirection: VerticalDirection.up,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Expanded(
              child: ConstrainedBox(
                constraints: const BoxConstraints(minHeight: 128),
                child: LautNyala(mimik: mimik, geleng: geleng),
              ),
            ),
            Padding(
              padding: EdgeInsets.fromLTRB(
                24,
                MediaQuery.paddingOf(context).top + 14,
                12,
                0,
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  SizedBox(
                    height: 48,
                    child: Row(
                      children: [
                        SvgPicture.asset(
                          'assets/tulisan-putih.svg',
                          height: 30,
                          semanticsLabel: 'SMART',
                        ),
                        const Spacer(),
                        if (k != null)
                          IconButton(
                            tooltip: k.label,
                            color: Warna.putih,
                            onPressed: k.aksi,
                            icon: const Icon(Icons.arrow_back_rounded),
                          ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    judul,
                    style: t.headlineMedium?.copyWith(
                      fontSize: 28,
                      color: Warna.putih,
                    ),
                  ),
                  const SizedBox(height: 4),
                  ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 280),
                    child: Text(
                      subjudul,
                      style: t.bodyMedium?.copyWith(color: Warna.heroTeks),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Mimik mengikuti kolom yang sedang diisi: melirik ke tulisan, memejam saat kata sandi tersembunyi, mengintip saat
/// kata sandi ditampilkan, dan bingung bila gagal.
MimikNyala _mimikIsian({
  required bool galat,
  required FocusNode sandi,
  required bool lihat,
  required Map<FocusNode, TextEditingController> isian,
  MimikNyala diam = MimikNyala.senang,
}) {
  if (galat) return MimikNyala.heran;
  if (sandi.hasFocus && !lihat) return MimikNyala.tertutup;
  for (final MapEntry(key: fokus, value: teks) in isian.entries) {
    if (fokus.hasFocus) return MimikNyala.lirik(teks.text.length);
  }
  return diam;
}

class LoginPage extends StatefulWidget {
  const LoginPage({super.key});

  @override
  State<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends State<LoginPage> {
  final _kunci = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _sandi = TextEditingController();
  final _fEmail = FocusNode();
  final _fSandi = FocusNode();
  final _c = Get.find<AuthController>();
  late final _isian = Listenable.merge([_email, _sandi, _fEmail, _fSandi]);
  bool _lihat = false;

  @override
  void initState() {
    super.initState();
    _c.bersihkanForm();
  }

  @override
  void dispose() {
    _email.dispose();
    _sandi.dispose();
    _fEmail.dispose();
    _fSandi.dispose();
    super.dispose();
  }

  Future<void> _masuk() async {
    if (!_kunci.currentState!.validate()) return;
    await _c.masuk(_email.text.trim(), _sandi.text);
  }

  @override
  Widget build(BuildContext context) => Obx(() {
    final galat = _c.galatForm.value;
    final mengirim = _c.mengirim.value;
    return ListenableBuilder(
      listenable: _isian,
      builder: (context, _) => _Kerangka(
        judul: 'Halo lagi!',
        subjudul: 'Masuk untuk melihat tenggat dan rekomendasimu.',
        geleng: galat != null,
        mimik: _mimikIsian(
          galat: galat != null,
          sandi: _fSandi,
          lihat: _lihat,
          isian: {_fEmail: _email, _fSandi: _sandi},
        ),
        kaki: _Ajakan(
          tanya: 'Belum punya akun?',
          aksi: 'Daftar Akun Baru',
          onTap: () => context.go('/daftar'),
        ),
        anak: Form(
          key: _kunci,
          child: AutofillGroup(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _KolomEmail(
                  kendali: _email,
                  fokus: _fEmail,
                  onUbah: _c.bersihkanGalat,
                ),
                const SizedBox(height: 14),
                _KolomSandi(
                  kendali: _sandi,
                  fokus: _fSandi,
                  lihat: _lihat,
                  onLihat: () => setState(() => _lihat = !_lihat),
                  onUbah: _c.bersihkanGalat,
                  onKirim: _masuk,
                  autofill: AutofillHints.password,
                  periksa: (v) => v.isEmpty ? 'Kata sandi wajib diisi.' : null,
                ),
                _KotakGalat(galat),
                Wrap(
                  alignment: WrapAlignment.spaceBetween,
                  children: [
                    TextButton(
                      style: TextButton.styleFrom(
                        padding: const EdgeInsets.symmetric(horizontal: 4),
                      ),
                      onPressed: () => context.go('/lupa-sandi'),
                      child: const Text('Lupa kata sandi'),
                    ),
                    TextButton(
                      style: TextButton.styleFrom(
                        padding: const EdgeInsets.symmetric(horizontal: 4),
                      ),
                      onPressed: () => context.go('/kode'),
                      child: const Text('Punya kode'),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                _TombolKirim(
                  label: 'Masuk',
                  mengirim: mengirim,
                  onTekan: _masuk,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  });
}

class DaftarPage extends StatefulWidget {
  const DaftarPage({super.key});

  @override
  State<DaftarPage> createState() => _DaftarPageState();
}

class _DaftarPageState extends State<DaftarPage> {
  final _kunci = GlobalKey<FormState>();
  final _nama = TextEditingController();
  final _email = TextEditingController();
  final _sandi = TextEditingController();
  final _fNama = FocusNode();
  final _fEmail = FocusNode();
  final _fSandi = FocusNode();
  final _c = Get.find<AuthController>();
  late final _isian = Listenable.merge([
    _nama,
    _email,
    _sandi,
    _fNama,
    _fEmail,
    _fSandi,
  ]);
  bool _lihat = false;
  String _peran = 'mahasiswa';

  /// 1: pilih peran, 2: isi akun.
  int _langkah = 1;

  @override
  void initState() {
    super.initState();
    _c.bersihkanForm();
  }

  @override
  void dispose() {
    _nama.dispose();
    _email.dispose();
    _sandi.dispose();
    _fNama.dispose();
    _fEmail.dispose();
    _fSandi.dispose();
    super.dispose();
  }

  Future<void> _daftar() async {
    if (!_kunci.currentState!.validate()) return;
    await _c.daftar(
      _nama.text.trim(),
      _email.text.trim(),
      _sandi.text,
      peran: _peran,
    );
  }

  void _keLangkah(int n) {
    FocusScope.of(context).unfocus();
    _c.bersihkanGalat();
    setState(() => _langkah = n);
  }

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: _langkah == 1,
    onPopInvokedWithResult: (keluar, _) {
      if (!keluar) _keLangkah(1);
    },
    child: Obx(() {
      final galat = _c.galatForm.value;
      final mengirim = _c.mengirim.value;
      return ListenableBuilder(
        listenable: _isian,
        builder: (context, _) => _Kerangka(
          judul: _langkah == 1 ? 'Kenalan dulu' : 'Hampir selesai',
          subjudul: _langkah == 1
              ? 'Langkah 1 dari 2: siapa kamu?'
              : 'Langkah 2 dari 2: buat akunmu.',
          kembali: _langkah == 1
              ? null
              : (label: 'Ganti peran', aksi: () => _keLangkah(1)),
          geleng: galat != null,
          mimik: _mimikIsian(
            galat: galat != null,
            sandi: _fSandi,
            lihat: _lihat,
            isian: {_fNama: _nama, _fEmail: _email, _fSandi: _sandi},
            diam: _langkah == 1 && _peran == 'mahasiswa'
                ? MimikNyala.gembira
                : MimikNyala.senang,
          ).berkacamata(_peran == 'dosen'),
          kaki: _Ajakan(
            tanya: 'Sudah punya akun?',
            aksi: 'Masuk',
            onTap: () => context.go('/masuk'),
          ),
          anak: Form(
            key: _kunci,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                _Tahap(_langkah),
                const SizedBox(height: 16),
                AnimatedSize(
                  duration: MediaQuery.disableAnimationsOf(context)
                      ? Duration.zero
                      : _alih,
                  curve: Curves.easeOutCubic,
                  alignment: Alignment.topCenter,
                  child: _langkah == 1
                      ? _pilihPeran()
                      : _isiAkun(galat, mengirim),
                ),
              ],
            ),
          ),
        ),
      );
    }),
  );

  Widget _pilihPeran() => _Muncul(
    key: const ValueKey(1),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        IntrinsicHeight(
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              for (final (i, p) in _pilihanPeran.indexed) ...[
                if (i > 0) const SizedBox(width: 12),
                Expanded(
                  child: _KartuPeran(
                    pilihan: p,
                    terpilih: _peran == p.nilai,
                    onTap: () => setState(() => _peran = p.nilai),
                  ),
                ),
              ],
            ],
          ),
        ),
        const SizedBox(height: 16),
        FilledButton(
          onPressed: () => _keLangkah(2),
          child: const Text('Lanjut'),
        ),
      ],
    ),
  );

  Widget _isiAkun(String? galat, bool mengirim) => _Muncul(
    key: const ValueKey(2),
    child: AutofillGroup(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextFormField(
            controller: _nama,
            focusNode: _fNama,
            textInputAction: TextInputAction.next,
            autofillHints: const [AutofillHints.name],
            textCapitalization: TextCapitalization.words,
            onChanged: (_) => _c.bersihkanGalat(),
            decoration: const InputDecoration(
              labelText: 'Nama lengkap',
              prefixIcon: Icon(Icons.person_outline),
            ),
            validator: (v) => (v ?? '').trim().isEmpty
                ? 'Nama wajib diisi.'
                : (v!.trim().length > 200 ? 'Nama terlalu panjang.' : null),
          ),
          const SizedBox(height: 14),
          _KolomEmail(
            kendali: _email,
            fokus: _fEmail,
            onUbah: _c.bersihkanGalat,
          ),
          const SizedBox(height: 14),
          _KolomSandi(
            kendali: _sandi,
            fokus: _fSandi,
            lihat: _lihat,
            onLihat: () => setState(() => _lihat = !_lihat),
            onUbah: _c.bersihkanGalat,
            onKirim: _daftar,
            autofill: AutofillHints.newPassword,
            bantuan: _SyaratSandi(_sandi.text.length >= 8),
            periksa: (v) =>
                v.length < 8 ? 'Kata sandi minimal 8 karakter.' : null,
          ),
          _KotakGalat(galat),
          const SizedBox(height: 18),
          _TombolKirim(
            label: 'Buat akun',
            mengirim: mengirim,
            onTekan: _daftar,
          ),
        ],
      ),
    ),
  );
}

class _KolomEmail extends StatelessWidget {
  const _KolomEmail({
    required this.kendali,
    required this.fokus,
    required this.onUbah,
    this.onKirim,
  });

  final TextEditingController kendali;
  final FocusNode fokus;
  final VoidCallback onUbah;

  /// Diisi bila email adalah kolom terakhir, sehingga papan ketik langsung mengirim.
  final VoidCallback? onKirim;

  @override
  Widget build(BuildContext context) => TextFormField(
    controller: kendali,
    focusNode: fokus,
    keyboardType: TextInputType.emailAddress,
    autofillHints: const [AutofillHints.email],
    textInputAction: onKirim == null
        ? TextInputAction.next
        : TextInputAction.done,
    onChanged: (_) => onUbah(),
    onFieldSubmitted: onKirim == null ? null : (_) => onKirim!(),
    decoration: const InputDecoration(
      labelText: 'Email',
      prefixIcon: Icon(Icons.mail_outline),
    ),
    validator: (v) => _pola.hasMatch((v ?? '').trim())
        ? null
        : 'Masukkan alamat email yang valid.',
  );
}

class _KolomSandi extends StatelessWidget {
  const _KolomSandi({
    required this.kendali,
    required this.fokus,
    required this.lihat,
    required this.onLihat,
    required this.onUbah,
    required this.onKirim,
    required this.autofill,
    required this.periksa,
    this.bantuan,
  });

  final TextEditingController kendali;
  final FocusNode fokus;
  final bool lihat;
  final VoidCallback onLihat, onUbah, onKirim;
  final String autofill;
  final String? Function(String) periksa;
  final Widget? bantuan;

  @override
  Widget build(BuildContext context) => TextFormField(
    controller: kendali,
    focusNode: fokus,
    obscureText: !lihat,
    autofillHints: [autofill],
    onChanged: (_) => onUbah(),
    onFieldSubmitted: (_) => onKirim(),
    decoration: InputDecoration(
      labelText: 'Kata sandi',
      prefixIcon: const Icon(Icons.lock_outline),
      helper: bantuan,
      suffixIcon: IconButton(
        tooltip: lihat ? 'Sembunyikan' : 'Tampilkan',
        icon: Icon(lihat ? Icons.visibility_off : Icons.visibility_outlined),
        onPressed: onLihat,
      ),
    ),
    validator: (v) => periksa(v ?? ''),
  );
}

/// Syarat panjang kata sandi yang tercentang begitu terpenuhi, sebelum formulir dikirim.
class _SyaratSandi extends StatelessWidget {
  const _SyaratSandi(this.cukup);

  final bool cukup;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      Icon(
        cukup ? Icons.check_circle_rounded : Icons.circle_outlined,
        size: 16,
        color: cukup ? Warna.sukses : Warna.muted,
      ),
      const SizedBox(width: 6),
      Expanded(
        child: Text(
          'Minimal 8 karakter',
          style: Theme.of(context).textTheme.bodySmall
              ?.copyWith(color: cukup ? Warna.sukses : Warna.muted),
        ),
      ),
    ],
  );
}

class _TombolKirim extends StatelessWidget {
  const _TombolKirim({
    required this.label,
    required this.mengirim,
    required this.onTekan,
  });

  final String label;
  final bool mengirim;
  final VoidCallback onTekan;

  @override
  Widget build(BuildContext context) => FilledButton(
    onPressed: mengirim ? null : onTekan,
    child: mengirim
        ? const SizedBox(
            height: 20,
            width: 20,
            child: CircularProgressIndicator(strokeWidth: 2),
          )
        : Text(label),
  );
}

/// Muncul sekali dengan memudar dan naik sedikit.
class _Muncul extends StatelessWidget {
  const _Muncul({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    if (MediaQuery.disableAnimationsOf(context)) return child;
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: _alih,
      curve: Curves.easeOutCubic,
      builder: (_, v, anak) => Opacity(
        opacity: v,
        child: Transform.translate(
          offset: Offset(0, 14 * (1 - v)),
          child: anak,
        ),
      ),
      child: child,
    );
  }
}

/// Dua garis kemajuan pendaftaran. Teksnya sudah ada di judul layar.
class _Tahap extends StatelessWidget {
  const _Tahap(this.langkah);

  final int langkah;

  @override
  Widget build(BuildContext context) => Row(
    children: [
      for (var i = 0; i < 2; i++) ...[
        if (i > 0) const SizedBox(width: 6),
        Expanded(
          child: AnimatedContainer(
            duration: _alih,
            height: 5,
            decoration: BoxDecoration(
              color: i < langkah ? Warna.primary : Warna.container4,
              borderRadius: BorderRadius.circular(3),
            ),
          ),
        ),
      ],
    ],
  );
}

const _pilihanPeran = [
  (
    nilai: 'mahasiswa',
    label: 'Mahasiswa atau umum',
    keterangan: 'S1 sampai S3',
    ikon: Icons.school_outlined,
  ),
  (
    nilai: 'dosen',
    label: 'Dosen',
    keterangan: 'Studi lanjut dan riset',
    ikon: Icons.badge_outlined,
  ),
];

class _KartuPeran extends StatelessWidget {
  const _KartuPeran({
    required this.pilihan,
    required this.terpilih,
    required this.onTap,
  });

  final ({String nilai, String label, String keterangan, IconData ikon})
  pilihan;
  final bool terpilih;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Semantics(
      selected: terpilih,
      inMutuallyExclusiveGroup: true,
      button: true,
      child: Material(
        color: terpilih ? Warna.container3 : Warna.kartu,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(Jari.kartu),
          side: BorderSide(
            color: terpilih ? Warna.primary : Warna.outline,
            width: 2,
          ),
        ),
        child: InkWell(
          key: Key('peran-${pilihan.nilai}'),
          borderRadius: BorderRadius.circular(Jari.kartu),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(pilihan.ikon, color: Warna.primary, size: 26),
                    const Spacer(),
                    AnimatedScale(
                      scale: terpilih ? 1 : 0,
                      duration: const Duration(milliseconds: 180),
                      curve: Curves.easeOutBack,
                      child: Icon(
                        Icons.check_circle_rounded,
                        color: Warna.primary,
                        size: 22,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Text(pilihan.label, style: t.titleSmall),
                const SizedBox(height: 2),
                Text(pilihan.keterangan, style: t.bodySmall),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Pertanyaan berwarna teks biasa, hanya tautannya yang menonjol.
class _Ajakan extends StatelessWidget {
  const _Ajakan({required this.tanya, required this.aksi, required this.onTap});

  final String tanya;
  final String aksi;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Wrap(
      alignment: WrapAlignment.center,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        Text(tanya, style: t.bodyMedium),
        TextButton(
          onPressed: onTap,
          child: Text(
            aksi,
            style: TextStyle(
              fontWeight: FontWeight.w700,
              decoration: TextDecoration.underline,
              decorationColor: Warna.primary,
            ),
          ),
        ),
      ],
    );
  }
}

/// Pesan galat dari server; tidak memakan tempat bila [pesan] kosong.
class _KotakGalat extends StatelessWidget {
  const _KotakGalat(this.pesan);

  final String? pesan;

  @override
  Widget build(BuildContext context) {
    final p = pesan;
    if (p == null) return const SizedBox.shrink();
    return Semantics(
      liveRegion: true,
      child: Container(
        margin: const EdgeInsets.only(top: 14),
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: Warna.errorSoft,
          borderRadius: BorderRadius.circular(12),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(Icons.error_outline_rounded, size: 20, color: Warna.error),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                p,
                key: const Key('galat-form'),
                style: TextStyle(color: Warna.error),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
