import 'package:file_picker/file_picker.dart';
import 'package:open_filex/open_filex.dart';
import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/dependensi.dart';
import '../../../core/lokal/ekstrak_teks.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/samudra.dart';
import '../data/dokumen_repository.dart';
import '../domain/dokumen.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../chat/presentation/chat_controller.dart';
import 'dokumen_controller.dart';
import 'koreksi_page.dart';

const _jenis = {
  'cv': 'CV',
  'transkrip': 'Transkrip nilai',
  'sertifikat': 'Sertifikat',
  'pengalaman_organisasi': 'Pengalaman organisasi',
};

class DokumenPage extends StatefulWidget {
  const DokumenPage({super.key});

  @override
  State<DokumenPage> createState() => _DokumenPageState();
}

class _DokumenPageState extends State<DokumenPage> {
  final _c = Get.find<DokumenController>();

  /// Saringan daftar berkas tersimpan; null berarti semua jenis.
  String? _saring;

  @override
  void initState() {
    super.initState();
    _c.daftar.muat();
    _c.penyimpanan.muat();
  }

  Future<void> _unggah() async {
    final pesan = ScaffoldMessenger.of(context);
    final hasil = await FilePicker.pickFiles(
      type: FileType.custom,
      allowedExtensions: ChatController.jenisDidukung,
    );
    final berkas = hasil.isEmpty ? null : hasil.first;
    if (berkas?.path == null) return;
    try {
      final info = await _c.unggah(berkas!.path!, berkas.name);
      pesan.showSnackBar(SnackBar(content: Text(info)));
    } on EkstrakGagal catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(e.pesan)));
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<void> _bersihkan() async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      pesan.showSnackBar(SnackBar(content: Text(await _c.bersihkanRuang())));
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<void> _lihat(Dokumen d) async {
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      builder: (ctx) {
        final t = Theme.of(ctx).textTheme;
        final teks = (d.hasilBaca?['ringkasan_teks'] ?? '') as String;
        return SafeArea(
          child: ConstrainedBox(
            constraints: BoxConstraints(
              maxHeight: MediaQuery.of(ctx).size.height * 0.75,
            ),
            child: ListView(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
              shrinkWrap: true,
              children: [
                Text(d.namaBerkas, style: t.titleMedium),
                const SizedBox(height: 8),
                if (d.rincian.isEmpty)
                  Text(
                    d.alasanGagal ?? 'Belum ada nilai yang terbaca.',
                    style: t.bodyMedium,
                  ),
                for (final (label, nilai) in d.rincian)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 5),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        SizedBox(
                          width: 130,
                          child: Text(label, style: t.bodySmall),
                        ),
                        Expanded(child: Text(nilai, style: t.titleSmall)),
                      ],
                    ),
                  ),
                if (teks.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  Text('Cuplikan isi', style: t.labelLarge),
                  const SizedBox(height: 4),
                  Text(teks, style: t.bodySmall),
                ],
                const SizedBox(height: 16),
                FilledButton.icon(
                  onPressed: d.adaBerkas
                      ? () {
                          Navigator.pop(ctx);
                          _bukaAsli(d);
                        }
                      : null,
                  icon: const Icon(Icons.open_in_new_rounded),
                  label: Text(
                    d.adaBerkas
                        ? 'Buka berkas asli'
                        : 'Berkas asli tidak tersimpan',
                  ),
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Future<void> _bukaAsli(Dokumen d) async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      final jalur = await Get.find<DokumenRepository>().unduhAsli(
        d.id,
        d.namaBerkas,
      );
      final r = await OpenFilex.open(jalur);
      if (r.type != ResultType.done) {
        pesan.showSnackBar(
          const SnackBar(
            content: Text('Tidak ada aplikasi di HP untuk membuka berkas ini.'),
          ),
        );
      }
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  bool get _dosen => Get.find<AuthController>().pengguna?.dosen ?? false;

  Future<void> _koreksi(Dokumen d) async {
    final pesan = ScaffoldMessenger.of(context);
    final jadi = await Navigator.of(context).push<bool>(
      MaterialPageRoute(
        builder: (_) => KoreksiPage(dokumen: d, dosen: _dosen),
      ),
    );
    if (jadi == true) {
      pesan.showSnackBar(
        const SnackBar(
          content: Text(
            'Tersimpan. Tekan Terapkan ke profil untuk memakainya.',
          ),
        ),
      );
    }
  }

  /// Dokumen yang sedang dibaca ulang.
  final _dibaca = <String>{};

  Future<void> _bacaUlang(Dokumen d) async {
    final pesan = ScaffoldMessenger.of(context);
    setState(() => _dibaca.add(d.id));
    String teks;
    try {
      teks = await _c.bacaUlang(d.id);
    } catch (e) {
      teks = pesanGalat(e);
    }
    if (mounted) setState(() => _dibaca.remove(d.id));
    pesan.showSnackBar(SnackBar(content: Text(teks)));
  }

  Future<void> _terapkan(Dokumen d) async {
    final pesan = ScaffoldMessenger.of(context);
    String teks;
    try {
      teks = await _c.terapkan(d.id);
    } catch (e) {
      teks = pesanGalat(e);
    }
    pesan.showSnackBar(SnackBar(content: Text(teks)));
  }

  Future<void> _hapus(Dokumen d) async {
    final pesan = ScaffoldMessenger.of(context);
    final yakin = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('Hapus ${d.namaBerkas}?'),
        content: const Text(
          'Data profil yang sudah terisi dari berkas ini tidak ikut terhapus.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: const Text('Batal'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: Warna.bahaya,
              foregroundColor: Warna.putih,
            ),
            onPressed: () => Navigator.pop(ctx, true),
            child: const Text('Hapus'),
          ),
        ],
      ),
    );
    if (yakin != true || !mounted) return;
    try {
      await _c.hapus(d.id);
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final nilai = _c.daftar.state.value;
    final pilihanJenis = _c.jenis.value;
    final kirim = _c.mengirim.value;
    return Scaffold(
      appBar: const KepalaHalaman('Dokumen Saya'),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
        children: [
          Text(
            _dosen
                ? 'Unggah CV atau berkas pendukung. SMART membacanya untuk mengisi profil akademik.'
                : 'Unggah CV, transkrip, atau sertifikat. SMART membacanya untuk mengisi profil.',
            style: t.bodyMedium,
          ),
          const SizedBox(height: 4),
          Text(
            'PDF, Word, PowerPoint, Excel, gambar, dan teks, paling besar 10 MB. Tanpa jaringan, berkas diunggah otomatis saat tersambung lagi.',
            style: t.bodySmall,
          ),
          const SizedBox(height: 12),
          Obx(() => _KartuRuang(_c.penyimpanan.state.value.value, _bersihkan)),
          const SizedBox(height: 16),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            child: Row(
              children: [
                for (final e in _jenis.entries) ...[
                  ChipFilter(
                    label: e.value,
                    terpilih: pilihanJenis == e.key,
                    onTap: () => _c.jenis.value = e.key,
                  ),
                  const SizedBox(width: 8),
                ],
              ],
            ),
          ),
          const SizedBox(height: 12),
          Material(
            color: Warna.kartu,
            borderRadius: BorderRadius.circular(Jari.kartu),
            child: InkWell(
              borderRadius: BorderRadius.circular(Jari.kartu),
              onTap: kirim ? null : _unggah,
              child: CustomPaint(
                painter: _GarisPutus(Warna.primary),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 22),
                  child: Center(
                    child: kirim
                        ? Column(
                            children: [
                              const SizedBox(
                                width: 24,
                                height: 24,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                'Membaca, bisa sampai satu menit',
                                style: t.bodySmall,
                              ),
                            ],
                          )
                        : Column(
                            children: [
                              Icon(Icons.upload_rounded, color: Warna.primary),
                              const SizedBox(height: 6),
                              Text('Unggah Dokumen', style: t.titleSmall),
                            ],
                          ),
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(height: 10),
          Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(Icons.lock_outline_rounded, size: 18, color: Warna.sukses),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Berkas disimpan terkunci dan hanya bisa dibuka akunmu. Untuk PDF, Word, dan teks, nomor identitas, email, dan telepon disamarkan sebelum dibaca AI. Foto dan hasil pindaian dibaca AI apa adanya, jadi tutup dulu bagian yang tidak ingin dibagikan.',
                  style: t.bodySmall,
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),
          nilai.when(
            loading: () => const MemuatState(jam: true),
            error: (e, _) => Text(pesanGalat(e)),
            data: (daftar) {
              if (daftar.isEmpty) {
                return const KosongState(
                  judul: 'Belum ada dokumen',
                  pesan: 'Pilih jenis dokumen, lalu unggah CV atau sertifikat. Nilai pentingnya dibaca untuk mengisi profil lebih cepat.',
                  ikon: Icons.description_outlined,
                );
              }
              final jenisAda = [
                for (final k in _jenis.keys)
                  if (daftar.any((d) => d.jenis == k)) k,
              ];
              final saring = jenisAda.contains(_saring) ? _saring : null;
              final tampil = saring == null
                  ? daftar
                  : daftar.where((d) => d.jenis == saring).toList();
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Berkas tersimpan', style: t.titleMedium),
                  const SizedBox(height: 8),
                  if (jenisAda.length > 1) ...[
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: [
                        ChipFilter(
                          label: 'Semua (${daftar.length})',
                          terpilih: saring == null,
                          onTap: () => setState(() => _saring = null),
                        ),
                        for (final k in jenisAda)
                          ChipFilter(
                            label:
                                '${_jenis[k]} (${daftar.where((d) => d.jenis == k).length})',
                            terpilih: saring == k,
                            onTap: () => setState(() => _saring = k),
                          ),
                      ],
                    ),
                    const SizedBox(height: 12),
                  ],
                  for (final d in tampil)
                    _KartuDokumen(
                      d: d,
                      jenis: _jenis[d.jenis] ?? d.jenis,
                      onHapus: () => _hapus(d),
                      onLihat: () => _lihat(d),
                      onTerapkan: () => _terapkan(d),
                      onKoreksi: () => _koreksi(d),
                      onBacaUlang: _dibaca.contains(d.id)
                          ? null
                          : () => _bacaUlang(d),
                    ),
                ],
              );
            },
          ),
        ],
      ),
    );
  }
}

