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

/// Nilai di luar daftar pilihan membuat kolom pilihan gagal dibangun, jadi dianggap belum diisi.
String? pilihanDikenal(String? v, Iterable<String> pilihan) =>
    pilihan.contains(v) ? v : null;
const jenjangTarget = [
  (nilai: 'S2', label: 'S2'),
  (nilai: 'S3', label: 'S3'),
  (nilai: 'pascadoktoral', label: 'Pascadoktoral'),
];
const maksMinat = 10;
const maksNegara = 5;
const statusKepegawaian = [
  (nilai: 'tetap_pns', label: 'Dosen tetap PNS'),
  (nilai: 'tetap_non_pns', label: 'Dosen tetap non PNS'),
  (nilai: 'pppk', label: 'Dosen PPPK'),
  (nilai: 'tidak_tetap', label: 'Dosen tidak tetap'),
];
const jenisKampus = [
  (nilai: 'negeri', label: 'Negeri'),
  (nilai: 'swasta', label: 'Swasta'),
];
const tujuanStudi = [
  (nilai: 'dalam_negeri', label: 'Dalam negeri'),
  (nilai: 'luar_negeri', label: 'Luar negeri'),
  (nilai: 'keduanya', label: 'Keduanya'),
];

/// Angka dari isian teks; koma dibaca sebagai titik desimal. Null bila kosong atau bukan angka.
num? angkaIsian(String? v) {
  final t = (v ?? '').trim().replaceAll(',', '.');
  if (t.isEmpty) return null;
  return num.tryParse(t);
}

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
    this.tanggalLahir,
    this.statusKepegawaian,
    this.jenisKampus,
    this.ipkTerakhir,
    this.skorBahasa = const {},
    this.tujuanStudi,
    this.negaraTujuan = const [],
    this.tahunMulaiMengabdi,
    this.openalexId,
    this.tautanScopus,
    this.tautanScholar,
    this.tautanSinta,
    this.publikasi,
    this.publikasiDiperbarui,
  });

  final String jenisIdentitas;
  final String nomorIdentitas;
  final String? jabatanFungsional;
  final String? pendidikanTerakhir;
  final String? bidangIlmu;
  final List<String> minatRiset;
  final String? jenjangTarget;
  final String? orcid;
  final DateTime? tanggalLahir;
  final String? statusKepegawaian;
  final String? jenisKampus;
  final double? ipkTerakhir;
  final Map<String, num> skorBahasa;
  final String? tujuanStudi;
  final List<String> negaraTujuan;
  final int? tahunMulaiMengabdi;
  final String? openalexId;
  final String? tautanScopus;
  final String? tautanScholar;
  final String? tautanSinta;

  /// Ringkasan publikasi dari OpenAlex; null bila belum diambil.
  final RingkasanPublikasi? publikasi;
  final DateTime? publikasiDiperbarui;

  /// Tautan profil riset yang terisi, berurutan Scopus, Google Scholar, SINTA.
  List<({String label, String url})> get tautanRisetTerisi => [
    for (final (label, url) in [
      ('Scopus', tautanScopus),
      ('Google Scholar', tautanScholar),
      ('SINTA', tautanSinta),
    ])
      if ((url ?? '').isNotEmpty) (label: label, url: url!),
  ];

  bool get terhubungPublikasi =>
      (orcid ?? '').isNotEmpty || (openalexId ?? '').isNotEmpty;

  factory ProfilDosen.fromJson(Map<String, dynamic> j) => ProfilDosen(
    jenisIdentitas: (j['jenis_identitas'] as String?) ?? 'nidn',
    nomorIdentitas: (j['nomor_identitas'] as String?) ?? '',
    jabatanFungsional: j['jabatan_fungsional'] as String?,
    pendidikanTerakhir: j['pendidikan_terakhir'] as String?,
    bidangIlmu: j['bidang_ilmu'] as String?,
    minatRiset: [for (final x in (j['minat_riset'] as List? ?? [])) '$x'],
    jenjangTarget: j['jenjang_target'] as String?,
    orcid: j['orcid'] as String?,
    tanggalLahir: j['tanggal_lahir'] == null
        ? null
        : DateTime.tryParse('${j['tanggal_lahir']}'),
    statusKepegawaian: j['status_kepegawaian'] as String?,
    jenisKampus: j['jenis_kampus'] as String?,
    ipkTerakhir: j['ipk_terakhir'] == null
        ? null
        : double.tryParse('${j['ipk_terakhir']}'),
    skorBahasa: {
      for (final e in ((j['skor_bahasa'] as Map?) ?? const {}).entries)
        if (num.tryParse('${e.value}') != null)
          '${e.key}': num.parse('${e.value}'),
    },
    tujuanStudi: j['tujuan_studi'] as String?,
    negaraTujuan: [for (final x in (j['negara_tujuan'] as List? ?? [])) '$x'],
    tahunMulaiMengabdi: (j['tahun_mulai_mengabdi'] as num?)?.toInt(),
    openalexId: j['openalex_id'] as String?,
    tautanScopus: j['tautan_scopus'] as String?,
    tautanScholar: j['tautan_scholar'] as String?,
    tautanSinta: j['tautan_sinta'] as String?,
    publikasi: j['publikasi'] is Map
        ? RingkasanPublikasi.fromJson(
            (j['publikasi'] as Map).cast<String, dynamic>(),
          )
        : null,
    publikasiDiperbarui: j['publikasi_diperbarui'] == null
        ? null
        : DateTime.tryParse('${j['publikasi_diperbarui']}'),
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
      'tanggal_lahir': tanggalLahir == null
          ? null
          : '${tanggalLahir!.year.toString().padLeft(4, '0')}-'
                '${tanggalLahir!.month.toString().padLeft(2, '0')}-'
                '${tanggalLahir!.day.toString().padLeft(2, '0')}',
      'status_kepegawaian': isi(statusKepegawaian),
      'jenis_kampus': isi(jenisKampus),
      'ipk_terakhir': ipkTerakhir,
      'skor_bahasa': skorBahasa.isEmpty ? null : skorBahasa,
      'tujuan_studi': isi(tujuanStudi),
      // negara tujuan hanya berarti bila tujuan studi mencakup luar negeri
      'negara_tujuan': tujuanStudi == 'dalam_negeri' || negaraTujuan.isEmpty
          ? null
          : negaraTujuan,
      'tahun_mulai_mengabdi': tahunMulaiMengabdi,
      'openalex_id': openalexBaku(openalexId ?? ''),
      'tautan_scopus': isi(tautanScopus),
      'tautan_scholar': isi(tautanScholar),
      'tautan_sinta': isi(tautanSinta),
    };
  }
}

