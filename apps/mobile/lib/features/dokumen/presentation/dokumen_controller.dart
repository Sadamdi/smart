import 'dart:async';
import 'dart:io';

import 'package:path_provider/path_provider.dart';

import '../../../core/api_client.dart';
import '../../../core/lokal/ekstrak_dokumen.dart';
import '../../../core/lokal/ekstrak_teks.dart';
import 'package:get/get.dart';

import '../../../core/async_state.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../dosen/presentation/dosen_controller.dart';
import '../../rekomendasi/presentation/rekomendasi_controller.dart';
import '../data/dokumen_repository.dart';
import '../domain/dokumen.dart';

class DokumenController extends GetxController {
  DokumenRepository get _repo => Get.find<DokumenRepository>();

  late final daftar = Muatan<List<Dokumen>>(_repo.daftar);
  late final penyimpanan = Muatan<Map<String, dynamic>>(_repo.penyimpanan);

  /// Membersihkan sekarang; mengembalikan keterangan untuk pengguna.
  Future<String> bersihkanRuang() async {
    final h = await _repo.bersihkan();
    await Future.wait([daftar.muat(), penyimpanan.muat()]);
    final d = (h['dokumen_dihapus'] as num?)?.toInt() ?? 0;
    final m = (h['memori_dihapus'] as num?)?.toInt() ?? 0;
    if (d == 0 && m == 0) return 'Tidak ada yang perlu dibersihkan.';
    return 'Dibersihkan: $d lampiran chat dan $m butir memori.';
  }

  /// Jenis dokumen yang dipilih sebelum mengunggah.
  final jenis = 'cv'.obs;

  /// Sedang mengunggah.
  final mengirim = false.obs;

  /// Mengunggah dokumen. Mengembalikan keterangan untuk pengguna.
  /// Jenis yang tak dibaca server dibaca di ponsel dan diunggah sebagai teks; tanpa jaringan berkas diantrekan.
  Future<String> unggah(String path, String nama) async {
    mengirim.value = true;
    try {
      final ext = ekstensiDari(nama);
      var kirimPath = path;
      var kirimNama = nama;
      File? sementara;
      if (!DokumenRepository.jenisServer.contains(ext)) {
        final h = await EkstrakDokumen.baca(path, nama);
        final dir = await getTemporaryDirectory();
        sementara = File('${dir.path}/${DateTime.now().microsecondsSinceEpoch}.txt');
        await sementara.writeAsString(h.teks);
        kirimPath = sementara.path;
        kirimNama = '${nama.substring(0, nama.contains('.') ? nama.lastIndexOf('.') : nama.length)}.txt';
      }
      try {
        await _repo.unggah(jenis: jenis.value, path: kirimPath, nama: kirimNama);
        await daftar.muat();
        unawaited(penyimpanan.muat());
        return 'Dokumen diunggah.';
      } on ApiException catch (e) {
        if (!e.galatJaringan) rethrow;
        await _repo.antrekan(jenis: jenis.value, path: kirimPath, nama: kirimNama);
        return 'Tidak ada jaringan. Dokumen disimpan dan diunggah otomatis saat online.';
      } finally {
        if (sementara != null && sementara.existsSync()) sementara.deleteSync();
      }
    } finally {
      mengirim.value = false;
    }
  }

  /// Menerapkan hasil baca ke profil, lalu memuat ulang profil dan rekomendasi yang memakainya.
  Future<String> terapkan(String id) async {
    final h = await _repo.terapkanKeProfil(id);
    if (h.terisi.isNotEmpty) {
      final akun = Get.find<AuthController>();
      await akun.muatUlangPengguna();
      if (akun.pengguna?.dosen ?? false) {
        await Get.find<DosenController>().profil.muat();
      }
      if (Get.isRegistered<RekomendasiController>()) {
        Get.find<RekomendasiController>().perbaruiSetelahProfil();
      }
    }
    return pesanTerapkan(h.terisi, h.catatan);
  }

  Future<void> koreksi(String id, Map<String, dynamic> hasil) async {
    await _repo.koreksi(id, hasil);
    await daftar.muat();
  }

  /// Mengembalikan keterangan untuk pengguna.
  Future<String> bacaUlang(String id) async {
    final d = await _repo.bacaUlang(id);
    await daftar.muat();
    return d.statusBaca == 'selesai'
        ? 'Dokumen terbaca. Periksa hasilnya sebelum diterapkan.'
        : d.alasanGagal ?? 'Dokumen masih belum terbaca.';
  }

  Future<void> hapus(String id) async {
    await _repo.hapus(id);
    await daftar.muat();
  }

  void bersihkan() {
    daftar.reset();
    penyimpanan.reset();
    jenis.value = 'cv';
  }
}
