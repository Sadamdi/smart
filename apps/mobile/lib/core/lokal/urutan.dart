/// Urutan rekomendasi luring yang sama dengan backend (app/rekomendasi/mesin.py): faktor kepercayaan menurut jumlah
/// syarat terukur dan pembuangan program ganda.
library;

const terukurPenuh = 3;

/// 0 syarat 0,5, satu 0,67, dua 0,83, tiga atau lebih 1.
double kepercayaan(int jumlahTerukur) {
  final n = jumlahTerukur.clamp(0, terukurPenuh);
  return 0.5 + 0.5 * n / terukurPenuh;
}

const _kataUmum = {
  'beasiswa', 'scholarship', 'scholarships', 'program', 'programme', 'the', 'of', 'for', 'dan', 'and', //
};
const _pembeda = {
  'graduate', 'under', 'undergraduate', 'master', 'masters', 'magister', 'sarjana', 'doctoral', 'doktor', //
  'doktoral', 'phd', 'postdoctoral', 'postdoc', 'research', 'short', 'course', 'courses', 'diploma', //
  's1', 's2', 's3', 'd3', 'd4',
};
final _tahun = RegExp(r'\b(19|20)\d{2}(/\d{2,4})?\b');

/// Kata penting nama program, terurut, tanpa tahun, tanda baca, dan kata umum.
List<String> kunciNama(String nama) {
  final teks = nama.toLowerCase().replaceAll(_tahun, ' ');
  final kata = {
    for (final m in RegExp(r'[a-z0-9]+').allMatches(teks))
      if (!_kataUmum.contains(m.group(0))) m.group(0)!,
  }.toList()..sort();
  return kata;
}

bool miripNama(List<String> a, List<String> b) {
  if (a.isEmpty || b.isEmpty) return false;
  final sa = a.toSet(), sb = b.toSet();
  final beda = sa.difference(sb).union(sb.difference(sa));
  if (beda.any(_pembeda.contains)) return false;
  final kecil = sa.length < sb.length ? sa.length : sb.length;
  if (kecil < 3) return sa.length == sb.length && sa.containsAll(sb);
  return sa.intersection(sb).length / sa.union(sb).length >= 0.8;
}

const batasGandaLonggar = 200;

/// Satu baris per program untuk daftar yang sudah terurut; yang dipertahankan adalah yang paling atas.
List<T> buangGanda<T>(List<T> daftar, String Function(T) nama) {
  final hasil = <T>[];
  final ada = <String>{};
  final atas = <List<String>>[];
  for (final x in daftar) {
    final k = kunciNama(nama(x));
    final kunci = k.join(' ');
    if (k.isNotEmpty) {
      if (ada.contains(kunci)) continue;
      if (atas.length < batasGandaLonggar && atas.any((a) => miripNama(k, a))) {
        continue;
      }
      ada.add(kunci);
      if (atas.length < batasGandaLonggar) atas.add(k);
    }
    hasil.add(x);
  }
  return hasil;
}
