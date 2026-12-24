import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../profil/presentation/foto_profil.dart';
import '../../profil/presentation/menu_akun.dart';
import '../domain/profil_dosen.dart';
import 'data_diri.dart';
import 'dosen_controller.dart';
import 'kartu_publikasi.dart';

/// Profil akademik dosen: identitas, rencana studi dan riset, serta syarat beasiswa yang dipakai mesin rekomendasi.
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
      appBar: const SmartAppBar(judul: 'Akun'),
      body: Obx(
        () => _c.profil.state.value.when(
          loading: () => const MemuatState(),
          error: (e, _) => ListView(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
            children: [
              GalatState(pesan: pesanGalat(e), cobaLagi: _c.profil.muat),
              const SizedBox(height: 16),
              const MenuAkun(dosen: true),
            ],
          ),
          data: (p) => FormProfilDosen(
            awal: p,
            simpan: _c.simpan,
            atas: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Obx(() {
                  final akun = Get.find<AuthController>().pengguna;
                  return akun == null
                      ? const SizedBox.shrink()
                      : KepalaAkun(akun);
                }),
                const SizedBox(height: 16),
                const KartuDataDiri(),
                if (p != null) ...[
                  const SizedBox(height: 16),
                  KartuPublikasi(profil: p, ambil: _c.ambilPublikasi),
                ],
              ],
            ),
            bawah: const MenuAkun(dosen: true),
          ),
        ),
      ),
    );
  }
}

class FormProfilDosen extends StatefulWidget {
  const FormProfilDosen({
    super.key,
    this.awal,
    required this.simpan,
    this.atas,
    this.bawah,
  });

  final ProfilDosen? awal;

  /// Widget di atas formulir, misalnya kartu publikasi.
  final Widget? atas;

  /// Widget di bawah formulir, misalnya menu akun.
  final Widget? bawah;
  final Future<void> Function(ProfilDosen) simpan;

  @override
  State<FormProfilDosen> createState() => _FormProfilDosenState();
}

class _FormProfilDosenState extends State<FormProfilDosen> {
  final _kunci = GlobalKey<FormState>();
  late String _jenis = widget.awal?.jenisIdentitas == 'nuptk'
      ? 'nuptk'
      : 'nidn';
  late final _nomor = TextEditingController(text: widget.awal?.nomorIdentitas);
  late final _bidang = TextEditingController(text: widget.awal?.bidangIlmu);
  late final _minat = TextEditingController(
    text: (widget.awal?.minatRiset ?? const []).join(', '),
  );
  late final _orcid = TextEditingController(text: widget.awal?.orcid);
  late final _openalex = TextEditingController(text: widget.awal?.openalexId);
  late final _tautan = {
    'scopus': TextEditingController(text: widget.awal?.tautanScopus),
    'scholar': TextEditingController(text: widget.awal?.tautanScholar),
    'sinta': TextEditingController(text: widget.awal?.tautanSinta),
  };
  late String? _jabatan = pilihanDikenal(
    widget.awal?.jabatanFungsional,
    jabatanFungsional,
  );
  late String? _pendidikan = pilihanDikenal(
    widget.awal?.pendidikanTerakhir,
    pendidikanTerakhir,
  );
  late String? _target = widget.awal?.jenjangTarget;
  late DateTime? _lahir = widget.awal?.tanggalLahir;
  late String? _status = widget.awal?.statusKepegawaian;
  late String? _kampus = widget.awal?.jenisKampus;
  late String? _tujuan = widget.awal?.tujuanStudi;
  late final _tahun = TextEditingController(
    text: widget.awal?.tahunMulaiMengabdi?.toString(),
  );
  late final _ipk = TextEditingController(
    text: widget.awal?.ipkTerakhir?.toString(),
  );
  late final _toefl = TextEditingController(
    text: widget.awal?.skorBahasa['toefl']?.toString(),
  );
  late final _ielts = TextEditingController(
    text: widget.awal?.skorBahasa['ielts']?.toString(),
  );
  late final _negara = TextEditingController(
    text: (widget.awal?.negaraTujuan ?? const []).join(', '),
  );
  bool _sibuk = false;
  String? _galat;
  String? _berhasil;

