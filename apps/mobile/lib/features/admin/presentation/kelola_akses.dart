import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:get/get.dart';

import '../../../core/async_state.dart';
import '../../../core/dependensi.dart';
import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/domain/kode_akses.dart';
import '../../instansi/domain/instansi.dart';
import '../data/admin_repository.dart';

typedef Bantuan = Widget Function(String judul, List<String> baris);

void _pesan(BuildContext context, String teks) => ScaffoldMessenger.of(context)
  ..removeCurrentSnackBar()
  ..showSnackBar(SnackBar(content: Text(teks)));

/// Kode hanya tampil sekali. Bila emailnya tidak terkirim otomatis, jalan mengirimnya harus langsung terlihat.
Future<void> tampilkanKode(BuildContext context, KodeAkses k) =>
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (_) => LembarKode(k),
    );

class LembarKode extends StatefulWidget {
  const LembarKode(this.k, {super.key});

  final KodeAkses k;

  @override
  State<LembarKode> createState() => _LembarKodeState();
}

class _LembarKodeState extends State<LembarKode> {
  String? _tersalin;
  late bool _kirimSendiri = !widget.k.terkirim;

  Future<void> _salin(String apa, String teks) async {
    await Clipboard.setData(ClipboardData(text: teks));
    if (mounted) setState(() => _tersalin = apa);
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final k = widget.k;
    final kode = k.kode ?? '';
    final sampai = k.berlakuSampai;
    return SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              '${k.undangan ? 'Undangan' : 'Kode'} ${k.terkirim ? 'terkirim' : 'siap dikirim'}',
              style: t.titleLarge,
            ),
            const SizedBox(height: 6),
            Text(
              '${k.terkirim ? 'SMART sudah mengirimnya ke' : 'Kirim hanya ke'} ${k.email}. Penerima membuat kata sandinya sendiri.',
              style: t.bodyMedium,
            ),
            const SizedBox(height: 14),
            if (k.terkirim) ...[
              FilledButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('Selesai'),
              ),
              if (!_kirimSendiri)
                TextButton(
                  onPressed: () => setState(() => _kirimSendiri = true),
                  child: const Text('Emailnya tidak sampai? Kirim sendiri'),
                )
              else
                const SizedBox(height: 14),
            ],
            if (_kirimSendiri) ...[
              Container(
                padding: const EdgeInsets.symmetric(
                  vertical: 18,
                  horizontal: 12,
                ),
                decoration: BoxDecoration(
                  color: Warna.container2,
                  borderRadius: BorderRadius.circular(Jari.kartu),
                ),
                child: FittedBox(
                  fit: BoxFit.scaleDown,
                  child: SelectableText(
                    kode,
                    key: const Key('kode-baru'),
                    style: t.titleLarge?.copyWith(letterSpacing: 1),
                  ),
                ),
              ),
              const SizedBox(height: 14),
              FilledButton.icon(
                onPressed: () => Get.find<PembukaTautan>().buka(suratKode(k)),
                icon: const Icon(Icons.mail_outline),
                label: const Text('Tulis email ke penerima'),
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  for (final (i, (apa, teks)) in [
                    ('tautan', tautanKode(kode)),
                    ('kode', kode),
                  ].indexed) ...[
                    if (i > 0) const SizedBox(width: 8),
                    Expanded(
                      child: OutlinedButton(
                        onPressed: () => _salin(apa, teks),
                        child: Text(
                          _tersalin == apa ? 'Tersalin' : 'Salin $apa',
                        ),
                      ),
                    ),
                  ],
                ],
              ),
              const SizedBox(height: 12),
              Text(
                'Kode ini hanya ditampilkan sekali${sampai == null ? '' : ' dan berlaku sampai ${formatTanggal(sampai.toLocal())}'}. Bila hilang, buat yang baru; yang lama otomatis tidak berlaku.',
                style: t.bodySmall,
              ),
            ],
          ],
        ),
      ),
    );
  }
}

/// Kampus dan lembaga beserta adminnya: mengundang, membatalkan undangan, dan mencabut peran.
class TabInstansi extends StatefulWidget {
  const TabInstansi({super.key, required this.bantuan});

  final Bantuan bantuan;

  @override
  State<TabInstansi> createState() => _TabInstansiState();
}

