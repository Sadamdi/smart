import 'package:flutter_test/flutter_test.dart';
import 'package:smart_mobile/features/beasiswa/domain/beasiswa.dart';
import 'package:smart_mobile/features/kalender/domain/kalender.dart';

Acara _acara(String jenis, DateTime tanggal, {bool selesai = false}) => Acara(
  jenis: jenis,
  tanggal: tanggal,
  judul: jenis,
  refId: jenis,
  selesai: selesai,
);

void main() {
  final sekarang = DateTime(2026, 12, 18, 15);

  test('menghitung tenggat tujuh hari, berkas siap, dan tugas aktif', () {
    final r = RingkasanKalender.hitung(
      [
        _acara('tenggat', DateTime(2026, 12, 18)),
        _acara('rekomendasi', DateTime(2026, 12, 25)),
        _acara('tenggat', DateTime(2026, 12, 26)),
        _acara('tenggat', DateTime(2026, 12, 10)),
        _acara('tugas', DateTime(2026, 12, 19)),
        _acara('tugas', DateTime(2026, 12, 20), selesai: true),
      ],
      [
        ChecklistBeasiswa(
          beasiswa: BeasiswaRingkas.fromJson({
            'id': 'b1',
            'nama': 'Beasiswa Unggulan',
          }),
          berkas: const [
            BerkasChecklist(id: 'k1', namaBerkas: 'KTP', selesai: true),
            BerkasChecklist(id: 'k2', namaBerkas: 'Transkrip', selesai: false),
          ],
        ),
      ],
      sekarang: sekarang,
    );
    expect(r.tenggatDekat, 2);
    expect(r.berkasSiap, 1);
    expect(r.berkasTotal, 2);
    expect(r.tugasAktif, 1);
  });

  test('tanpa data semua angka nol', () {
    final r = RingkasanKalender.hitung(const [], const [], sekarang: sekarang);
    expect(r.tenggatDekat, 0);
    expect(r.berkasTotal, 0);
    expect(r.tugasAktif, 0);
  });
}
