part of 'auth_pages.dart';

/// Meminta kode atur ulang kata sandi. Kodenya dikirim otomatis ke email akun, atau oleh admin bila email mati.
class LupaSandiPage extends StatefulWidget {
  const LupaSandiPage({super.key});

  @override
  State<LupaSandiPage> createState() => _LupaSandiPageState();
}

class _LupaSandiPageState extends State<LupaSandiPage> {
  final _kunci = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _fEmail = FocusNode();
  final _c = Get.find<AuthController>();
  late final _isian = Listenable.merge([_email, _fEmail]);
  bool _terkirim = false;
  bool _otomatis = false;

  @override
  void initState() {
    super.initState();
    _c.bersihkanForm();
  }

  @override
  void dispose() {
    _email.dispose();
    _fEmail.dispose();
    super.dispose();
  }

  Future<void> _minta() async {
    if (!_kunci.currentState!.validate()) return;
    FocusScope.of(context).unfocus();
    final otomatis = await _c.mintaAturUlang(_email.text.trim());
    if (otomatis == null || !mounted) return;
    setState(() {
      _terkirim = true;
      _otomatis = otomatis;
    });
  }

  @override
  Widget build(BuildContext context) => _KembaliKeMasuk(
    anak: Obx(() {
      final galat = _c.galatForm.value;
      final mengirim = _c.mengirim.value;
      return ListenableBuilder(
        listenable: _isian,
        builder: (context, _) => _Kerangka(
          judul: _terkirim
              ? (_otomatis ? 'Periksa emailmu' : 'Permintaan tercatat')
              : 'Tenang, bisa diatur ulang',
          subjudul: 'Data dan beasiswa tersimpanmu tetap ada.',
          kembali: (label: 'Kembali masuk', aksi: () => context.go('/masuk')),
          geleng: galat != null,
          mimik: galat != null
              ? MimikNyala.heran
              : _terkirim
              ? MimikNyala.gembira
              : _fEmail.hasFocus
              ? MimikNyala.lirik(_email.text.length)
              : MimikNyala.senang,
          kaki: _Ajakan(
            tanya: 'Sudah punya kode?',
            aksi: 'Masukkan kode',
            onTap: () => context.go('/kode'),
          ),
          anak: _terkirim ? _hasil(context) : _formulir(galat, mengirim),
        ),
      );
    }),
  );

  Widget _formulir(String? galat, bool mengirim) => Form(
    key: _kunci,
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(
          'Tulis email akunmu. Kode untuk membuat kata sandi baru dikirim ke email itu.',
          style: Theme.of(context).textTheme.bodyMedium,
        ),
        const SizedBox(height: 14),
        _KolomEmail(
          kendali: _email,
          fokus: _fEmail,
          onUbah: _c.bersihkanGalat,
          onKirim: _minta,
        ),
        _KotakGalat(galat),
        const SizedBox(height: 18),
        _TombolKirim(label: 'Minta kode', mengirim: mengirim, onTekan: _minta),
      ],
    ),
  );

  Widget _hasil(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          _otomatis
              ? 'Bila ${_email.text.trim()} terdaftar, tautan untuk membuat kata sandi baru segera sampai di email itu. Tautannya berlaku 24 jam.'
              : 'Bila ${_email.text.trim()} terdaftar, admin SMART mengirim kodenya ke email itu. Ini dikerjakan orang, jadi bisa memakan waktu sampai satu hari kerja.',
          style: t.bodyMedium,
        ),
        const SizedBox(height: 10),
        Text(
          '${_otomatis ? 'Belum ada setelah beberapa menit? Periksa folder spam, lalu minta lagi.' : 'Periksa juga folder spam.'} SMART tidak pernah meminta kata sandimu.',
          style: t.bodyMedium,
        ),
        const SizedBox(height: 18),
        SizedBox(
          width: double.infinity,
          child: FilledButton(
            onPressed: () => context.go('/masuk'),
            child: const Text('Kembali ke halaman masuk'),
          ),
        ),
      ],
    );
  }
}

/// Memakai kode dari email: menerima undangan admin instansi atau membuat kata sandi baru.
class KodePage extends StatefulWidget {
  const KodePage({super.key});

  @override
  State<KodePage> createState() => _KodePageState();
}

class _KodePageState extends State<KodePage> {
  final _kunci = GlobalKey<FormState>();
  final _kode = TextEditingController();
  final _nama = TextEditingController();
  final _sandi = TextEditingController();
  final _fKode = FocusNode();
  final _fNama = FocusNode();
  final _fSandi = FocusNode();
  final _c = Get.find<AuthController>();
  late final _isian = Listenable.merge([
    _kode,
    _nama,
    _sandi,
    _fKode,
    _fNama,
    _fSandi,
  ]);
  IsiKode? _isi;
  bool _lihat = false;

  bool get _akunLama => _isi!.undangan && _isi!.sudahPunyaAkun;

  @override
  void initState() {
    super.initState();
    _c.bersihkanForm();
  }

  @override
  void dispose() {
    for (final x in [_kode, _nama, _sandi]) {
      x.dispose();
    }
    for (final x in [_fKode, _fNama, _fSandi]) {
      x.dispose();
    }
    super.dispose();
  }

  Future<void> _periksa() async {
    if (!_kunci.currentState!.validate()) return;
    FocusScope.of(context).unfocus();
    final isi = await _c.periksaKode(_kode.text.trim());
    if (isi != null && mounted) setState(() => _isi = isi);
  }

