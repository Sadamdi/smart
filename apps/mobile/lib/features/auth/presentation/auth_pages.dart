import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import 'auth_controller.dart';

final _pola = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');

/// Kepala biru dengan Nyala di atas lembar isian.
class _Kerangka extends StatelessWidget {
  const _Kerangka({
    required this.judul,
    required this.subjudul,
    required this.anak,
    required this.kaki,
    this.rasa = 'nyala',
  });

  final String judul;
  final String subjudul;
  final String rasa;
  final Widget anak;
  final Widget kaki;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    // Kepala selalu biru tua, jadi ikon status dibuat terang di kedua mode.
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: Scaffold(
        backgroundColor: Warna.hero,
        body: SafeArea(
          bottom: false,
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(24, 16, 16, 18),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          SvgPicture.asset(
                            'assets/tulisan-putih.svg',
                            height: 30,
                            semanticsLabel: 'SMART',
                          ),
                          const SizedBox(height: 14),
                          FittedBox(
                            fit: BoxFit.scaleDown,
                            child: Text(
                              judul,
                              style: t.headlineMedium?.copyWith(
                                color: Colors.white,
                              ),
                            ),
                          ),
                          // Selalu memesan dua baris supaya tinggi kepala sama.
                          Stack(
                            children: [
                              ExcludeSemantics(
                                child: Text('\n', style: t.bodySmall),
                              ),
                              Text(
                                subjudul,
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: t.bodySmall?.copyWith(
                                  color: Warna.heroTeks,
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                    ExcludeSemantics(
                      child: SvgPicture.asset(
                        'assets/$rasa.svg',
                        width: 108,
                        height: 108,
                      ),
                    ),
                  ],
                ),
              ),
              Expanded(
                child: Container(
                  width: double.infinity,
                  decoration: BoxDecoration(
                    color: Warna.surface,
                    borderRadius: const BorderRadius.vertical(
                      top: Radius.circular(28),
                    ),
                  ),
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.fromLTRB(22, 22, 22, 24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        anak,
                        const SizedBox(height: 14),
                        Center(child: kaki),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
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
  final _c = Get.find<AuthController>();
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
    super.dispose();
  }

  Future<void> _masuk() async {
    if (!_kunci.currentState!.validate()) return;
    await _c.masuk(_email.text.trim(), _sandi.text);
  }

  @override
  Widget build(BuildContext context) {
    return _Kerangka(
      judul: 'Halo lagi!',
      subjudul: 'Masuk untuk melihat tenggat dan rekomendasimu.',
      kaki: _Ajakan(
        tanya: 'Belum punya akun?',
        aksi: 'Daftar Akun Baru',
        onTap: () => context.go('/daftar'),
      ),
      anak: Form(
        key: _kunci,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextFormField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              autofillHints: const [AutofillHints.email],
              textInputAction: TextInputAction.next,
              decoration: const InputDecoration(
                labelText: 'Email',
                prefixIcon: Icon(Icons.mail_outline),
              ),
              validator: (v) => _pola.hasMatch((v ?? '').trim())
                  ? null
                  : 'Masukkan alamat email yang valid.',
            ),
            const SizedBox(height: 14),
            TextFormField(
              controller: _sandi,
              obscureText: !_lihat,
              autofillHints: const [AutofillHints.password],
              decoration: InputDecoration(
                labelText: 'Kata sandi',
                prefixIcon: const Icon(Icons.lock_outline),
                suffixIcon: IconButton(
                  tooltip: _lihat ? 'Sembunyikan' : 'Tampilkan',
                  icon: Icon(
                    _lihat ? Icons.visibility_off : Icons.visibility_outlined,
                  ),
                  onPressed: () => setState(() => _lihat = !_lihat),
                ),
              ),
              validator: (v) =>
                  (v ?? '').isEmpty ? 'Kata sandi wajib diisi.' : null,
              onFieldSubmitted: (_) => _masuk(),
            ),
            Obx(
              () => _c.galatForm.value == null
                  ? const SizedBox.shrink()
                  : Padding(
                      padding: const EdgeInsets.only(top: 14),
                      child: _KotakGalat(_c.galatForm.value!),
                    ),
            ),
            const SizedBox(height: 20),
            Obx(
              () => FilledButton(
                onPressed: _c.mengirim.value ? null : _masuk,
                child: _c.mengirim.value
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      )
                    : const Text('Masuk'),
              ),
            ),
          ],
        ),
      ),
    );
  }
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
  final _c = Get.find<AuthController>();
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

  @override
  Widget build(BuildContext context) {
    return PopScope(
      canPop: _langkah == 1,
      onPopInvokedWithResult: (keluar, _) {
        if (!keluar) setState(() => _langkah = 1);
      },
      child: _Kerangka(
        judul: _langkah == 1 ? 'Kenalan dulu' : 'Hampir selesai',
        subjudul: _langkah == 1
            ? 'Langkah 1 dari 2: siapa kamu?'
            : 'Langkah 2 dari 2: buat akunmu.',
        rasa: _langkah == 1 ? 'nyala-girang' : 'nyala',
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
              if (_langkah == 1) ...[
                for (final p in _pilihanPeran) ...[
                  _KartuPeran(
                    pilihan: p,
                    terpilih: _peran == p.nilai,
                    onTap: () => setState(() => _peran = p.nilai),
                  ),
                  const SizedBox(height: 10),
                ],
                const SizedBox(height: 4),
                FilledButton(
                  onPressed: () => setState(() => _langkah = 2),
                  child: const Text('Lanjut'),
                ),
              ] else ...[
                Align(
                  alignment: Alignment.centerLeft,
                  child: TextButton.icon(
                    onPressed: () => setState(() => _langkah = 1),
                    icon: const Icon(Icons.arrow_back_rounded, size: 18),
                    label: const Text('Ganti peran'),
                  ),
                ),
                TextFormField(
                  controller: _nama,
                  textInputAction: TextInputAction.next,
                  autofillHints: const [AutofillHints.name],
                  textCapitalization: TextCapitalization.words,
                  decoration: const InputDecoration(
                    labelText: 'Nama lengkap',
                    prefixIcon: Icon(Icons.person_outline),
                  ),
                  validator: (v) => (v ?? '').trim().isEmpty
                      ? 'Nama wajib diisi.'
                      : (v!.trim().length > 200
                            ? 'Nama terlalu panjang.'
                            : null),
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _email,
                  keyboardType: TextInputType.emailAddress,
                  textInputAction: TextInputAction.next,
                  autofillHints: const [AutofillHints.email],
                  decoration: const InputDecoration(
                    labelText: 'Email',
                    prefixIcon: Icon(Icons.mail_outline),
                  ),
                  validator: (v) => _pola.hasMatch((v ?? '').trim())
                      ? null
                      : 'Masukkan alamat email yang valid.',
                ),
                const SizedBox(height: 14),
                TextFormField(
                  controller: _sandi,
                  obscureText: !_lihat,
                  autofillHints: const [AutofillHints.newPassword],
                  onFieldSubmitted: (_) => _daftar(),
                  decoration: InputDecoration(
                    labelText: 'Kata sandi',
                    prefixIcon: const Icon(Icons.lock_outline),
                    suffixIcon: IconButton(
                      tooltip: _lihat ? 'Sembunyikan' : 'Tampilkan',
                      icon: Icon(
                        _lihat
                            ? Icons.visibility_off
                            : Icons.visibility_outlined,
                      ),
                      onPressed: () => setState(() => _lihat = !_lihat),
                    ),
                  ),
                  validator: (v) => (v ?? '').length < 8
                      ? 'Kata sandi minimal 8 karakter.'
                      : null,
                ),
                Obx(
                  () => _c.galatForm.value == null
                      ? const SizedBox.shrink()
                      : Padding(
                          padding: const EdgeInsets.only(top: 14),
                          child: _KotakGalat(_c.galatForm.value!),
                        ),
                ),
                const SizedBox(height: 20),
                Obx(
                  () => FilledButton(
                    onPressed: _c.mengirim.value ? null : _daftar,
                    child: _c.mengirim.value
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Text('Daftar'),
                  ),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

const _pilihanPeran = [
  (
    nilai: 'mahasiswa',
    label: 'Mahasiswa atau umum',
    keterangan: 'Cari beasiswa S1 sampai S3 sesuai profil Anda.',
    ikon: Icons.school_outlined,
  ),
  (
    nilai: 'dosen',
    label: 'Dosen',
    keterangan: 'Cari beasiswa studi lanjut dan riset dengan NIDN atau NUPTK.',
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
      button: true,
      child: Material(
        color: terpilih ? Warna.container3 : Warna.kartu,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(Jari.kartuDalam),
          side: BorderSide(
            color: terpilih ? Warna.primary : Warna.outline,
            width: terpilih ? 2 : 1,
          ),
        ),
        child: InkWell(
          key: Key('peran-${pilihan.nilai}'),
          borderRadius: BorderRadius.circular(Jari.kartuDalam),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              children: [
                Icon(pilihan.ikon, color: Warna.primary),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(pilihan.label, style: t.titleSmall),
                      Text(pilihan.keterangan, style: t.bodySmall),
                    ],
                  ),
                ),
                Icon(
                  terpilih
                      ? Icons.radio_button_checked
                      : Icons.radio_button_unchecked,
                  color: terpilih ? Warna.primary : Warna.muted,
                ),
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

class _KotakGalat extends StatelessWidget {
  const _KotakGalat(this.pesan);

  final String pesan;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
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
              pesan,
              key: const Key('galat-form'),
              style: TextStyle(color: Warna.error),
            ),
          ),
        ],
      ),
    );
  }
}
