import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../dosen/domain/profil_dosen.dart';
import '../data/instansi_repository.dart';
import '../domain/instansi.dart';

/// Tambah atau perbaiki satu dosen tanpa menyiapkan berkas. Mengembalikan true bila tersimpan.
class FormDosenPage extends StatefulWidget {
  const FormDosenPage({super.key, this.dosen});

  final DosenInstansi? dosen;

  @override
  State<FormDosenPage> createState() => _FormDosenPageState();
}

class _FormDosenPageState extends State<FormDosenPage> {
  final _kunci = GlobalKey<FormState>();
  late final _nama = TextEditingController(text: widget.dosen?.nama);
  late final _nomor = TextEditingController(text: widget.dosen?.nomorIdentitas);
  late final _email = TextEditingController(text: widget.dosen?.email);
  late final _prodi = TextEditingController(text: widget.dosen?.programStudi);
  late final _bidang = TextEditingController(text: widget.dosen?.bidangIlmu);
  late final _minat = TextEditingController(
    text: widget.dosen?.minatRiset.join(', '),
  );
  late String? _jabatan = _dikenal(
    widget.dosen?.jabatanFungsional,
    jabatanFungsional,
  );
  late String? _pendidikan = _dikenal(
    widget.dosen?.pendidikanTerakhir,
    pendidikanTerakhir,
  );
  late String? _target = _dikenal(widget.dosen?.jenjangTarget, [
    for (final j in jenjangTarget) j.nilai,
  ]);
  bool _sibuk = false;
  String? _galat;

  /// Pilihan di luar daftar akan membuat kolom pilihan gagal dibangun.
  static String? _dikenal(String? v, List<String> pilihan) =>
      pilihan.contains(v) ? v : null;

  @override
  void dispose() {
    for (final c in [_nama, _nomor, _email, _prodi, _bidang, _minat]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _simpan() async {
    if (_sibuk || !_kunci.currentState!.validate()) return;
    setState(() {
      _sibuk = true;
      _galat = null;
    });
    try {
      await Get.find<InstansiRepository>().simpanDosen(
        muatanDosen(
          nama: _nama.text,
          nomor: _nomor.text,
          email: _email.text,
          programStudi: _prodi.text,
          jabatan: _jabatan,
          pendidikan: _pendidikan,
          bidang: _bidang.text,
          minat: _minat.text,
          target: _target,
        ),
        id: widget.dosen?.id,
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

  Widget _teks(
    String kunci,
    TextEditingController c,
    String label, {
    String? bantuan,
    TextInputType? jenis,
    TextCapitalization huruf = TextCapitalization.none,
    String? Function(String?)? periksa,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: TextFormField(
      key: Key('dosen-$kunci'),
      controller: c,
      keyboardType: jenis,
      textCapitalization: huruf,
      textInputAction: TextInputAction.next,
      decoration: InputDecoration(labelText: label, helperText: bantuan),
      validator: periksa,
    ),
  );

  Widget _pilih(
    String label,
    String? nilai,
    List<({String nilai, String label})> pilihan,
    ValueChanged<String?> ubah,
  ) => Padding(
    padding: const EdgeInsets.only(bottom: 14),
    child: DropdownButtonFormField<String?>(
      initialValue: nilai,
      decoration: InputDecoration(labelText: label),
      items: [
        const DropdownMenuItem(child: Text('Belum diisi')),
        for (final p in pilihan)
          DropdownMenuItem(value: p.nilai, child: Text(p.label)),
      ],
      onChanged: ubah,
    ),
  );

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: KepalaHalaman(
        widget.dosen == null ? 'Tambah dosen' : 'Ubah data dosen',
      ),
      body: Form(
        key: _kunci,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
          children: [
            _teks(
              'nama',
              _nama,
              'Nama lengkap dan gelar',
              huruf: TextCapitalization.words,
              periksa: (v) =>
                  (v ?? '').trim().isEmpty ? 'Nama wajib diisi.' : null,
            ),
            _teks(
              'nomor',
              _nomor,
              'NIDN atau NUPTK',
              bantuan: 'NIDN 10 digit atau NUPTK 16 digit',
              jenis: TextInputType.number,
              periksa: periksaNidnNuptk,
            ),
            const SizedBox(height: 4),
            Text('Boleh dilengkapi nanti', style: t.titleSmall),
            const SizedBox(height: 12),
            _teks('email', _email, 'Email', jenis: TextInputType.emailAddress),
            _teks(
              'prodi',
              _prodi,
              'Program studi',
              huruf: TextCapitalization.words,
            ),
            _pilih('Jabatan fungsional', _jabatan, [
              for (final j in jabatanFungsional) (nilai: j, label: j),
            ], (v) => _jabatan = v),
            _pilih('Pendidikan terakhir', _pendidikan, [
              for (final j in pendidikanTerakhir) (nilai: j, label: j),
            ], (v) => _pendidikan = v),
            _pilih(
              'Jenjang target',
              _target,
              jenjangTarget,
              (v) => _target = v,
            ),
            _teks('bidang', _bidang, 'Bidang ilmu'),
            _teks(
              'minat',
              _minat,
              'Minat riset',
              bantuan: 'Pisahkan dengan koma',
            ),
            if (_galat != null)
              Padding(
                padding: const EdgeInsets.only(bottom: 14),
                child: Text(
                  _galat!,
                  key: const Key('galat-dosen'),
                  style: TextStyle(color: Warna.error),
                ),
              ),
            FilledButton(
              onPressed: _sibuk ? null : _simpan,
              child: Text(_sibuk ? 'Menyimpan' : 'Simpan'),
            ),
          ],
        ),
      ),
    );
  }
}