class _KartuDokumen extends StatelessWidget {
  const _KartuDokumen({
    required this.d,
    required this.jenis,
    required this.onHapus,
    required this.onLihat,
    required this.onTerapkan,
    required this.onKoreksi,
    required this.onBacaUlang,
  });

  final Dokumen d;
  final String jenis;
  final VoidCallback onHapus;
  final VoidCallback onLihat;
  final VoidCallback onTerapkan;
  final VoidCallback onKoreksi;

  /// Null selama berkas ini sedang dibaca ulang.
  final VoidCallback? onBacaUlang;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final terbaca = d.statusBaca == 'selesai';
    final gagal = d.statusBaca == 'gagal';
    final rincian = d.rincian;
    final keterangan = terbaca
        ? d.ringkasan.join(', ')
        : gagal
        ? d.alasanGagal ?? 'Isinya belum terbaca. Baca ulang, atau isi sendiri.'
        : 'Sedang dibaca';
    final tambahan = d.asal == 'chat'
        ? 'Lampiran chat, dihapus otomatis bila 30 hari tak dipakai'
        : null;
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.fromLTRB(12, 12, 4, 12),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(Jari.kartu),
        border: Border.all(color: Warna.container4),
        boxShadow: bayanganKartu,
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: 44,
            height: 52,
            decoration: BoxDecoration(
              color: Warna.container2,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(Icons.description_outlined, color: Warna.primary),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  d.namaBerkas,
                  style: t.titleSmall?.copyWith(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 2),
                Text(jenis, style: t.bodySmall),
                if (keterangan.isNotEmpty)
                  Padding(
                    padding: const EdgeInsets.only(top: 4),
                    child: Text(keterangan, style: t.bodyMedium),
                  ),
                if (tambahan != null)
                  Padding(
                    padding: const EdgeInsets.only(top: 2),
                    child: Text(
                      tambahan,
                      style: t.bodySmall?.copyWith(color: Warna.muted),
                    ),
                  ),
                const SizedBox(height: 6),
                terbaca
                    ? Lencana(
                        'Terbaca',
                        latar: Warna.suksesSoft,
                        warna: Warna.sukses,
                      )
                    : gagal
                    ? Lencana(
                        'Belum terbaca',
                        latar: Warna.errorSoft,
                        warna: Warna.error,
                      )
                    : Lencana(
                        'Menunggu',
                        latar: Warna.container4,
                        warna: Warna.navy,
                      ),
                const SizedBox(height: 4),
                Wrap(
                  spacing: 4,
                  children: [
                    if (terbaca && rincian.isNotEmpty)
                      _Aksi('Terapkan ke profil', onTerapkan),
                    if (terbaca || gagal)
                      _Aksi(terbaca ? 'Koreksi' : 'Isi manual', onKoreksi),
                    if (gagal && d.adaBerkas)
                      _Aksi(
                        onBacaUlang == null ? 'Membaca' : 'Baca ulang',
                        onBacaUlang,
                      ),
                  ],
                ),
              ],
            ),
          ),
          IconButton(
            tooltip: 'Lihat isi',
            onPressed: onLihat,
            icon: Icon(Icons.visibility_outlined, color: Warna.primary),
          ),
          IconButton(
            tooltip: 'Hapus',
            onPressed: onHapus,
            icon: Icon(Icons.delete_outline_rounded, color: Warna.muted),
          ),
        ],
      ),
    );
  }
}

