// Dibangkitkan dari design/token/smart-token.json oleh design/token/bangun-token.mjs. Jangan disunting langsung.

import 'package:flutter/painting.dart';

/// Token warna mode terang.
class TokenTerang {
  TokenTerang._();

  /// Teks, tautan, ikon aksen.
  static const primary = Color(0xFF1F5FD1);

  /// Warna utama bila satu warna dipakai untuk teks dan latar tombol (mobile).
  static const primaryTunggal = Color(0xFF1F5FD1);

  /// Latar tombol dan penanda aktif, teks putih di atasnya.
  static const fill = Color(0xFF1F5FD1);
  static const fillHover = Color(0xFF1A4FB0);
  static const primarySoft = Color(0xFF6E9CF5);

  /// Judul.
  static const navy = Color(0xFF0B1F44);
  static const emas = Color(0xFFFFB627);

  /// Teks isi.
  static const ink = Color(0xFF33415F);

  /// Teks sekunder.
  static const muted = Color(0xFF54637F);

  /// Latar halaman.
  static const surface = Color(0xFFF5F8FF);

  /// Latar kartu.
  static const card = Color(0xFFFFFFFF);
  static const c1 = Color(0xFFEEF3FF);
  static const c2 = Color(0xFFE4ECFF);
  static const c3 = Color(0xFFD9E5FF);
  static const c4 = Color(0xFFCFDFFF);

  /// Garis pemisah.
  static const outline = Color(0xFFC6D2EA);

  /// Garis kontrol formulir, kontras bukan teks 3:1.
  static const line = Color(0xFF7C8596);
  static const error = Color(0xFFBA1A1A);
  static const dangerFill = Color(0xFFBA1A1A);
  static const dangerFillHover = Color(0xFF93000A);
  static const errorSoft = Color(0xFFFFDAD6);
  static const dangerInk = Color(0xFF8C1212);
  static const ok = Color(0xFF14744A);
  static const okSoft = Color(0xFFD8F3E5);
  static const warn = Color(0xFF8A5A00);
  static const warnSoft = Color(0xFFFFEFD0);
  static const infoSoft = Color(0xFFCFDFFF);
  static const infoInk = Color(0xFF0B3A8A);
  static const gold = Color(0xFFFFB627);
  static const heroA = Color(0xFF0B2A66);
  static const heroB = Color(0xFF0B2A66);

  /// Latar hero tanpa gradasi (mobile).
  static const heroDatar = Color(0xFF0B2A66);

  /// Laut pada bola dunia.
  static const laut = Color(0xFFD9E6FF);

  /// Negara tanpa beasiswa pada bola dunia.
  static const darat = Color(0xFFAEBFE3);
  static const onHero = Color(0xFFFFFFFF);
  static const onHeroMuted = Color(0xFFC6D6F8);
}

/// Token warna mode gelap.
class TokenGelap {
  TokenGelap._();

  /// Teks, tautan, ikon aksen.
  static const primary = Color(0xFF8AB0FF);

  /// Warna utama bila satu warna dipakai untuk teks dan latar tombol (mobile).
  static const primaryTunggal = Color(0xFF5B8FF0);

  /// Latar tombol dan penanda aktif, teks putih di atasnya.
  static const fill = Color(0xFF2F6AD6);
  static const fillHover = Color(0xFF3A76E0);
  static const primarySoft = Color(0xFF6E9CF5);

  /// Judul.
  static const navy = Color(0xFFE9EFFF);
  static const emas = Color(0xFFFFB627);

  /// Teks isi.
  static const ink = Color(0xFFC5D0E8);

  /// Teks sekunder.
  static const muted = Color(0xFF96A6C8);

  /// Latar halaman.
  static const surface = Color(0xFF0B1428);

  /// Latar kartu.
  static const card = Color(0xFF14203B);
  static const c1 = Color(0xFF17243F);
  static const c2 = Color(0xFF1B2B4D);
  static const c3 = Color(0xFF1F3260);
  static const c4 = Color(0xFF2A3F70);

  /// Garis pemisah.
  static const outline = Color(0xFF34476E);

  /// Garis kontrol formulir, kontras bukan teks 3:1.
  static const line = Color(0xFF6B7A94);
  static const error = Color(0xFFFF8F86);
  static const dangerFill = Color(0xFFC23B32);
  static const dangerFillHover = Color(0xFFD24A40);
  static const errorSoft = Color(0xFF3B1B1F);
  static const dangerInk = Color(0xFFFFB4AB);
  static const ok = Color(0xFF5FD39A);
  static const okSoft = Color(0xFF123527);
  static const warn = Color(0xFFFFD27A);
  static const warnSoft = Color(0xFF33270F);
  static const infoSoft = Color(0xFF24396B);
  static const infoInk = Color(0xFFBCD4FF);
  static const gold = Color(0xFFFFB627);
  static const heroA = Color(0xFF081A45);
  static const heroB = Color(0xFF081A45);

  /// Latar hero tanpa gradasi (mobile).
  static const heroDatar = Color(0xFF081A45);

  /// Laut pada bola dunia.
  static const laut = Color(0xFF12234A);

  /// Negara tanpa beasiswa pada bola dunia.
  static const darat = Color(0xFF33497C);
  static const onHero = Color(0xFFFFFFFF);
  static const onHeroMuted = Color(0xFFC6D6F8);
}
