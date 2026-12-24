import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/widgets/samudra.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../dosen/domain/profil_dosen.dart';
import '../data/instansi_repository.dart';
import '../domain/instansi.dart';
import 'form_dosen_page.dart';
import 'instansi_controller.dart';
import 'komponen_instansi.dart';

/// Daftar data dosen milik instansi admin dengan pencarian, halaman berikutnya, dan hapus.
class DosenInstansiPage extends StatefulWidget {
  const DosenInstansiPage({super.key});

  @override
  State<DosenInstansiPage> createState() => _DosenInstansiPageState();
}

class _DosenInstansiPageState extends State<DosenInstansiPage> {
  final _repo = Get.find<InstansiRepository>();
  final _cari = TextEditingController();
  final _butir = <DosenInstansi>[];
  Timer? _tunda;
  int _halaman = 0;
  int _total = 0;
  bool _adaLagi = false;
  bool _memuat = false;
  Object? _galat;
  int _generasi = 0;

  @override
  void initState() {
    super.initState();
    _muat(ulang: true);
  }

  @override
  void dispose() {
    _tunda?.cancel();
    _cari.dispose();
    super.dispose();
  }

  Future<void> _muat({bool ulang = false}) async {
    final g = ulang ? ++_generasi : _generasi;
    setState(() {
      _memuat = true;
      _galat = null;
      if (ulang) {
        _butir.clear();
        _halaman = 0;
      }
    });
    try {
      final h = await _repo.dosen(
        cari: _cari.text.trim().isEmpty ? null : _cari.text.trim(),
        halaman: _halaman + 1,
      );
      if (!mounted || g != _generasi) return;
      setState(() {
        _butir.addAll(h.butir);
        _halaman = h.halaman;
        _total = h.total;
        _adaLagi = h.adaLagi;
      });
    } catch (e) {
      if (mounted && g == _generasi) setState(() => _galat = e);
    } finally {
      if (mounted && g == _generasi) setState(() => _memuat = false);
    }
  }

  void _ubahCari(String _) {
    _tunda?.cancel();
    _tunda = Timer(const Duration(milliseconds: 350), () => _muat(ulang: true));
  }

  Future<void> _formulir([DosenInstansi? d]) async {
    final pesan = ScaffoldMessenger.of(context);
    final jadi = await Navigator.of(context).push<bool>(
      MaterialPageRoute(builder: (_) => FormDosenPage(dosen: d)),
    );
    if (jadi != true || !mounted) return;
    pesan.showSnackBar(
      SnackBar(
        content: Text(d == null ? 'Dosen ditambahkan.' : 'Data dosen diperbarui.'),
      ),
    );
    Get.find<InstansiController>().ringkasan.muat();
    await _muat(ulang: true);
  }

