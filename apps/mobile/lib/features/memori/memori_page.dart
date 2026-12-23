import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';

import '../../core/widgets/samudra.dart';
import '../../core/api_client.dart';
import '../../core/dependensi.dart';
import '../../core/lokal/mesin_lokal.dart';
import '../../core/theme/app_theme.dart';

class ButirMemori {
  const ButirMemori({
    required this.id,
    required this.jenis,
    required this.isi,
    required this.aktif,
    this.sumber,
    this.mentah = const {},
  });

  final String id;
  final String jenis;
  final String isi;
  final bool aktif;
  final String? sumber;

  /// Data asli dari server, ditampilkan di rincian.
  final Map<String, dynamic> mentah;

  /// Asal butir: dibuat otomatis oleh AI dari percakapan atau dokumen, atau ditulis sendiri.
  String get asal => switch (sumber) {
    'chat' => 'otomatis dari percakapan',
    'padat' => 'dipadatkan otomatis',
    'manual' => 'ditulis sendiri',
    null => 'ditulis sendiri',
    _ => 'otomatis dari dokumen',
  };

  factory ButirMemori.fromJson(Map<String, dynamic> j) => ButirMemori(
    id: j['id'] as String,
    jenis: j['jenis'] as String,
    isi: j['isi'] as String,
    aktif: (j['aktif'] ?? true) as bool,
    sumber: j['sumber'] as String?,
    mentah: j,
  );
}

/// Seluruh memori sebagai satu dokumen markdown, dikelompokkan per jenis; yang dimatikan diberi tanda.
String dokumenMemori(List<ButirMemori> daftar) {
  final buf = StringBuffer('# Memori Pintar\n');
  for (final jenis in {for (final b in daftar) b.jenis}) {
    buf.write('\n## ${_judulJenis(jenis)}\n\n');
    for (final b in daftar.where((b) => b.jenis == jenis)) {
      final mati = b.aktif ? '' : ', tidak dipakai';
      buf.writeln('- ${b.isi} (${b.asal}$mati)');
    }
  }
  return buf.toString();
}

String _judulJenis(String j) => '${j[0].toUpperCase()}${j.substring(1)}';

/// Halaman Memori AI: apa yang dipelajari asisten dari dokumen dan percakapan. Setiap butir dapat dinyalakan atau
/// dimatikan, disunting, atau dihapus; ada saklar utama dan perkiraan beban (token) yang ditambahkan ke tiap pertanyaan.
class MemoriPage extends StatefulWidget {
  const MemoriPage({super.key});

  @override
  State<MemoriPage> createState() => _MemoriPageState();
}

class _MemoriPageState extends State<MemoriPage> {
  final _api = Get.find<ApiClient>();
  List<ButirMemori>? _daftar;
  Map<String, dynamic> _stat = const {};
  String? _galat;

  /// Jenis yang sedang disaring; null berarti semua.
  String? _saring;

  @override
  void initState() {
    super.initState();
    _muat();
  }

  Future<void> _muat() async {
    try {
      final r = await _api.get('/me/memori');
      final s = await _api.get('/me/memori/statistik');
      // Salinan di ponsel: dipakai model di ponsel dan agar halaman ini tetap terbaca saat internet mati.
      Get.find<MesinLokal>().chat.catatMemori(
        r.data as List,
        aktif: (s.data as Map)['memori_aktif'] as bool?,
      );
      if (!mounted) return;
      setState(() {
        _daftar = [
          for (final x in r.data as List)
            ButirMemori.fromJson(x as Map<String, dynamic>),
        ];
        _stat = s.data as Map<String, dynamic>;
        _galat = null;
      });
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    }
  }

  Future<void> _jalankan(Future<void> Function() f) async {
    try {
      await f();
      await _muat();
    } catch (e) {
      if (mounted) setState(() => _galat = pesanGalat(e));
    }
  }

