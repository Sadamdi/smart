// Dibangkitkan dari design/token/smart-token.json oleh design/token/bangun-token.mjs. Jangan disunting langsung.

import 'package:flutter/painting.dart';

/// Token warna mode terang.
class TokenTerang {
  TokenTerang._();

  /// Teks, tautan, ikon aksen.
  static const primary = Color(0xFF3C3FAE);
  /// Teks, tautan, dan ikon aksen di mobile.
  static const primaryTunggal = Color(0xFF3C3FAE);
  /// Latar tombol dan penanda aktif, teks putih di atasnya.
  static const fill = Color(0xFF3C3FAE);
  static const fillHover = Color(0xFF2E3196);
  static const primarySoft = Color(0xFF8A8DF0);
  /// Judul.
  static const navy = Color(0xFF151A4A);
  static const emas = Color(0xFFFFB627);
  /// Teks isi.
  static const ink = Color(0xFF3A3E6B);
  /// Teks sekunder.
  static const muted = Color(0xFF5D608A);
  /// Latar halaman.
  static const surface = Color(0xFFF7F6FF);
  /// Latar kartu.
  static const card = Color(0xFFFFFFFF);
  static const c1 = Color(0xFFF1F0FF);
  static const c2 = Color(0xFFE9E7FF);
  static const c3 = Color(0xFFDFDCFF);
  static const c4 = Color(0xFFD3D0FB);
  /// Garis pemisah.
  static const outline = Color(0xFFCFCDEA);
  /// Garis kontrol formulir, kontras bukan teks 3:1.
  static const line = Color(0xFF7F81A6);
  static const error = Color(0xFFC22F3F);
  static const dangerFill = Color(0xFFBA1A1A);
  static const dangerFillHover = Color(0xFF93000A);
  static const errorSoft = Color(0xFFFDE3E8);
  static const dangerInk = Color(0xFF8C1212);
  static const ok = Color(0xFF14744A);
  static const okSoft = Color(0xFFD8F3E5);
  static const warn = Color(0xFF8A5A00);
  static const warnSoft = Color(0xFFFFEFD0);
  static const infoSoft = Color(0xFFDFDCFF);
  static const infoInk = Color(0xFF2E3196);
  static const gold = Color(0xFFFFB627);
  static const heroA = Color(0xFF14206A);
  static const heroB = Color(0xFF50359B);
  /// Latar hero tanpa gradasi (mobile).
  static const heroDatar = Color(0xFF0A1440);
  /// Laut pada bola dunia.
  static const laut = Color(0xFF50359B);
  /// Negara tanpa beasiswa pada bola dunia.
  static const darat = Color(0xFF6A62C6);
  static const onHero = Color(0xFFFFFFFF);
  static const onHeroMuted = Color(0xFFD5D6FF);
  /// Teks dan ikon di atas kuning.
  static const onAksi = Color(0xFF14206A);
  /// Cahaya ekor Nyala: tombol utama, pilihan aktif, tenggat.
  static const aksiA = Color(0xFFFFCE54);
  static const aksiB = Color(0xFFFFAE2E);
  /// Tenggat di atas gradien gelap.
  static const tenggat = Color(0xFFFFCF6B);
  /// Langit senja, dari atas ke cakrawala.
  static const langitA = Color(0xFF0A1440);
  static const langitB = Color(0xFF14206A);
  static const langitC = Color(0xFF50359B);
  static const langitD = Color(0xFFC14F8F);
  /// Cahaya di atas cakrawala.
  static const fajar = Color(0xFFFF9DBD);
  static const plum = Color(0xFF85409A);
  static const nila = Color(0xFF2E2F8C);
  /// Kartu bergradien malam.
  static const malamA = Color(0xFF0F1B5C);
  static const malamB = Color(0xFF24339B);
  static const malamC = Color(0xFF4B49C4);
  /// Kartu bergradien senja.
  static const senjaA = Color(0xFF2C2580);
  static const senjaB = Color(0xFF5A379F);
  static const senjaC = Color(0xFF8F4DB0);
  /// Kartu bergradien fajar.
  static const fajarA = Color(0xFF4F2A86);
  static const fajarB = Color(0xFF8C3D93);
  static const fajarC = Color(0xFFC04F86);
  /// Negara yang punya beasiswa.
  static const daratAda = Color(0xFFCDC6FF);
  /// Pilihan terpilih dan gelembung pengguna, teks putih di atasnya.
  static const gradasiA = Color(0xFF2A37A3);
  static const gradasiB = Color(0xFF6A3AA6);
}

