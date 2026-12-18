import 'package:get/get.dart';

import '../../../core/async_state.dart';
import '../data/instansi_repository.dart';
import '../domain/instansi.dart';

/// Data yang dipakai bersama oleh beranda instansi dan layar pengajuan.
class InstansiController extends GetxController {
  InstansiRepository get _repo => Get.find<InstansiRepository>();

  late final ringkasan = Muatan<RingkasanInstansi>(() => _repo.ringkasan());
  late final pengajuan = Muatan<PengajuanSaya?>(() => _repo.pengajuanSaya());

  void bersihkan() {
    ringkasan.reset();
    pengajuan.reset();
  }
}
