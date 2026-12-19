import 'package:get/get.dart';

import '../../../core/async_state.dart';
import '../../rekomendasi/presentation/rekomendasi_controller.dart';
import '../data/dosen_repository.dart';
import '../domain/profil_dosen.dart';

class DosenController extends GetxController {
  DosenRepository get _repo => Get.find<DosenRepository>();

  late final profil = Muatan<ProfilDosen?>(_repo.ambil);

  Future<void> simpan(ProfilDosen p) async {
    profil.atur(await _repo.simpan(p));
    // Profil akademik menentukan rekomendasi dosen: muat ulang ringkasan dan daftar.
    if (Get.isRegistered<RekomendasiController>()) {
      Get.find<RekomendasiController>().perbaruiSetelahProfil();
    }
  }

  /// Ringkasan publikasi ikut dipakai rekomendasi, jadi rekomendasi dimuat ulang setelahnya.
  Future<void> ambilPublikasi() async {
    profil.atur(await _repo.ambilPublikasi());
    if (Get.isRegistered<RekomendasiController>()) {
      Get.find<RekomendasiController>().perbaruiSetelahProfil();
    }
  }

  void bersihkan() => profil.reset();
}
