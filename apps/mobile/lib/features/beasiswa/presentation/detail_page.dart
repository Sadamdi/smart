import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/format.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/gambar_beasiswa.dart';
import '../../../core/widgets/metrik_dan_progres.dart';
import '../../../core/widgets/pemandangan.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../../kalender/presentation/kalender_controller.dart';
import '../../rekomendasi/domain/rekomendasi.dart';
import '../domain/beasiswa.dart';
import 'tombol_jelaskan_ai.dart';
import 'detail_controller.dart';
import 'rincian_resmi.dart';
import 'simpan_aksi.dart';
import 'tersimpan_controller.dart';

class DetailPage extends StatefulWidget {
  const DetailPage({super.key, required this.id});

  final String id;

  @override
  State<DetailPage> createState() => _DetailPageState();
}

class _DetailPageState extends State<DetailPage> {
  late final DetailController _c;
  final _simpan = Get.find<TersimpanController>();
  final _kalender = Get.find<KalenderController>();

  String get id => widget.id;

  @override
  void initState() {
    super.initState();
    // Satu controller per beasiswa (tag = id); dibuang saat halaman ditutup.
    _c = Get.put(DetailController(id), tag: id);
    _simpan.idTersimpan.pastikan();
    _kalender.checklist.pastikan();
  }

  @override
  void dispose() {
    Get.delete<DetailController>(tag: id);
    super.dispose();
  }

