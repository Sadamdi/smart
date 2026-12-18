import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../domain/profil_dosen.dart';
import 'dosen_controller.dart';

/// Profil akademik dosen: NIDN atau NUPTK, jabatan, pendidikan, bidang ilmu, minat riset, jenjang target, ORCID.
class ProfilDosenPage extends StatefulWidget {
  const ProfilDosenPage({super.key});

  @override
  State<ProfilDosenPage> createState() => _ProfilDosenPageState();
}

class _ProfilDosenPageState extends State<ProfilDosenPage> {
  final _c = Get.find<DosenController>();

  @override
  void initState() {
    super.initState();
    _c.profil.pastikan();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: const SmartAppBar(),
      body: Obx(
        () => _c.profil.state.value.when(
          loading: () => const MemuatState(),
          error: (e, _) =>
              GalatState(pesan: pesanGalat(e), cobaLagi: _c.profil.muat),
          data: (p) => FormProfilDosen(awal: p, simpan: _c.simpan),
        ),
      ),
    );
  }
}

class FormProfilDosen extends StatefulWidget {
  const FormProfilDosen({super.key, this.awal, required this.simpan});

  final ProfilDosen? awal;
  final Future<void> Function(ProfilDosen) simpan;

  @override
  State<FormProfilDosen> createState() => _FormProfilDosenState();
}

class _FormProfilDosenState extends State<FormProfilDosen> {
  final _kunci = GlobalKey<FormState>();
  late String _jenis = widget.awal?.jenisIdentitas == 'nuptk' ? 'nuptk' : 'nidn';
  late final _nomor = TextEditingController(text: widget.awal?.nomorIdentitas);
  late final _bidang = TextEditingController(text: widget.awal?.bidangIlmu);
  late final _minat = TextEditingController(
    text: (widget.awal?.minatRiset ?? const []).join(', '),
  );
  late final _orcid = TextEditingController(text: widget.awal?.orcid);
  late String? _jabatan = widget.awal?.jabatanFungsional;
  late String? _pendidikan = widget.awal?.pendidikanTerakhir;
  late String? _target = widget.awal?.jenjangTarget;
  bool _sibuk = false;
  String? _galat;
  String? _berhasil;

  @override
  void dispose() {
    _nomor.dispose();
    _bidang.dispose();
    _minat.dispose();
    _orcid.dispose();
    super.dispose();
  }

  Future<void> _kirim() async {
    setState(() {
      _galat = null;
      _berhasil = null;
    });
    if (!_kunci.currentState!.validate()) return;
    setState(() => _sibuk = true);
    try {
      await widget.simpan(
        ProfilDosen(
          jenisIdentitas: _jenis,
          nomorIdentitas: _nomor.text,
          jabatanFungsional: _jabatan,
          pendidikanTerakhir: _pendidikan,
          bidangIlmu: _bidang.text,
          minatRiset: pecahMinat(_minat.text),
          jenjangTarget: _target,
          orcid: _orcid.text,
        ),
      );
      if (mounted) setState(() => _berhasil = 'Profil akademik tersimpan.');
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
      key: _kunci,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
        children: [
          Text(
            'Profil Akademik',
            style: t.headlineMedium?.copyWith(fontSize: 22),
          ),
          const SizedBox(height: 4),
          Text(
            'Data ini dipakai untuk menyaring beasiswa studi lanjut dan riset. Tidak ada estimasi peluang yang ditampilkan.',
            style: t.bodyMedium,
          ),
          const SizedBox(height: 20),
          Text('Jenis identitas', style: t.labelLarge),
          const SizedBox(height: 8),
          SegmentedButton<String>(
            segments: const [
              ButtonSegment(value: 'nidn', label: Text('NIDN')),
              ButtonSegment(value: 'nuptk', label: Text('NUPTK')),
            ],
            selected: {_jenis},
            onSelectionChanged: (s) => setState(() => _jenis = s.first),
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('nomor-identitas'),
            controller: _nomor,
            keyboardType: TextInputType.number,
            decoration: InputDecoration(
              labelText: _jenis == 'nidn' ? 'NIDN (10 digit)' : 'NUPTK (16 digit)',
            ),
            validator: (v) => periksaNomorIdentitas(_jenis, v ?? ''),
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            key: const Key('jenjang-target'),
            initialValue: _target,
            decoration: const InputDecoration(labelText: 'Jenjang target'),
            items: [
              for (final j in jenjangTarget)
                DropdownMenuItem(value: j.nilai, child: Text(j.label)),
            ],
            onChanged: (v) => setState(() => _target = v),
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('bidang-ilmu'),
            controller: _bidang,
            decoration: const InputDecoration(
              labelText: 'Bidang ilmu',
              hintText: 'Contoh: Informatika',
            ),
            validator: (v) => (v ?? '').trim().length > 120
                ? 'Bidang ilmu paling panjang 120 karakter.'
                : null,
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('minat-riset'),
            controller: _minat,
            minLines: 2,
            maxLines: 4,
            decoration: const InputDecoration(
              labelText: 'Minat riset',
              helperText: 'Pisahkan dengan koma, paling banyak 10 butir.',
            ),
            validator: (v) {
              final m = pecahMinat(v ?? '');
              if (m.length > maksMinat) {
                return 'Minat riset paling banyak $maksMinat butir.';
              }
              if (m.any((x) => x.length > 80)) {
                return 'Setiap minat riset paling panjang 80 karakter.';
              }
              return null;
            },
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            initialValue: _jabatan,
            decoration: const InputDecoration(labelText: 'Jabatan fungsional'),
            items: [
              for (final j in jabatanFungsional)
                DropdownMenuItem(value: j, child: Text(j)),
            ],
            onChanged: (v) => setState(() => _jabatan = v),
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            initialValue: _pendidikan,
            decoration: const InputDecoration(labelText: 'Pendidikan terakhir'),
            items: [
              for (final j in pendidikanTerakhir)
                DropdownMenuItem(value: j, child: Text(j)),
            ],
            onChanged: (v) => setState(() => _pendidikan = v),
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('orcid'),
            controller: _orcid,
            decoration: const InputDecoration(
              labelText: 'ORCID (opsional)',
              hintText: '0000-0000-0000-000X',
            ),
            validator: (v) => (v ?? '').trim().isEmpty || orcidSah(v!)
                ? null
                : 'ORCID tidak sah. Gunakan format 0000-0000-0000-000X.',
          ),
          if (_galat != null) ...[
            const SizedBox(height: 14),
            Text(_galat!, style: TextStyle(color: Warna.error)),
          ],
          if (_berhasil != null) ...[
            const SizedBox(height: 14),
            Text(_berhasil!, style: TextStyle(color: Warna.sukses)),
          ],
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _sibuk ? null : _kirim,
            child: Text(_sibuk ? 'Menyimpan' : 'Simpan profil'),
          ),
        ],
      ),
    );
  }
}
