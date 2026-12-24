/// Isi laman resmi beasiswa: manfaat, syarat, berkas, cara mendaftar, jadwal, dan bagian lain dengan judul aslinya.
/// Bagian yang tidak tertulis di laman penyelenggara kosong.
class RincianBeasiswa {
  const RincianBeasiswa(this._j);

  final Map<String, dynamic> _j;

  /// Null bila belum ada isinya.
  static RincianBeasiswa? dari(Object? v) {
    if (v is! Map) return null;
    final r = RincianBeasiswa(v.cast<String, dynamic>());
    return r.kosong ? null : r;
  }

  List<String> _teks(String kunci) => [
    for (final x in (_j[kunci] as List? ?? const [])) '$x',
  ];

  List<(String, String)> _pasang(String kunci, String judul) => [
    for (final x in (_j[kunci] as List? ?? const []))
      ('${(x as Map)[judul] ?? ''}', '${x['teks'] ?? ''}'),
  ];

  List<String> get manfaat => _teks('manfaat');
  List<String> get berkas => _teks('berkas');
  List<String> get caraDaftar => _teks('cara_daftar');
  List<String> get kontak => _teks('kontak');
  List<String> get catatan => _teks('catatan');
  List<String> get sumber => _teks('sumber');
  String? get kuota => _j['kuota'] as String?;
  String? get bahasa => _j['bahasa'] as String?;
  DateTime? get dibacaPada => DateTime.tryParse('${_j['dibaca_pada']}');

  /// (waktu, keterangan)
  List<(String, String)> get jadwal => _pasang('jadwal', 'waktu');

  /// Syarat menurut pengantar aslinya, misalnya "Pelamar tidak dapat mendaftar bila".
  List<(String, List<String>)> get syarat {
    final hasil = <(String, List<String>)>[];
    for (final (judul, teks) in _pasang('syarat', 'judul')) {
      if (hasil.isNotEmpty && hasil.last.$1 == judul) {
        hasil.last.$2.add(teks);
      } else {
        hasil.add((judul, [teks]));
      }
    }
    return hasil;
  }

  List<(String, List<String>)> get lainnya => [
    for (final x in (_j['lainnya'] as List? ?? const []))
      (
        '${(x as Map)['judul']}',
        [for (final b in (x['butir'] as List? ?? const [])) '$b'],
      ),
  ];

  bool get kosong =>
      kuota == null &&
      [
        'manfaat',
        'syarat',
        'berkas',
        'cara_daftar',
        'jadwal',
        'kontak',
        'catatan',
        'lainnya',
      ].every((k) => (_j[k] as List? ?? const []).isEmpty);

  Map<String, dynamic> toJson() => _j;
}
