import 'package:get/get.dart';

import '../../../core/async_state.dart';
import '../data/dosen_repository.dart';
import '../domain/profil_dosen.dart';

class DosenController extends GetxController {
  DosenRepository get _repo => Get.find<DosenRepository>();

  late final profil = Muatan<ProfilDosen?>(_repo.ambil);

  Future<void> simpan(ProfilDosen p) async {
    profil.atur(await _repo.simpan(p));
  }

  void bersihkan() => profil.reset();
}
