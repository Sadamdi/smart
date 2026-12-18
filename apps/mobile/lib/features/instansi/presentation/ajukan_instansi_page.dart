import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../../auth/presentation/auth_controller.dart';
import '../data/instansi_repository.dart';
import '../domain/instansi.dart';
import 'instansi_controller.dart';
import 'komponen_instansi.dart';

/// Pengajuan diri sebagai admin instansi. Admin sistem memeriksa lalu menyetujui atau menolak.
class AjukanInstansiPage extends StatefulWidget {
  const AjukanInstansiPage({super.key});

  @override
  State<AjukanInstansiPage> createState() => _AjukanInstansiPageState();
}

class _AjukanInstansiPageState extends State<AjukanInstansiPage> {
  final _c = Get.find<InstansiController>();
  bool _ajukanUlang = false;

  @override
  void initState() {
    super.initState();
    _c.pengajuan.muat();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(
        leadingWidth: 56,
        leading: Padding(
          padding: const EdgeInsets.only(left: 12),
          child: TombolBulat.kembali(context),
        ),
        title: Text('Ajukan admin instansi', style: t.titleMedium),
      ),
      body: Obx(
        () => _c.pengajuan.state.value.when(
          loading: () => const MemuatState(baris: 2),
          error: (e, _) =>
              GalatState(pesan: pesanGalat(e), cobaLagi: _c.pengajuan.muat),
          data: (p) => ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
            children: [
              if (p != null) ...[
                _StatusPengajuan(pengajuan: p),
                const SizedBox(height: 16),
              ],
              if (p == null || (p.status == 'ditolak' && _ajukanUlang))
                FormPengajuanInstansi(
                  awal: p,
                  onTerkirim: (baru) => setState(() {
                    _ajukanUlang = false;
                    _c.pengajuan.atur(baru);
                  }),
                )
              else if (p.status == 'ditolak')
                OutlinedButton(
                  onPressed: () => setState(() => _ajukanUlang = true),
                  child: const Text('Ajukan lagi'),
                ),
            ],
          ),
        ),
      ),
    );
  }
}

class _StatusPengajuan extends StatefulWidget {
  const _StatusPengajuan({required this.pengajuan});

  final PengajuanSaya pengajuan;

  @override
  State<_StatusPengajuan> createState() => _StatusPengajuanState();
}

class _StatusPengajuanState extends State<_StatusPengajuan> {
  bool _membuka = false;

  Future<void> _bukaPanel() async {
    setState(() => _membuka = true);
    try {
      await Get.find<AuthController>().muatUlangPengguna();
      if (mounted) context.go('/');
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(
          context,
        ).showSnackBar(SnackBar(content: Text(pesanGalat(e))));
      }
    } finally {
      if (mounted) setState(() => _membuka = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final p = widget.pengajuan;
    final warna = switch (p.status) {
      'disetujui' => Warna.sukses,
      'ditolak' => Warna.error,
      _ => Warna.primary,
    };
    return KartuInstansi(
      anak: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            p.labelStatus,
            key: const Key('status-pengajuan'),
            style: t.labelLarge?.copyWith(color: warna),
          ),
          const SizedBox(height: 4),
          Text(p.instansi.nama, style: t.titleMedium),
          const SizedBox(height: 8),
          Text(switch (p.status) {
            'disetujui' =>
              'Akun Anda sekarang admin instansi. Buka Panel Instansi untuk mulai mengunggah data dosen.',
            'ditolak' =>
              'Pengajuan belum dapat disetujui. Anda dapat memperbaiki data lalu mengajukan lagi.',
            _ =>
              'Admin SMART sedang memeriksa pengajuan Anda. Kami dapat menghubungi Anda atau kontak resmi instansi untuk memastikan.',
          }, style: t.bodyMedium),
          if ((p.catatan ?? '').isNotEmpty) ...[
            const SizedBox(height: 8),
            Text('Catatan admin: ${p.catatan}', style: t.bodyMedium),
          ],
          if (p.status == 'disetujui') ...[
            const SizedBox(height: 12),
            FilledButton(
              onPressed: _membuka ? null : _bukaPanel,
              child: Text(_membuka ? 'Membuka' : 'Buka Panel Instansi'),
            ),
          ],
        ],
      ),
    );
  }
}

