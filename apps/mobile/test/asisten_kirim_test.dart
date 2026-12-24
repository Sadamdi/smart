import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:get/get.dart';
import 'package:smart_mobile/core/lokal/mesin_lokal.dart';
import 'package:smart_mobile/features/chat/data/chat_repository.dart';
import 'package:smart_mobile/features/chat/presentation/chat_controller.dart';
import 'package:smart_mobile/features/chat/presentation/saran_chat.dart';

class _Mesin extends GetxService implements MesinLokal {
  @override
  bool get aiLokalAktif => false;
  @override
  dynamic noSuchMethod(Invocation i) => super.noSuchMethod(i);
}

class _Repo extends GetxService implements ChatRepository {
  Object? galatSesi;
  StreamController<KejadianChat>? alir;

  @override
  final versiSinkron = 0.obs;
  @override
  Future<SesiChat> buatSesi() async {
    if (galatSesi != null) throw galatSesi!;
    return SesiChat(id: 's1', judul: 'Percakapan baru', diubah: DateTime(2026));
  }

  @override
  Stream<KejadianChat> kirimAlir(
    String pesan, {
    String? sesiId,
    CancelToken? batal,
    List<String> dokumenIds = const [],
    List<({String nama, String teks, String? path})> teksLampiran = const [],
  }) => (alir = StreamController<KejadianChat>()).stream;

  @override
  Future<List<PesanChat>> riwayat(String? sesiId) async => const [];
  @override
  Future<List<SesiChat>> daftarSesi() async => const [];
  @override
  List<String> saranData() => const [];
  @override
  dynamic noSuchMethod(Invocation i) => super.noSuchMethod(i);
}

void main() {
  late _Repo repo;
  late ChatController c;

  setUp(() {
    Get.reset();
    Get.put<MesinLokal>(_Mesin());
    repo = _Repo();
    Get.put<ChatRepository>(repo);
    c = Get.put(ChatController());
  });
  tearDown(Get.reset);

  test('pesan yang gagal terkirim kembali ke kotak ketik', () async {
    repo.galatSesi = Exception('jaringan putus');
    expect(await c.kirim('Syarat LPDP?'), isFalse);
    expect(c.pesanKembali.value, 'Syarat LPDP?');
    expect(c.pesanSementara.value, isNull);
    expect(c.mengirim.value, isFalse);
  });

  test('aliran yang putus mengembalikan pesan, yang selesai tidak', () async {
    await c.kirim('Pertama');
    repo.alir!.addError(Exception('putus'));
    await Future<void>.delayed(const Duration(milliseconds: 20));
    expect(c.pesanKembali.value, 'Pertama');

    await c.kirim('Kedua');
    expect(c.pesanKembali.value, isNull);
    await repo.alir!.close();
    await Future<void>.delayed(const Duration(milliseconds: 20));
    expect(c.pesanKembali.value, isNull);
    expect(c.mengirim.value, isFalse);
  });

  test('tombol berhenti mengembalikan pesan, pindah sesi tidak', () async {
    await c.kirim('Dihentikan');
    await c.hentikan();
    expect(c.pesanKembali.value, 'Dihentikan');

    await c.kirim('Ditinggal');
    await c.batalkan();
    expect(c.pesanKembali.value, isNull);
  });

  test('saran memakai nama lengkap beasiswa', () {
    const nama = 'Split-Site Masters Program (SSMP) di Inggris untuk Dosen';
    final saran = saranBerikut([
      PesanChat(id: 'p1', pesan: 'halo', jawaban: 'ada', rujukan: const [(id: '1', nama: nama)]),
    ]);
    expect(saran, contains('Syarat lengkap $nama'));
    expect(saran.any((s) => s.contains('…')), isFalse);
  });
}