/// Ringkasan publikasi dosen dari OpenAlex (kolom profil_dosen.publikasi).
class RingkasanPublikasi {
  const RingkasanPublikasi({
    required this.jumlahKarya,
    required this.jumlahSitasi,
    this.hIndex,
    this.topik = const [],
    this.negaraMitra = const [],
    this.karyaKolaborasiInternasional = 0,
    this.karyaTerbaru = const [],
  });

  final int jumlahKarya;
  final int jumlahSitasi;
  final int? hIndex;
  final List<String> topik;
  final List<String> negaraMitra;
  final int karyaKolaborasiInternasional;
  final List<({String judul, int? tahun})> karyaTerbaru;

  factory RingkasanPublikasi.fromJson(Map<String, dynamic> j) {
    int angka(Object? v) => (v as num?)?.toInt() ?? 0;
    return RingkasanPublikasi(
      jumlahKarya: angka(j['jumlah_karya']),
      jumlahSitasi: angka(j['jumlah_sitasi']),
      hIndex: (j['h_index'] as num?)?.toInt(),
      topik: [
        for (final t in (j['topik'] as List? ?? []))
          if (t is Map && t['nama'] != null) '${t['nama']}',
      ],
      negaraMitra: [for (final n in (j['negara_mitra'] as List? ?? [])) '$n'],
      karyaKolaborasiInternasional: angka(j['karya_kolaborasi_internasional']),
      karyaTerbaru: [
        for (final k in (j['karya_terbaru'] as List? ?? []))
          if (k is Map && k['judul'] != null)
            (judul: '${k['judul']}', tahun: (k['tahun'] as num?)?.toInt()),
      ],
    );
  }
}

