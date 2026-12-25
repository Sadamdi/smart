import 'package:flutter/material.dart';

import 'theme/app_theme.dart';

import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import 'dependensi.dart';
import '../features/admin/presentation/admin_page.dart';
import '../features/admin/presentation/gerbang_dua_langkah.dart';
import '../features/auth/presentation/auth_controller.dart';
import '../features/auth/presentation/auth_pages.dart';
import '../features/beasiswa/presentation/cari_page.dart';
import '../features/beasiswa/presentation/detail_page.dart';
import '../features/beasiswa/presentation/jelajah_page.dart';
import '../features/beasiswa/presentation/persiapan_page.dart';
import '../features/beasiswa/presentation/tersimpan_page.dart';
import '../features/beranda/presentation/beranda_page.dart';
import '../features/chat/presentation/chat_page.dart';
import '../features/chat/presentation/sesi_page.dart';
import '../features/dosen/presentation/beranda_dosen_page.dart';
import '../features/dosen/presentation/profil_dosen_page.dart';
import '../features/instansi/presentation/ajukan_instansi_page.dart';
import '../features/instansi/presentation/akun_instansi_page.dart';
import '../features/instansi/presentation/beranda_instansi_page.dart';
import '../features/instansi/presentation/dosen_instansi_page.dart';
import '../features/instansi/presentation/unggah_dosen_page.dart';
import '../features/pengaturan/presentation/keamanan_page.dart';
import '../features/pengaturan/presentation/model_ai_page.dart';
import '../features/memori/memori_page.dart';
import '../features/dokumen/presentation/dokumen_page.dart';
import '../features/pengaturan/presentation/pengaturan_page.dart';
import '../features/profil/presentation/profil_lanjutan_page.dart';
import '../features/kalender/presentation/kalender_page.dart';
import '../features/notifikasi/presentation/notifikasi_page.dart';
import '../features/profil/presentation/privasi_page.dart';
import '../features/profil/presentation/profil_controller.dart';
import '../features/profil/presentation/profil_page.dart';
import '../features/rekomendasi/presentation/rekomendasi_page.dart';
import 'widgets/item_menu_bawah.dart';
import 'widgets/pita_sinkron.dart';
import '../features/auth/presentation/mulai_page.dart';
import 'widgets/banner_perbarui.dart';
import 'widgets/ilustrasi_gerak.dart';

/// Penyegar router: dipicu setiap status auth berubah agar redirect dievaluasi ulang.
class SegarkanRouter extends ChangeNotifier {
  void ping() => notifyListeners();
}

