import '../../dosen/domain/profil_dosen.dart';

/// Label hasil baca, urut menurut kepentingannya untuk profil. Sama dengan web (lib/hasilBaca.ts).
const _label = {
  'kampus': 'Kampus',
  'jenis_kampus': 'Jenis kampus',
  'program_studi': 'Program studi',
  'jenjang': 'Jenjang',
  'semester': 'Semester',
  'ipk': 'IPK',
  'skor_bahasa': 'Skor bahasa',
  'nomor_identitas': 'Nomor identitas',
  'jabatan_fungsional': 'Jabatan fungsional',
  'pendidikan_terakhir': 'Pendidikan terakhir',
  'bidang_ilmu': 'Bidang ilmu',
  'minat_riset': 'Minat riset',
  'jenjang_target': 'Jenjang target',
  'negara_tujuan': 'Negara tujuan',
  'tahun_mulai_mengabdi': 'Mulai mengabdi',
  'fakultas': 'Fakultas',
  'sekolah_asal': 'Sekolah asal',
  'keahlian': 'Keahlian',
  'organisasi': 'Organisasi',
  'prestasi': 'Prestasi',
  'sertifikat': 'Sertifikat',
  'pengalaman': 'Pengalaman',
  'pengalaman_organisasi': 'Pengalaman organisasi',
};

String _satu(Object? v) => v is Map ? '${v['nama'] ?? ''}' : '${v ?? ''}';

/// Hasil baca sebagai pasangan label dan teks yang siap ditampilkan.
List<(String, String)> rincianHasil(Map<String, dynamic>? h) {
  final keluar = <(String, String)>[];
  for (final MapEntry(key: k, value: label) in _label.entries) {
    final v = h?[k];
    if (v == null || v == '') continue;
    final teks = v is List
        ? v.map(_satu).where((x) => x.isNotEmpty).join(', ')
        : v is Map
        ? [for (final e in v.entries) '${'${e.key}'.toUpperCase()} ${e.value}']
              .join(', ')
        : '$v';
    if (teks.isEmpty) continue;
    keluar.add((
      k == 'nomor_identitas'
          ? '${h!['jenis_identitas'] ?? 'nidn'}'.toUpperCase()
          : label,
      teks,
    ));
  }
  return keluar;
}

enum JenisIsian { teks, angka, daftar }

class KolomKoreksi {
  const KolomKoreksi(
    this.kunci,
    this.label, {
    this.jenis = JenisIsian.teks,
    this.pilihan,
  });

  final String kunci;
  final String label;
  final JenisIsian jenis;
  final List<String>? pilihan;
}

const _bahasa = [
  KolomKoreksi('toefl', 'Skor TOEFL ITP', jenis: JenisIsian.angka),
  KolomKoreksi('ielts', 'Skor IELTS', jenis: JenisIsian.angka),
];

/// Kolom yang dapat dikoreksi: persis yang dipakai "Terapkan ke profil" untuk peran itu.
List<KolomKoreksi> kolomKoreksi({required bool dosen}) => dosen
    ? [
        const KolomKoreksi(
          'jabatan_fungsional',
          'Jabatan fungsional',
          pilihan: jabatanFungsional,
        ),
        const KolomKoreksi(
          'pendidikan_terakhir',
          'Pendidikan terakhir',
          pilihan: pendidikanTerakhir,
        ),
        const KolomKoreksi('bidang_ilmu', 'Bidang ilmu'),
        const KolomKoreksi(
          'minat_riset',
          'Minat riset, pisahkan dengan koma',
          jenis: JenisIsian.daftar,
        ),
        KolomKoreksi(
          'jenjang_target',
          'Jenjang target',
          pilihan: [for (final j in jenjangTarget) j.nilai],
        ),
        const KolomKoreksi('ipk', 'IPK terakhir', jenis: JenisIsian.angka),
        ..._bahasa,
      ]
    : const [
        KolomKoreksi('kampus', 'Kampus'),
        KolomKoreksi('program_studi', 'Program studi'),
        KolomKoreksi(
          'jenjang',
          'Jenjang',
          pilihan: ['D3', 'D4', 'S1', 'S2', 'S3'],
        ),
        KolomKoreksi('semester', 'Semester', jenis: JenisIsian.angka),
        KolomKoreksi('ipk', 'IPK', jenis: JenisIsian.angka),
        ..._bahasa,
      ];

bool _skorBahasa(String k) => k == 'toefl' || k == 'ielts';

String isianKoreksi(Map<String, dynamic> h, String kunci) {
  final sumber = _skorBahasa(kunci) ? h['skor_bahasa'] as Map? : h;
  final v = sumber?[kunci];
  return v is List ? v.map(_satu).join(', ') : '${v ?? ''}';
}

/// Menyusun hasil baca dari isian; kolom lain dari hasil lama dipertahankan, kolom yang dikosongkan dihapus.
Map<String, dynamic> susunHasil(
  Map<String, dynamic> lama,
  Map<String, String> isian, {
  required bool dosen,
}) {
  final hasil = {...lama}
    ..remove('skor_bahasa')
    ..remove('alasan_gagal');
  final bahasa = <String, num>{};
  for (final k in kolomKoreksi(dosen: dosen)) {
    final teks = (isian[k.kunci] ?? '').trim();
    hasil.remove(k.kunci);
    if (teks.isEmpty) continue;
    switch (k.jenis) {
      case JenisIsian.daftar:
        hasil[k.kunci] = [
          for (final x in teks.split(','))
            if (x.trim().isNotEmpty) x.trim(),
        ];
      case JenisIsian.angka:
        final n = angkaIsian(teks);
        if (n == null) continue;
        if (_skorBahasa(k.kunci)) {
          bahasa[k.kunci] = n;
        } else {
          hasil[k.kunci] = n;
        }
      case JenisIsian.teks:
        hasil[k.kunci] = teks;
    }
  }
  if (bahasa.isNotEmpty) hasil['skor_bahasa'] = bahasa;
  return hasil;
}
