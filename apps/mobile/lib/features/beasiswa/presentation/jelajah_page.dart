import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/logo.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import 'jelajah_controller.dart';
import 'simpan_aksi.dart';
import 'tersimpan_controller.dart';

class JelajahPage extends StatefulWidget {
  const JelajahPage({super.key});

  @override
  State<JelajahPage> createState() => _JelajahPageState();
}

class _JelajahPageState extends State<JelajahPage> {
  final _c = Get.find<JelajahController>();
  final _simpan = Get.find<TersimpanController>();
  final _cari = TextEditingController();
  Timer? _tunda;

  static const _jenjang = ['S1', 'S2', 'S3', 'D3', 'D4'];

  @override
  void initState() {
    super.initState();
    _c.pastikan();
    _simpan.idTersimpan.pastikan();
  }

  @override
  void dispose() {
    _tunda?.cancel();
    _cari.dispose();
    super.dispose();
  }

  void _onCari(String v) {
    _tunda?.cancel();
    _tunda = Timer(const Duration(milliseconds: 400), () => _c.cari(v));
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final s = _c.state.value;
    final c = _c;
    final tersimpan = _simpan.ids;

    return Scaffold(
      appBar: const SmartAppBar(judul: 'Jelajah'),
      body: RefreshIndicator(
        onRefresh: c.muat,
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
          children: [
            KotakCari(
              petunjuk: 'Cari nama atau penyelenggara',
              pengendali: _cari,
              onUbah: _onCari,
            ),
            const SizedBox(height: 12),
            TabWilayah(nilai: s.wilayah, onPilih: c.pilihWilayah),
            if (s.wilayah == 'luar') ...[
              const SizedBox(height: 8),
              ExcludeSemantics(
                child: SvgPicture.asset('assets/gambar/globe.svg', height: 120),
              ),
              if (s.daftarNegara.isNotEmpty)
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(
                    children: [
                      for (final n in <String?>[null, ...s.daftarNegara])
                        _Negara(
                          nama: n,
                          terpilih: s.negara == n,
                          onTap: () => c.pilihNegara(n),
                        ),
                    ],
                  ),
                ),
            ],
            const SizedBox(height: 12),
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: Row(
                children: [
                  ChipFilter(
                    label: 'Semua',
                    terpilih: s.jenjang == null,
                    onTap: () => c.pilihJenjang(null),
                  ),
                  for (final j in _jenjang) ...[
                    const SizedBox(width: 8),
                    ChipFilter(
                      label: j,
                      terpilih: s.jenjang == j,
                      onTap: () => c.pilihJenjang(j),
                    ),
                  ],
                ],
              ),
            ),
            const SizedBox(height: 8),
            if (s.memuat || s.galat != null || s.items.isEmpty)
              _BarisInfo(
                teks: '',
                onTersimpan: () => context.push('/tersimpan'),
              ),
            if (s.memuat)
              const Padding(
                padding: EdgeInsets.only(top: 80),
                child: MemuatState(jam: true),
              )
            else if (s.galat != null)
              Padding(
                padding: const EdgeInsets.only(top: 40),
                child: GalatState(pesan: s.galat!, cobaLagi: c.muat),
              )
            else if (s.items.isEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 40),
                child: KosongState(
                  ikon: Icons.search_off,
                  judul: 'Belum ada beasiswa yang sesuai',
                  pesan: s.q.isEmpty && s.jenjang == null
                      ? 'Belum ada beasiswa terbit saat ini. Tarik layar ke bawah untuk memuat ulang.'
                      : 'Ubah kata kunci atau hapus filter jenjang untuk melihat lebih banyak.',
                  aksi: s.jenjang == null && s.q.isEmpty
                      ? null
                      : () {
                          _cari.clear();
                          c.cari('');
                          c.pilihJenjang(null);
                        },
                  labelAksi: 'Hapus pencarian dan filter',
                ),
              )
            else ...[
              _BarisInfo(
                teks: 'Menampilkan ${s.items.length} beasiswa',
                onTersimpan: () => context.push('/tersimpan'),
              ),
              const SizedBox(height: 4),
              for (final b in s.items) ...[
                BarisBeasiswa(
                  key: ValueKey(b.id),
                  beasiswa: b,
                  tersimpan: tersimpan.contains(b.id),
                  onSimpan: () => ubahSimpan(
                    context,
                    b.id,
                    tersimpan: tersimpan.contains(b.id),
                  ),
                  onBuka: () => context.push('/beasiswa/${b.id}'),
                ),
              ],
              if (s.galatLagi != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Text(
                    s.galatLagi!,
                    style: TextStyle(color: Warna.error),
                  ),
                ),
              if (s.adaLagi)
                OutlinedButton(
                  onPressed: s.memuatLagi ? null : c.lagi,
                  child: s.memuatLagi
                      ? const SizedBox(
                          height: 18,
                          width: 18,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : Text(
                          s.galatLagi != null
                              ? 'Coba lagi'
                              : 'Muat beasiswa lainnya',
                        ),
                ),
            ],
          ],
        ),
      ),
    );
  }
}

/// Bulatan negara tujuan; null berarti semua negara.
class _Negara extends StatelessWidget {
  const _Negara({
    required this.nama,
    required this.terpilih,
    required this.onTap,
  });

  final String? nama;
  final bool terpilih;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final label = nama ?? 'Semua';
    return Semantics(
      button: true,
      selected: terpilih,
      child: InkWell(
        borderRadius: BorderRadius.circular(18),
        onTap: onTap,
        child: SizedBox(
          width: 72,
          child: Column(
            children: [
              Container(
                width: 48,
                height: 48,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: const Color(0xFF0B2A66),
                  border: Border.all(
                    color: terpilih
                        ? const Color(0xFFFFB627)
                        : Colors.transparent,
                    width: 3,
                  ),
                ),
                clipBehavior: Clip.antiAlias,
                child: nama == null || urlBendera(nama!) == null
                    ? Text(
                        label
                            .substring(0, label.length < 2 ? 1 : 2)
                            .toUpperCase(),
                        style: const TextStyle(
                          color: Colors.white,
                          fontWeight: FontWeight.w800,
                          fontSize: 13,
                        ),
                      )
                    : Image.network(
                        urlBendera(nama!)!,
                        width: 48,
                        height: 48,
                        fit: BoxFit.cover,
                        errorBuilder: (_, _, _) => const Icon(
                          Icons.flag_outlined,
                          color: Colors.white,
                        ),
                      ),
              ),
              const SizedBox(height: 4),
              Text(
                label,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const SizedBox(height: 4),
            ],
          ),
        ),
      ),
    );
  }
}

class _BarisInfo extends StatelessWidget {
  const _BarisInfo({required this.teks, required this.onTersimpan});

  final String teks;
  final VoidCallback onTersimpan;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Row(
      children: [
        Expanded(child: Text(teks, style: t.bodySmall)),
        TextButton.icon(
          onPressed: onTersimpan,
          icon: const Icon(Icons.bookmark_border_rounded, size: 18),
          label: const Text('Tersimpan'),
          style: TextButton.styleFrom(
            minimumSize: const Size(48, 40),
            padding: const EdgeInsets.symmetric(horizontal: 8),
            textStyle: t.labelLarge?.copyWith(fontSize: 12),
          ),
        ),
      ],
    );
  }
}
