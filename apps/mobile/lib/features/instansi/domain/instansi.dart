/// Model dan aturan untuk peran admin instansi: pengajuan, ringkasan, data dosen, dan unggah massal.
library;

const jenisInstansi = [
  (nilai: 'perguruan_tinggi', label: 'Perguruan tinggi'),
  (nilai: 'lembaga', label: 'Lembaga'),
  (nilai: 'asosiasi', label: 'Asosiasi'),
];

const labelStatusPengajuan = {
  'menunggu': 'Menunggu keputusan',
  'disetujui': 'Disetujui',
  'ditolak': 'Ditolak',
};

const labelKolom = {
  'nama': 'Nama',
  'email': 'Email',
  'nidn_atau_nuptk': 'NIDN atau NUPTK',
  'program_studi': 'Program studi',
  'jabatan_fungsional': 'Jabatan fungsional',
  'pendidikan_terakhir': 'Pendidikan terakhir',
  'bidang_ilmu': 'Bidang ilmu',
  'minat_riset': 'Minat riset',
  'jenjang_target': 'Jenjang target',
};

const ekstensiTabel = ['csv', 'xlsx'];
const batasTabelByte = 2 * 1024 * 1024;

class InstansiRingkas {
  const InstansiRingkas({
    required this.id,
    required this.nama,
    required this.jenis,
    required this.status,
    this.domainSurel,
  });

  factory InstansiRingkas.fromJson(Map<String, dynamic> j) => InstansiRingkas(
    id: (j['id'] ?? '') as String,
    nama: (j['nama'] ?? '') as String,
    jenis: (j['jenis'] ?? 'perguruan_tinggi') as String,
    status: (j['status'] ?? '') as String,
    domainSurel: j['domain_surel'] as String?,
  );

  final String id;
  final String nama;
  final String jenis;
  final String status;
  final String? domainSurel;

  String get labelJenis => jenisInstansi
      .firstWhere((x) => x.nilai == jenis, orElse: () => (nilai: jenis, label: jenis))
      .label;
}

class PengajuanSaya {
  const PengajuanSaya({
    required this.id,
    required this.status,
    required this.instansi,
    this.alasan,
    this.catatan,
  });

  factory PengajuanSaya.fromJson(Map<String, dynamic> j) => PengajuanSaya(
    id: j['id'] as String,
    status: (j['status'] ?? 'menunggu') as String,
    instansi: InstansiRingkas.fromJson(
      ((j['instansi'] as Map?) ?? const {}).cast<String, dynamic>(),
    ),
    alasan: j['alasan'] as String?,
    catatan: j['catatan_keputusan'] as String?,
  );

  final String id;
  final String status;
  final InstansiRingkas instansi;
  final String? alasan;
  final String? catatan;

  String get labelStatus => labelStatusPengajuan[status] ?? status;
}

class JumlahPerNilai {
  const JumlahPerNilai(this.nilai, this.jumlah);

  final String nilai;
  final int jumlah;

  static List<JumlahPerNilai> daftar(Object? x) => [
    for (final e in (x as List?) ?? const [])
      JumlahPerNilai(
        (e as Map)['nilai'] as String,
        (e['jumlah'] as num).toInt(),
      ),
  ];
}

class RingkasanInstansi {
  const RingkasanInstansi({
    required this.instansi,
    required this.totalDosen,
    required this.profilLengkap,
    this.perJenjangTarget = const [],
    this.perJabatanFungsional = const [],
    this.perPendidikanTerakhir = const [],
    this.perProgramStudi = const [],
    this.minatTeratas = const [],
    this.diperbaruiTerakhir,
  });

  factory RingkasanInstansi.fromJson(Map<String, dynamic> j) =>
      RingkasanInstansi(
        instansi: InstansiRingkas.fromJson(
          (j['instansi'] as Map).cast<String, dynamic>(),
        ),
        totalDosen: (j['total_dosen'] as num? ?? 0).toInt(),
        profilLengkap: (j['profil_lengkap'] as num? ?? 0).toInt(),
        perJenjangTarget: JumlahPerNilai.daftar(j['per_jenjang_target']),
        perJabatanFungsional: JumlahPerNilai.daftar(
          j['per_jabatan_fungsional'],
        ),
        perPendidikanTerakhir: JumlahPerNilai.daftar(
          j['per_pendidikan_terakhir'],
        ),
        perProgramStudi: JumlahPerNilai.daftar(j['per_program_studi']),
        minatTeratas: JumlahPerNilai.daftar(j['minat_teratas']),
        diperbaruiTerakhir: DateTime.tryParse(
          (j['diperbarui_terakhir'] ?? '') as String,
        ),
      );

