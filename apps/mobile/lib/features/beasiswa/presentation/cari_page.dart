import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/preferensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/bendera.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../data/beasiswa_repository.dart';
import '../domain/beasiswa.dart';
import 'jelajah_controller.dart';
import 'simpan_aksi.dart';
import 'tersimpan_controller.dart';

/// Kotak cari yang sama di Beranda dan halaman Cari: saat ditekan ia bergerak ke atas, bukan berpindah tiba-tiba.
class HeroKotakCari extends StatelessWidget {
  const HeroKotakCari({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) => Hero(
    tag: 'kotak-cari',
    // Selama terbang dipakai tiruan tanpa isian agar fokus dan papan ketik tidak terganggu.
    flightShuttleBuilder: (_, _, _, _, _) => const Material(
      type: MaterialType.transparency,
      child: IgnorePointer(
        child: KotakCari(petunjuk: 'Cari nama, kampus, atau negara'),
      ),
    ),
    child: Material(type: MaterialType.transparency, child: child),
  );
}

class CariPage extends StatefulWidget {
  const CariPage({super.key});

  @override
  State<CariPage> createState() => _CariPageState();
}

class _CariPageState extends State<CariPage> {
  final _repo = Get.find<BeasiswaRepository>();
  final _pref = Get.find<PreferensiLokal>();
  final _simpan = Get.find<TersimpanController>();
  final _isi = TextEditingController();
  final _fokus = FocusNode();
  Timer? _tunda;
  Animation<double>? _masuk;

  List<NegaraTujuan> _negara = const [];
  List<BeasiswaRingkas> _hasil = const [];
  String? _jenjang;
  String? _kursor;
  String? _galat;
  bool _memuat = false;
  int _generasi = 0;

  static const _jenjangPilihan = ['S1', 'S2', 'S3', 'D3', 'D4'];

  String get _q => _isi.text.trim();
  bool get _mencari => _q.length >= 2 || _jenjang != null;

  @override
  void initState() {
    super.initState();
    _simpan.idTersimpan.pastikan();
    _repo.negara().then((n) {
      if (mounted) setState(() => _negara = n);
    }, onError: (_) {});
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_masuk != null) return;
    // Papan ketik muncul sesudah kotak sampai di tempatnya, supaya geraknya tidak tersendat.
    final a = _masuk = ModalRoute.of(context)?.animation;
    if (a == null || a.isCompleted) {
      _fokuskan();
    } else {
      a.addStatusListener(_selesaiMasuk);
    }
  }

  void _selesaiMasuk(AnimationStatus s) {
    if (s != AnimationStatus.completed) return;
    _masuk?.removeStatusListener(_selesaiMasuk);
    _fokuskan();
  }

