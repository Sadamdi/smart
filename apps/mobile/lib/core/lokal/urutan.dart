/// Urutan rekomendasi luring yang sama dengan backend (app/rekomendasi/mesin.py dan app/rekomendasi/ganda.py): faktor
/// kepercayaan menurut jumlah syarat terukur, pengali program yang tidak sesuai target dosen, dan pembuangan program ganda.
library;

import 'kelayakan.dart';

const terukurPenuh = 3;
const pengaliBedaTujuan = 0.85;

/// 0 syarat 0,5, satu 0,67, dua 0,83, tiga atau lebih 1.
double kepercayaan(int jumlahTerukur) {
  final n = jumlahTerukur.clamp(0, terukurPenuh);
  return 0.5 + 0.5 * n / terukurPenuh;
}

/// Dosen dengan target jenjang: program yang jenjangnya tidak memuat target diletakkan lebih bawah (sama dengan backend).
bool bedaTarget(ProfilKelayakan p, List? syarat) {
  if (!p.dosen || p.jenjangTuju.isEmpty) return false;
  final jenjang = <String>{};
  for (final s in syarat ?? const []) {
    if (s is List && s.isNotEmpty && s[0] == 'jenjang') {
      final nilai = (s.length > 1 && s[1] is Map)
          ? (s[1] as Map)['nilai']
          : null;
      if (nilai is List) {
        jenjang.addAll(nilai.map((x) => '$x'));
      } else if (nilai != null) {
        jenjang.add('$nilai');
      }
    }
  }
  return jenjang.isNotEmpty && !jenjang.any(p.jenjangTuju.contains);
}

const _kataUmum = {
  'beasiswa', 'scholarship', 'scholarships', 'program', 'programme', 'programs', 'the', 'of', 'for', 'dan', //
  'and', 'di', 'in', 'untuk', 'bagi', 'a', 'de', 'del', 'des', 'du', 'la', 'le', 'der', 'die', 'das', //
  'und', 'et', 'y', 'fur', 'para', 'pour',
};
const _pembeda = {
  'graduate', 'under', 'undergraduate', 'master', 'masters', 'magister', 'sarjana', 'doctoral', 'doktor', //
  'doktoral', 'phd', 'postdoctoral', 'postdoc', 'pascadoktoral', 'research', 'riset', 'penelitian', 'art', //
  'arts', 'seni', 'short', 'course', 'courses', 'diploma', 's1', 's2', 's3', 'd3', 'd4', 'sma', 'smk',
};
const _romawi = {
  'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv', 'xvi', //
  'xvii', 'xviii', 'xix', 'xx',
};
const _generikUmum = {
  'prestasi', 'berprestasi', 'akademik', 'nonakademik', 'unggulan', 'reguler', 'mahasiswa', 'kuliah', //
  'pendidikan', 'bantuan', 'kurang', 'mampu', 'yatim', 'piatu', 'daerah', 'kampus', 'internal', 'eksternal', //
  'khusus', 'umum', 'mandiri', 'penuh', 'parsial', 'tahfidz', 'hafidz', 'santri', 'atlet', 'afirmasi', //
  'biaya', 'studi',
};
const _sinonim = <String, String?>{
  'burslari': null, 'bursu': null, 'burs': null, 'beca': null, 'becas': null, 'bourse': null, //
  'bourses': null, 'stipendium': null, 'stipendien': null, 'stipendi': null, //
  'doktora': 'doctoral', 'doktoral': 'doctoral', 'doktor': 'doctoral', 'phd': 'doctoral', //
  'arastirma': 'research', 'riset': 'research', 'penelitian': 'research', //
  'magister': 'master', 'masters': 'master', 'lisans': 'undergraduate', 'sarjana': 'undergraduate', //
  'seni': 'art', 'arts': 'art', 'courses': 'course',
  'bolsa': null, 'bolsas': null, 'borsa': null, 'borse': null, 'beurs': null, 'beurzen': null, //
  'stypendium': null, 'stypendia': null, 'stipendie': null, 'stipendier': null, 'apurahat': null, //
  'apuraha': null, 'minhah': null, //
  'doctorado': 'doctoral', 'doutorado': 'doctoral', 'dottorato': 'doctoral', 'doctorat': 'doctoral', //
  'maestria': 'master', 'mestrado': 'master', 'magistrale': 'master', 'magisterium': 'master', //
  'licenciatura': 'undergraduate', 'graduacao': 'undergraduate', 'licence': 'undergraduate', //
  'postdoc': 'postdoctoral', 'postdoctorate': 'postdoctoral', 'pascadoktoral': 'postdoctoral', //
  'posdoktoral': 'postdoctoral', 'posdoc': 'postdoctoral', 'postdoctorado': 'postdoctoral', //
  'investigacion': 'research', 'recherche': 'research', 'ricerca': 'research', 'forschung': 'research', //
  'fellowships': 'fellowship',
};
const _huruf = {
  'ı': 'i', 'ş': 's', 'ğ': 'g', 'ü': 'u', 'ö': 'o', 'ç': 'c', 'â': 'a', 'î': 'i', 'û': 'u', 'é': 'e', //
  'è': 'e', 'ê': 'e', 'á': 'a', 'à': 'a', 'ä': 'a', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n', 'ã': 'a', //
  'õ': 'o', 'å': 'a', 'ø': 'o',
};
final _tahun = RegExp(r'^(19|20)\d{2}$');