  final InstansiRingkas instansi;
  final int totalDosen;
  final int profilLengkap;
  final List<JumlahPerNilai> perJenjangTarget;
  final List<JumlahPerNilai> perJabatanFungsional;
  final List<JumlahPerNilai> perPendidikanTerakhir;
  final List<JumlahPerNilai> perProgramStudi;
  final List<JumlahPerNilai> minatTeratas;
  final DateTime? diperbaruiTerakhir;
}

class DosenInstansi {
  const DosenInstansi({
    required this.nama,
    required this.jenisIdentitas,
    required this.nomorIdentitas,
    this.id,
    this.email,
    this.programStudi,
    this.jabatanFungsional,
    this.pendidikanTerakhir,
    this.bidangIlmu,
    this.minatRiset = const [],
    this.jenjangTarget,
    this.sudahAda = false,
  });

  factory DosenInstansi.fromJson(Map<String, dynamic> j) => DosenInstansi(
    id: j['id'] as String?,
    nama: (j['nama'] ?? '') as String,
    email: j['email'] as String?,
    jenisIdentitas: (j['jenis_identitas'] ?? 'nidn') as String,
    nomorIdentitas: (j['nomor_identitas'] ?? '') as String,
    programStudi: j['program_studi'] as String?,
    jabatanFungsional: j['jabatan_fungsional'] as String?,
    pendidikanTerakhir: j['pendidikan_terakhir'] as String?,
    bidangIlmu: j['bidang_ilmu'] as String?,
    minatRiset: [
      for (final m in (j['minat_riset'] as List?) ?? const []) m as String,
    ],
    jenjangTarget: j['jenjang_target'] as String?,
    sudahAda: (j['sudah_ada'] ?? false) as bool,
  );

  final String? id;
  final String nama;
  final String? email;
  final String jenisIdentitas;
  final String nomorIdentitas;
  final String? programStudi;
  final String? jabatanFungsional;
  final String? pendidikanTerakhir;
  final String? bidangIlmu;
  final List<String> minatRiset;
  final String? jenjangTarget;

  /// Pada pratinjau unggahan: baris ini memperbarui data yang sudah tersimpan.
  final bool sudahAda;

  String get identitas => '${jenisIdentitas.toUpperCase()} $nomorIdentitas';
}

class HalamanDosen {
  const HalamanDosen({
    required this.butir,
    required this.total,
    required this.halaman,
    required this.perHalaman,
  });

  factory HalamanDosen.fromJson(Map<String, dynamic> j) => HalamanDosen(
    butir: [
      for (final x in (j['butir'] as List?) ?? const [])
        DosenInstansi.fromJson((x as Map).cast<String, dynamic>()),
    ],
    total: (j['total'] as num? ?? 0).toInt(),
    halaman: (j['halaman'] as num? ?? 1).toInt(),
    perHalaman: (j['per_halaman'] as num? ?? 25).toInt(),
  );

  final List<DosenInstansi> butir;
  final int total;
  final int halaman;
  final int perHalaman;

  bool get adaLagi => halaman * perHalaman < total;
}

class GalatBaris {
  const GalatBaris(this.baris, this.kolom, this.pesan);

  final int baris;
  final String? kolom;
  final String pesan;
}

class HasilUnggah {
  const HasilUnggah({
    required this.namaBerkas,
    required this.totalBaris,
    required this.barisSah,
    required this.baru,
    required this.diperbarui,
    required this.disimpan,
    this.galat = const [],
    this.peringatan = const [],
    this.pratinjau = const [],
  });

  factory HasilUnggah.fromJson(Map<String, dynamic> j) => HasilUnggah(
    namaBerkas: (j['nama_berkas'] ?? '') as String,
    totalBaris: (j['total_baris'] as num? ?? 0).toInt(),
    barisSah: (j['baris_sah'] as num? ?? 0).toInt(),
    baru: (j['baru'] as num? ?? 0).toInt(),
    diperbarui: (j['diperbarui'] as num? ?? 0).toInt(),
    disimpan: (j['disimpan'] ?? false) as bool,
    galat: [
      for (final g in (j['galat'] as List?) ?? const [])
        GalatBaris(
          ((g as Map)['baris'] as num).toInt(),
          g['kolom'] as String?,
          (g['pesan'] ?? '') as String,
        ),
    ],
    peringatan: [
      for (final p in (j['peringatan'] as List?) ?? const []) p as String,
    ],
    pratinjau: [
      for (final x in (j['pratinjau'] as List?) ?? const [])
        DosenInstansi.fromJson((x as Map).cast<String, dynamic>()),
    ],
  );

