import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/core/lokal/mesin_lokal.dart';
import 'package:smart_mobile/core/lokal/urutan.dart';

/// Membandingkan mesin luring dengan hasil server pada data dan profil nyata (diambil 18 November 2026).
void main() {
  test('kategori, estimasi, dan syarat sama dengan server pada profil nyata', () async {
    final tmp = Directory.systemTemp.createTempSync('nyata');
    final m = MesinLokal(tmp, false);
    await m.muat(
      teksWilayah: File('assets/data/wilayah.json').readAsStringSync(),
    );
    final data =
        jsonDecode(File('test/sinkron_nyata.json').readAsStringSync()) as List;
    final acuan = jsonDecode(
      File('test/paritas_nyata.json').readAsStringSync(),
    ) as Map<String, dynamic>;
    await m.simpanSinkron(
      beasiswa: [for (final x in data) Map<String, dynamic>.from(x as Map)],
      profil: Map<String, dynamic>.from(acuan['profil'] as Map),
      tersimpan: {},
      berkas: {...(acuan['berkas'] as List).cast<String>()},
    );
    // Hari acuan: server memakai tanggal hitung 18 November 2026.
    final lokal = m.hitung(DateTime(2026, 11, 18));
    final hasil = (acuan['hasil'] as Map<String, dynamic>);
    var beda = <String>[];
    for (final x in lokal) {
      final s = hasil[x.b['id']] as List?;
      if (s == null) {
        beda.add('${x.b['nama']}: tidak ada di server');
        continue;
      }
      // Alasan dan catatan yang sama kini hanya dihitung sekali (sama dengan backend), sedangkan data acuan diambil
      // sebelum aturan itu. Bila jumlahnya sama, semua harus persis; bila lebih kecil, kategori tetap harus sama.
      final hitunganSama = x.m.terpenuhi == s[2] && x.m.total == s[3];
      final lebihKecil =
          x.m.terpenuhi <= (s[2] as num) && x.m.total <= (s[3] as num);
      if (x.h.kategori != s[0] ||
          (hitunganSama && x.estimasi != s[1]) ||
          (!hitunganSama && !lebihKecil)) {
        beda.add(
          '${x.b['nama']}: lokal ${x.h.kategori} ${x.estimasi} ${x.m.terpenuhi}/${x.m.total} | server ${s.join(' ')}',
        );
      }
    }
    // Mesin kini menyimpan satu baris per program. Data acuan diambil sebelum aturan itu, jadi setiap baris server yang
    // tidak ada di hasil lokal harus berupa program ganda dari baris yang ada.
    expect(lokal.length, lessThanOrEqualTo(hasil.length));
    final namaServer = {
      for (final x in data) '${(x as Map)['id']}': '${x['nama']}',
    };
    final lokalId = [
      for (final x in lokal)
        (
          nama: '${x.b['nama'] ?? ''}',
          penyelenggara: x.b['penyelenggara'] as String?,
          tautan: x.b['tautan_resmi'] as String?,
        ),
    ];
    final dataPerId = {
      for (final x in data) '${(x as Map)['id']}': Map<String, dynamic>.from(x),
    };
    final idLokal = {for (final x in lokal) '${x.b['id']}'};
    final hilangBukanGanda = [
      for (final id in hasil.keys)
        if (!idLokal.contains(id))
          if (!lokalId.any(
            (k) => samaProgram(
              k.nama,
              '${dataPerId[id]?['nama'] ?? ''}',
              penyelenggaraA: k.penyelenggara,
              penyelenggaraB: dataPerId[id]?['penyelenggara'] as String?,
              tautanA: k.tautan,
              tautanB: dataPerId[id]?['tautan_resmi'] as String?,
            ),
          ))
            namaServer[id] ?? id,
    ];
    expect(hilangBukanGanda, isEmpty);
    expect(
      beda,
      isEmpty,
      reason: '${beda.length} berbeda:\n${beda.take(8).join('\n')}',
    );
  });
}
