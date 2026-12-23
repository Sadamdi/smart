import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../kalender/presentation/kalender_controller.dart';
import '../domain/beasiswa.dart';
import 'detail_controller.dart';
import 'tersimpan_controller.dart';

/// Perjalanan persiapan satu beasiswa: disimpan, akan daftar, siapkan berkas, daftar di laman resmi.
class PersiapanPage extends StatefulWidget {
  const PersiapanPage({super.key, required this.id});

  final String id;

  @override
  State<PersiapanPage> createState() => _PersiapanPageState();
}

class _PersiapanPageState extends State<PersiapanPage> {
  late final _c = Get.put(
    DetailController(widget.id),
    tag: 'siap-${widget.id}',
  );
  final _simpan = Get.find<TersimpanController>();
  final _kalender = Get.find<KalenderController>();

  @override
  void initState() {
    super.initState();
    _simpan.idTersimpan.pastikan();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _simpan.muatRencana();
      _kalender.checklist.muat();
    });
  }

  @override
  void dispose() {
    Get.delete<DetailController>(tag: 'siap-${widget.id}');
    super.dispose();
  }

  Future<void> _jalankan(Future<void> Function() aksi) async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      await aksi();
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<void> _rencana(String kode) => _jalankan(() async {
    await _c.rencanaDaftar(kode);
    _simpan.rencana[widget.id] = kode;
  });

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: const KepalaHalaman('Persiapan'),
    body: Obx(() {
      return AsyncIsi<BeasiswaDetail>(
        nilai: _c.detail.state.value,
        ulang: _c.detail.muat,
        bangun: _isi,
      );
    }),
  );

  Widget _isi(BeasiswaDetail d) => Obx(() => _tahapan(d));

  Widget _tahapan(BeasiswaDetail d) {
    final t = Theme.of(context).textTheme;
    final disimpan = _simpan.apakahTersimpan(widget.id);
    final rencana = _simpan.rencana[widget.id];
    final checklist = _kalender.checklist.value
        ?.where((c) => c.beasiswa.id == widget.id)
        .firstOrNull;
    final berkas = checklist?.berkas ?? const [];
    final siap = checklist?.jumlahSelesai ?? 0;
    final berkasLengkap = berkas.isNotEmpty && siap == berkas.length;
    final terkirim = rencana == 'sudah_daftar';
    final selesai = [
      disimpan,
      rencana == 'akan_daftar' || terkirim,
      berkasLengkap || terkirim,
      terkirim,
    ];
    final kini = selesai.indexOf(false);
    final tenggat = d.ringkas.tenggat;
    final sisa = tenggat == null ? null : sisaHari(tenggat);
    final langkah = [
      ('Disimpan', disimpan ? 'Ada di daftar tersimpan' : 'Belum disimpan'),
      ('Akan daftar', selesai[1] ? 'Masuk ke rencanamu' : 'Belum ditandai'),
      (
        'Siapkan berkas',
        berkas.isEmpty
            ? (disimpan
                  ? 'Daftar berkas belum tercatat'
                  : 'Simpan dulu untuk mencentang berkas')
            : '$siap dari ${berkas.length} siap',
      ),
      (
        'Daftar di laman resmi',
        terkirim ? 'Sudah dikirim' : 'Tandai setelah mengirim',
      ),
    ];
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
      children: [
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: Warna.hero,
            borderRadius: BorderRadius.circular(24),
          ),
          child: Row(
            children: [
              ExcludeSemantics(
                child: SvgPicture.asset('assets/gambar/bintang.svg', width: 72),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      kini < 0
                          ? 'Semua tahap selesai'
                          : 'Tahap ${kini + 1} dari 4',
                      style: t.titleMedium?.copyWith(color: Colors.white),
                    ),
                    Text(
                      [
                        d.ringkas.nama,
                        if (sisa != null && sisa >= 0) '$sisa hari lagi',
                      ].join(', '),
                      style: t.bodySmall?.copyWith(color: Warna.heroTeks),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),
        for (final (i, (judul, ket)) in langkah.indexed)
          IntrinsicHeight(
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Column(
                  children: [
                    Container(
                      width: 34,
                      height: 34,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: selesai[i]
                            ? Warna.primary
                            : i == kini
                            ? const Color(0xFFFFB627)
                            : Warna.kartu,
                        border: Border.all(
                          color: selesai[i] || i == kini
                              ? Colors.transparent
                              : Warna.primary,
                          width: 2,
                        ),
                      ),
                      child: Icon(
                        selesai[i]
                            ? Icons.check_rounded
                            : Icons.more_horiz_rounded,
                        size: 18,
                        color: selesai[i]
                            ? Colors.white
                            : const Color(0xFF0B1F44),
                        semanticLabel: selesai[i] ? 'Selesai' : 'Belum',
                      ),
                    ),
                    if (i < 3)
                      Expanded(
                        child: Container(width: 2, color: Warna.container4),
                      ),
                  ],
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.only(bottom: 16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(judul, style: t.titleSmall),
                        Text(ket, style: t.bodySmall),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        if (berkas.isNotEmpty) ...[
          Text('Berkas wajib', style: t.titleMedium),
          const SizedBox(height: 8),
          for (final k in berkas)
            BarisKartu(
              ikon: Icons.description_outlined,
              warnaIkon: k.selesai ? Warna.sukses : Warna.error,
              latarIkon: k.selesai ? Warna.suksesSoft : Warna.errorSoft,
              judul: k.namaBerkas,
              keterangan: k.selesai ? 'Siap' : 'Belum siap',
              ekor: Checkbox(
                value: k.selesai,
                onChanged: (v) =>
                    _jalankan(() => _kalender.centang(k.id, v ?? false)),
              ),
            ),
        ],
        const SizedBox(height: 8),
        if (!disimpan)
          FilledButton(
            onPressed: () => _jalankan(() => _simpan.simpan(widget.id)),
            child: const Text('Simpan beasiswa'),
          )
        else if (!selesai[1])
          FilledButton(
            onPressed: () => _rencana('akan_daftar'),
            child: const Text('Saya akan daftar'),
          )
        else if (!terkirim)
          FilledButton(
            onPressed: () => _rencana('sudah_daftar'),
            child: const Text('Saya sudah mendaftar'),
          ),
        const SizedBox(height: 8),
        OutlinedButton(
          onPressed: () => context.push('/beasiswa/${widget.id}'),
          child: const Text('Lihat detail beasiswa'),
        ),
      ],
    );
  }
}
