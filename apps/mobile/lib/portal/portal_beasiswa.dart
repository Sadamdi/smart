import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../core/api_client.dart';
import '../core/dependensi.dart';
import '../core/format.dart';
import '../core/theme/app_theme.dart';
import '../core/widgets/gambar_beasiswa.dart';
import '../core/widgets/pemandangan.dart';
import '../core/widgets/samudra.dart';
import '../core/widgets/state_widgets.dart';
import '../features/beasiswa/domain/beasiswa.dart';
import '../features/beasiswa/presentation/bola_dunia.dart';
import '../features/beasiswa/presentation/rincian_resmi.dart';
import 'portal_data.dart';
import 'portal_halaman.dart';

/// Beasiswa S3 dari bola dunia, daftar, atau pencarian. Semuanya terbuka tanpa akun.
class BeasiswaPortal extends StatefulWidget {
  const BeasiswaPortal({super.key});

  @override
  State<BeasiswaPortal> createState() => _BeasiswaPortalState();
}

class _BeasiswaPortalState extends State<BeasiswaPortal> {
  final _data = Get.find<PortalData>();
  final _cari = TextEditingController();
  final _gulir = ScrollController();
  Timer? _tunda;
  String _q = '', _negara = '', _wilayah = '';
  List<BeasiswaRingkas> _item = [];
  String? _berikut, _galat;
  bool _memuat = false;
  int _urutan = 0;

  @override
  void initState() {
    super.initState();
    _gulir.addListener(() {
      if (_berikut != null && !_memuat && _gulir.position.extentAfter < 500) {
        _ambil(lanjut: true);
      }
    });
    _ambil();
  }

  @override
  void dispose() {
    _tunda?.cancel();
    _cari.dispose();
    _gulir.dispose();
    super.dispose();
  }

  Future<void> _ambil({bool lanjut = false}) async {
    final ke = ++_urutan;
    setState(() {
      _memuat = true;
      _galat = null;
      if (!lanjut) _item = [];
    });
    try {
      final h = await _data.beasiswa(
        q: _q,
        negara: _negara,
        wilayah: _negara.isEmpty ? _wilayah : '',
        kursor: lanjut ? _berikut : null,
      );
      if (!mounted || ke != _urutan) return; // pilihan sudah berganti
      _item = [..._item, ...h.item];
      _berikut = h.berikut;
    } catch (e) {
      if (!mounted || ke != _urutan) return;
      _galat = e is ApiException ? e.message : 'Data gagal dimuat.';
    }
    setState(() => _memuat = false);
  }

  void _pilih({String negara = '', String wilayah = ''}) {
    _negara = negara;
    _wilayah = wilayah;
    _ambil();
  }

