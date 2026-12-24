import 'hasil_baca.dart';

class Dokumen {
  const Dokumen({
    required this.id,
    required this.jenis,
    required this.namaBerkas,
    required this.statusBaca,
    this.hasilBaca,
    this.adaBerkas = false,
    this.asal = 'profil',
  });

  final String id;
  final String jenis;
  final String namaBerkas;
  final String statusBaca;
  final Map<String, dynamic>? hasilBaca;
  final bool adaBerkas;

  /// 'profil' (halaman Dokumen) atau 'chat' (lampiran chat; dibersihkan otomatis bila lama tak dipakai).
  final String asal;

  /// Semua yang terbaca sebagai pasangan label dan teks.
  List<(String, String)> get rincian => rincianHasil(hasilBaca);

  /// Penjelasan server mengapa berkas tidak terbaca, dalam bahasa pengguna.
  String? get alasanGagal => hasilBaca?['alasan_gagal'] as String?;

  /// Ringkasan nilai yang terbaca (IPK, semester, skor bahasa) untuk ditampilkan.
  List<String> get ringkasan {
    final h = hasilBaca ?? const <String, dynamic>{};
    return [
      if (h['ipk'] != null) 'IPK ${h['ipk']}',
      if (h['semester'] != null) 'Semester ${h['semester']}',
      if (h['skor_bahasa'] is Map)
        for (final e in (h['skor_bahasa'] as Map).entries)
          '${'${e.key}'.toUpperCase()} ${e.value}',
    ];
  }

  factory Dokumen.fromJson(Map<String, dynamic> j) => Dokumen(
    id: j['id'] as String,
    jenis: j['jenis'] as String,
    namaBerkas: j['nama_berkas'] as String,
    statusBaca: j['status_baca'] as String,
    hasilBaca: j['hasil_baca'] as Map<String, dynamic>?,
    adaBerkas: (j['ada_berkas'] ?? false) as bool,
    asal: (j['asal'] ?? 'profil') as String,
  );
}

const _labelKolom = {
  'ipk': 'IPK',
  'ipk_terakhir': 'IPK terakhir',
  'semester': 'semester',
  'skor_bahasa': 'skor bahasa',
};

/// Keterangan setelah "Terapkan ke profil", sama dengan web.
String pesanTerapkan(List<String> terisi, String? catatan) {
  final nama = [
    for (final k in terisi)
      _labelKolom[k] ??
          k.replaceFirst('profil_lanjutan.', '').replaceAll('_', ' '),
  ];
  return [
    if (nama.isNotEmpty) 'Terisi di profil: ${nama.join(', ')}.',
    if (nama.isEmpty && catatan == null)
      'Tidak ada kolom profil kosong yang bisa diisi. Data profil yang sudah ada tidak ditimpa.',
    ?catatan,
  ].join(' ');
}
