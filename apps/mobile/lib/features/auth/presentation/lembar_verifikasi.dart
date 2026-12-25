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

typedef Kerjakan = Future<void> Function(BuktiVerifikasi);

/// Isi lembar sesudah pemilik akun terbukti. Bukti null berarti buktinya harus kata sandi, jadi formulirnya memuat kolom
/// kata sandi sendiri. [LembarVerifikasiState] dipakai untuk menutup lembar atau melanjutkan ke kode berikutnya.
typedef BuatFormulir = Widget Function(BuktiVerifikasi?, LembarVerifikasiState);

/// Meminta bukti lewat email, lalu langsung mengerjakan perubahannya. True bila selesai, false bila dibatalkan. Galat saat
/// meminta kode diteruskan ke pemanggil.
Future<bool> verifikasiLalu(
  BuildContext context,
  MintaVerifikasi minta,
  Kerjakan jalankan,
) async {
  final v = await Get.find<AuthRepository>().mintaVerifikasi(minta);
  if (!v.perlu && minta.tujuan == TujuanVerifikasi.emailAkun) {
    await jalankan(const BuktiVerifikasi());
    return true;
  }
  if (!context.mounted) return false;
  return _buka(context, _Tahap(minta, v.perlu ? v : null, jalankan: jalankan));
}

/// Meminta bukti lewat email, lalu membuka [formulir] di lembar yang sama. [tanpaKode]: alamat lama belum pernah terbukti,
/// jadi surat ke sana bisa sampai ke orang lain dan tidak dikirim.
Future<bool> isiSesudahTerbukti(
  BuildContext context,
  MintaVerifikasi minta,
  BuatFormulir formulir, {
  bool tanpaKode = false,
}) async {
  final v = tanpaKode
      ? null
      : await Get.find<AuthRepository>().mintaVerifikasi(minta);
  if (!context.mounted) return false;
  return _buka(
    context,
    _Tahap(minta, v?.perlu == true ? v : null, formulir: formulir),
  );
}

Future<bool> _buka(BuildContext context, _Tahap awal) async =>
    await showModalBottomSheet<bool>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      useSafeArea: true,
      builder: (_) => _LembarVerifikasi(awal),
    ) ??
    false;

class _Tahap {
  const _Tahap(this.minta, this.kode, {this.jalankan, this.formulir});

  final MintaVerifikasi minta;
  final PermintaanVerifikasi? kode;
  final Kerjakan? jalankan;
  final BuatFormulir? formulir;
}

class _LembarVerifikasi extends StatefulWidget {
  const _LembarVerifikasi(this.awal);

  final _Tahap awal;

  @override
  State<_LembarVerifikasi> createState() => LembarVerifikasiState();
}

class LembarVerifikasiState extends State<_LembarVerifikasi> {
  late _Tahap _tahap = widget.awal;
  BuktiVerifikasi? _bukti;

  void selesai() {
    if (mounted) Navigator.pop(context, true);
  }

  /// Langkah berikutnya memakai kode baru, misalnya ke alamat email yang baru. [sandi] yang sudah diketik langsung menjadi
  /// bukti bila server tidak mengirim kode.
  Future<void> lanjut(
    MintaVerifikasi minta,
    Kerjakan jalankan, {
    String? sandi,
  }) async {
    final v = await Get.find<AuthRepository>().mintaVerifikasi(minta);
    if (!v.perlu && sandi != null) {
      await jalankan(BuktiVerifikasi(sandi: sandi));
      return selesai();
    }
    if (mounted) {
      setState(
        () => _tahap = _Tahap(minta, v.perlu ? v : null, jalankan: jalankan),
      );
    }
  }

  Future<void> _terbukti(BuktiVerifikasi b) async {
    if (_tahap.jalankan != null) {
      await _tahap.jalankan!(b);
      return selesai();
    }
    if (b.kode != null) {
      await Get.find<AuthRepository>().konfirmasiKode(b.id!, b.kode!);
    }
    if (mounted) setState(() => _bukti = BuktiVerifikasi(id: b.id));
  }

  @override
  Widget build(BuildContext context) {
    final formulir = _tahap.formulir, kode = _tahap.kode;
    void batal() => Navigator.pop(context, false);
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
          Text(
            _tahap.minta.judul,
            style: Theme.of(context).textTheme.titleLarge,
          ),
          const SizedBox(height: 14),
          if (formulir != null && (_bukti != null || kode == null))
            formulir(_bukti, this)
          else if (kode != null)
            LangkahKode(
              key: ValueKey(kode.id),
              minta: _tahap.minta,
              awal: kode,
              terbukti: _terbukti,
              batal: batal,
            )
          else
            FormulirAkun(
              kolom: const [KolomIsian('Kata sandi akun', wajibDiisi)],
              tombol: 'Lanjut',
              kirim: (v) => _terbukti(BuktiVerifikasi(sandi: v[0])),
            ),
        ],
      ),
    );
  }
}

/// Isian kode yang juga memantau persetujuan lewat tautan di email. [terbukti] boleh melempar galat untuk ditampilkan.
class LangkahKode extends StatefulWidget {
  const LangkahKode({
    super.key,
    required this.minta,
    required this.awal,
    required this.terbukti,
    required this.batal,
    this.teksBatal = 'Batal',
  });