  Future<void> _bukaPortal(BuildContext context, BeasiswaRingkas b) async {
    final pesan = ScaffoldMessenger.of(context);
    final galat = await _c.bukaPortal(b);
    if (galat != null) {
      pesan.showSnackBar(SnackBar(content: Text(galat)));
    }
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final nilai = _c.detail.state.value;
    final tersimpan = _simpan.apakahTersimpan(id);

    return Scaffold(
      appBar: AppBar(
        backgroundColor: nilai.hasValue ? TokenTerang.malamA : null,
        systemOverlayStyle: nilai.hasValue ? SystemUiOverlayStyle.light : null,
        leadingWidth: 60,
        leading: Center(
          child: nilai.hasValue
              ? TombolLangit(
                  ikon: Icons.arrow_back_rounded,
                  tooltip: 'Kembali',
                  onTap: () =>
                      context.canPop() ? context.pop() : context.go('/'),
                )
              : TombolBulat.kembali(context),
        ),
        actions: [
          if (nilai.hasValue)
            Padding(
              padding: const EdgeInsets.only(right: 8),
              child: TombolLangit(
                ikon: tersimpan
                    ? Icons.bookmark_rounded
                    : Icons.bookmark_border_rounded,
                tooltip: tersimpan ? 'Hapus dari tersimpan' : 'Simpan beasiswa',
                onTap: () => ubahSimpan(context, id, tersimpan: tersimpan),
              ),
            ),
        ],
      ),
      body: AsyncIsi<BeasiswaDetail>(
        nilai: nilai,
        ulang: _c.detail.muat,
        bangun: (d) => _Isi(detail: d, tersimpan: tersimpan),
      ),
      bottomNavigationBar: nilai.hasValue
          ? DecoratedBox(
              decoration: BoxDecoration(color: Warna.surface),
              child: SafeArea(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 10, 20, 12),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      SizedBox(
                        width: double.infinity,
                        child: OutlinedButton.icon(
                          onPressed: () =>
                              _bukaPortal(context, nilai.value!.ringkas),
                          icon: const Icon(Icons.open_in_new_rounded, size: 18),
                          label: Text(
                            labelTautan(nilai.value!.ringkas.jenisTautan)
                                .tombol,
                          ),
                        ),
                      ),
                      const SizedBox(height: 8),
                      Row(
                        children: [
                          Tooltip(
                            message: 'Tanya Asisten',
                            child: OutlinedButton(
                              onPressed: () => context.go('/chat'),
                              style: OutlinedButton.styleFrom(
                                minimumSize: const Size(52, 48),
                                padding: EdgeInsets.zero,
                                shape: RoundedRectangleBorder(
                                  borderRadius: BorderRadius.circular(12),
                                ),
                              ),
                              child: const Icon(
                                Icons.chat_bubble_outline_rounded,
                                size: 20,
                              ),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: FilledButton.icon(
                              onPressed: () async {
                                final router = GoRouter.of(context);
                                final pesan = ScaffoldMessenger.of(context);
                                try {
                                  if (!tersimpan) await _simpan.simpan(id);
                                  await _c.rencanaDaftar('akan_daftar');
                                  router.push('/persiapan/$id');
                                } catch (e) {
                                  pesan.showSnackBar(
                                    SnackBar(content: Text(pesanGalat(e))),
                                  );
                                }
                              },
                              icon: const Icon(Icons.check_rounded, size: 18),
                              label: const Text('Akan daftar'),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            )
          : null,
    );
  }
}

class _Isi extends StatelessWidget {
  const _Isi({required this.detail, required this.tersimpan});

  final BeasiswaDetail detail;
  final bool tersimpan;

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final b = detail.ringkas;
    final tenggat = b.tenggat;
    final sisa = tenggat == null ? null : sisaHari(tenggat);
    final kalender = Get.find<KalenderController>();
    final checklist = kalender.checklist.value
        ?.where((c) => c.beasiswa.id == b.id)
        .firstOrNull;

    final catatan = detail.catatanKekurangan;

    return ListView(
      padding: const EdgeInsets.only(bottom: 24),
      children: [
        _Kepala(detail: detail),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              DeretAngka([
                UbinAngka(
                  Icons.schedule_rounded,
                  sisa == null ? '-' : (sisa < 0 ? 'Lewat' : '$sisa hari'),
                  'Tenggat',
                ),
                UbinAngka(
                  Icons.checklist_rounded,
                  '${detail.persyaratan.length}',
                  'Syarat',
                ),
                UbinAngka(
                  Icons.description_outlined,
                  '${detail.berkasWajib.length}',
                  'Berkas',
                ),
              ]),
              if (detail.ringkas.kelayakan != null) ...[
                const SizedBox(height: 16),
                _KartuStatus(kelayakan: detail.ringkas.kelayakan!),
                TombolJelaskanAi(nama: detail.ringkas.nama),
              ],
              if (detail.ringkas.kelayakan != null) ...[
                const SizedBox(height: 12),
                _DataSeleksi(statistik: detail.statistik),
              ],
              const SizedBox(height: 24),
              _Bagian(
                judul: 'Syarat dan kelayakanmu',
                anak: detail.persyaratan.isEmpty
                    ? Text(
                        detail.rincian?.syarat.isEmpty ?? true
                            ? 'Persyaratan belum tercatat.'
                            : 'Belum ada syarat yang dapat dinilai otomatis. Baca syarat lengkapnya di bawah.',
                        style: t.bodyMedium,
                      )
                    : Column(
                        children: [
                          for (final p in detail.persyaratan) _BarisSyarat(p),
                        ],
                      ),
              ),
              if (detail.alasan.isNotEmpty || catatan.isNotEmpty)
                _Bagian(
                  judul: 'Alasan rekomendasi',
                  anak: Text(
                    [
                      ...detail.alasan,
                      ...catatan,
                    ].map((e) => e.endsWith('.') ? e : '$e.').join(' '),
                    style: t.bodyMedium?.copyWith(fontSize: 13, height: 1.5),
                  ),
                ),
              if (detail.rincian == null ||
                  (detail.rincian!.manfaat.isEmpty &&
                      (detail.manfaat ?? '').trim().isNotEmpty))
                _Bagian(
                  judul: 'Yang kamu dapat',
                  anak: Text(
                    (detail.manfaat ?? '').trim().isEmpty
                        ? 'Rincian manfaat belum tercatat. Lihat laman resmi.'
                        : detail.manfaat!,
                    style: t.bodyMedium?.copyWith(fontSize: 13, height: 1.5),
                  ),
                ),
              if (detail.rincian case final r?)
                _Bagian(
                  judul: 'Rincian dari laman resmi',
                  anak: RincianResmi(r),
                ),
              _Bagian(
                judul: 'Berkas wajib',
                anak: detail.berkasWajib.isEmpty
                    ? Text(
                        detail.rincian?.berkas.isEmpty ?? true
                            ? 'Laman resmi belum mencantumkan daftar berkas.'
                            : 'Lihat bagian Dokumen yang diminta pada rincian laman resmi.',
                        style: t.bodyMedium,
                      )
                    : Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (checklist != null) ...[
                            Text(
                              '${checklist.jumlahSelesai} dari ${checklist.berkas.length} berkas siap',
                              style: t.bodySmall,
                            ),
                            const SizedBox(height: 6),
                            BarProgres(
                              nilai: checklist.berkas.isEmpty
                                  ? 0
                                  : checklist.jumlahSelesai /
                                        checklist.berkas.length,
                            ),
                            const SizedBox(height: 6),
                            for (final k in checklist.berkas)
                              CheckboxListTile(
                                contentPadding: EdgeInsets.zero,
                                controlAffinity:
                                    ListTileControlAffinity.leading,
                                value: k.selesai,
                                title: Text(k.namaBerkas),
                                onChanged: (v) async {
                                  final pesan = ScaffoldMessenger.of(context);
                                  try {
                                    await kalender.centang(k.id, v ?? false);
                                  } catch (e) {
                                    pesan.showSnackBar(
                                      SnackBar(content: Text(pesanGalat(e))),
                                    );
                                  }
                                },
                              ),
                          ] else ...[
                            for (final k in detail.berkasWajib)
                              ListTile(
                                dense: true,
                                contentPadding: EdgeInsets.zero,
                                leading: Icon(
                                  Icons.description_outlined,
                                  color: Warna.primary,
                                ),
                                title: Text(k.namaBerkas),
                              ),
                            const SizedBox(height: 4),
                            Text(
                              'Simpan beasiswa ini untuk mencentang berkas yang sudah siap.',
                              style: t.bodySmall,
                            ),
                          ],
                        ],
                      ),
              ),
              _Bagian(
                judul: 'Rencana pendaftaran',
                anak: _RencanaDaftar(id: b.id, tersimpan: tersimpan),
              ),
              if (labelTautan(b.jenisTautan).catatan case final catatan?)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Text(
                    catatan,
                    style: t.bodySmall?.copyWith(color: Warna.ink),
                  ),
                ),
              if (detail.tanggalDiperiksa != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Text(
                    'Diperiksa terakhir ${formatTanggal(detail.tanggalDiperiksa!)}. Pendaftaran dilakukan di laman penyelenggara; SMART tidak mengurus pendaftaran.',
                    style: t.bodySmall,
                  ),
                ),
              Text(
                'Hasil ini bantuan memilih, bukan jaminan diterima. Penyelenggara yang menentukan hasil seleksi.',
                style: t.bodySmall,
              ),
            ],
          ),
        ),
      ],
    );
  }
}

