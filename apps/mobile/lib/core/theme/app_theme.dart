import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import 'token_warna.g.dart';

export 'token_warna.g.dart' show TokenTerang;

/// Satu set warna lengkap untuk satu mode tampilan.
class Palet {
  const Palet({
    required this.primary,
    required this.primarySoft,
    required this.navy,
    required this.ink,
    required this.muted,
    required this.surface,
    required this.kartu,
    required this.container1,
    required this.container2,
    required this.container3,
    required this.container4,
    required this.error,
    required this.errorSoft,
    required this.outline,
    required this.sukses,
    required this.suksesSoft,
    required this.isian,
    required this.brightness,
  });

  final Color primary,
      primarySoft,
      navy,
      ink,
      muted,
      surface,
      kartu,
      container1,
      container2,
      container3,
      container4,
      error,
      errorSoft,
      outline,
      sukses,
      suksesSoft,
      isian;
  final Brightness brightness;

  /// Nilai diambil dari token tunggal (design/token/smart-token.json), sama dengan web.
  static const terang = Palet(
    primary: TokenTerang.primaryTunggal,
    primarySoft: TokenTerang.primarySoft,
    navy: TokenTerang.navy,
    ink: TokenTerang.ink,
    muted: TokenTerang.muted,
    surface: TokenTerang.surface,
    kartu: TokenTerang.card,
    container1: TokenTerang.c1,
    container2: TokenTerang.c2,
    container3: TokenTerang.c3,
    container4: TokenTerang.c4,
    error: TokenTerang.error,
    errorSoft: TokenTerang.errorSoft,
    outline: TokenTerang.outline,
    sukses: TokenTerang.ok,
    suksesSoft: TokenTerang.okSoft,
    isian: TokenTerang.fill,
    brightness: Brightness.light,
  );

  /// Laut malam: latar navy keunguan, kartu sedikit lebih terang, teks putih keunguan.
  static const gelap = Palet(
    primary: TokenGelap.primaryTunggal,
    primarySoft: TokenGelap.primarySoft,
    navy: TokenGelap.navy,
    ink: TokenGelap.ink,
    muted: TokenGelap.muted,
    surface: TokenGelap.surface,
    kartu: TokenGelap.card,
    container1: TokenGelap.c1,
    container2: TokenGelap.c2,
    container3: TokenGelap.c3,
    container4: TokenGelap.c4,
    error: TokenGelap.error,
    errorSoft: TokenGelap.errorSoft,
    outline: TokenGelap.outline,
    sukses: TokenGelap.ok,
    suksesSoft: TokenGelap.okSoft,
    isian: TokenGelap.fill,
    brightness: Brightness.dark,
  );
}

/// Akses warna dari mana saja. Mengikuti mode aktif; [pakai] dipanggil sekali oleh aplikasi sebelum
/// menggambar, dan seluruh tampilan dibangun ulang ketika mode berganti.
class Warna {
  Warna._();

  static Palet _p = Palet.terang;
  static void pakai(Palet p) => _p = p;
  static bool get gelap => _p.brightness == Brightness.dark;

  /// Navy untuk latar di belakang pemandangan senja, dan teks lembut di atasnya.
  static Color get hero => gelap ? TokenGelap.heroDatar : TokenTerang.heroDatar;
  static const heroTeks = TokenTerang.onHeroMuted;

  static const emas = TokenTerang.emas;

  /// Kuning cahaya ekor Nyala: tombol utama, pilihan aktif, dan tenggat. Teks di atasnya [diAksi].
  static const aksi = TokenTerang.emas;
  static const diAksi = TokenTerang.onAksi;

  /// Penanda beasiswa tersimpan. Kuning kurang terbaca di atas kartu putih.
  static Color get tandaSimpan => gelap ? aksi : isian;

  /// Tenggat di atas gradien gelap.
  static const tenggat = TokenTerang.tenggat;