  /// IPK dan skor bahasa dapat terisi dari dokumen saat formulir ini masih terpasang di tab. Nilai baru dipakai hanya
  /// bila kolomnya belum disentuh, supaya ketikan pengguna tidak hilang dan nilai baru tidak tertimpa kosong saat disimpan.
  @override
  void didUpdateWidget(FormProfilDosen lama) {
    super.didUpdateWidget(lama);
    if (identical(lama.awal, widget.awal)) return;
    void selaraskan(
      TextEditingController c,
      Object? Function(ProfilDosen? p) nilai,
    ) {
      if (c.text == (nilai(lama.awal)?.toString() ?? '')) {
        c.text = nilai(widget.awal)?.toString() ?? '';
      }
    }

    selaraskan(_ipk, (p) => p?.ipkTerakhir);
    selaraskan(_toefl, (p) => p?.skorBahasa['toefl']);
    selaraskan(_ielts, (p) => p?.skorBahasa['ielts']);
  }

  @override
  void dispose() {
    _nomor.dispose();
    _bidang.dispose();
    _minat.dispose();
    _orcid.dispose();
    _openalex.dispose();
    for (final c in _tautan.values) {
      c.dispose();
    }
    _tahun.dispose();
    _ipk.dispose();
    _toefl.dispose();
    _ielts.dispose();
    _negara.dispose();
    super.dispose();
  }

  Future<void> _pilihTanggalLahir() async {
    final sekarang = DateTime.now();
    final d = await showDatePicker(
      context: context,
      initialDate: _lahir ?? DateTime(sekarang.year - 35),
      firstDate: DateTime(1930),
      lastDate: sekarang,
      helpText: 'Tanggal lahir',
    );
    if (d != null) setState(() => _lahir = d);
  }