/// Router mengikuti status masuk: belum masuk selalu ke layar masuk.
GoRouter buatRouter(SegarkanRouter segarkan, {bool mulai = false}) {
  final auth = Get.find<AuthController>();
  // Layar Mulai hanya disodorkan sekali per jalannya aplikasi; setelah itu tujuan tanpa sesi adalah layar masuk.
  var sambut = mulai;
  return GoRouter(
    navigatorKey: Get.find<NavigasiController>().kunci,
    initialLocation: '/',
    refreshListenable: segarkan,
    redirect: (context, state) {
      final status = auth.status;
      final lokasi = state.matchedLocation;
      final halamanAuth = const {
        '/masuk',
        '/daftar',
        '/mulai',
        '/lupa-sandi',
        '/kode',
      }.contains(lokasi);
      if (status == StatusAuth.memeriksa) {
        return lokasi == '/memuat' ? null : '/memuat';
      }
      if (status == StatusAuth.keluar) {
        if (!halamanAuth) return sambut ? '/mulai' : '/masuk';
        sambut = false;
        return null;
      }
      sambut = false;
      if (auth.verifikasiAwal != null) {
        return lokasi == '/verifikasi-email' ? null : '/verifikasi-email';
      }
      if (halamanAuth || lokasi == '/memuat' || lokasi == '/verifikasi-email') {
        return '/';
      }
      // Admin instansi mengelola data dosen; layar mahasiswa tidak dipakai, dan layar instansi hanya untuknya.
      final adminInstansi = auth.pengguna?.adminInstansi == true;
      if (adminInstansi &&
          (lokasi == '/rekomendasi' || lokasi == '/kalender')) {
        return '/';
      }
      if (!adminInstansi &&
          (lokasi == '/instansi/dosen' || lokasi == '/instansi/unggah')) {
        return '/';
      }
      return null;
    },
    routes: [
      GoRoute(
        path: '/memuat',
        builder: (_, _) => const Scaffold(body: MemuatHalaman()),
      ),
      GoRoute(
        path: '/mulai',
        pageBuilder: (_, s) => _pudar(s, const MulaiPage()),
      ),
      GoRoute(
        path: '/masuk',
        pageBuilder: (_, s) => _pudar(s, const LoginPage()),
      ),
      GoRoute(
        path: '/daftar',
        pageBuilder: (_, s) => _pudar(s, const DaftarPage()),
      ),
      GoRoute(
        path: '/lupa-sandi',
        pageBuilder: (_, s) => _pudar(s, const LupaSandiPage()),
      ),
      GoRoute(
        path: '/verifikasi-email',
        pageBuilder: (_, s) => _pudar(s, const VerifikasiAwalPage()),
      ),
      GoRoute(
        path: '/kode',
        pageBuilder: (_, s) => _pudar(s, const KodePage()),
      ),
      GoRoute(
        path: '/cari',
        pageBuilder: (_, s) => _pudar(s, const CariPage(), lama: 320),
      ),
      GoRoute(path: '/privasi', builder: (_, _) => const PrivasiPage()),
      GoRoute(path: '/notifikasi', builder: (_, _) => const NotifikasiPage()),
      GoRoute(path: '/tersimpan', builder: (_, _) => const TersimpanPage()),
      GoRoute(
        path: '/persiapan/:id',
        builder: (_, s) => PersiapanPage(id: s.pathParameters['id']!),
      ),
      GoRoute(path: '/dokumen', builder: (_, _) => const DokumenPage()),
      GoRoute(path: '/memori', builder: (_, _) => const MemoriPage()),
      GoRoute(path: '/chat/sesi', builder: (_, _) => const SesiPage()),
      GoRoute(
        path: '/profil-lanjutan',
        builder: (_, _) => const ProfilLanjutanPage(),
      ),
      GoRoute(path: '/pengaturan', builder: (_, _) => const PengaturanPage()),
      GoRoute(
        path: '/pengaturan/keamanan',
        builder: (_, _) => const KeamananPage(),
      ),
      GoRoute(
        path: '/pengaturan/model-ai',
        builder: (_, _) => const ModelAiPage(),
      ),
      GoRoute(
        path: '/instansi/dosen',
        builder: (_, _) => const DosenInstansiPage(),
      ),
      GoRoute(
        path: '/instansi/unggah',
        builder: (_, _) => const UnggahDosenPage(),
      ),
      GoRoute(
        path: '/instansi/ajukan',
        builder: (_, _) => const AjukanInstansiPage(),
      ),
      GoRoute(
        path: '/admin',
        builder: (_, _) => const GerbangDuaLangkah(anak: AdminPage()),
      ),
      GoRoute(
        path: '/beasiswa/:id',
        builder: (_, s) => DetailPage(id: s.pathParameters['id']!),
      ),
      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => _Cangkang(shell: shell),
        branches: [
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/',
                builder: (_, _) => const _MenurutPeran(
                  dosen: BerandaDosenPage(),
                  instansi: BerandaInstansiPage(),
                  lainnya: BerandaPage(),
                ),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/rekomendasi',
                builder: (_, _) => const RekomendasiPage(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(path: '/jelajah', builder: (_, _) => const JelajahPage()),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/kalender',
                builder: (_, _) => const KalenderPage(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(path: '/chat', builder: (_, _) => const ChatPage()),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: '/profil',
                builder: (_, _) => const _MenurutPeran(
                  dosen: ProfilDosenPage(),
                  instansi: AkunInstansiPage(),
                  lainnya: ProfilPage(),
                ),
              ),
            ],
          ),
        ],
      ),
    ],
  );
}

const _menu = [
  (Icons.home_outlined, Icons.home_rounded, 'Beranda'),
  (Icons.star_border_rounded, Icons.star_rounded, 'Rekomendasi'),
  (Icons.search_rounded, Icons.search_rounded, 'Jelajah'),
  (Icons.calendar_today_outlined, Icons.calendar_today, 'Kalender'),
  (Icons.chat_bubble_outline_rounded, Icons.chat_bubble_rounded, 'Asisten'),
];

/// Memilih layar menurut peran akun yang sedang masuk.
class _MenurutPeran extends StatelessWidget {
  const _MenurutPeran({
    required this.dosen,
    required this.instansi,
    required this.lainnya,
  });