/// Kepala bergradien: logo dan penyelenggara, nama beasiswa, tenggat, lalu negara, jenjang, dan kategori.
class _Kepala extends StatelessWidget {
  const _Kepala({required this.detail});

  final BeasiswaDetail detail;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final b = detail.ringkas;
    final tenggat = b.tenggat;
    final sisa = tenggat == null ? null : sisaHari(tenggat);
    return DecoratedBox(
      // Tegak dan mulai dari warna bilah atas supaya keduanya menyambung.
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomRight,
          colors: [TokenTerang.malamA, TokenTerang.malamB, TokenTerang.senjaB],
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 10, 20, 18),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    GambarBeasiswa(b, ukuran: 52),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Text(
                        b.penyelenggara ?? 'Penyelenggara belum tercatat',
                        style: t.bodyMedium?.copyWith(color: Warna.heroTeks),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Text(
                  b.nama,
                  style: t.headlineSmall?.copyWith(
                    color: Warna.putih,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 10),
                Row(
                  children: [
                    const Icon(
                      Icons.schedule_rounded,
                      size: 18,
                      color: Warna.tenggat,
                    ),
                    const SizedBox(width: 6),
                    Flexible(
                      child: Text(
                        sisa == null
                            ? 'Tenggat belum diumumkan'
                            : sisa < 0
                            ? 'Tenggat sudah lewat, ${formatTanggal(tenggat!)}'
                            : sisa == 0
                            ? 'Tenggat hari ini'
                            : '$sisa hari lagi, ${formatTanggal(tenggat!)}',
                        style: t.titleSmall?.copyWith(color: Warna.tenggat),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: [
                    if ((b.negara ?? '').isNotEmpty) _Tanda(b.negara!),
                    if ((b.jenjang ?? '').isNotEmpty) _Tanda(b.jenjang!),
                    if (detail.kategori != null)
                      Lencana.kategori(Kategori.dari(detail.kategori!)),
                  ],
                ),
              ],
            ),
          ),
          const TepiLembar(),
        ],
      ),
    );
  }
}