  Future<void> _ekspor() async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      if (await _repo.simpanSemuaDosen()) {
        pesan.showSnackBar(
          const SnackBar(content: Text('Data dosen disimpan sebagai Excel.')),
        );
      }
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<void> _hapus(DosenInstansi d) async {
    final pesan = ScaffoldMessenger.of(context);
    final ya = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Hapus data dosen?'),
        content: Text(
          'Data ${d.nama} (${d.identitas}) akan dihapus dari instansi Anda. Akun dosen tersebut tidak ikut terhapus.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Hapus'),
          ),
        ],
      ),
    );
    if (ya != true || d.id == null) return;
    try {
      await _repo.hapusDosen(d.id!);
      if (!mounted) return;
      setState(() {
        _butir.removeWhere((x) => x.id == d.id);
        _total = (_total - 1).clamp(0, 1 << 30);
      });
      Get.find<InstansiController>().ringkasan.muat();
      pesan.showSnackBar(SnackBar(content: Text('Data ${d.nama} dihapus.')));
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: KepalaHalaman(
        'Data dosen',
        aksi: [
          IconButton(
            tooltip: 'Unggah data dosen',
            onPressed: () => context.push('/instansi/unggah'),
            icon: const Icon(Icons.upload_file_rounded),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _formulir,
        icon: const Icon(Icons.person_add_alt_1_rounded),
        label: const Text('Tambah dosen'),
      ),
      body: RefreshIndicator(
        onRefresh: () => _muat(ulang: true),
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 96),
          children: [
            TextField(
              key: const Key('cari-dosen'),
              controller: _cari,
              onChanged: _ubahCari,
              textInputAction: TextInputAction.search,
              onSubmitted: (_) => _muat(ulang: true),
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search_rounded),
                hintText: 'Cari nama, NIDN, NUPTK, atau program studi',
              ),
            ),
            const SizedBox(height: 12),
            if (_butir.isNotEmpty || !_memuat)
              Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  children: [
                    Expanded(child: Text('$_total data', style: t.bodySmall)),
                    if (_total > 0)
                      TextButton.icon(
                        onPressed: _ekspor,
                        icon: const Icon(Icons.download_rounded, size: 18),
                        label: const Text('Unduh Excel'),
                      ),
                  ],
                ),
              ),
            if (_galat != null && _butir.isEmpty)
              GalatState(
                pesan: pesanGalat(_galat!),
                cobaLagi: () => _muat(ulang: true),
              )
            else if (_memuat && _butir.isEmpty)
              const MemuatState(baris: 3)
            else if (_butir.isEmpty)
              KosongState(
                judul: _cari.text.trim().isEmpty
                    ? 'Belum ada data dosen'
                    : 'Tidak ada yang cocok',
                pesan: _cari.text.trim().isEmpty
                    ? 'Tambahkan satu per satu, atau unggah banyak sekaligus lewat Excel.'
                    : 'Coba kata kunci lain.',
                ikon: Icons.groups_2_outlined,
              )
            else ...[
              for (final d in _butir)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: KartuDosenInstansi(
                    dosen: d,
                    onUbah: d.id == null ? null : () => _formulir(d),
                    onHapus: d.id == null ? null : () => _hapus(d),
                  ),
                ),
              if (_adaLagi)
                Center(
                  child: OutlinedButton(
                    onPressed: _memuat ? null : _muat,
                    child: Text(_memuat ? 'Memuat' : 'Muat lebih banyak'),
                  ),
                ),
            ],
          ],
        ),
      ),
    );
  }
}

class KartuDosenInstansi extends StatelessWidget {
  const KartuDosenInstansi({
    super.key,
    required this.dosen,
    this.onUbah,
    this.onHapus,
    this.pratinjau = false,
  });

  final DosenInstansi dosen;
  final VoidCallback? onUbah;

  /// Menandai baris baru atau yang memperbarui data lama sebelum disimpan.
  final bool pratinjau;
  final VoidCallback? onHapus;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final d = dosen;
    final rincian = [
      d.identitas,
      if (d.programStudi != null) d.programStudi!,
      if (d.jabatanFungsional != null) d.jabatanFungsional!,
    ].join(', ');
    return KartuInstansi(
      anak: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Avatar(d.nama),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(d.nama, style: t.titleSmall),
                const SizedBox(height: 2),
                Text(rincian, style: t.bodySmall),
                if (pratinjau ||
                    d.jenjangTarget != null ||
                    d.bidangIlmu != null) ...[
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 6,
                    runSpacing: 6,
                    children: [
                      if (pratinjau)
                        d.sudahAda
                            ? const Lencana('Diperbarui')
                            : Lencana(
                                'Baru',
                                latar: Warna.suksesSoft,
                                warna: Warna.sukses,
                              ),
                      if (d.jenjangTarget != null)
                        Lencana(
                          'Target ${labelJenjangTarget(d.jenjangTarget) ?? d.jenjangTarget}',
                          latar: Warna.container2,
                        ),
                      if (d.bidangIlmu != null) Lencana(d.bidangIlmu!),
                    ],
                  ),
                ],
              ],
            ),
          ),
          if (onUbah != null)
            IconButton(
              tooltip: 'Ubah ${d.nama}',
              onPressed: onUbah,
              icon: Icon(Icons.edit_outlined, color: Warna.primary),
            ),
          if (onHapus != null)
            IconButton(
              tooltip: 'Hapus ${d.nama}',
              onPressed: onHapus,
              icon: Icon(Icons.delete_outline_rounded, color: Warna.muted),
            ),
        ],
      ),
    );
  }
}