  final String namaBerkas;
  final int totalBaris;
  final int barisSah;
  final int baru;
  final int diperbarui;
  final bool disimpan;
  final List<GalatBaris> galat;
  final List<String> peringatan;
  final List<DosenInstansi> pratinjau;

  bool get bisaDisimpan => galat.isEmpty && barisSah > 0 && !disimpan;
}

/// Mengelompokkan galat menurut nomor baris agar satu baris tampil satu kali dengan semua masalahnya.
List<({int baris, List<String> pesan})> galatPerBaris(List<GalatBaris> galat) {
  final peta = <int, List<String>>{};
  for (final g in galat) {
    final teks = g.kolom == null
        ? g.pesan
        : '${labelKolom[g.kolom] ?? g.kolom}: ${g.pesan}';
    (peta[g.baris] ??= []).add(teks);
  }
  final kunci = peta.keys.toList()..sort();
  return [for (final k in kunci) (baris: k, pesan: peta[k]!)];
}

String? periksaNidnNuptk(String? v) {
  final t = (v ?? '').replaceAll(RegExp(r'[\s.\-]'), '');
  return RegExp(r'^(\d{10}|\d{16})$').hasMatch(t)
      ? null
      : 'NIDN harus 10 digit atau NUPTK 16 digit.';
}

/// Isian satu dosen; kolom kosong dikirim sebagai null supaya nilai lamanya terhapus.
Map<String, dynamic> muatanDosen({
  required String nama,
  required String nomor,
  String email = '',
  String programStudi = '',
  String? jabatan,
  String? pendidikan,
  String bidang = '',
  String minat = '',
  String? target,
}) {
  String? isi(String v) => v.trim().isEmpty ? null : v.trim();
  final butir = [
    for (final m in minat.split(','))
      if (m.trim().isNotEmpty) m.trim(),
  ];
  return {
    'nama': nama.trim(),
    'nidn_atau_nuptk': nomor.trim(),
    'email': isi(email),
    'program_studi': isi(programStudi),
    'jabatan_fungsional': jabatan,
    'pendidikan_terakhir': pendidikan,
    'bidang_ilmu': isi(bidang),
    'minat_riset': butir.isEmpty ? null : butir,
    'jenjang_target': target,
  };
}

int persen(int bagian, int total) =>
    total > 0 ? (bagian * 100 / total).round() : 0;

/// Memeriksa berkas sebelum diunggah. Mengembalikan pesan galat atau null bila boleh diunggah.
String? periksaBerkasTabel(String nama, int ukuran) {
  final titik = nama.lastIndexOf('.');
  final ext = titik < 0 ? '' : nama.substring(titik + 1).toLowerCase();
  if (!ekstensiTabel.contains(ext)) return 'Tipe berkas harus CSV atau XLSX.';
  if (ukuran == 0) return 'Berkas kosong.';
  if (ukuran > batasTabelByte) {
    return 'Ukuran berkas maksimal 2 MB. Pecah menjadi beberapa berkas.';
  }
  return null;
}

final _domain = RegExp(r'^@?[a-z0-9-]+(\.[a-z0-9-]+)+$', caseSensitive: false);

/// Validasi isian pengajuan admin instansi; sama dengan aturan di web dan backend.
String? periksaNamaInstansi(String? v) {
  final t = (v ?? '').trim();
  if (t.length < 3) return 'Nama instansi minimal 3 karakter';
  if (t.length > 200) return 'Nama instansi maksimal 200 karakter';
  return null;
}

String? periksaDomainSurel(String? v) {
  final t = (v ?? '').trim();
  if (t.isEmpty) return null;
  if (t.length > 120 || !_domain.hasMatch(t)) {
    return 'Domain surel tidak valid, contoh: uin-malang.ac.id';
  }
  return null;
}

String? periksaAlasan(String? v) {
  final t = (v ?? '').trim();
  if (t.length < 10) return 'Jelaskan peran Anda di instansi, minimal 10 karakter';
  if (t.length > 1000) return 'Alasan maksimal 1000 karakter';
  return null;
}

Map<String, dynamic> muatanPengajuan({
  required String namaInstansi,
  required String jenis,
  required String domainSurel,
  required String alasan,
}) {
  final d = domainSurel.trim();
  return {
    'nama_instansi': namaInstansi.trim().split(RegExp(r'\s+')).join(' '),
    'jenis': jenis,
    'domain_surel': d.isEmpty ? null : d.replaceFirst('@', '').toLowerCase(),
    'alasan': alasan.trim(),
  };
}
