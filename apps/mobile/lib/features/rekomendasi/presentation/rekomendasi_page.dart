import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/preferensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/cincin_skor.dart';
import '../../../core/widgets/kartu_beasiswa.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tab_segmen.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../beasiswa/presentation/tersimpan_controller.dart';
import '../../beasiswa/presentation/simpan_aksi.dart';
import '../domain/rekomendasi.dart';
import 'panduan_kartu.dart';
import 'rekomendasi_controller.dart';
import 'tumpukan_kartu.dart';

class RekomendasiPage extends StatefulWidget {
  const RekomendasiPage({super.key});

  @override
  State<RekomendasiPage> createState() => _RekomendasiPageState();
}

class _RekomendasiPageState extends State<RekomendasiPage> {
  final _c = Get.find<RekomendasiController>();
  final _tersimpan = Get.find<TersimpanController>();
  final _pref = Get.find<PreferensiLokal>();
  var _panduanTerbuka = false;

  @override
  void initState() {
    super.initState();
    _c.pastikan();
    _tersimpan.idTersimpan.pastikan();
  }

  /// Panduan muncul sekali, saat tumpukan kartu pertama kali benar-benar terlihat.
  void _tawarkanPanduan(bool perlu) {
    if (!perlu || _panduanTerbuka) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted ||
          _panduanTerbuka ||
          !TickerMode.valuesOf(context).enabled) {
        return;
      }
      if (ModalRoute.of(context)?.isCurrent != true) return;
      _bukaPanduan();
    });
  }

  Future<void> _bukaPanduan() async {
    _panduanTerbuka = true;
    await tampilkanPanduanKartu(context);
    _panduanTerbuka = false;
    await _pref.selesaikanPanduanKartu();
  }

  String _singkat(Kategori k) => switch (k) {
    Kategori.memenuhi => 'Memenuhi',
    Kategori.hampirMemenuhi => 'Hampir',
    Kategori.belumMemenuhi => 'Belum',
  };

  Future<void> _hitungUlang() async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      await _c.hitungUlang();
      pesan.showSnackBar(
        const SnackBar(content: Text('Rekomendasi dihitung ulang.')),
      );
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
  }

  Future<bool> _coba(Future<void> Function() aksi) async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      await aksi();
      return true;
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
      return false;
    }
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final kategori = _c.kategori.value;
    final nilai = _c.daftarUntuk(kategori).state.value;
    final ringkasan = _c.ringkasan.value;
    final tersimpan = _tersimpan.ids;
    final menghitung = _c.menghitung.value;
    final tampilan = _pref.tampilan.value;
    _tawarkanPanduan(
      _pref.siap.value &&
          !_pref.panduanKartuSelesai.value &&
          tampilan == 'kartu' &&
          (nilai.value ?? const []).isNotEmpty,
    );

    String hitung(Kategori? k, String label) {
      if (ringkasan == null) return label;
      final n = switch (k) {
        null =>
          ringkasan.memenuhi +
              ringkasan.hampirMemenuhi +
              ringkasan.belumMemenuhi,
        Kategori.memenuhi => ringkasan.memenuhi,
        Kategori.hampirMemenuhi => ringkasan.hampirMemenuhi,
        Kategori.belumMemenuhi => ringkasan.belumMemenuhi,
      };
      return '$label ($n)';
    }

    return Scaffold(
      appBar: const SmartAppBar(judul: 'Untukmu'),
      body: RefreshIndicator(
        onRefresh: () async {
          await _c.muatSemua();
        },
        child: ListView(
          padding: const EdgeInsets.fromLTRB(16, 8, 16, 24),
          children: [
            TabSegmen<String>(
              label: 'Tampilan rekomendasi',
              nilai: tampilan,
              pilihan: const [
                PilihanSegmen('kartu', 'Kartu', ikon: Icons.style_outlined),
                PilihanSegmen(
                  'daftar',
                  'Daftar',
                  ikon: Icons.view_agenda_outlined,
                ),
              ],
              onPilih: _pref.aturTampilan,
            ),
            const SizedBox(height: 8),
            Text(
              tampilan == 'kartu'
                  ? 'Satu per satu: geser kanan untuk menyimpan, kiri untuk melewati.'
                  : 'Semua sekaligus, urut dari yang paling sesuai profilmu.',
              style: t.bodySmall,
            ),
            const SizedBox(height: 14),
            TabWilayah(nilai: _c.wilayah.value, onPilih: _c.pilihWilayah),
            const SizedBox(height: 12),
            TabSegmen<String>(
              label: 'Urutkan rekomendasi',
              nilai: _c.urut.value,
              pilihan: const [
                PilihanSegmen('kecocokan', 'Paling sesuai'),
                PilihanSegmen('tenggat', 'Sesuai, tenggat terdekat'),
              ],
              onPilih: _c.pilihUrut,
            ),
            const SizedBox(height: 12),
            SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: Row(
                children: [
                  ChipFilter(
                    label: hitung(null, 'Semua'),
                    terpilih: kategori == null,
                    onTap: () => _c.pilih(null),
                  ),
                  for (final k in Kategori.values) ...[
                    const SizedBox(width: 8),
                    ChipFilter(
                      label: hitung(k, _singkat(k)),
                      terpilih: kategori == k,
                      onTap: () => _c.pilih(k),
                    ),
                  ],
                  const SizedBox(width: 8),
                  Semantics(
                    button: true,
                    label: 'Hitung ulang',
                    child: InkWell(
                      borderRadius: BorderRadius.circular(17),
                      onTap: menghitung ? null : _hitungUlang,
                      child: Container(
                        height: 34,
                        padding: const EdgeInsets.symmetric(horizontal: 12),
                        alignment: Alignment.center,
                        child: menghitung
                            ? const SizedBox(
                                height: 16,
                                width: 16,
                                child: CircularProgressIndicator(
                                  strokeWidth: 2,
                                ),
                              )
                            : Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Icon(
                                    Icons.refresh,
                                    size: 16,
                                    color: Warna.primary,
                                  ),
                                  const SizedBox(width: 4),
                                  Text(
                                    'Hitung ulang',
                                    style: t.labelLarge?.copyWith(
                                      fontSize: 13,
                                      color: Warna.primary,
                                    ),
                                  ),
                                ],
                              ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            nilai.when(
              loading: () => const Padding(
                padding: EdgeInsets.only(top: 60),
                child: MemuatState(jam: true),
              ),
              error: (e, _) => Padding(
                padding: const EdgeInsets.only(top: 40),
                child: GalatState(
                  pesan: pesanGalat(e),
                  cobaLagi: _c.daftarUntuk(kategori).muat,
                ),
              ),
              data: (daftar) {
                if (daftar.isEmpty) {
                  return Padding(
                    padding: const EdgeInsets.only(top: 40),
                    child: KosongState(
                      ikon: Icons.person_search_outlined,
                      judul: 'Belum ada rekomendasi',
                      pesan: Get.find<AuthController>().pengguna?.dosen == true
                          ? 'Lengkapi profil akademik (pendidikan terakhir, jenjang target, bidang ilmu) agar Mesin Rekomendasi dapat bekerja, lalu hitung ulang.'
                          : 'Lengkapi profil akademik (kampus, jenjang, semester, IPK) agar Mesin Rekomendasi dapat bekerja, lalu hitung ulang.',
                      aksi: () => context.go('/profil'),
                      labelAksi: 'Lengkapi profil',
                    ),
                  );
                }
                if (tampilan == 'kartu') {
                  return TumpukanKartu(
                    key: ValueKey('${_c.wilayah.value}-${kategori?.kode}'),
                    daftar: daftar,
                    tersimpan: {...tersimpan},
                    onSimpan: (id) => _coba(() => _tersimpan.simpan(id)),
                    onLewati: (id) => _coba(() => _c.lewati(id)),
                    onBuka: (id) => context.push('/beasiswa/$id'),
                    onUrungkan: (id, {required simpan}) => _coba(
                      () =>
                          simpan ? _tersimpan.hapus(id) : _c.urungkanLewati(id),
                    ),
                    onUlang: () => _coba(_c.batalLewati),
                    onPanduan: _bukaPanduan,
                  );
                }
                return Column(
                  children: [
                    for (final r in daftar) ...[
                      KartuBeasiswa(
                        key: ValueKey('${r.beasiswa.id}-${r.kategori.kode}'),
                        beasiswa: r.beasiswa,
                        kategori: r.kategori,
                        kelayakan: r.kelayakan,
                        alasan: r.alasan,
                        catatan: r.catatanKekurangan,
                        tersimpan: tersimpan.contains(r.beasiswa.id),
                        onSimpan: () => ubahSimpan(
                          context,
                          r.beasiswa.id,
                          tersimpan: tersimpan.contains(r.beasiswa.id),
                        ),
                        onBuka: () =>
                            context.push('/beasiswa/${r.beasiswa.id}'),
                      ),
                      const SizedBox(height: 12),
                    ],
                  ],
                );
              },
            ),
          ],
        ),
      ),
    );
  }
}