  Future<void> _pakai() async {
    if (!_kunci.currentState!.validate()) return;
    await _c.pakaiKode(
      _kode.text.trim(),
      _isi!,
      nama: _nama.text.trim(),
      sandi: _sandi.text,
    );
  }

  void _ulang() {
    _c.bersihkanGalat();
    _sandi.clear();
    setState(() => _isi = null);
  }

  @override
  Widget build(BuildContext context) => _KembaliKeMasuk(
    anak: Obx(() {
      final galat = _c.galatForm.value;
      final mengirim = _c.mengirim.value;
      final isi = _isi;
      return ListenableBuilder(
        listenable: _isian,
        builder: (context, _) => _Kerangka(
          judul: 'Satu langkah lagi',
          subjudul: isi == null
              ? 'Untuk undangan admin instansi atau kata sandi baru.'
              : isi.undangan
              ? 'Terima undangan untuk mulai mengelola data dosen.'
              : 'Buat kata sandi baru yang mudah kamu ingat.',
          kembali: isi == null
              ? (label: 'Kembali masuk', aksi: () => context.go('/masuk'))
              : (label: 'Pakai kode lain', aksi: _ulang),
          geleng: galat != null,
          mimik: _mimikIsian(
            galat: galat != null,
            sandi: _fSandi,
            lihat: _lihat,
            isian: {_fKode: _kode, _fNama: _nama, _fSandi: _sandi},
          ),
          kaki: isi != null && !_akunLama
              ? const SizedBox(height: 8)
              : _Ajakan(
                  tanya: isi == null ? 'Belum punya kode?' : 'Tidak ingat?',
                  aksi: isi == null ? 'Minta kode' : 'Lupa kata sandi',
                  onTap: () => context.go('/lupa-sandi'),
                ),
          anak: Form(
            key: _kunci,
            child: isi == null
                ? _kolomKode(galat, mengirim)
                : _langkahKedua(isi, galat, mengirim),
          ),
        ),
      );
    }),
  );

  Widget _kolomKode(String? galat, bool mengirim) => Column(
    key: const ValueKey('kode'),
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: [
      TextFormField(
        key: const Key('kolom-kode'),
        controller: _kode,
        focusNode: _fKode,
        textCapitalization: TextCapitalization.characters,
        autocorrect: false,
        enableSuggestions: false,
        onChanged: (_) => _c.bersihkanGalat(),
        onFieldSubmitted: (_) => _periksa(),
        decoration: const InputDecoration(
          labelText: 'Kode',
          hintText: 'ABCDE-FGHJK-LMNPQ-RSTUV',
          helperText: 'Ada di email dari SMART.',
          prefixIcon: Icon(Icons.key_outlined),
        ),
        validator: (v) =>
            (v ?? '').trim().length < 10 ? 'Tulis kode lengkapnya.' : null,
      ),
      _KotakGalat(galat),
      const SizedBox(height: 18),
      _TombolKirim(label: 'Lanjut', mengirim: mengirim, onTekan: _periksa),
    ],
  );

  Widget _langkahKedua(IsiKode isi, String? galat, bool mengirim) {
    final t = Theme.of(context).textTheme;
    return _Muncul(
      key: const ValueKey('pakai'),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Warna.container2,
              borderRadius: BorderRadius.circular(Jari.kartu),
            ),
            child: Row(
              children: [
                Icon(
                  isi.undangan ? Icons.apartment_rounded : Icons.key_outlined,
                  color: Warna.primary,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        isi.undangan
                            ? 'Admin ${isi.namaInstansi}'
                            : 'Akun kamu',
                        style: t.titleSmall,
                      ),
                      Text(isi.email, style: t.bodySmall),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 14),
          if (_akunLama) ...[
            Text(
              'Email ini sudah punya akun SMART. Masukkan kata sandinya untuk menerima undangan.',
              style: t.bodyMedium,
            ),
            const SizedBox(height: 14),
          ],
          if (isi.undangan && !_akunLama) ...[
            TextFormField(
              key: const Key('kolom-nama'),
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
              validator: (v) =>
                  (v ?? '').trim().isEmpty ? 'Nama wajib diisi.' : null,
            ),
            const SizedBox(height: 14),
          ],
          _KolomSandi(
            kendali: _sandi,
            fokus: _fSandi,
            lihat: _lihat,
            onLihat: () => setState(() => _lihat = !_lihat),
            onUbah: _c.bersihkanGalat,
            onKirim: _pakai,
            autofill: _akunLama
                ? AutofillHints.password
                : AutofillHints.newPassword,
            bantuan: _akunLama ? null : _SyaratSandi(_sandi.text.length >= 8),
            periksa: (v) => _akunLama
                ? (v.isEmpty ? 'Kata sandi wajib diisi.' : null)
                : (v.length < 8 ? 'Kata sandi minimal 8 karakter.' : null),
          ),
          _KotakGalat(galat),
          const SizedBox(height: 18),
          _TombolKirim(
            label: !isi.undangan
                ? 'Simpan kata sandi'
                : _akunLama
                ? 'Masuk dan terima undangan'
                : 'Terima undangan',
            mengirim: mengirim,
            onTekan: _pakai,
          ),
        ],
      ),
    );
  }
}

/// Tombol kembali ponsel menuju layar masuk, bukan menutup aplikasi.
class _KembaliKeMasuk extends StatelessWidget {
  const _KembaliKeMasuk({required this.anak});

  final Widget anak;

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: false,
    onPopInvokedWithResult: (keluar, _) {
      if (!keluar) context.go('/masuk');
    },
    child: anak,
  );
}