  void _ketik(String v) {
    _tunda?.cancel();
    _tunda = Timer(const Duration(milliseconds: 350), () {
      _q = v.trim();
      _ambil();
    });
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      body: CustomScrollView(
        controller: _gulir,
        slivers: [
          SliverToBoxAdapter(
            child: Container(
              decoration: const BoxDecoration(gradient: Gradien.samudra),
              child: Column(
                children: [
                  Padding(
                    padding: EdgeInsets.fromLTRB(
                      16,
                      MediaQuery.paddingOf(context).top + 14,
                      16,
                      0,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _negara.isEmpty
                              ? 'Beasiswa S3 dunia'
                              : 'S3 di $_negara',
                          style: t.headlineSmall?.copyWith(color: Warna.putih),
                        ),
                        Text(
                          'Putar bola dunia, lalu ketuk titiknya.',
                          style: t.bodyMedium?.copyWith(color: Warna.heroTeks),
                        ),
                        const SizedBox(height: 12),
                        TabLingkup(
                          nilai: _negara.isEmpty
                              ? _wilayah
                              : (_negara == 'Indonesia' ? 'dalam' : 'luar'),
                          pilihan: const [
                            (kode: '', label: 'Semua', jumlah: null),
                            (
                              kode: 'dalam',
                              label: 'Dalam negeri',
                              jumlah: null,
                            ),
                            (kode: 'luar', label: 'Luar negeri', jumlah: null),
                          ],
                          onPilih: (k) => _pilih(wilayah: k),
                        ),
                        Muat(
                          ambil: _data.ringkasan,
                          bangun: (r) => BolaDunia(
                            daftar: r.negara,
                            lingkup: LingkupBola.semua,
                            terpilih: _negara.isEmpty ? null : _negara,
                            tinggi: 270,
                            onPilih: (n) => _pilih(negara: n),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const TepiLembar(),
                ],
              ),
            ),
          ),
          SliverPadding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
            sliver: SliverToBoxAdapter(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  KotakCari(
                    petunjuk: 'Nama atau penyelenggara',
                    pengendali: _cari,
                    onUbah: _ketik,
                  ),
                  if (_negara.isNotEmpty)
                    TextButton.icon(
                      onPressed: _pilih,
                      icon: const Icon(Icons.close, size: 18),
                      label: const Text('Tampilkan semua negara'),
                    ),
                ],
              ),
            ),
          ),
          SliverPadding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
            sliver: SliverList.builder(
              itemCount: _item.length + 1,
              itemBuilder: (context, i) {
                if (i < _item.length) {
                  final b = _item[i];
                  return BarisBeasiswa(
                    beasiswa: b,
                    onBuka: () => Navigator.push(
                      context,
                      MaterialPageRoute<void>(
                        builder: (_) => DetailPortal(b.id),
                      ),
                    ),
                  );
                }
                if (_galat != null) {
                  return GalatState(
                    pesan: _galat!,
                    cobaLagi: () => _ambil(lanjut: _item.isNotEmpty),
                  );
                }
                if (_memuat) return MemuatState(baris: _item.isEmpty ? 4 : 1);
                return _item.isEmpty
                    ? const KosongState(
                        ikon: Icons.search_off_rounded,
                        judul: 'Tidak ada yang sesuai',
                        pesan: 'Coba kata kunci lain atau pilih semua negara.',
                      )
                    : const SizedBox.shrink();
              },
            ),
          ),
        ],
      ),
    );
  }
}

class DetailPortal extends StatelessWidget {
  const DetailPortal(this.id, {super.key});

  final String id;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const KepalaHalaman('Detail beasiswa'),
      body: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
        child: Muat(
          ambil: () => Get.find<PortalData>().detail(id),
          baris: 4,
          bangun: (d) {
            final b = d.ringkas;
            final tautan = labelTautan(b.jenisTautan);
            return Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Container(
                  padding: const EdgeInsets.all(18),
                  margin: const EdgeInsets.only(bottom: 14),
                  decoration: hiasKartu(sudut: 20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Row(
                        children: [
                          GambarBeasiswa(b, ukuran: 56),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Text(
                              b.penyelenggara ?? 'Penyelenggara belum tercatat',
                              style: t.bodySmall,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      Text(b.nama, style: t.titleLarge),
                      const SizedBox(height: 8),
                      Text(
                        [
                          ?b.negara,
                          ?b.jenjang,
                          b.tenggat == null
                              ? 'Tenggat belum diumumkan'
                              : 'Tenggat ${formatTanggal(b.tenggat!)}',
                        ].join(', '),
                        style: t.bodyMedium,
                      ),
                      const SizedBox(height: 16),
                      FilledButton.icon(
                        onPressed: () => Get.find<PembukaTautan>().buka(
                          Uri.parse(b.tautanResmi),
                        ),
                        icon: const Icon(Icons.open_in_new, size: 18),
                        label: Text(tautan.tombol),
                      ),
                      if (tautan.catatan != null) ...[
                        const SizedBox(height: 8),
                        Text(tautan.catatan!, style: t.bodySmall),
                      ],
                    ],
                  ),
                ),
                if (d.manfaat != null && (d.rincian?.manfaat.isEmpty ?? true))
                  KartuPortal(
                    judul: 'Manfaat',
                    anak: Text(d.manfaat!, style: t.bodyMedium),
                  ),
                if (d.persyaratan.isNotEmpty)
                  DaftarButir(
                    judul: 'Syarat utama',
                    butir: [
                      for (final p in d.persyaratan)
                        (
                          judul: p.label,
                          isi: p.nilai.isEmpty ? 'Lihat laman resmi' : p.nilai,
                        ),
                    ],
                  ),
                if (d.rincian != null)
                  KartuPortal(
                    judul: 'Dari laman resmi',
                    anak: RincianResmi(d.rincian!),
                  ),
                Text(
                  'Pendaftaran dilakukan di laman penyelenggara.${d.tanggalDiperiksa == null ? '' : ' Terakhir diperiksa ${formatTanggal(d.tanggalDiperiksa!)}.'}',
                  style: t.bodySmall,
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}