class _Aksi extends StatelessWidget {
  const _Aksi(this.label, this.onTekan);

  final String label;
  final VoidCallback? onTekan;

  @override
  Widget build(BuildContext context) => TextButton(
    style: TextButton.styleFrom(
      padding: const EdgeInsets.symmetric(horizontal: 6),
      minimumSize: const Size(48, 44),
    ),
    onPressed: onTekan,
    child: Text(label),
  );
}

/// Pemakaian ruang dokumen di server beserta tombol bersihkan manual.
class _KartuRuang extends StatelessWidget {
  const _KartuRuang(this.data, this.onBersihkan);

  final Map<String, dynamic>? data;
  final VoidCallback onBersihkan;

  @override
  Widget build(BuildContext context) {
    final d = data;
    if (d == null) return const SizedBox.shrink();
    final t = Theme.of(context).textTheme;
    final terpakai = (d['terpakai_byte'] as num?)?.toInt() ?? 0;
    final maks = (d['maks_byte'] as num?)?.toInt() ?? 1;
    final persen = (d['persen'] as num?)?.toInt() ?? 0;
    final penuh = persen >= 80;
    String mb(int b) {
      if (b < 1024 * 1024) return '${(b / 1024).round()} KB';
      final v = b / (1024 * 1024);
      return v == v.roundToDouble()
          ? '${v.round()} MB'
          : '${v.toStringAsFixed(1)} MB';
    }

    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(Jari.kartu),
        border: Border.all(color: penuh ? Warna.error : Warna.container4),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: Text(
                  'Ruang dokumen',
                  style: t.titleSmall?.copyWith(fontWeight: FontWeight.w700),
                ),
              ),
              Text('${mb(terpakai)} dari ${mb(maks)}', style: t.labelLarge),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(6),
            child: LinearProgressIndicator(
              value: (terpakai / maks).clamp(0.0, 1.0),
              minHeight: 8,
              color: penuh ? Warna.error : Warna.primary,
              backgroundColor: Warna.container4,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            penuh
                ? 'Ruang hampir penuh. Lampiran chat lama dibersihkan otomatis, atau bersihkan sekarang.'
                : 'Lampiran chat yang 30 hari tak dipakai dan memori yang tak terpakai dibersihkan otomatis. Dokumen profil tidak pernah dihapus otomatis.',
            style: t.bodySmall,
          ),
          const SizedBox(height: 6),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton.icon(
              onPressed: onBersihkan,
              icon: const Icon(Icons.cleaning_services_outlined, size: 18),
              label: const Text('Bersihkan yang tidak terpakai'),
            ),
          ),
        ],
      ),
    );
  }
}

/// Bingkai putus-putus kotak unggah.
class _GarisPutus extends CustomPainter {
  const _GarisPutus(this.warna);

  final Color warna;

  @override
  void paint(Canvas canvas, Size size) {
    final jalur = Path()
      ..addRRect(
        RRect.fromRectAndRadius(
          (Offset.zero & size).deflate(1),
          const Radius.circular(Jari.kartu),
        ),
      );
    final kuas = Paint()
      ..color = warna
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.5;
    for (final m in jalur.computeMetrics()) {
      for (var d = 0.0; d < m.length; d += 11) {
        canvas.drawPath(m.extractPath(d, d + 6), kuas);
      }
    }
  }

  @override
  bool shouldRepaint(_GarisPutus lama) => lama.warna != warna;
}