  /// Latar tombol hapus dan tindakan berbahaya, teks putih di atasnya.
  static Color get bahaya =>
      gelap ? TokenGelap.dangerFill : TokenTerang.dangerFill;

  /// Bola dunia di Jelajah: laut dan negara yang belum punya beasiswa.
  static Color get laut => gelap ? TokenGelap.laut : TokenTerang.laut;
  static Color get darat => gelap ? TokenGelap.darat : TokenTerang.darat;

  /// Teks, tautan, dan ikon aksen. Untuk latar berteks putih pakai [isian].
  static Color get primary => _p.primary;
  static Color get isian => _p.isian;
  static Color get primarySoft => _p.primarySoft;
  static Color get navy => _p.navy;
  static Color get ink => _p.ink;
  static Color get muted => _p.muted;
  static Color get surface => _p.surface;
  static Color get kartu => _p.kartu;
  static Color get container1 => _p.container1;
  static Color get container2 => _p.container2;
  static Color get container3 => _p.container3;
  static Color get container4 => _p.container4;
  static Color get error => _p.error;
  static Color get errorSoft => _p.errorSoft;
  static Color get outline => _p.outline;
  static Color get sukses => _p.sukses;
  static Color get suksesSoft => _p.suksesSoft;

  /// Putih murni untuk teks dan ikon di atas warna utama; untuk latar kartu pakai [kartu].
  static const putih = Color(0xFFFFFFFF);
}

/// Gradien Laut Senja (design/revamp/warna.py). Dipakai pada gambar, kartu sorotan, dan pilihan aktif; permukaan
/// bacaan tetap datar.
class Gradien {
  Gradien._();

  /// Langit dari atas ke [cakrawala] (0 sampai 1); di situlah pink muncul, tepat di atas permukaan air.
  static LinearGradient langit(double cakrawala) => LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: const [
      TokenTerang.langitA,
      TokenTerang.langitB,
      TokenTerang.langitC,
      TokenTerang.langitD,
      TokenTerang.langitB,
    ],
    stops: [0, cakrawala * 0.38, cakrawala * 0.78, cakrawala, 1],
  );

  static const _miring = (
    begin: Alignment(-1, -0.7),
    end: Alignment(1, 0.7),
    stops: [0.0, 0.6, 1.0],
  );
  static final malam = LinearGradient(
    begin: _miring.begin,
    end: _miring.end,
    stops: _miring.stops,
    colors: const [TokenTerang.malamA, TokenTerang.malamB, TokenTerang.malamC],
  );
  static final senja = LinearGradient(
    begin: _miring.begin,
    end: _miring.end,
    stops: _miring.stops,
    colors: const [TokenTerang.senjaA, TokenTerang.senjaB, TokenTerang.senjaC],
  );
  static final fajar = LinearGradient(
    begin: _miring.begin,
    end: _miring.end,
    stops: _miring.stops,
    colors: const [TokenTerang.fajarA, TokenTerang.fajarB, TokenTerang.fajarC],
  );

  /// Bergiliran untuk kartu berurutan.
  static LinearGradient kartu(int i) => [malam, senja, fajar][i % 3];

  /// Bola dunia dan kepala Jelajah.
  static const samudra = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [TokenTerang.langitA, TokenTerang.langitB, TokenTerang.langitC],
    stops: [0, 0.45, 1],
  );

  /// Pilihan terpilih dan gelembung pengguna, teks putih di atasnya.
  static LinearGradient get pilihan => LinearGradient(
    colors: Warna.gelap
        ? const [TokenGelap.gradasiA, TokenGelap.gradasiB]
        : const [TokenTerang.gradasiA, TokenTerang.gradasiB],
  );

  static const aksi = LinearGradient(
    begin: Alignment.topCenter,
    end: Alignment.bottomCenter,
    colors: [TokenTerang.aksiA, TokenTerang.aksiB],
  );
}