/// Token warna mode gelap.
class TokenGelap {
  TokenGelap._();

  /// Teks, tautan, ikon aksen.
  static const primary = Color(0xFFB3B8FF);
  /// Teks, tautan, dan ikon aksen di mobile.
  static const primaryTunggal = Color(0xFFB3B8FF);
  /// Latar tombol dan penanda aktif, teks putih di atasnya.
  static const fill = Color(0xFF5560DD);
  static const fillHover = Color(0xFF6670EA);
  static const primarySoft = Color(0xFF8A8DF0);
  /// Judul.
  static const navy = Color(0xFFEFEEFF);
  static const emas = Color(0xFFFFB627);
  /// Teks isi.
  static const ink = Color(0xFFD0D1F2);
  /// Teks sekunder.
  static const muted = Color(0xFFA9ABD8);
  /// Latar halaman.
  static const surface = Color(0xFF0E1138);
  /// Latar kartu.
  static const card = Color(0xFF1B1D4C);
  static const c1 = Color(0xFF1F2153);
  static const c2 = Color(0xFF272A63);
  static const c3 = Color(0xFF30326F);
  static const c4 = Color(0xFF3A3C80);
  /// Garis pemisah.
  static const outline = Color(0xFF45478A);
  /// Garis kontrol formulir, kontras bukan teks 3:1.
  static const line = Color(0xFF7F82BA);
  static const error = Color(0xFFFF93A0);
  static const dangerFill = Color(0xFFC23B32);
  static const dangerFillHover = Color(0xFFD24A40);
  static const errorSoft = Color(0xFF4A1C38);
  static const dangerInk = Color(0xFFFFB4AB);
  static const ok = Color(0xFF5FD39A);
  static const okSoft = Color(0xFF123F38);
  static const warn = Color(0xFFFFD27A);
  static const warnSoft = Color(0xFF33270F);
  static const infoSoft = Color(0xFF30326F);
  static const infoInk = Color(0xFFCDD0FF);
  static const gold = Color(0xFFFFB627);
  static const heroA = Color(0xFF14206A);
  static const heroB = Color(0xFF50359B);
  /// Latar hero tanpa gradasi (mobile).
  static const heroDatar = Color(0xFF0A1440);
  /// Laut pada bola dunia.
  static const laut = Color(0xFF50359B);
  /// Negara tanpa beasiswa pada bola dunia.
  static const darat = Color(0xFF6A62C6);
  static const onHero = Color(0xFFFFFFFF);
  static const onHeroMuted = Color(0xFFD5D6FF);
  /// Teks dan ikon di atas kuning.
  static const onAksi = Color(0xFF14206A);
  /// Cahaya ekor Nyala: tombol utama, pilihan aktif, tenggat.
  static const aksiA = Color(0xFFFFCE54);
  static const aksiB = Color(0xFFFFAE2E);
  /// Tenggat di atas gradien gelap.
  static const tenggat = Color(0xFFFFCF6B);
  /// Langit senja, dari atas ke cakrawala.
  static const langitA = Color(0xFF0A1440);
  static const langitB = Color(0xFF14206A);
  static const langitC = Color(0xFF50359B);
  static const langitD = Color(0xFFC14F8F);
  /// Cahaya di atas cakrawala.
  static const fajar = Color(0xFFFF9DBD);
  static const plum = Color(0xFF85409A);
  static const nila = Color(0xFF2E2F8C);
  /// Kartu bergradien malam.
  static const malamA = Color(0xFF0F1B5C);
  static const malamB = Color(0xFF24339B);
  static const malamC = Color(0xFF4B49C4);
  /// Kartu bergradien senja.
  static const senjaA = Color(0xFF2C2580);
  static const senjaB = Color(0xFF5A379F);
  static const senjaC = Color(0xFF8F4DB0);
  /// Kartu bergradien fajar.
  static const fajarA = Color(0xFF4F2A86);
  static const fajarB = Color(0xFF8C3D93);
  static const fajarC = Color(0xFFC04F86);
  /// Negara yang punya beasiswa.
  static const daratAda = Color(0xFFCDC6FF);
  /// Pilihan terpilih dan gelembung pengguna, teks putih di atasnya.
  static const gradasiA = Color(0xFF4353D6);
  static const gradasiB = Color(0xFF8547B0);
}