class FormPengajuanInstansi extends StatefulWidget {
  const FormPengajuanInstansi({super.key, this.awal, required this.onTerkirim});

  final PengajuanSaya? awal;
  final ValueChanged<PengajuanSaya> onTerkirim;

  @override
  State<FormPengajuanInstansi> createState() => _FormPengajuanInstansiState();
}

class _FormPengajuanInstansiState extends State<FormPengajuanInstansi> {
  final _form = GlobalKey<FormState>();
  late final _nama = TextEditingController(text: widget.awal?.instansi.nama);
  late final _domain = TextEditingController(
    text: widget.awal?.instansi.domainSurel,
  );
  late final _alasan = TextEditingController(text: widget.awal?.alasan);
  late String _jenis = widget.awal?.instansi.jenis ?? 'perguruan_tinggi';
  bool _sibuk = false;
  String? _galat;

  @override
  void dispose() {
    _nama.dispose();
    _domain.dispose();
    _alasan.dispose();
    super.dispose();
  }

  Future<void> _kirim() async {
    if (!(_form.currentState?.validate() ?? false)) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      final p = await Get.find<InstansiRepository>().ajukan(
        muatanPengajuan(
          namaInstansi: _nama.text,
          jenis: _jenis,
          domainSurel: _domain.text,
          alasan: _alasan.text,
        ),
      );
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Pengajuan terkirim.')),
      );
      widget.onTerkirim(p);
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    } finally {
      if (mounted) setState(() => _sibuk = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Form(
      key: _form,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            'Admin instansi mengunggah dan mengelola data dosen di instansinya. Pengajuan diperiksa oleh admin SMART sebelum aktif.',
            style: t.bodyMedium,
          ),
          const SizedBox(height: 16),
          TextFormField(
            key: const Key('nama-instansi'),
            controller: _nama,
            textCapitalization: TextCapitalization.words,
            decoration: const InputDecoration(
              labelText: 'Nama instansi',
              hintText: 'UIN Maulana Malik Ibrahim Malang',
            ),
            validator: periksaNamaInstansi,
          ),
          const SizedBox(height: 12),
          Text('Jenis instansi', style: t.labelLarge),
          const SizedBox(height: 6),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final j in jenisInstansi)
                ChoiceChip(
                  key: Key('jenis-${j.nilai}'),
                  label: Text(j.label),
                  selected: _jenis == j.nilai,
                  onSelected: (_) => setState(() => _jenis = j.nilai),
                ),
            ],
          ),
          const SizedBox(height: 12),
          TextFormField(
            key: const Key('domain-surel'),
            controller: _domain,
            keyboardType: TextInputType.url,
            autocorrect: false,
            decoration: const InputDecoration(
              labelText: 'Domain surel resmi (opsional)',
              hintText: 'uin-malang.ac.id',
              helperText: 'Membantu admin memeriksa bahwa surel Anda milik instansi.',
            ),
            validator: periksaDomainSurel,
          ),
          const SizedBox(height: 12),
          TextFormField(
            key: const Key('alasan-pengajuan'),
            controller: _alasan,
            minLines: 3,
            maxLines: 6,
            maxLength: 1000,
            decoration: const InputDecoration(
              labelText: 'Peran Anda di instansi',
              hintText: 'Misalnya staf bagian kepegawaian yang mengelola data dosen',
            ),
            validator: periksaAlasan,
          ),
          if (_galat != null) ...[
            const SizedBox(height: 8),
            Text(_galat!, style: TextStyle(color: Warna.error)),
          ],
          const SizedBox(height: 12),
          FilledButton(
            onPressed: _sibuk ? null : _kirim,
            child: Text(_sibuk ? 'Mengirim' : 'Kirim pengajuan'),
          ),
        ],
      ),
    );
  }
}