class _Tanda extends StatelessWidget {
  const _Tanda(this.teks);

  final String teks;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
    decoration: BoxDecoration(
      color: const Color(0x29FFFFFF),
      borderRadius: BorderRadius.circular(Jari.bulat),
    ),
    child: Text(
      teks,
      style: Theme.of(context).textTheme.labelMedium
          ?.copyWith(color: Warna.putih, fontWeight: FontWeight.w700),
    ),
  );
}

class _Bagian extends StatelessWidget {
  const _Bagian({required this.judul, required this.anak});

  final String judul;
  final Widget anak;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(judul, style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 10),
          Material(type: MaterialType.transparency, child: anak),
        ],
      ),
    );
  }
}

class _BarisSyarat extends StatelessWidget {
  const _BarisSyarat(this.p);

  final Persyaratan p;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final warna = switch (p.status) {
      'terpenuhi' => Warna.sukses,
      'dalam_toleransi' => Warna.primary,
      'gagal' => Warna.error,
      _ => Warna.outline,
    };
    final Widget tanda = switch (p.status) {
      'terpenuhi' => Container(
        width: 22,
        height: 22,
        decoration: BoxDecoration(color: Warna.sukses, shape: BoxShape.circle),
        child: Icon(Icons.check_rounded, size: 16, color: Warna.putih),
      ),
      'dalam_toleransi' => Icon(Icons.schedule_rounded, size: 22, color: warna),
      'gagal' => Icon(Icons.cancel_rounded, size: 22, color: warna),
      _ => Container(
        width: 22,
        height: 22,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          border: Border.all(color: Warna.outline, width: 1.5),
        ),
      ),
    };
    final judul = p.nilai.isEmpty ? p.label : '${p.label} ${p.nilai}';
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 11),
      decoration: BoxDecoration(
        color: Warna.kartu,
        border: Border.all(color: Warna.container4),
        borderRadius: BorderRadius.circular(Jari.kartuDalam),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          tanda,
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  judul,
                  style: t.bodyMedium?.copyWith(fontWeight: FontWeight.w500),
                ),
                if (p.catatan != null && p.catatan!.isNotEmpty)
                  Text(
                    p.catatan!,
                    style: t.bodySmall?.copyWith(
                      color: p.status == 'terpenuhi' ? Warna.sukses : warna,
                    ),
                  ),
                if (!p.dapatDikejar && p.status != 'terpenuhi')
                  Text(
                    'Tidak dapat dikejar dalam waktu singkat',
                    style: t.bodySmall,
                  ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _RencanaDaftar extends StatelessWidget {
  const _RencanaDaftar({required this.id, required this.tersimpan});

  final String id;
  final bool tersimpan;

  static const _opsi = [
    ('akan_daftar', 'Akan daftar'),
    ('sudah_daftar', 'Sudah daftar'),
    ('tidak_jadi', 'Tidak jadi'),
  ];

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 8,
      runSpacing: 8,
      children: [
        for (final (kode, label) in _opsi)
          ActionChip(
            label: Text(label),
            onPressed: () async {
              final pesan = ScaffoldMessenger.of(context);
              try {
                await Get.find<DetailController>(tag: id).rencanaDaftar(kode);
                pesan.showSnackBar(
                  SnackBar(content: Text('Rencana dicatat: $label.')),
                );
              } catch (e) {
                pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
              }
            },
          ),
      ],
    );
  }
}