/// ID penulis OpenAlex dalam bentuk A123 dari ID atau tautan openalex.org, null bila kosong atau tidak sah.
String? openalexBaku(String teks) {
  final m = RegExp(
    r'^(?:https?://(?:api\.)?openalex\.org/(?:authors/)?)?(A\d{4,12})/?$',
    caseSensitive: false,
  ).firstMatch(teks.trim());
  return m?.group(1)!.toUpperCase();
}

/// Host yang diterima untuk tautan profil riset (sama dengan backend). Isinya tidak diambil.
const tautanRiset = {
  'scopus': (label: 'Scopus', host: ['scopus.com']),
  'scholar': (
    label: 'Google Scholar',
    host: ['scholar.google.com', 'scholar.google.co.id'],
  ),
  'sinta': (
    label: 'SINTA',
    host: ['sinta.kemdiktisaintek.go.id', 'sinta.kemdikbud.go.id'],
  ),
};

/// Pesan galat tautan profil riset, atau null bila kosong atau sah.
String? periksaTautan(String jenis, String? v) {
  final t = (v ?? '').trim();
  if (t.isEmpty) return null;
  final aturan = tautanRiset[jenis]!;
  final u = Uri.tryParse(t);
  final host = u?.host.toLowerCase() ?? '';
  final sah =
      u != null &&
      u.scheme == 'https' &&
      aturan.host.any((h) => host == h || host.endsWith('.$h'));
  return sah
      ? null
      : 'Tautan ${aturan.label} harus alamat https di situs ${aturan.label}.';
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

/// Memecah isian berpisah koma atau baris baru tanpa butir ganda.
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

/// Banyaknya kolom yang dihitung [kelengkapanDosen].
final int jumlahKolomPenting = kelengkapanDosen(null).kurang.length;

/// Kelengkapan profil dosen 0 sampai 100 dan label kolom yang masih kosong (sama dengan web).
({int nilai, List<String> kurang}) kelengkapanDosen(ProfilDosen? p) {
  bool ada(String? v) => (v ?? '').trim().isNotEmpty;
  final kolom = <(String, bool)>[
    ('NIDN atau NUPTK', ada(p?.nomorIdentitas)),
    ('Bidang ilmu', ada(p?.bidangIlmu)),
    ('Minat riset', (p?.minatRiset ?? const []).isNotEmpty),
    ('Jenjang target', ada(p?.jenjangTarget)),
    ('Pendidikan terakhir', ada(p?.pendidikanTerakhir)),
    ('Tanggal lahir', p?.tanggalLahir != null),
    ('Status kepegawaian', ada(p?.statusKepegawaian)),
    ('IPK terakhir', p?.ipkTerakhir != null),
  ];
  final kurang = [
    for (final (label, ada) in kolom)
      if (!ada) label,
  ];
  final nilai = ((kolom.length - kurang.length) / kolom.length * 100).round();
  return (nilai: nilai, kurang: kurang);
}

/// Pesan galat tahun mulai mengabdi, atau null bila kosong atau sah.
String? periksaTahunMengabdi(String? v, {DateTime? sekarang}) {
  if ((v ?? '').trim().isEmpty) return null;
  final n = int.tryParse(v!.trim());
  final tahunIni = (sekarang ?? DateTime.now()).year;
  if (n == null || n < 1950 || n > tahunIni) {
    return 'Tahun mulai mengabdi antara 1950 dan $tahunIni.';
  }
  return null;
}

/// Pesan galat angka dalam rentang [min] sampai [maks], atau null bila kosong atau sah.
String? periksaRentang(String? v, num min, num maks, String label) {
  if ((v ?? '').trim().isEmpty) return null;
  final n = angkaIsian(v);
  if (n == null || n < min || n > maks) {
    return '$label antara ${_fmt(min)} dan ${_fmt(maks)}.';
  }
  return null;
}

String _fmt(num n) => n == n.roundToDouble() ? '${n.toInt()}' : '$n';
