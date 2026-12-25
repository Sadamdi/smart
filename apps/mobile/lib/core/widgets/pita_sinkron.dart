import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../api_client.dart';
import '../dependensi.dart';
import '../lokal/mesin_lokal.dart';
import '../sinkron_controller.dart';
import '../theme/app_theme.dart';
import 'samudra.dart';

/// Pita tipis di atas menu bawah: keadaan sambungan, perubahan yang menunggu, dan data yang perlu dipilih.
class PitaSinkron extends StatelessWidget {
  const PitaSinkron({super.key});

  @override
  Widget build(BuildContext context) {
    final c = Get.find<SinkronController>();
    return Obx(() {
      final s = c.status.value;
      final n = c.menunggu.value;
      final diam = MediaQuery.of(context).disableAnimations;
      final (ikon, latar, warna) = switch (s) {
        StatusSinkron.luring => (
          Icons.cloud_off_rounded,
          Warna.container3,
          Warna.navy,
        ),
        StatusSinkron.mengirim => (
          Icons.sync_rounded,
          Warna.container3,
          Warna.navy,
        ),
        StatusSinkron.selesai => (
          Icons.cloud_done_outlined,
          Warna.suksesSoft,
          Warna.sukses,
        ),
        _ => (Icons.error_outline_rounded, Warna.errorSoft, Warna.error),
      };
      final aksi = switch (s) {
        StatusSinkron.luring => n > 0 ? '$n menunggu' : 'Rincian',
        StatusSinkron.bentrok => 'Periksa',
        _ => null,
      };
      return AnimatedSize(
        // Nol memicu galat tata letak di AnimatedSize.
        duration: Duration(milliseconds: diam ? 1 : 220),
        curve: Curves.easeOutCubic,
        alignment: Alignment.bottomCenter,
        child: s == StatusSinkron.diam
            ? const SizedBox(width: double.infinity)
            : Material(
                color: latar,
                child: InkWell(
                  onTap: aksi == null
                      ? null
                      : () => s == StatusSinkron.bentrok
                            ? bukaBentrok(context)
                            : bukaMenunggu(context),
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(minHeight: 44),
                    child: Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 8,
                      ),
                      child: Row(
                        children: [
                          Icon(ikon, size: 18, color: warna),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Semantics(
                              liveRegion: true,
                              child: Text(
                                c.teks.value,
                                style: Theme.of(context).textTheme.bodySmall
                                    ?.copyWith(
                                      color: warna,
                                      fontWeight: FontWeight.w600,
                                    ),
                              ),
                            ),
                          ),
                          if (aksi != null) ...[
                            const SizedBox(width: 10),
                            Text(
                              aksi,
                              style: Theme.of(context).textTheme.bodySmall
                                  ?.copyWith(
                                    color: warna,
                                    fontWeight: FontWeight.w800,
                                  ),
                            ),
                          ],
                        ],
                      ),
                    ),
                  ),
                ),
              ),
      );
    });
  }
}

String _jam(Object? iso) {
  final w = DateTime.tryParse('$iso');
  return w == null
      ? ''
      : 'Pukul ${w.hour.toString().padLeft(2, '0')}.${w.minute.toString().padLeft(2, '0')}';
}

/// Daftar perubahan yang belum sampai ke server.
Future<void> bukaMenunggu(BuildContext context) => showModalBottomSheet<void>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (_) => const _LembarMenunggu(),
);

class _LembarMenunggu extends StatefulWidget {
  const _LembarMenunggu();

  @override
  State<_LembarMenunggu> createState() => _LembarMenungguState();
}

class _LembarMenungguState extends State<_LembarMenunggu> {
  final _m = Get.find<MesinLokal>();
  bool _mencoba = false;
  String? _hasil;