/// Status kelayakan di atas Detail: kategori, jumlah syarat terpenuhi, dan titik syarat.
/// Estimasi peluang sengaja tidak ditampilkan (keputusan 18 Desember 2026); kolomnya tetap dikirim server.
class _KartuStatus extends StatelessWidget {
  const _KartuStatus({required this.kelayakan});

  final Kelayakan kelayakan;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final warna = warnaKategoriSkor(kelayakan.kategori);
    final kat = kelayakan.kategori == null
        ? null
        : Kategori.dari(kelayakan.kategori!);
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(24),
        border: Border.all(color: Warna.container4),
        boxShadow: bayanganKartu,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Kesesuaian dengan profil Anda', style: t.bodySmall),
          const SizedBox(height: 8),
          if (kat != null && kelayakan.adaSyarat) ...[
            ChipStatus.kategori(kat),
            const SizedBox(height: 10),
            Text(
              'Syarat terpenuhi ${kelayakan.terpenuhi} dari ${kelayakan.total}',
              style: t.bodyMedium?.copyWith(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 6),
            TitikSyarat(
              terpenuhi: kelayakan.terpenuhi,
              total: kelayakan.total,
              warna: warna,
            ),
          ] else
            Text(
              'Syarat beasiswa ini belum tercatat, cek laman resmi.',
              style: t.bodyMedium,
            ),
          const SizedBox(height: 8),
          Text(
            'Dinilai dari syarat yang tercatat terhadap profil Anda. Bukan jaminan diterima.',
            style: t.bodySmall?.copyWith(fontSize: 11.5),
          ),
        ],
      ),
    );
  }
}

String _ribuan(int n) =>
    n.toString().replaceAllMapped(RegExp(r'\B(?=(\d{3})+(?!\d))'), (_) => '.');

/// Data seleksi sebelumnya dari sumber resmi. Tanpa data, dinyatakan terus terang.
class _DataSeleksi extends StatelessWidget {
  const _DataSeleksi({required this.statistik});

  final List<StatistikSeleksi> statistik;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: Warna.container4),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Data seleksi sebelumnya', style: t.titleSmall),
          const SizedBox(height: 6),
          if (statistik.isEmpty)
            Text(
              'Belum ada data resmi jumlah pendaftar dan penerima untuk program ini.',
              style: t.bodySmall,
            )
          else
            for (final s in statistik) ...[
              Text(
                '${s.program}, ${s.periode}',
                style: t.bodyMedium?.copyWith(fontWeight: FontWeight.w700),
              ),
              Text(
                [
                  if (s.kuota != null) 'kuota ${_ribuan(s.kuota!)}',
                  if (s.pendaftar != null) '${_ribuan(s.pendaftar!)} pendaftar',
                  if (s.diterima != null) '${_ribuan(s.diterima!)} diterima',
                ].join(', '),
                style: t.bodySmall,
              ),
              if (s.catatan != null)
                Text(s.catatan!, style: t.bodySmall?.copyWith(fontSize: 11.5)),
              InkWell(
                onTap: () => Get.find<PembukaTautan>().buka(Uri.parse(s.url)),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 6),
                  child: Text(
                    'Sumber: ${s.sumber}',
                    style: t.bodySmall?.copyWith(
                      color: Warna.primary,
                      decoration: TextDecoration.underline,
                    ),
                  ),
                ),
              ),
            ],
        ],
      ),
    );
  }
}