class Ciri {
  Ciri(this.kata, this.angka, this.romawi, this.tahun);

  final Set<String> kata;
  final Set<String> angka;
  final Set<String> romawi;
  final Set<String> tahun;

  bool get generik =>
      kata.length < 2 || (kata.length == 2 && kata.any(_generikUmum.contains));
}

String _dasar(String teks) {
  final b = StringBuffer();
  for (final c in teks.split('')) {
    b.write(_huruf[c] ?? c);
  }
  return b.toString();
}

final _hurufAtauTanda = RegExp(r'[\p{L}\p{M}]', unicode: true);
final _deretKata = RegExp(r'[\p{L}\p{M}\p{N}]+', unicode: true);

/// Sama dengan _bukan_latin() di backend: huruf di luar aksara Latin (Tionghoa, Jepang, Korea, Arab, Sirilik).
bool _bukanLatin(int o) {
  if (o < 0x0370 ||
      (o >= 0x1E00 && o <= 0x1EFF) ||
      (o >= 0x2C60 && o <= 0x2C7F) ||
      (o >= 0xA720 && o <= 0xA7FF) ||
      (o >= 0xFF21 && o <= 0xFF5A)) {
    return false;
  }
  return _hurufAtauTanda.hasMatch(String.fromCharCode(o));
}

/// Sama dengan _kata_non_latin() di backend.
List<String> _kataNonLatin(String teks) => [
  for (final m in _deretKata.allMatches(teks))
    if (m.group(0)!.runes.any(_bukanLatin)) m.group(0)!,
];

/// Sama dengan ciri() di backend: kata penting setelah padanan lintas bahasa, angka, nomor angkatan, dan tahun.
Ciri ciri(String nama) {
  final teks = _dasar(nama.toLowerCase())
      .replaceAll(RegExp(r"['\u2019]s\b"), 's')
      .replaceAll('%', ' persen ');
  final token = [
    for (final m in RegExp(r'[a-z0-9]+').allMatches(teks)) m.group(0)!,
  ];
  final baku = <String>[];
  for (var i = 0; i < token.length; i++) {
    final t = token[i];
    final lanjut = i + 1 < token.length ? token[i + 1] : '';
    if (t == 'under' && lanjut == 'graduate') {
      baku.add('undergraduate');
      i++;
      continue;
    }
    if (t == 'yuksek' && lanjut == 'lisans') {
      baku.add('master');
      i++;
      continue;
    }
    if (_sinonim.containsKey(t)) {
      final s = _sinonim[t];
      if (s != null) baku.add(s);
    } else {
      baku.add(t);
    }
  }
  final kata = <String>{};
  final angka = <String>{};
  final romawi = <String>{};
  final tahun = <String>{};
  for (final t in baku) {
    if (_tahun.hasMatch(t)) {
      tahun.add(t);
    } else if (int.tryParse(t) != null) {
      angka.add('${int.parse(t)}');
    } else if (_romawi.contains(t)) {
      romawi.add(t);
    } else if (!_kataUmum.contains(t) && t != 'persen') {
      kata.add(t);
    }
  }
  // Nama tanpa kata Latin sama sekali (燕京奖学金): kata beraksara asli menjadi ciri, sama dengan backend.
  if (kata.isEmpty) kata.addAll(_kataNonLatin(nama.toLowerCase()));
  return Ciri(kata, angka, romawi, tahun);
}