class _TabInstansiState extends State<TabInstansi>
    with AutomaticKeepAliveClientMixin {
  AdminRepository get _repo => Get.find<AdminRepository>();
  late final _data = Muatan<List<InstansiKelola>>(() => _repo.instansi());

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _data.pastikan();
  }

  Future<void> _undang([InstansiKelola? i]) async {
    final k = await showModalBottomSheet<KodeAkses>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (_) => LembarUndang(instansi: i),
    );
    if (k == null || !mounted) return;
    _data.muat();
    await tampilkanKode(context, k);
  }

  Future<void> _cabut(({String id, String nama, String email}) a) async {
    final jadi = await showModalBottomSheet<bool>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (_) => LembarCabut(id: a.id, nama: a.nama),
    );
    if (jadi != true || !mounted) return;
    _pesan(context, 'Peran ${a.nama} dicabut.');
    await _data.muat();
  }

  Future<void> _batalkan(KodeAkses u) async {
    try {
      await _repo.cabutKode(u.id);
      if (mounted) _pesan(context, 'Undangan ${u.email} dibatalkan.');
    } catch (e) {
      if (mounted) _pesan(context, pesanGalat(e));
    }
    await _data.muat();
  }

  Widget _kartu(InstansiKelola i, TextTheme t) {
    final (label, latar, warna) = switch (i.status) {
      'terverifikasi' => ('Terverifikasi', Warna.suksesSoft, Warna.sukses),
      'ditolak' => ('Ditolak', Warna.errorSoft, Warna.error),
      _ => ('Belum diperiksa', Warna.container4, Warna.navy),
    };
    final jenis = jenisInstansi
        .firstWhereOrNull((j) => j.nilai == i.jenis)
        ?.label;
    Widget orang(String judul, String ket, String aksi, VoidCallback tekan) =>
        Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(judul, style: t.titleSmall),
                  Text(ket, style: t.bodySmall),
                ],
              ),
            ),
            TextButton(
              onPressed: tekan,
              child: Text(
                aksi,
                semanticsLabel: '$aksi $judul',
                style: aksi == 'Cabut' ? TextStyle(color: Warna.error) : null,
              ),
            ),
          ],
        );
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: hiasKartu(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(child: Text(i.nama, style: t.titleMedium)),
              const SizedBox(width: 8),
              Lencana(label, latar: latar, warna: warna),
            ],
          ),
          Text(
            '${jenis ?? i.jenis}, ${i.jumlahDosen} dosen',
            style: t.bodySmall,
          ),
          const SizedBox(height: 8),
          for (final a in i.admin)
            orang(a.nama, a.email, 'Cabut', () => _cabut(a)),
          for (final u in i.undangan)
            orang(
              u.email,
              u.status == 'aktif' && u.berlakuSampai != null
                  ? 'Undangan berlaku sampai ${formatTanggal(u.berlakuSampai!.toLocal())}'
                  : 'Undangan kedaluwarsa',
              'Batalkan',
              () => _batalkan(u),
            ),
          if (i.admin.isEmpty && i.undangan.isEmpty)
            Text('Belum ada admin.', style: t.bodyMedium),
          const SizedBox(height: 8),
          OutlinedButton(
            onPressed: () => _undang(i),
            child: const Text('Undang admin'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final t = Theme.of(context).textTheme;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        FilledButton.icon(
          onPressed: _undang,
          icon: const Icon(Icons.person_add_alt_1_rounded),
          label: const Text('Undang admin instansi'),
        ),
        const SizedBox(height: 14),
        Obx(
          () => _data.state.value.when(
            loading: () => const MemuatState(baris: 2),
            error: (e, _) =>
                GalatState(pesan: pesanGalat(e), cobaLagi: _data.muat),
            data: (daftar) => daftar.isEmpty
                ? const KosongState(
                    judul: 'Belum ada instansi',
                    pesan: 'Undang admin pertama. Instansinya dibuat bersama undangannya.',
                    ikon: Icons.apartment_rounded,
                  )
                : Column(children: [for (final i in daftar) _kartu(i, t)]),
          ),
        ),
        widget.bantuan('Mengajukan sendiri atau diundang', const [
          'Seseorang menjadi admin instansi dengan mengajukan diri dari Pengaturan lalu Anda putuskan di tab Pengajuan, atau Anda undang dari sini.',
          'Penerima undangan membuat kata sandinya sendiri, jadi Anda tidak pernah mengetahuinya.',
        ]),
      ],
    );
  }
}

/// Rangka lembar isian yang naik bersama papan ketik.
class _LembarIsian extends StatelessWidget {
  const _LembarIsian({required this.judul, required this.anak});

  final String judul;
  final List<Widget> anak;

  @override
  Widget build(BuildContext context) => Padding(
    padding: EdgeInsets.only(bottom: MediaQuery.viewInsetsOf(context).bottom),
    child: SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(judul, style: Theme.of(context).textTheme.titleLarge),
            const SizedBox(height: 14),
            ...anak,
          ],
        ),
      ),
    ),
  );
}

class LembarUndang extends StatefulWidget {
  const LembarUndang({super.key, this.instansi});

  /// Bila diisi, undangan untuk instansi yang sudah ada dan hanya emailnya yang ditanyakan.
  final InstansiKelola? instansi;