  void _fokuskan() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (mounted) _fokus.requestFocus();
  });

  @override
  void dispose() {
    _masuk?.removeStatusListener(_selesaiMasuk);
    _tunda?.cancel();
    _isi.dispose();
    _fokus.dispose();
    super.dispose();
  }

  void _ubah(String _) {
    _tunda?.cancel();
    setState(() {});
    _tunda = Timer(const Duration(milliseconds: 350), _muat);
  }

  Future<void> _muat({bool lagi = false}) async {
    final g = ++_generasi;
    if (!_mencari) {
      setState(() {
        _hasil = const [];
        _kursor = null;
        _galat = null;
        _memuat = false;
      });
      return;
    }
    setState(() {
      _memuat = true;
      _galat = null;
    });
    try {
      final h = await _repo.daftar(
        q: _q.length >= 2 ? _q : null,
        jenjang: _jenjang,
        kursor: lagi ? _kursor : null,
      );
      if (!mounted || g != _generasi) return;
      setState(() {
        _hasil = lagi ? [..._hasil, ...h.items] : h.items;
        _kursor = h.kursorBerikut;
        _memuat = false;
      });
    } catch (e) {
      if (!mounted || g != _generasi) return;
      setState(() {
        _galat = pesanGalat(e);
        _memuat = false;
      });
    }
  }

  void _pakai(String kata) {
    _isi.text = kata;
    _isi.selection = TextSelection.collapsed(offset: kata.length);
    _muat();
  }

  void _bukaNegara(NegaraTujuan n) {
    _pref.catatCari(n.nama);
    final c = Get.find<JelajahController>();
    n.luarNegeri ? c.bukaNegara(n.nama) : c.bukaDalam();
    context.go('/jelajah');
  }

  void _pilihJenjang(String? j) {
    setState(() => _jenjang = j);
    _muat();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 12, 16, 8),
              child: Row(
                children: [
                  TombolBulat.kembali(context),
                  const SizedBox(width: 10),
                  Expanded(
                    child: HeroKotakCari(
                      child: KotakCari(
                        petunjuk: 'Nama, kampus, atau negara',
                        pengendali: _isi,
                        fokus: _fokus,
                        onUbah: _ubah,
                        onKirim: (v) {
                          _pref.catatCari(v);
                          _tunda?.cancel();
                          _muat();
                        },
                        onHapus: _isi.text.isEmpty
                            ? null
                            : () {
                                _isi.clear();
                                _fokus.requestFocus();
                                _muat();
                              },
                      ),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: AnimatedSwitcher(
                duration: MediaQuery.of(context).disableAnimations
                    ? Duration.zero
                    : const Duration(milliseconds: 180),
                child: _mencari
                    ? _daftarHasil(context)
                    : Obx(() => _awal(context)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _judul(BuildContext context, String teks) => Padding(
    padding: const EdgeInsets.only(top: 18, bottom: 10),
    child: Text(teks, style: Theme.of(context).textTheme.titleMedium),
  );

  Widget _barisJenjang() => Wrap(
    spacing: 8,
    runSpacing: 8,
    children: [
      for (final j in _jenjangPilihan)
        ChipFilter(
          label: j,
          terpilih: _jenjang == j,
          onTap: () => _pilihJenjang(_jenjang == j ? null : j),
        ),
    ],
  );

  Widget _awal(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final lama = _pref.cariTerakhir.toList();
    return ListView(
      key: const ValueKey('awal'),
      padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
      children: [
        if (lama.isNotEmpty) ...[
          _judul(context, 'Terakhir dicari'),
          for (final k in lama)
            ListTile(
              contentPadding: EdgeInsets.zero,
              dense: true,
              leading: Icon(Icons.history_rounded, color: Warna.muted),
              title: Text(k, style: t.bodyMedium),
              trailing: IconButton(
                tooltip: 'Hapus $k dari riwayat',
                onPressed: () => _pref.hapusCari(k),
                icon: const Icon(Icons.close_rounded, size: 18),
              ),
              onTap: () => _pakai(k),
            ),
        ],
        if (_negara.any((n) => n.luarNegeri)) ...[
          _judul(context, 'Negara tujuan'),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final n in _negara.where((n) => n.luarNegeri).take(8))
                ActionChip(
                  avatar: Bendera(n.nama, lebar: 22),
                  label: Text(n.nama),
                  onPressed: () => _bukaNegara(n),
                ),
            ],
          ),
        ],
        _judul(context, 'Jenjang'),
        _barisJenjang(),
      ],
    );
  }

  Widget _daftarHasil(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final kata = _q.toLowerCase();
    final negara = _q.length < 2
        ? const <NegaraTujuan>[]
        : [
            for (final n in _negara)
              if (n.nama.toLowerCase().contains(kata)) n,
          ].take(2);
    return ListView(
      key: const ValueKey('hasil'),
      padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
      children: [
        _barisJenjang(),
        const SizedBox(height: 14),
        for (final n in negara)
          BarisKartu(
            depan: Bendera(n.nama, lebar: 40),
            judul: 'Semua beasiswa di ${n.nama}',
            keterangan: '${n.jumlah} beasiswa',
            onTap: () => _bukaNegara(n),
          ),
        if (_galat != null)
          GalatState(pesan: _galat!, cobaLagi: _muat)
        else if (_memuat && _hasil.isEmpty)
          const Padding(padding: EdgeInsets.only(top: 60), child: MemuatState())
        else if (_hasil.isEmpty)
          Padding(
            padding: const EdgeInsets.only(top: 30),
            child: KosongState(
              ikon: Icons.search_off,
              judul: 'Tidak ada hasil',
              pesan: 'Coba kata yang lebih pendek, nama negara, atau hapus pilihan jenjang.',
              aksi: _jenjang == null ? null : () => _pilihJenjang(null),
              labelAksi: 'Hapus pilihan jenjang',
            ),
          )
        else ...[
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: Text(
              _q.length < 2 ? 'Beasiswa jenjang $_jenjang' : 'Paling mendekati',
              style: t.titleMedium,
            ),
          ),
          Obx(() {
            final ids = _simpan.ids;
            return Column(
              children: [
                for (final b in _hasil)
                  BarisBeasiswa(
                    key: ValueKey(b.id),
                    beasiswa: b,
                    tersimpan: ids.contains(b.id),
                    onSimpan: () => ubahSimpan(
                      context,
                      b.id,
                      tersimpan: ids.contains(b.id),
                    ),
                    onBuka: () {
                      if (_q.isNotEmpty) _pref.catatCari(_q);
                      context.push('/beasiswa/${b.id}');
                    },
                  ),
              ],
            );
          }),
          if (_kursor != null)
            OutlinedButton(
              onPressed: _memuat ? null : () => _muat(lagi: true),
              child: Text(_memuat ? 'Memuat' : 'Muat beasiswa lainnya'),
            ),
        ],
      ],
    );
  }
}
