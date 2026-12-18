/// Panjang nomor identitas dosen: NIDN 10 digit, NUPTK 16 digit (sama dengan backend).
const panjangIdentitas = {'nidn': 10, 'nuptk': 16};

const jabatanFungsional = [
  'Tenaga Pengajar',
  'Asisten Ahli',
  'Lektor',
  'Lektor Kepala',
  'Profesor',
];
const pendidikanTerakhir = ['S1', 'S2', 'S3'];
const jenjangTarget = [
  (nilai: 'S2', label: 'S2'),
  (nilai: 'S3', label: 'S3'),
  (nilai: 'pascadoktoral', label: 'Pascadoktoral'),
];
const maksMinat = 10;

String? labelJenjangTarget(String? nilai) {
  for (final j in jenjangTarget) {
    if (j.nilai == nilai) return j.label;
  }
  return null;
}

class ProfilDosen {
  const ProfilDosen({
    required this.jenisIdentitas,
    required this.nomorIdentitas,
    this.jabatanFungsional,
    this.pendidikanTerakhir,
    this.bidangIlmu,
    this.minatRiset = const [],
    this.jenjangTarget,
    this.orcid,
  });

  final String jenisIdentitas;
  final String nomorIdentitas;
  final String? jabatanFungsional;
  final String? pendidikanTerakhir;
  final String? bidangIlmu;
  final List<String> minatRiset;
  final String? jenjangTarget;
  final String? orcid;

  factory ProfilDosen.fromJson(Map<String, dynamic> j) => ProfilDosen(
    jenisIdentitas: (j['jenis_identitas'] as String?) ?? 'nidn',
    nomorIdentitas: (j['nomor_identitas'] as String?) ?? '',
    jabatanFungsional: j['jabatan_fungsional'] as String?,
    pendidikanTerakhir: j['pendidikan_terakhir'] as String?,
    bidangIlmu: j['bidang_ilmu'] as String?,
    minatRiset: [for (final x in (j['minat_riset'] as List? ?? [])) '$x'],
    jenjangTarget: j['jenjang_target'] as String?,
    orcid: j['orcid'] as String?,
  );

  /// Muatan PUT /me/dosen. Kolom kosong dikirim sebagai null.
  Map<String, dynamic> toJson() {
    String? isi(String? v) => (v ?? '').trim().isEmpty ? null : v!.trim();
    return {
      'jenis_identitas': jenisIdentitas,
      'nomor_identitas': nomorIdentitas.replaceAll(RegExp(r'\s'), ''),
      'jabatan_fungsional': isi(jabatanFungsional),
      'pendidikan_terakhir': isi(pendidikanTerakhir),
      'bidang_ilmu': isi(bidangIlmu),
      'minat_riset': minatRiset.isEmpty ? null : minatRiset,
      'jenjang_target': isi(jenjangTarget),
      'orcid': isi(orcid)?.toUpperCase(),
    };
  }
}

/// Pesan galat nomor identitas, atau null bila sah.
String? periksaNomorIdentitas(String jenis, String nomor) {
  final n = nomor.replaceAll(RegExp(r'\s'), '');
  if (n.isEmpty) return 'Nomor identitas wajib diisi.';
  final panjang = panjangIdentitas[jenis] ?? 10;
  if (!RegExp(r'^\d+$').hasMatch(n) || n.length != panjang) {
    return '${jenis.toUpperCase()} harus terdiri dari $panjang digit angka.';
  }
  return null;
}

/// Format 0000-0000-0000-000X dengan digit pemeriksa ISO 7064 MOD 11-2, sama dengan backend.
bool orcidSah(String orcid) {
  final v = orcid.trim().toUpperCase();
  if (!RegExp(r'^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$').hasMatch(v)) return false;
  final angka = v.replaceAll('-', '');
  var total = 0;
  for (final c in angka.substring(0, angka.length - 1).split('')) {
    total = (total + int.parse(c)) * 2;
  }
  final sisa = (12 - total % 11) % 11;
  return angka[angka.length - 1] == (sisa == 10 ? 'X' : '$sisa');
}

/// Memecah isian minat riset (dipisah koma atau baris baru) tanpa butir ganda.
List<String> pecahMinat(String teks) {
  final hasil = <String>[];
  final sudah = <String>{};
  for (final b in teks.split(RegExp(r'[,\n]'))) {
    final v = b.trim().replaceAll(RegExp(r'\s+'), ' ');
    if (v.isEmpty || !sudah.add(v.toLowerCase())) continue;
    hasil.add(v);
  }
  return hasil;
}

/// Kelengkapan profil dosen 0 sampai 100 dan label kolom yang masih kosong (sama dengan web).
({int nilai, List<String> kurang}) kelengkapanDosen(ProfilDosen? p) {
  bool ada(String? v) => (v ?? '').trim().isNotEmpty;
  final kolom = <(String, bool)>[
    ('NIDN atau NUPTK', ada(p?.nomorIdentitas)),
    ('Bidang ilmu', ada(p?.bidangIlmu)),
    ('Minat riset', (p?.minatRiset ?? const []).isNotEmpty),
    ('Jenjang target', ada(p?.jenjangTarget)),
    ('Pendidikan terakhir', ada(p?.pendidikanTerakhir)),
  ];
  final kurang = [
    for (final (label, ada) in kolom)
      if (!ada) label,
  ];
  final nilai = ((kolom.length - kurang.length) / kolom.length * 100).round();
  return (nilai: nilai, kurang: kurang);
}
