import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/format.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/pemandangan.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_profil.dart';
import '../domain/beasiswa.dart';
import 'bola_dunia.dart';
import 'jelajah_controller.dart';
import 'pilih_negara.dart';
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

  static const _jenjang = ['S1', 'S2', 'S3', 'D3', 'D4'];

  @override
  void initState() {
    super.initState();
    _c.pastikan();
    _simpan.idTersimpan.pastikan();
  }

  DateTime? _terdekat(List<BeasiswaRingkas> items) => items
      .map((b) => b.tenggat)
      .nonNulls
      .where((t) => sisaHari(t) >= 0)
      .fold<DateTime?>(null, (a, b) => a == null || b.isBefore(a) ? b : a);

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final s = _c.state.value;
    final c = _c;
    return Scaffold(
      body: RefreshIndicator(
        onRefresh: c.muat,
        edgeOffset: MediaQuery.paddingOf(context).top,
        child: ListView(
          padding: EdgeInsets.zero,
          children: [
            _kepala(s),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: _isi(context, s),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _kepala(JelajahState s) {
    final t = Theme.of(context).textTheme;
    int? angka(int n) => s.daftarNegara.isEmpty ? null : n;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: SystemUiOverlayStyle.light,
      child: DecoratedBox(
        decoration: const BoxDecoration(gradient: Gradien.samudra),
        child: Column(
          children: [
            Padding(
              padding: EdgeInsets.fromLTRB(
                20,
                MediaQuery.paddingOf(context).top + 8,
                12,
                8,
              ),
              child: Row(
                children: [
                  Expanded(
                    child: Text(
                      'Jelajah',
                      style: t.headlineMedium?.copyWith(color: Warna.putih),
                    ),
                  ),
                  TombolLangit(
                    ikon: Icons.search_rounded,
                    tooltip: 'Cari beasiswa',
                    onTap: () => context.push('/cari'),
                  ),
                  TombolLangit(
                    ikon: Icons.bookmark_border_rounded,
                    tooltip: 'Tersimpan',
                    onTap: () => context.push('/tersimpan'),
                  ),
                  const TombolProfil(),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: TabLingkup(
                nilai: s.wilayah,
                onPilih: _c.pilihWilayah,
                pilihan: [
                  (kode: 'semua', label: 'Semua', jumlah: angka(s.jumlahSemua)),
                  (
                    kode: 'dalam',
                    label: 'Dalam negeri',
                    jumlah: angka(s.jumlahDalam),
                  ),
                  (
                    kode: 'luar',
                    label: 'Luar negeri',
                    jumlah: angka(s.jumlahLuar),
                  ),
                ],
              ),
            ),
            if (s.q.isEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 6),
                child: BolaDunia(
                  daftar: s.tujuan,
                  terpilih: s.terpilih,
                  lingkup: switch (s.wilayah) {
                    'dalam' => LingkupBola.dalam,
                    'luar' => LingkupBola.luar,
                    _ => LingkupBola.semua,
                  },
                  onPilih: _c.pilihTujuan,
                ),
              )
            else
              const SizedBox(height: 14),
            const TepiLembar(),
          ],
        ),
      ),
    );
  }

  /// Jumlah pada lingkup yang dibuka, dan dari mana saja.
  (String, String) _judul(JelajahState s) {
    final n = s.negaraLuar.length;
    return switch (s.wilayah) {
      'dalam' => (
        '${s.jumlahDalam} beasiswa dalam negeri',
        'Titik menurut kantor penyelenggaranya',
      ),
      'luar' => ('${s.jumlahLuar} beasiswa luar negeri', '$n negara tujuan'),
      _ => ('${s.jumlahSemua} beasiswa', 'Indonesia dan $n negara lain'),
    };
  }

  List<Widget> _isi(BuildContext context, JelajahState s) {
    final t = Theme.of(context).textTheme;
    final c = _c;
    final tersimpan = _simpan.ids;
    final (judul, ket) = _judul(s);
    return [
      if (s.q.isNotEmpty)
        BarisKartu(
          ikon: Icons.search_rounded,
          judul: 'Hasil untuk "${s.q}"',
          onTap: () => context.push('/cari'),
          ekor: IconButton(
            tooltip: 'Hapus pencarian',
            onPressed: () => c.cari(''),
            icon: const Icon(Icons.close_rounded),
          ),
        )
      else if (s.daftarNegara.isNotEmpty || s.terpilih != null) ...[
        if (s.terpilih == null) ...[
          Row(
            children: [
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(judul, style: t.titleMedium?.copyWith(fontSize: 18)),
                    Text(ket, style: t.bodySmall),
                  ],
                ),
              ),
              IconButton(
                tooltip: s.wilayah == 'dalam'
                    ? 'Pilih provinsi'
                    : 'Pilih negara',
                onPressed: () async {
                  final n = await pilihNegaraLembar(
                    context,
                    s.tujuan,
                    provinsi: s.wilayah == 'dalam',
                  );
                  if (n != null) await c.pilihTujuan(n);
                },
                icon: Icon(
                  Icons.format_list_bulleted_rounded,
                  color: Warna.primary,
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
        ],
        StripTujuan(
          daftar: s.tujuan,
          terpilih: s.terpilih,
          terdekat: s.memuat ? null : _terdekat(s.items),
          provinsi: s.wilayah == 'dalam',
          onPilih: c.pilihTujuan,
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
                    c.cari('');
                    c.pilihJenjang(null);
                  },
            labelAksi: 'Hapus pencarian dan filter',
          ),
        )
      else ...[
        Text('Menampilkan ${s.items.length} beasiswa', style: t.bodySmall),
        const SizedBox(height: 8),
        for (final b in s.items) ...[
          BarisBeasiswa(
            key: ValueKey(b.id),
            beasiswa: b,
            tersimpan: tersimpan.contains(b.id),
            onSimpan: () =>
                ubahSimpan(context, b.id, tersimpan: tersimpan.contains(b.id)),
            onBuka: () => context.push('/beasiswa/${b.id}'),
          ),
        ],
        if (s.galatLagi != null)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Text(s.galatLagi!, style: TextStyle(color: Warna.error)),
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
                    s.galatLagi != null ? 'Coba lagi' : 'Muat beasiswa lainnya',
                  ),
          ),
      ],
    ];
  }
}