  @override
  State<LembarUndang> createState() => _LembarUndangState();
}

class _LembarUndangState extends State<LembarUndang> {
  final _kunci = GlobalKey<FormState>();
  final _email = TextEditingController();
  late final _nama = TextEditingController(text: widget.instansi?.nama);
  late final _domain = TextEditingController(text: widget.instansi?.domain);
  late String _jenis = widget.instansi?.jenis ?? jenisInstansi.first.nilai;
  bool _sibuk = false;
  String? _galat;

  @override
  void dispose() {
    _email.dispose();
    _nama.dispose();
    _domain.dispose();
    super.dispose();
  }

  Future<void> _kirim() async {
    if (_sibuk || !_kunci.currentState!.validate()) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    final d = _domain.text.trim().replaceFirst('@', '').toLowerCase();
    try {
      final k = await Get.find<AdminRepository>().undang(
        email: _email.text.trim(),
        namaInstansi: _nama.text.trim(),
        jenis: _jenis,
        domain: d.isEmpty ? null : d,
      );
      if (mounted) Navigator.pop(context, k);
    } catch (e) {
      if (mounted) {
        setState(() {
          _galat = pesanGalat(e);
          _sibuk = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final i = widget.instansi;
    return Form(
      key: _kunci,
      child: _LembarIsian(
        judul: i == null ? 'Undang admin instansi' : 'Undang admin ${i.nama}',
        anak: [
          TextFormField(
            key: const Key('undang-email'),
            controller: _email,
            keyboardType: TextInputType.emailAddress,
            decoration: const InputDecoration(
              labelText: 'Email calon admin',
              helperText: 'Pakai email resmi kampus bila ada.',
            ),
            validator: (v) =>
                RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch((v ?? '').trim())
                ? null
                : 'Masukkan alamat email yang valid.',
          ),
          const SizedBox(height: 14),
          if (i == null) ...[
            TextFormField(
              key: const Key('undang-instansi'),
              controller: _nama,
              textCapitalization: TextCapitalization.words,
              decoration: const InputDecoration(labelText: 'Nama instansi'),
              validator: periksaNamaInstansi,
            ),
            const SizedBox(height: 14),
            DropdownButtonFormField<String>(
              initialValue: _jenis,
              decoration: const InputDecoration(labelText: 'Jenis instansi'),
              items: [
                for (final j in jenisInstansi)
                  DropdownMenuItem(value: j.nilai, child: Text(j.label)),
              ],
              onChanged: (v) => _jenis = v ?? _jenis,
            ),
            const SizedBox(height: 14),
            TextFormField(
              controller: _domain,
              decoration: const InputDecoration(
                labelText: 'Domain email resmi, boleh kosong',
                hintText: 'kampus.ac.id',
              ),
              validator: periksaDomainSurel,
            ),
            const SizedBox(height: 14),
          ],
          if (_galat != null)
            Padding(
              padding: const EdgeInsets.only(bottom: 14),
              child: Text(_galat!, style: TextStyle(color: Warna.error)),
            ),
          FilledButton(
            onPressed: _sibuk ? null : _kirim,
            child: Text(_sibuk ? 'Membuat' : 'Buat undangan'),
          ),
        ],
      ),
    );
  }
}

class LembarCabut extends StatefulWidget {
  const LembarCabut({super.key, required this.id, required this.nama});

  final String id;
  final String nama;

  @override
  State<LembarCabut> createState() => _LembarCabutState();
}

class _LembarCabutState extends State<LembarCabut> {
  final _alasan = TextEditingController();
  String _peran = 'dosen';
  bool _sibuk = false;
  String? _galat;

  @override
  void dispose() {
    _alasan.dispose();
    super.dispose();
  }

  Future<void> _kirim() async {
    if (_alasan.text.trim().length < 5) {
      setState(() => _galat = 'Tuliskan alasannya, minimal 5 karakter.');
      return;
    }
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      await Get.find<AdminRepository>().cabutAdmin(
        widget.id,
        alasan: _alasan.text.trim(),
        peranBaru: _peran,
      );
      if (mounted) Navigator.pop(context, true);
    } catch (e) {
      if (mounted) {
        setState(() {
          _galat = pesanGalat(e);
          _sibuk = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) => _LembarIsian(
    judul: 'Cabut peran ${widget.nama}?',
    anak: [
      Text(
        'Akunnya tidak dihapus, tetapi sesi yang sedang berjalan langsung berakhir. Data dosen instansi tetap tersimpan untuk admin berikutnya.',
        style: Theme.of(context).textTheme.bodyMedium,
      ),
      const SizedBox(height: 14),
      TextField(
        key: const Key('alasan-cabut'),
        controller: _alasan,
        maxLines: 3,
        minLines: 2,
        maxLength: 500,
        decoration: InputDecoration(
          labelText: 'Alasan',
          helperText: 'Tercatat di jejak audit.',
          errorText: _galat,
        ),
      ),
      const SizedBox(height: 14),
      DropdownButtonFormField<String>(
        initialValue: _peran,
        decoration: const InputDecoration(labelText: 'Peran sesudahnya'),
        items: const [
          DropdownMenuItem(value: 'dosen', child: Text('Dosen')),
          DropdownMenuItem(
            value: 'mahasiswa',
            child: Text('Mahasiswa atau umum'),
          ),
        ],
        onChanged: (v) => _peran = v ?? _peran,
      ),
      const SizedBox(height: 18),
      FilledButton(
        style: FilledButton.styleFrom(
          backgroundColor: Warna.bahaya,
          foregroundColor: Warna.putih,
        ),
        onPressed: _sibuk ? null : _kirim,
        child: const Text('Cabut peran'),
      ),
    ],
  );
}

/// Permintaan atur ulang kata sandi yang dijawab admin dengan kode sekali pakai.
class TabLupaSandi extends StatefulWidget {
  const TabLupaSandi({super.key, required this.bantuan, required this.onUbah});

  final Bantuan bantuan;

  /// Memperbarui angka di judul tab dan ringkasan.
  final Future<void> Function() onUbah;

  @override
  State<TabLupaSandi> createState() => _TabLupaSandiState();
}

class _TabLupaSandiState extends State<TabLupaSandi>
    with AutomaticKeepAliveClientMixin {
  AdminRepository get _repo => Get.find<AdminRepository>();
  late final _data = Muatan<List<KodeAkses>>(() => _repo.lupaSandi());
  String? _sibuk;

  @override
  bool get wantKeepAlive => true;

  @override
  void initState() {
    super.initState();
    _data.pastikan();
  }

  Future<void> _jalankan(KodeAkses k, Future<void> Function() aksi) async {
    setState(() => _sibuk = k.id);
    try {
      await aksi();
    } catch (e) {
      if (mounted) _pesan(context, pesanGalat(e));
    }
    if (mounted) setState(() => _sibuk = null);
    await Future.wait([_data.muat(), widget.onUbah()]);
  }

  Widget _baris(KodeAkses k, TextTheme t) {
    final (label, latar, warna) = switch (k.status) {
      'aktif' => ('Kode sudah dibuat', Warna.suksesSoft, Warna.sukses),
      'kedaluwarsa' => ('Kode kedaluwarsa', Warna.errorSoft, Warna.error),
      _ => ('Perlu kode', Warna.container4, Warna.navy),
    };
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: hiasKartu(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(k.nama ?? k.email, style: t.titleSmall),
          Text(k.email, style: t.bodyMedium),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Lencana(label, latar: latar, warna: warna),
              if (k.dibuat != null)
                Text(
                  'Diminta ${formatTanggal(k.dibuat!.toLocal())}',
                  style: t.bodySmall,
                ),
            ],
          ),
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            children: [
              FilledButton(
                onPressed: _sibuk != null
                    ? null
                    : () => _jalankan(k, () async {
                        final baru = await _repo.terbitkanKode(k.id);
                        if (mounted) await tampilkanKode(context, baru);
                      }),
                child: Text(
                  k.status == 'diminta' ? 'Buat kode' : 'Buat ulang kode',
                ),
              ),
              TextButton(
                onPressed: _sibuk != null
                    ? null
                    : () => _jalankan(k, () => _repo.cabutKode(k.id)),
                child: const Text('Tutup'),
              ),
            ],
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    super.build(context);
    final t = Theme.of(context).textTheme;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        widget.bantuan('Cara menjawab dengan aman', const [
          'Kode biasanya terkirim otomatis. Yang bertanda Perlu kode belum terkirim, jadi buat dan kirim sendiri.',
          'Kirim kodenya hanya ke email yang tertera, walaupun pemohon meminta ke tempat lain. Hanya pemilik email itu yang berhak.',
          'Kode berlaku 24 jam dan sekali pakai. Setelah dipakai, semua sesi lama akun itu berakhir.',
        ]),
        Obx(
          () => _data.state.value.when(
            loading: () => const MemuatState(baris: 2),
            error: (e, _) =>
                GalatState(pesan: pesanGalat(e), cobaLagi: _data.muat),
            data: (daftar) => daftar.isEmpty
                ? const KosongState(
                    judul: 'Tidak ada permintaan',
                    pesan: 'Permintaan dari layar Lupa kata sandi akan tampil di sini.',
                    ikon: Icons.key_outlined,
                  )
                : Column(children: [for (final k in daftar) _baris(k, t)]),
          ),
        ),
      ],
    );
  }
}
