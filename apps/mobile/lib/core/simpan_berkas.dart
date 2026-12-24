import 'dart:io';
import 'dart:typed_data';

import 'package:file_picker/file_picker.dart';
import 'package:path_provider/path_provider.dart';

import 'api_client.dart';

const _xlsx =
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';

/// Mengunduh berkas dari server lalu membuka dialog simpan ponsel. Mengembalikan false bila dibatalkan.
/// Salinan sementara langsung dihapus karena bisa memuat data pribadi.
Future<bool> unduhLaluSimpan(ApiClient api, String jalur, String nama) async {
  final dir = await (await getTemporaryDirectory()).createTemp('unduh');
  try {
    final f = File('${dir.path}/$nama');
    await api.unduh(
      jalur,
      f.path,
      pesanGagal: 'Berkas belum bisa diunduh. Coba lagi sebentar lagi.',
    );
    final uri = await FilePicker.saveFile(
      fileName: nama,
      bytes: Uint8List.fromList(await f.readAsBytes()),
      mimeType: nama.endsWith('.csv') ? 'text/csv' : _xlsx,
    );
    return uri != null;
  } finally {
    await dir.delete(recursive: true);
  }
}