/// Kilau tipis dari atas di latar tombol, apa pun warnanya.
Widget _kilau(BuildContext _, Set<WidgetState> s, Widget? anak) =>
    s.contains(WidgetState.disabled)
    ? anak ?? const SizedBox.shrink()
    : DecoratedBox(
        decoration: const ShapeDecoration(
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.all(Radius.circular(Jari.kontrol)),
          ),
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: [Color(0x3DFFFFFF), Color(0x00FFFFFF)],
          ),
        ),
        child: anak,
      );

class Jari {
  Jari._();

  static const double kontrol = 14;
  static const double kartuDalam = 12;
  static const double kartu = 18;
  static const double bulat = 9999;
}

/// Bayangan tipis kartu putih: 0 1px 2px rgba(0,0,0,0.05).
List<BoxShadow> get bayanganKartu => Warna.gelap
    ? const []
    : const [
        BoxShadow(
          color: Color(0x1214206A),
          offset: Offset(0, 1),
          blurRadius: 2,
        ),
      ];

/// [googleFonts] dimatikan pada uji agar tidak mengunduh huruf.
ThemeData buatTema({bool googleFonts = true, Palet w = Palet.terang}) {
  final skema = ColorScheme(
    brightness: w.brightness,
    primary: w.primary,
    onPrimary: w.brightness == Brightness.dark
        ? TokenGelap.langitB
        : Warna.putih,
    primaryContainer: w.container4,
    onPrimaryContainer: w.navy,
    secondary: w.primarySoft,
    onSecondary: w.navy,
    secondaryContainer: w.container2,
    onSecondaryContainer: w.navy,
    tertiary: w.muted,
    onTertiary: Warna.putih,
    error: w.error,
    onError: w.brightness == Brightness.dark ? TokenGelap.langitB : Warna.putih,
    errorContainer: w.errorSoft,
    onErrorContainer: w.error,
    surface: w.surface,
    onSurface: w.ink,
    onSurfaceVariant: w.muted,
    outline: w.outline,
    outlineVariant: w.container4,
    surfaceContainerLowest: w.kartu,
    surfaceContainerLow: w.container1,
    surfaceContainer: w.container2,
    surfaceContainerHigh: w.container3,
    surfaceContainerHighest: w.container4,
  );

  final dasar = ThemeData(
    useMaterial3: true,
    colorScheme: skema,
    scaffoldBackgroundColor: w.surface,
  );
  // Dipetakan per gaya karena TextTheme google_fonts bertipe lain dari TextTheme Flutter.
  TextStyle? pj(TextStyle? s) =>
      googleFonts && s != null ? GoogleFonts.plusJakartaSans(textStyle: s) : s;
  final d = dasar.textTheme;
  final teks = TextTheme(
    displayLarge: pj(d.displayLarge),
    displayMedium: pj(d.displayMedium),
    displaySmall: pj(d.displaySmall),
    headlineLarge: pj(d.headlineLarge),
    headlineMedium: pj(d.headlineMedium),
    headlineSmall: pj(d.headlineSmall),
    titleLarge: pj(d.titleLarge),
    titleMedium: pj(d.titleMedium),
    titleSmall: pj(d.titleSmall),
    bodyLarge: pj(d.bodyLarge),
    bodyMedium: pj(d.bodyMedium),
    bodySmall: pj(d.bodySmall),
    labelLarge: pj(d.labelLarge),
    labelMedium: pj(d.labelMedium),
    labelSmall: pj(d.labelSmall),
  );
  final tema = teks.copyWith(
    headlineMedium: teks.headlineMedium?.copyWith(
      fontSize: 26,
      fontWeight: FontWeight.w700,
      color: w.navy,
    ),
    titleLarge: teks.titleLarge?.copyWith(
      fontSize: 20,
      fontWeight: FontWeight.w700,
      color: w.navy,
    ),
    titleMedium: teks.titleMedium?.copyWith(
      fontSize: 16,
      fontWeight: FontWeight.w700,
      color: w.navy,
    ),
    titleSmall: teks.titleSmall?.copyWith(
      fontSize: 14,
      fontWeight: FontWeight.w600,
      color: w.navy,
    ),
    bodyLarge: teks.bodyLarge?.copyWith(fontSize: 16, color: w.ink),
    bodyMedium: teks.bodyMedium?.copyWith(fontSize: 14, color: w.ink),
    bodySmall: teks.bodySmall?.copyWith(fontSize: 12, color: w.muted),
    labelLarge: teks.labelLarge?.copyWith(
      fontSize: 14,
      fontWeight: FontWeight.w600,
    ),
    labelSmall: teks.labelSmall?.copyWith(
      fontSize: 11,
      fontWeight: FontWeight.w700,
      letterSpacing: 0.5,
      color: w.muted,
    ),
  );

  OutlineInputBorder garis(Color c, [double w = 1]) => OutlineInputBorder(
    borderRadius: BorderRadius.circular(Jari.kontrol),
    borderSide: BorderSide(color: c, width: w),
  );

  return dasar.copyWith(
    textTheme: tema,
    primaryTextTheme: tema,
    appBarTheme: AppBarTheme(
      backgroundColor: w.surface,
      foregroundColor: w.navy,
      elevation: 0,
      scrolledUnderElevation: 0,
      centerTitle: false,
      titleTextStyle: tema.titleMedium,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: w.kartu,
      contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
      hintStyle: tema.bodyMedium?.copyWith(color: w.muted),
      border: garis(w.outline),
      enabledBorder: garis(w.outline),
      focusedBorder: garis(w.primary, 2),
      errorBorder: garis(w.error),
      focusedErrorBorder: garis(w.error, 2),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: Warna.aksi,
        foregroundColor: Warna.diAksi,
        iconColor: Warna.diAksi,
        disabledBackgroundColor: w.container2,
        disabledForegroundColor: w.muted,
        disabledIconColor: w.muted,
        backgroundBuilder: _kilau,
        minimumSize: const Size.fromHeight(52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        textStyle: tema.labelLarge,
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: w.primary,
        minimumSize: const Size.fromHeight(48),
        side: BorderSide(color: w.outline),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        textStyle: tema.labelLarge,
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(
        foregroundColor: w.primary,
        textStyle: tema.labelLarge,
      ),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: Colors.transparent,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      height: 68,
      indicatorColor: w.container3,
      indicatorShape: const StadiumBorder(),
      iconTheme: WidgetStateProperty.resolveWith(
        (s) => IconThemeData(
          color: s.contains(WidgetState.selected) ? w.primary : w.muted,
        ),
      ),
      labelTextStyle: WidgetStateProperty.resolveWith(
        (s) => tema.labelSmall?.copyWith(
          fontSize: 11,
          letterSpacing: 0,
          fontWeight: s.contains(WidgetState.selected)
              ? FontWeight.w700
              : FontWeight.w500,
          color: s.contains(WidgetState.selected) ? w.primary : w.muted,
        ),
      ),
    ),
    cardTheme: CardThemeData(
      color: w.kartu,
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
    ),
    chipTheme: ChipThemeData(
      backgroundColor: w.kartu,
      selectedColor: w.isian,
      side: BorderSide(color: w.container4),
      shape: const StadiumBorder(),
      checkmarkColor: Warna.putih,
      // Bawaan Material memakai teks gelap pada chip terpilih, padahal latarnya bergradien.
      labelStyle: tema.labelLarge?.copyWith(
        color: WidgetStateColor.resolveWith(
          (s) => s.contains(WidgetState.selected) ? Warna.putih : w.ink,
        ),
      ),
    ),
    dividerTheme: DividerThemeData(color: w.container4, space: 1),
    snackBarTheme: const SnackBarThemeData(behavior: SnackBarBehavior.floating),
  );
}