  /// Mengubah saklar langsung di layar (tanpa menunggu server), lalu menyelaraskan; dikembalikan bila gagal.
  Future<void> _ubahAktif(ButirMemori b, bool v) async {
    final d = _daftar;
    if (d == null) return;
    setState(() {
      _daftar = [
        for (final x in d)
          if (x.id == b.id)
            ButirMemori(
              id: x.id,
              jenis: x.jenis,
              isi: x.isi,
              aktif: v,
              sumber: x.sumber,
            )
          else
            x,
      ];
    });
    try {
      await _api.patch('/me/memori/${b.id}', body: {'aktif': v});
      await _muat();
    } catch (e) {
      if (!mounted) return;
      setState(() => _daftar = d);
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<void> _sunting(ButirMemori b) async {
    final c = TextEditingController(text: b.isi);
    final baru = await showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Sunting memori'),
        content: TextField(
          controller: c,
          maxLines: 4,
          maxLength: 480,
          autofocus: true,
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Batal'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, c.text),
            child: const Text('Simpan'),
          ),
        ],
      ),
    );
    if (baru == null || baru.trim().isEmpty) return;
    await _jalankan(
      () => _api.patch('/me/memori/${b.id}', body: {'isi': baru}),
    );
  }

  Future<void> _tambah() async {
    final c = TextEditingController();
    var jenis = 'lainnya';
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setD) => AlertDialog(
          title: const Text('Tambah memori'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              DropdownButton<String>(
                value: jenis,
                isExpanded: true,
                items: [
                  for (final j in [
                    'keahlian',
                    'prestasi',
                    'organisasi',
                    'sertifikat',
                    'pengalaman',
                    'minat',
                    'kepribadian',
                    'lainnya',
                  ])
                    DropdownMenuItem(value: j, child: Text(j)),
                ],
                onChanged: (v) => setD(() => jenis = v ?? jenis),
              ),
              TextField(
                controller: c,
                maxLines: 3,
                maxLength: 480,
                decoration: const InputDecoration(
                  hintText: 'Contoh: Aktif sebagai relawan mengajar 2 tahun',
                ),
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: const Text('Batal'),
            ),
            TextButton(
              onPressed: () => Navigator.pop(ctx, true),
              child: const Text('Tambah'),
            ),
          ],
        ),
      ),
    );
    if (ok != true || c.text.trim().isEmpty) return;
    await _jalankan(
      () => _api.post('/me/memori', body: {'jenis': jenis, 'isi': c.text}),
    );
  }

  Future<void> _hapusSemua() async {
    final ya = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Hapus seluruh memori?'),
        content: const Text(
          'Asisten tidak lagi mengingat hal-hal ini. Dokumenmu tidak ikut terhapus.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Batal'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Hapus semua'),
          ),
        ],
      ),
    );
    if (ya == true) await _jalankan(() => _api.delete('/me/memori'));
  }

  IconData _ikon(String jenis) => switch (jenis) {
    'keahlian' => Icons.build_outlined,
    'prestasi' => Icons.emoji_events_outlined,
    'organisasi' => Icons.groups_outlined,
    'sertifikat' => Icons.workspace_premium_outlined,
    'pengalaman' => Icons.work_outline_rounded,
    'minat' => Icons.favorite_border_rounded,
    'kepribadian' => Icons.psychology_outlined,
    _ => Icons.sticky_note_2_outlined,
  };

  Future<void> _rinci(ButirMemori b) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    builder: (ctx) {
      final t = Theme.of(ctx).textTheme;
      return SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(_judulJenis(b.jenis), style: t.bodySmall),
              Text(b.isi, style: t.titleMedium),
              const SizedBox(height: 8),
              Text(
                'Sumber: ${b.asal}. ${b.aktif ? 'Dipakai saat menjawab.' : 'Tidak dipakai.'}',
                style: t.bodySmall,
              ),
              const SizedBox(height: 12),
              Text('Data asli yang disimpan', style: t.titleSmall),
              const SizedBox(height: 6),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Warna.surface,
                  borderRadius: BorderRadius.circular(Jari.kartu),
                ),
                child: SelectableText(
                  const JsonEncoder.withIndent('  ').convert(b.mentah),
                  style: t.bodySmall,
                ),
              ),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: () {
                  Navigator.pop(ctx);
                  _sunting(b);
                },
                child: const Text('Sunting'),
              ),
              const SizedBox(height: 8),
              TextButton(
                style: TextButton.styleFrom(foregroundColor: Warna.error),
                onPressed: () {
                  Navigator.pop(ctx);
                  _jalankan(() => _api.delete('/me/memori/${b.id}'));
                },
                child: const Text('Hapus'),
              ),
            ],
          ),
        ),
      );
    },
  );

  Future<void> _dokumen(List<ButirMemori> d) => showModalBottomSheet<void>(
    context: context,
    isScrollControlled: true,
    showDragHandle: true,
    builder: (ctx) {
      final teks = dokumenMemori(d);
      return SafeArea(
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: MediaQuery.of(ctx).size.height * .75,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Flexible(
                child: SingleChildScrollView(
                  padding: const EdgeInsets.symmetric(horizontal: 20),
                  child: SelectableText(
                    teks,
                    style: Theme.of(ctx).textTheme.bodyMedium,
                  ),
                ),
              ),
              Padding(
                padding: const EdgeInsets.all(20),
                child: FilledButton.icon(
                  onPressed: () async {
                    await Clipboard.setData(ClipboardData(text: teks));
                    if (ctx.mounted) Navigator.pop(ctx);
                  },
                  icon: const Icon(Icons.copy_rounded),
                  label: const Text('Salin markdown'),
                ),
              ),
            ],
          ),
        ),
      );
    },
  );

  Widget _kartu(ButirMemori b, bool utama) {
    return Opacity(
      key: ValueKey('memori-${b.id}'),
      opacity: utama && b.aktif ? 1 : 0.55,
      child: BarisKartu(
        judul: b.isi,
        keterangan: '${_judulJenis(b.jenis)}, ${b.asal}',
        depan: UbinIkon(_ikon(b.jenis)),
        ekor: Switch(value: b.aktif, onChanged: (v) => _ubahAktif(b, v)),
        onTap: () => _rinci(b),
      ),
    );
  }

  Widget _ringkasan(bool utama) {
    final t = Theme.of(context).textTheme;
    final jumlah = (_stat['jumlah'] ?? 0) as int;
    final dipakai = (_stat['jumlah_dipakai'] ?? 0) as int;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.fromLTRB(16, 14, 12, 14),
          decoration: BoxDecoration(
            color: Warna.container4,
            borderRadius: BorderRadius.circular(24),
          ),
          child: Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Pakai memori',
                      style: t.titleLarge?.copyWith(fontSize: 19),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      utama
                          ? 'Jawaban lebih personal, sedikit lebih lambat.'
                          : 'Mati: jawaban umum dan lebih cepat.',
                      style: t.bodySmall,
                    ),
                    Switch(
                      value: utama,
                      onChanged: (v) => _jalankan(
                        () => _api.put(
                          '/me/memori/pengaturan',
                          body: {'aktif': v},
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              SvgPicture.asset('assets/gambar/tunas.svg', width: 104),
            ],
          ),
        ),
        const SizedBox(height: 12),
        LinearProgressIndicator(
          value: jumlah == 0 ? 0 : dipakai / jumlah,
          minHeight: 8,
          borderRadius: BorderRadius.circular(4),
          backgroundColor: Warna.container4,
        ),
        const SizedBox(height: 6),
        Text(
          '$dipakai dari $jumlah dipakai, sekitar ${_stat['perkiraan_token'] ?? 0} token per pertanyaan.',
          style: t.bodySmall,
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final d = _daftar;
    final utama = (_stat['memori_aktif'] ?? true) as bool;
    final jenisAda = {for (final b in d ?? <ButirMemori>[]) b.jenis}.toList();
    final saring = jenisAda.contains(_saring) ? _saring : null;
    final tampil = [
      for (final b in d ?? <ButirMemori>[])
        if (saring == null || b.jenis == saring) b,
    ];
    return Scaffold(
      appBar: KepalaHalaman(
        'Memori Pintar',
        aksi: [
          IconButton(
            tooltip: 'Tambah memori',
            onPressed: _tambah,
            icon: const Icon(Icons.add_rounded),
          ),
          if (d != null && d.isNotEmpty)
            PopupMenuButton<String>(
              tooltip: 'Menu memori',
              onSelected: (v) => v == 'dokumen' ? _dokumen(d) : _hapusSemua(),
              itemBuilder: (_) => const [
                PopupMenuItem(
                  value: 'dokumen',
                  child: Text('Lihat sebagai dokumen'),
                ),
                PopupMenuItem(value: 'hapus', child: Text('Hapus semua')),
              ],
            ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _muat,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 4, 20, 32),
          children: [
            _ringkasan(utama),
            const SizedBox(height: 12),
            if (jenisAda.length > 1) ...[
              Wrap(
                spacing: 8,
                children: [
                  ChoiceChip(
                    label: Text('Semua ${d!.length}'),
                    selected: saring == null,
                    onSelected: (_) => setState(() => _saring = null),
                  ),
                  for (final j in jenisAda)
                    ChoiceChip(
                      label: Text(
                        '${_judulJenis(j)} ${d.where((b) => b.jenis == j).length}',
                      ),
                      selected: saring == j,
                      onSelected: (_) => setState(() => _saring = j),
                    ),
                ],
              ),
              const SizedBox(height: 12),
            ],
            if (_galat != null)
              Text(_galat!, style: t.bodyMedium?.copyWith(color: Warna.error))
            else if (d == null)
              const Center(child: CircularProgressIndicator())
            else if (d.isEmpty)
              Text(
                'Belum ada memori. Ceritakan dirimu di Asisten, lampirkan CV atau sertifikat, atau tekan tambah.',
                style: t.bodyMedium,
              )
            else
              for (final b in tampil) _kartu(b, utama),
            const SizedBox(height: 8),
            Text(
              'Diisi dari percakapan dan dokumenmu. Dipakai asisten di server maupun model di ponsel. Terenkripsi di server, hanya kamu yang bisa melihat.',
              textAlign: TextAlign.center,
              style: t.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
