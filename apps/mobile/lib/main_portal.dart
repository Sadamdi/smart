import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:google_fonts/google_fonts.dart';

import 'core/api_client.dart';
import 'core/dependensi.dart';
import 'core/tema_controller.dart';
import 'portal/portal_app.dart';
import 'portal/portal_data.dart';

/// Pintu masuk portal studi lanjut: tema dan komponennya sama dengan SMART, isinya terbuka tanpa akun.
/// Bangun dengan `scripts/build_android_release.ps1 -Portal`, yang juga memberi nama dan identitas aplikasi sendiri.
void main() {
  GoogleFonts.config.allowRuntimeFetching = false;
  WidgetsFlutterBinding.ensureInitialized();
  Get.put(TemaController());
  Get.put(PembukaTautan());
  Get.put(PortalData(buatDio()));
  runApp(const PortalApp());
}