  final Widget dosen;
  final Widget instansi;
  final Widget lainnya;

  @override
  Widget build(BuildContext context) => Obx(() {
    final p = Get.find<AuthController>().pengguna;
    // Sesaat setelah keluar belum ada peran. Memasang layar mahasiswa di sini akan meminta data tanpa sesi,
    // dan galatnya masih terlihat oleh akun berikutnya.
    if (p == null) return const Scaffold(body: SizedBox.shrink());
    if (p.dosen) return dosen;
    if (p.adminInstansi) return instansi;
    return lainnya;
  });
}

/// Indeks cabang yang tampil di menu bawah. Dosen memakai semua tab; rekomendasinya disusun dari profil akademik.
/// Admin instansi hanya memakai Beranda (panel instansi), Jelajah, dan Asisten.
List<int> menuUntuk({bool dosen = false, bool instansi = false}) => [
  for (var i = 0; i < _menu.length; i++)
    if (!(instansi && (i == 1 || i == 3))) i,
];

class _Cangkang extends StatelessWidget {
  const _Cangkang({required this.shell});

  final StatefulNavigationShell shell;

  @override
  Widget build(BuildContext context) {
    // Back di tab selain Beranda kembali ke Beranda dulu; aplikasi baru tertutup dari Beranda.
    return PopScope(
      canPop: shell.currentIndex == 0,
      onPopInvokedWithResult: (didPop, _) {
        // Formulir profil yang terbuka menangani Back sendiri.
        if (didPop || Get.find<ProfilController>().sedangDiubah.value) {
          return;
        }
        shell.goBranch(0);
      },
      child: Scaffold(
        // Spanduk melayang di atas isi (tanpa menggeser tata letak) dan tidak menahan sentuhan saat kosong.
        body: Stack(
          children: [
            shell,
            const Positioned(
              left: 0,
              right: 0,
              top: 0,
              child: SafeArea(bottom: false, child: BannerPerbarui()),
            ),
          ],
        ),
        bottomNavigationBar: Column(
          mainAxisSize: MainAxisSize.min,
          children: [const PitaSinkron(), _menuBawah(context, shell)],
        ),
      ),
    );
  }
}

Widget _menuBawah(
  BuildContext context,
  StatefulNavigationShell shell,
) => DecoratedBox(
  decoration: BoxDecoration(
    color: Warna.kartu,
    borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
    boxShadow: [
      BoxShadow(
        color: Colors.black.withValues(alpha: Warna.gelap ? 0.4 : 0.08),
        blurRadius: 20,
        offset: const Offset(0, -4),
      ),
    ],
  ),
  child: ClipRRect(
    borderRadius: const BorderRadius.vertical(top: Radius.circular(28)),
    child: MediaQuery.withClampedTextScaling(
      maxScaleFactor: 1.0,
      child: Obx(() {
        final p = Get.find<AuthController>().pengguna;
        final tampil = menuUntuk(
          dosen: p?.dosen == true,
          instansi: p?.adminInstansi == true,
        );
        final posisi = tampil.indexOf(shell.currentIndex);
        return NavigationBar(
          // Cabang di luar menu (Profil) menandai butir terakhir, seperti sebelumnya.
          selectedIndex: posisi < 0
              ? shell.currentIndex.clamp(0, tampil.length - 1)
              : posisi,
          onDestinationSelected: (_) {},
          destinations: [
            for (final i in tampil)
              ItemMenuBawah(
                ikon: _menu[i].$1,
                ikonAktif: _menu[i].$2,
                label: _menu[i].$3,
                aktif: shell.currentIndex == i,
                onTap: () {
                  // Pemberitahuan milik tab lama tidak ikut menutupi tab baru.
                  ScaffoldMessenger.of(context).hideCurrentSnackBar();
                  shell.goBranch(i, initialLocation: i == shell.currentIndex);
                },
              ),
          ],
        );
      }),
    ),
  ),
);

/// Antarhalaman masuk hanya memudar, sehingga kepala yang sama tampak diam.
Page<void> _pudar(GoRouterState s, Widget anak, {int lama = 220}) =>
    CustomTransitionPage<void>(
      key: s.pageKey,
      child: anak,
      transitionDuration: Duration(milliseconds: lama),
      reverseTransitionDuration: const Duration(milliseconds: 220),
      transitionsBuilder: (_, a, _, child) =>
          FadeTransition(opacity: a, child: child),
    );
