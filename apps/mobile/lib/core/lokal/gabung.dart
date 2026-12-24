/// Penggabungan tiga arah untuk perubahan yang dibuat saat luring.
///
/// [dasar] adalah nilai saat pengguna mulai mengubah, [milikku] nilai yang diketik di ponsel, dan [server] nilai terbaru
/// di server. Kolom yang hanya berubah di satu sisi digabung sendiri; kolom yang berubah di dua sisi dengan nilai berbeda
/// menjadi bentrok dan diputuskan pengguna.
library;

class Bentrok {
  const Bentrok(this.jalur, this.milikku, this.server);

  /// Nama kolom; isi peta ditulis bertitik, misalnya skor_bahasa.toefl.
  final String jalur;
  final Object? milikku;
  final Object? server;
}

bool _kosong(Object? x) =>
    x == null ||
    (x is String && x.trim().isEmpty) ||
    (x is Iterable && x.isEmpty) ||
    (x is Map && x.isEmpty);

/// Server mengirim angka desimal sebagai teks ("3.80"), ponsel mengirimnya sebagai angka (3.8); keduanya sama.
bool samaNilai(Object? a, Object? b) {
  if (_kosong(a) && _kosong(b)) return true;
  if (_kosong(a) || _kosong(b)) return false;
  if (a is Map && b is Map) {
    return {...a.keys, ...b.keys}.every((k) => samaNilai(a[k], b[k]));
  }
  if (a is List && b is List) {
    if (a.length != b.length) return false;
    for (var i = 0; i < a.length; i++) {
      if (!samaNilai(a[i], b[i])) return false;
    }
    return true;
  }
  if (a is num || b is num) {
    final x = num.tryParse('$a');
    final y = num.tryParse('$b');
    if (x != null && y != null) return (x - y).abs() < 1e-9;
  }
  return '$a' == '$b';
}

({Map<String, dynamic> hasil, List<Bentrok> bentrok}) gabungTigaArah({
  required Map<String, dynamic> dasar,
  required Map<String, dynamic> milikku,
  required Map<String, dynamic> server,
  String awalan = '',
}) {
  final hasil = <String, dynamic>{};
  final bentrok = <Bentrok>[];
  for (final k in milikku.keys) {
    final d = dasar[k];
    final m = milikku[k];
    final s = server[k];
    if (samaNilai(m, d) || samaNilai(m, s)) {
      hasil[k] = s; // tidak diubah di ponsel, atau sudah sama
    } else if (samaNilai(s, d)) {
      hasil[k] = m; // hanya berubah di ponsel
    } else if (m is Map && s is Map) {
      final dalam = gabungTigaArah(
        dasar: d is Map ? Map<String, dynamic>.from(d) : const {},
        milikku: {
          for (final x in {...m.keys, ...s.keys}) '$x': m[x],
        },
        server: Map<String, dynamic>.from(s),
        awalan: '$awalan$k.',
      );
      hasil[k] = {
        for (final e in dalam.hasil.entries)
          if (e.value != null) e.key: e.value,
      };
      bentrok.addAll(dalam.bentrok);
    } else {
      hasil[k] = s; // sementara memakai nilai server sampai pengguna memilih
      bentrok.add(Bentrok('$awalan$k', m, s));
    }
  }
  return (hasil: hasil, bentrok: bentrok);
}