  String _labelTanggal(DateTime d) {
    const bulan = [
      'Januari',
      'Februari',
      'Maret',
      'April',
      'Mei',
      'Juni',
      'Juli',
      'Agustus',
      'September',
      'Oktober',
      'November',
      'Desember',
    ];
    return '${d.day} ${bulan[d.month - 1]} ${d.year}';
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
          openalexId: _openalex.text,
          tautanScopus: _tautan['scopus']!.text,
          tautanScholar: _tautan['scholar']!.text,
          tautanSinta: _tautan['sinta']!.text,
          tanggalLahir: _lahir,
          statusKepegawaian: _status,
          jenisKampus: _kampus,
          ipkTerakhir: angkaIsian(_ipk.text)?.toDouble(),
          skorBahasa: {
            if (angkaIsian(_toefl.text) != null)
              'toefl': angkaIsian(_toefl.text)!,
            if (angkaIsian(_ielts.text) != null)
              'ielts': angkaIsian(_ielts.text)!,
          },
          tujuanStudi: _tujuan,
          negaraTujuan: pecahMinat(_negara.text),
          tahunMulaiMengabdi: int.tryParse(_tahun.text.trim()),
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
          if (widget.atas != null) ...[
            const SizedBox(height: 16),
            widget.atas!,
          ],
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
              labelText: _jenis == 'nidn'
                  ? 'NIDN (10 digit)'
                  : 'NUPTK (16 digit)',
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
          const SizedBox(height: 24),
          Text('Publikasi dan profil riset', style: t.titleMedium),
          const SizedBox(height: 4),
          Text(
            'Data publikasi diambil dari OpenAlex memakai ORCID atau ID OpenAlex. Tautan Scopus, Google Scholar, dan SINTA hanya disimpan dan ditampilkan.',
            style: t.bodySmall,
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
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('openalex'),
            controller: _openalex,
            decoration: const InputDecoration(
              labelText: 'ID OpenAlex (opsional)',
              hintText: 'Contoh: A5023888391',
              helperText:
                  'Cari nama Anda di openalex.org lalu salin ID penulis.',
            ),
            validator: (v) =>
                (v ?? '').trim().isEmpty || openalexBaku(v!) != null
                ? null
                : 'ID OpenAlex tidak sah. Contoh: A5023888391.',
          ),
          for (final e in tautanRiset.entries) ...[
            const SizedBox(height: 14),
            TextFormField(
              key: Key('tautan-${e.key}'),
              controller: _tautan[e.key],
              keyboardType: TextInputType.url,
              decoration: InputDecoration(
                labelText: 'Tautan ${e.value.label} (opsional)',
                hintText: 'https://${e.value.host.first}/...',
              ),
              validator: (v) => periksaTautan(e.key, v),
            ),
          ],
          const SizedBox(height: 24),
          Text('Syarat beasiswa', style: t.titleMedium),
          const SizedBox(height: 4),
          Text(
            'Banyak beasiswa dosen membatasi usia, status kepegawaian, masa kerja, IPK, dan skor bahasa. Kolom yang kosong ditandai belum dapat dipastikan.',
            style: t.bodySmall,
          ),
          const SizedBox(height: 14),
          InkWell(
            key: const Key('tanggal-lahir'),
            onTap: _pilihTanggalLahir,
            child: InputDecorator(
              decoration: const InputDecoration(labelText: 'Tanggal lahir'),
              child: Text(
                _lahir == null ? 'Belum dipilih' : _labelTanggal(_lahir!),
              ),
            ),
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            key: const Key('status-kepegawaian'),
            initialValue: _status,
            decoration: const InputDecoration(labelText: 'Status kepegawaian'),
            items: [
              for (final j in statusKepegawaian)
                DropdownMenuItem(value: j.nilai, child: Text(j.label)),
            ],
            onChanged: (v) => setState(() => _status = v),
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('tahun-mengabdi'),
            controller: _tahun,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(
              labelText: 'Tahun mulai mengabdi',
              hintText: 'Contoh: 2018',
              helperText: 'Dipakai untuk syarat masa kerja minimum.',
            ),
            validator: periksaTahunMengabdi,
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            initialValue: _kampus,
            decoration: const InputDecoration(labelText: 'Jenis kampus asal'),
            items: [
              for (final j in jenisKampus)
                DropdownMenuItem(value: j.nilai, child: Text(j.label)),
            ],
            onChanged: (v) => setState(() => _kampus = v),
          ),
          const SizedBox(height: 14),
          TextFormField(
            key: const Key('ipk-terakhir'),
            controller: _ipk,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: const InputDecoration(
              labelText: 'IPK terakhir',
              hintText: 'Contoh: 3,70',
            ),
            validator: (v) => periksaRentang(v, 0, 4, 'IPK'),
          ),
          const SizedBox(height: 14),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Expanded(
                child: TextFormField(
                  key: const Key('toefl'),
                  controller: _toefl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: 'Skor TOEFL'),
                  validator: (v) => periksaRentang(v, 0, 677, 'TOEFL'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: TextFormField(
                  key: const Key('ielts'),
                  controller: _ielts,
                  keyboardType: const TextInputType.numberWithOptions(
                    decimal: true,
                  ),
                  decoration: const InputDecoration(labelText: 'Skor IELTS'),
                  validator: (v) => periksaRentang(v, 0, 9, 'IELTS'),
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          DropdownButtonFormField<String>(
            key: const Key('tujuan-studi'),
            initialValue: _tujuan,
            decoration: const InputDecoration(
              labelText: 'Tujuan studi',
              helperText:
                  'Beasiswa di luar tujuan tetap tampil, di urutan bawah.',
            ),
            items: [
              for (final j in tujuanStudi)
                DropdownMenuItem(value: j.nilai, child: Text(j.label)),
            ],
            onChanged: (v) => setState(() => _tujuan = v),
          ),
          if (_tujuan != 'dalam_negeri') ...[
            const SizedBox(height: 14),
            TextFormField(
              key: const Key('negara-tujuan'),
              controller: _negara,
              decoration: const InputDecoration(
                labelText: 'Negara tujuan',
                hintText: 'Contoh: Jepang, Belanda',
                helperText: 'Pisahkan dengan koma, paling banyak 5 negara.',
              ),
              validator: (v) => pecahMinat(v ?? '').length > maksNegara
                  ? 'Negara tujuan paling banyak $maksNegara.'
                  : null,
            ),
          ],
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
          if (widget.bawah != null) ...[
            const SizedBox(height: 16),
            widget.bawah!,
          ],
        ],
      ),
    );
  }
}