String _domain(String? tautan) {
  final host = Uri.tryParse(tautan ?? '')?.host.toLowerCase() ?? '';
  return host.startsWith('www.') ? host.substring(4) : host;
}

String _ringkas(String? s) {
  final t = (s ?? '').toLowerCase();
  final latin = t.replaceAll(RegExp(r'[^a-z0-9]'), '');
  return latin.isNotEmpty ? latin : _kataNonLatin(t).join();
}

bool _samaHimpunan(Set<String> a, Set<String> b) =>
    a.length == b.length && a.containsAll(b);

/// Sama dengan sama_program() di backend.
bool samaProgram(
  String namaA,
  String namaB, {
  String? penyelenggaraA,
  String? penyelenggaraB,
  String? tautanA,
  String? tautanB,
}) {
  final a = ciri(namaA);
  final b = ciri(namaB);
  if (a.kata.isEmpty || b.kata.isEmpty) return false;
  if (!_samaHimpunan(a.angka, b.angka) ||
      !_samaHimpunan(a.romawi, b.romawi)) {
    return false;
  }
  if (a.tahun.isNotEmpty &&
      b.tahun.isNotEmpty &&
      !_samaHimpunan(a.tahun, b.tahun)) {
    return false;
  }
  final beda = a.kata.difference(b.kata).union(b.kata.difference(a.kata));
  if (beda.any(_pembeda.contains)) return false;
  if (a.generik || b.generik) {
    if (!_samaHimpunan(a.kata, b.kata)) return false;
    final pa = _ringkas(penyelenggaraA);
    final samaPenyelenggara = pa.isNotEmpty && pa == _ringkas(penyelenggaraB);
    final da = _domain(tautanA);
    return samaPenyelenggara || (da.isNotEmpty && da == _domain(tautanB));
  }
  if (_samaHimpunan(a.kata, b.kata)) return true;
  return a.kata.intersection(b.kata).length / a.kata.union(b.kata).length >=
      0.8;
}

/// Kunci kelompok calon program ganda (kata, angka, dan nomor angkatan, tanpa tahun).
String kunciNama(String nama) {
  final c = ciri(nama);
  final bagian = [
    ...c.kata,
    ...c.angka.map((x) => '#$x'),
    ...c.romawi.map((x) => '~$x'),
  ]..sort();
  return bagian.join(' ');
}

const batasGandaLonggar = 200;

typedef IdentitasProgram = ({
  String nama,
  String? penyelenggara,
  String? tautan,
});

/// Satu baris per program untuk daftar yang sudah terurut; yang dipertahankan adalah yang paling atas.
List<T> buangGanda<T>(List<T> daftar, IdentitasProgram Function(T) identitas) {
  final hasil = <T>[];
  final perKunci = <String, List<IdentitasProgram>>{};
  final atas = <IdentitasProgram>[];
  bool sama(IdentitasProgram x, IdentitasProgram y) => samaProgram(
    x.nama,
    y.nama,
    penyelenggaraA: x.penyelenggara,
    penyelenggaraB: y.penyelenggara,
    tautanA: x.tautan,
    tautanB: y.tautan,
  );
  for (final x in daftar) {
    final id = identitas(x);
    final k = kunciNama(id.nama);
    if ((perKunci[k] ?? const <IdentitasProgram>[]).any((y) => sama(id, y))) {
      continue;
    }
    if (atas.length < batasGandaLonggar && atas.any((y) => sama(id, y))) {
      continue;
    }
    perKunci.putIfAbsent(k, () => []).add(id);
    if (atas.length < batasGandaLonggar) atas.add(id);
    hasil.add(x);
  }
  return hasil;
}
