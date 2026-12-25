import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../core/tema_controller.dart';
import '../core/theme/app_theme.dart';
import '../core/widgets/item_menu_bawah.dart';
import '../core/widgets/layar_pembuka.dart';
import 'portal_beasiswa.dart';
import 'portal_halaman.dart';

const merekPortal = 'SMART Doktoral';
const namaPortal = 'Bidang Studi Lanjut (Doctoral)';

class PortalApp extends StatelessWidget {
  const PortalApp({super.key, this.googleFonts = true, this.pembuka = true});

  final bool googleFonts, pembuka;

  @override
  Widget build(BuildContext context) {
    final tema = Get.find<TemaController>();
    return Obx(
      () => MaterialApp(
        title: merekPortal,
        debugShowCheckedModeBanner: false,
        theme: buatTema(googleFonts: googleFonts),
        darkTheme: buatTema(googleFonts: googleFonts, w: Palet.gelap),
        themeMode: tema.mode.value,
        builder: (context, anak) {
          final gelap = Theme.of(context).brightness == Brightness.dark;
          Warna.pakai(gelap ? Palet.gelap : Palet.terang);
          return LayarPembuka(
            aktif: pembuka,
            child: KeyedSubtree(key: ValueKey(gelap), child: anak!),
          );
        },
        home: const KerangkaPortal(),
      ),
    );
  }
}

/// Lima halaman utama di menu bawah. Pemetaan dan Kemitraan dibuka dari Beranda.
class KerangkaPortal extends StatefulWidget {
  const KerangkaPortal({super.key});

  @override
  State<KerangkaPortal> createState() => _KerangkaPortalState();
}

class _KerangkaPortalState extends State<KerangkaPortal> {
  static const _menu = [
    (Icons.home_outlined, Icons.home_rounded, 'Beranda'),
    (Icons.school_outlined, Icons.school_rounded, 'Beasiswa'),
    (Icons.event_outlined, Icons.event_rounded, 'Kegiatan'),
    (Icons.menu_book_outlined, Icons.menu_book_rounded, 'Panduan'),
    (Icons.bar_chart_outlined, Icons.bar_chart_rounded, 'Dashboard'),
  ];
  final _dibuka = <int>{0};
  int _i = 0, _kunjungan = 0;

  void _pilih(int i) => setState(() {
    // Dashboard dibangun ulang tiap dibuka supaya mengikuti laporan yang baru masuk.
    if (i == 4 && i != _i) _kunjungan++;
    _i = i;
    _dibuka.add(i);
  });

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: _i == 0,
    onPopInvokedWithResult: (keluar, _) {
      if (!keluar) _pilih(0);
    },
    child: Scaffold(
      body: IndexedStack(
        index: _i,
        children: [
          for (final (i, h) in [
            BerandaPortal(onPindah: _pilih),
            const BeasiswaPortal(),
            const KegiatanPortal(),
            const PanduanPortal(),
            StatistikPortal(key: ValueKey(_kunjungan)),
          ].indexed)
            _dibuka.contains(i) ? h : const SizedBox.shrink(),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _i,
        destinations: [
          for (final (i, m) in _menu.indexed)
            ItemMenuBawah(
              ikon: m.$1,
              ikonAktif: m.$2,
              label: m.$3,
              aktif: i == _i,
              onTap: () => _pilih(i),
            ),
        ],
      ),
    ),
  );
}