  final MintaVerifikasi minta;
  final PermintaanVerifikasi awal;
  final Kerjakan terbukti;
  final VoidCallback batal;
  final String teksBatal;

  @override
  State<LangkahKode> createState() => _LangkahKodeState();
}

class _LangkahKodeState extends State<LangkahKode> {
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
          (s == 'dipakai' &&
              widget.minta.tujuan == TujuanVerifikasi.emailAkun)) {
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
      await widget.terbukti(bukti);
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
      final baru = await _repo.mintaVerifikasi(widget.minta);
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
    final penjelasan = widget.minta.penjelasan;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const UbinIkon(Icons.mark_email_read_outlined),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (penjelasan != null) ...[
                    Text(penjelasan, style: t.bodyMedium),
                    const SizedBox(height: 4),
                  ],
                  Text.rich(
                    TextSpan(
                      style: t.bodyMedium,
                      children: [
                        const TextSpan(text: 'Ketik kode yang dikirim ke '),
                        TextSpan(
                          text: _p.dikirimKe,
                          style: t.bodyMedium?.copyWith(
                            fontWeight: FontWeight.w700,
                            color: Warna.ink,
                          ),
                        ),
                        const TextSpan(
                          text: ', atau tekan tombol di email itu dan layar ini lanjut sendiri.',
                        ),
                      ],
                    ),
                  ),
                ],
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
          onPressed: _sibuk ? null : widget.batal,
          child: Text(widget.teksBatal),
        ),
      ],
    );
  }
}

String? wajibDiisi(String v) => v.isEmpty ? 'Wajib diisi.' : null;

class KolomIsian {
  const KolomIsian(
    this.label,
    this.periksa, {
    this.rahasia = true,
    this.bantuan,
  });

  final String label;
  final String? bantuan;
  final String? Function(String) periksa;
  final bool rahasia;
}

/// Formulir pendek di dalam lembar. [kirim] boleh melempar galat untuk ditampilkan.
class FormulirAkun extends StatefulWidget {
  const FormulirAkun({
    super.key,
    required this.kolom,
    required this.tombol,
    required this.kirim,
    this.pengantar,
    this.periksa,
  });

  final List<KolomIsian> kolom;
  final String tombol;
  final String? pengantar;
  final String? Function(List<String>)? periksa;
  final Future<void> Function(List<String>) kirim;

  @override
  State<FormulirAkun> createState() => _FormulirAkunState();
}

class _FormulirAkunState extends State<FormulirAkun> {
  final _kunci = GlobalKey<FormState>();
  late final _isi = [for (final _ in widget.kolom) TextEditingController()];
  bool _lihat = false, _sibuk = false;
  String? _galat;

  @override
  void dispose() {
    for (final c in _isi) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _kirim() async {
    if (_sibuk || !_kunci.currentState!.validate()) return;
    final v = [for (final c in _isi) c.text];
    final salah = widget.periksa?.call(v);
    setState(() {
      _galat = salah;
      _sibuk = salah == null;
    });
    if (salah != null) return;
    try {
      await widget.kirim(v);
    } catch (e) {
      _galat = pesanGalat(e);
    }
    if (mounted) setState(() => _sibuk = false);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Form(
      key: _kunci,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          if (widget.pengantar != null) ...[
            Text(widget.pengantar!, style: t.bodyMedium),
            const SizedBox(height: 14),
          ],
          for (final (i, k) in widget.kolom.indexed) ...[
            if (i > 0) const SizedBox(height: 12),
            TextFormField(
              controller: _isi[i],
              autofocus: i == 0,
              obscureText: k.rahasia && !_lihat,
              keyboardType: k.rahasia ? null : TextInputType.emailAddress,
              autocorrect: false,
              textInputAction: i == widget.kolom.length - 1
                  ? TextInputAction.done
                  : TextInputAction.next,
              onFieldSubmitted: (_) =>
                  i == widget.kolom.length - 1 ? _kirim() : null,
              decoration: InputDecoration(
                labelText: k.label,
                helperText: k.bantuan,
                suffixIcon: k.rahasia
                    ? IconButton(
                        tooltip: _lihat
                            ? 'Sembunyikan kata sandi'
                            : 'Tampilkan kata sandi',
                        icon: Icon(
                          _lihat
                              ? Icons.visibility_off
                              : Icons.visibility_outlined,
                        ),
                        onPressed: () => setState(() => _lihat = !_lihat),
                      )
                    : null,
              ),
              validator: (v) => k.periksa(v ?? ''),
            ),
          ],
          if (_galat != null) ...[
            const SizedBox(height: 12),
            Semantics(
              liveRegion: true,
              child: Text(
                _galat!,
                style: t.bodyMedium?.copyWith(color: Warna.error),
              ),
            ),
          ],
          const SizedBox(height: 18),
          FilledButton(
            onPressed: _sibuk ? null : _kirim,
            child: Text(_sibuk ? 'Memproses' : widget.tombol),
          ),
        ],
      ),
    );
  }
}

/// Membuktikan email akun, misalnya sebelum pengingat email dinyalakan. True bila sudah terbukti.
Future<bool> verifikasiEmailAkun(BuildContext context) => verifikasiLalu(
  context,
  const MintaVerifikasi(TujuanVerifikasi.emailAkun),
  Get.find<AuthController>().verifikasiEmail,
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