  Future<void> _coba() async {
    setState(() {
      _mencoba = true;
      _hasil = null;
    });
    final ok = await Get.find<SinkronController>().sambungkan();
    if (!mounted) return;
    if (ok) {
      Navigator.pop(context);
      return;
    }
    setState(() {
      _mencoba = false;
      _hasil = 'Server belum terjangkau. Dicoba lagi otomatis.';
    });
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return ListenableBuilder(
      listenable: Listenable.merge([_m.menunggu, _m.aktif]),
      builder: (context, _) {
        final daftar = _m.antrean;
        return SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(
                daftar.isEmpty ? 'Bekerja tanpa sambungan' : 'Menunggu dikirim',
                style: t.titleLarge,
              ),
              const SizedBox(height: 4),
              Text(
                daftar.isEmpty
                    ? 'Kamu tetap bisa mencari, menyimpan beasiswa, mengubah profil, dan bertanya ke Asisten. Beasiswa baru dimuat saat tersambung.'
                    : 'Tersimpan di ponsel dan dikirim otomatis saat tersambung.',
                style: t.bodyMedium?.copyWith(color: Warna.muted),
              ),
              const SizedBox(height: 14),
              for (final e in daftar)
                BarisKartu(
                  ikon: '${e['j']}'.contains('/interaksi')
                      ? Icons.bookmark_border_rounded
                      : '${e['j']}'.startsWith('/me/memori')
                      ? Icons.psychology_outlined
                      : '${e['j']}'.startsWith('/chat')
                      ? Icons.chat_bubble_outline_rounded
                      : Icons.edit_outlined,
                  judul: _m.judulAntrean(e),
                  keterangan: _jam(e['waktu']),
                  ekor: _m.bisaDibatalkan(e)
                      ? TextButton(
                          onPressed: () async {
                            await _m.batalkan(e);
                            segarkanSesudahSinkron();
                          },
                          child: const Text('Batalkan'),
                        )
                      : null,
                ),
              if (_hasil != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Text(_hasil!, style: t.bodySmall),
                ),
              if (_m.aktif.value)
                Text(
                  'Mode luring dinyalakan dari Pengaturan Asisten. Matikan di sana untuk mengirim perubahan.',
                  style: t.bodySmall,
                )
              else
                FilledButton.icon(
                  onPressed: _mencoba ? null : _coba,
                  icon: const Icon(Icons.sync_rounded),
                  label: Text(_mencoba ? 'Menyambungkan' : 'Coba sambungkan'),
                ),
            ],
          ),
        );
      },
    );
  }
}

/// Memilih nilai yang benar untuk kolom yang berubah di dua tempat.
Future<void> bukaBentrok(BuildContext context) => showModalBottomSheet<void>(
  context: context,
  showDragHandle: true,
  isScrollControlled: true,
  useSafeArea: true,
  builder: (_) => const _LembarBentrok(),
);

String _nilai(Object? v) {
  if (v == null || '$v'.isEmpty) return 'Kosong';
  if (v is List) return v.isEmpty ? 'Kosong' : v.join(', ');
  if (v is Map) {
    return v.entries
        .map((e) => '${MesinLokal.labelKolom('${e.key}')} ${e.value}')
        .join(', ');
  }
  return '$v'
      .replaceAll('_', ' ')
      .replaceFirstMapped(RegExp(r'^(\d+)\.(\d+)$'), (m) => '${m[1]},${m[2]}');
}

class _LembarBentrok extends StatelessWidget {
  const _LembarBentrok();

  Future<void> _pilih(
    BuildContext context,
    Map<String, dynamic> b,
    bool milikku,
  ) async {
    final m = Get.find<MesinLokal>();
    final tutup = m.bentrok.value.length == 1;
    final nav = Navigator.of(context);
    await m.putuskanBentrok(b, pakaiMilikku: milikku);
    if (tutup) nav.pop();
    if (milikku) await Get.find<ApiClient>().sinkronkan();
    segarkanSesudahSinkron();
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final m = Get.find<MesinLokal>();
    return ValueListenableBuilder(
      valueListenable: m.bentrok,
      builder: (context, daftar, _) => SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('Pilih data yang benar', style: t.titleLarge),
            const SizedBox(height: 4),
            Text(
              'Data ini diubah di ponsel saat luring dan juga diubah dari perangkat lain. Belum ada yang ditimpa.',
              style: t.bodyMedium?.copyWith(color: Warna.muted),
            ),
            for (final b in daftar) ...[
              const SizedBox(height: 18),
              Text(
                MesinLokal.labelKolom(
                  '${b['kolom']}',
                ).replaceFirstMapped(RegExp('^.'), (x) => x[0]!.toUpperCase()),
                style: t.titleMedium,
              ),
              const SizedBox(height: 8),
              for (final (label, kunci, milikku) in [
                ('Di ponsel ini', 'milikku', true),
                ('Di server', 'server', false),
              ])
                BarisKartu(
                  ikon: milikku
                      ? Icons.smartphone_rounded
                      : Icons.cloud_outlined,
                  judul: _nilai(b[kunci]),
                  keterangan: milikku ? '$label, ${_jam(b['waktu'])}' : label,
                  onTap: () => _pilih(context, b, milikku),
                  ekor: Text(
                    'Pakai',
                    style: t.labelLarge?.copyWith(color: Warna.primary),
                  ),
                ),
            ],
          ],
        ),
      ),
    );
  }
}
