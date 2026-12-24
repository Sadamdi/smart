import '../../../core/api_client.dart';
import '../../auth/domain/kode_akses.dart';

class SumberAdmin {
  const SumberAdmin({
    required this.id,
    required this.nama,
    required this.url,
    required this.jenis,
    required this.status,
    required this.aktif,
  });

  final String id;
  final String nama;
  final String url;
  final String jenis;
  final String status;
  final bool aktif;

  bool get bisaDipantau => jenis == 'pantau_otomatis';

  factory SumberAdmin.fromJson(Map<String, dynamic> j) => SumberAdmin(
    id: j['id'] as String,
    nama: j['nama'] as String,
    url: (j['url'] ?? '') as String,
    jenis: (j['jenis'] ?? '') as String,
    status: (j['status_terakhir'] ?? 'belum_pernah') as String,
    aktif: (j['aktif'] ?? true) as bool,
  );
}

class AntreanAdmin {
  const AntreanAdmin({
    required this.id,
    required this.nama,
    this.penyelenggara,
    this.namaSumber,
    this.alasanDitandai,
  });

  final String id;
  final String nama;
  final String? penyelenggara;
  final String? namaSumber;
  final String? alasanDitandai;

  factory AntreanAdmin.fromJson(Map<String, dynamic> j) => AntreanAdmin(
    id: j['id'] as String,
    nama: j['nama'] as String,
    penyelenggara: j['penyelenggara'] as String?,
    namaSumber: j['nama_sumber'] as String?,
    alasanDitandai: j['alasan_ditandai'] as String?,
  );
}

/// Urutan tab panel admin; indeksnya dipakai langsung oleh TabController.
enum TabAdmin { ringkasan, antrean, sumber, pengajuan, instansi, lupaSandi }

class LaporanAdmin {
  const LaporanAdmin({
    required this.beasiswa,
    required this.sumber,
    required this.jumlahSumber,
    required this.jumlahMahasiswa,
    this.jumlahDosen = 0,
    this.pengajuanMenunggu = 0,
    this.lupaSandiMenunggu = 0,
  });

  final Map<String, int> beasiswa;
  final Map<String, int> sumber;
  final int jumlahSumber;
  final int jumlahMahasiswa;
  final int jumlahDosen;
  final int pengajuanMenunggu;
  final int lupaSandiMenunggu;

  int get menunggu => beasiswa['menunggu_validasi'] ?? 0;
  int get terbit => beasiswa['terbit'] ?? 0;
  int get sumberGagal => sumber['gagal'] ?? 0;
  int get sumberBelum => sumber['belum_pernah'] ?? 0;

  /// Pekerjaan admin yang menunggu, tiap butir menyebut tab tujuannya.
  List<({String teks, TabAdmin tab})> get tindakan => [
    if (menunggu > 0)
      (teks: '$menunggu beasiswa menunggu validasi', tab: TabAdmin.antrean),
    if (sumberGagal > 0)
      (teks: '$sumberGagal sumber gagal diperiksa', tab: TabAdmin.sumber),
    if (sumberBelum > 0)
      (teks: '$sumberBelum sumber belum pernah dipantau', tab: TabAdmin.sumber),
    if (pengajuanMenunggu > 0)
      (
        teks: '$pengajuanMenunggu pengajuan admin instansi',
        tab: TabAdmin.pengajuan,
      ),
    if (lupaSandiMenunggu > 0)
      (
        teks: '$lupaSandiMenunggu permintaan lupa kata sandi',
        tab: TabAdmin.lupaSandi,
      ),
  ];

  static Map<String, int> _peta(Object? v) => {
    for (final e in ((v as Map?) ?? {}).entries)
      '${e.key}': (e.value as num).toInt(),
  };

  factory LaporanAdmin.fromJson(Map<String, dynamic> j) => LaporanAdmin(
    beasiswa: _peta(j['beasiswa_per_status']),
    sumber: _peta(j['sumber_per_status']),
    jumlahSumber: ((j['jumlah_sumber'] ?? 0) as num).toInt(),
    jumlahMahasiswa: ((j['jumlah_mahasiswa'] ?? 0) as num).toInt(),
    jumlahDosen: ((j['jumlah_dosen'] ?? 0) as num).toInt(),
    pengajuanMenunggu: ((j['pengajuan_menunggu'] ?? 0) as num).toInt(),
    lupaSandiMenunggu: ((j['lupa_sandi_menunggu'] ?? 0) as num).toInt(),
  );
}

/// Pengajuan menjadi admin instansi yang ditinjau admin sistem.
class PengajuanPeran {
  const PengajuanPeran({
    required this.id,
    required this.status,
    required this.namaInstansi,
    required this.namaPemohon,
    required this.emailPemohon,
    this.domainSurel,
    this.alasan,
    this.catatan,
    this.domainCocok = false,
  });

  final String id;
  final String status;
  final String namaInstansi;
  final String namaPemohon;
  final String emailPemohon;
  final String? domainSurel;
  final String? alasan;
  final String? catatan;
  final bool domainCocok;

  bool get menunggu => status == 'menunggu';

  factory PengajuanPeran.fromJson(Map<String, dynamic> j) {
    final instansi = (j['instansi'] as Map?) ?? const {};
    final pemohon = (j['pemohon'] as Map?) ?? const {};
    return PengajuanPeran(
      id: j['id'] as String,
      status: (j['status'] ?? 'menunggu') as String,
      namaInstansi: (instansi['nama'] ?? '') as String,
      domainSurel: instansi['domain_surel'] as String?,
      namaPemohon: (pemohon['nama'] ?? '') as String,
      emailPemohon: (pemohon['email'] ?? '') as String,
      alasan: j['alasan'] as String?,
      catatan: j['catatan_keputusan'] as String?,
      domainCocok: (j['domain_surel_cocok'] ?? false) as bool,
    );
  }
}

/// Instansi beserta adminnya dan undangan yang belum dipakai.
class InstansiKelola {
  const InstansiKelola({
    required this.id,
    required this.nama,
    required this.jenis,
    required this.status,
    required this.jumlahDosen,
    this.domain,
    this.admin = const [],
    this.undangan = const [],
  });

  factory InstansiKelola.fromJson(Map<String, dynamic> j) => InstansiKelola(
    id: j['id'] as String,
    nama: j['nama'] as String,
    jenis: (j['jenis'] ?? 'perguruan_tinggi') as String,
    status: (j['status'] ?? 'menunggu') as String,
    jumlahDosen: ((j['jumlah_dosen'] ?? 0) as num).toInt(),
    domain: j['domain_surel'] as String?,
    admin: [
      for (final a in (j['admin'] as List?) ?? const [])
        (
          id: (a as Map)['id'] as String,
          nama: a['nama'] as String,
          email: a['email'] as String,
        ),
    ],
    undangan: [
      for (final u in (j['undangan'] as List?) ?? const [])
        KodeAkses.fromJson((u as Map).cast<String, dynamic>()),
    ],
  );

  final String id;
  final String nama;
  final String jenis;
  final String status;
  final int jumlahDosen;
  final String? domain;
  final List<({String id, String nama, String email})> admin;
  final List<KodeAkses> undangan;
}

class AdminRepository {
  AdminRepository(this._api);

  final ApiClient _api;

  Future<LaporanAdmin> laporan() async {
    final r = await _api.get('/admin/laporan');
    return LaporanAdmin.fromJson(r.data as Map<String, dynamic>);
  }

  Future<List<AntreanAdmin>> antrean() async {
    final r = await _api.get('/admin/antrean-validasi');
    return [
      for (final x in r.data as List)
        AntreanAdmin.fromJson(x as Map<String, dynamic>),
    ];
  }

  Future<void> terbitkan(String id) =>
      _api.post('/admin/beasiswa/$id/terbitkan');

  Future<void> tolak(String id, String alasan) =>
      _api.post('/admin/beasiswa/$id/tolak', body: {'alasan': alasan});

  Future<List<SumberAdmin>> sumber() async {
    final r = await _api.get('/admin/sumber');
    return [
      for (final x in r.data as List)
        SumberAdmin.fromJson(x as Map<String, dynamic>),
    ];
  }

  Future<void> aturAktif(String id, bool aktif) =>
      _api.put('/admin/sumber/$id', body: {'aktif': aktif});

  /// Memantau satu sumber; mengembalikan teks hasil, mis. "12 ditemukan, 3 baru".
  Future<String> pantau(String id) async {
    final r = await _api.post('/admin/sumber/$id/pantau');
    final d = (r.data as Map?) ?? {};
    return '${d['ditemukan'] ?? 0} ditemukan, ${d['baru'] ?? 0} baru';
  }

  Future<List<InstansiKelola>> instansi() async {
    final r = await _api.get('/admin/instansi');
    return [
      for (final x in r.data as List)
        InstansiKelola.fromJson(x as Map<String, dynamic>),
    ];
  }

  Future<KodeAkses> undang({
    required String email,
    required String namaInstansi,
    required String jenis,
    String? domain,
  }) async {
    final r = await _api.post(
      '/admin/instansi/undangan',
      body: {
        'email': email,
        'nama_instansi': namaInstansi,
        'jenis': jenis,
        'domain_surel': domain,
      },
    );
    return KodeAkses.fromJson(r.data as Map<String, dynamic>);
  }

  Future<void> cabutAdmin(
    String id, {
    required String alasan,
    required String peranBaru,
  }) => _api.post(
    '/admin/instansi/admin/$id/cabut',
    body: {'alasan': alasan, 'peran_baru': peranBaru},
  );

  Future<List<KodeAkses>> lupaSandi() async {
    final r = await _api.get('/admin/lupa-sandi');
    return [
      for (final x in r.data as List)
        KodeAkses.fromJson(x as Map<String, dynamic>),
    ];
  }

  Future<KodeAkses> terbitkanKode(String id) async {
    final r = await _api.post('/admin/lupa-sandi/$id/terbitkan');
    return KodeAkses.fromJson(r.data as Map<String, dynamic>);
  }

  Future<void> cabutKode(String id) => _api.delete('/admin/kode-akses/$id');

  Future<List<PengajuanPeran>> pengajuan({String status = 'menunggu'}) async {
    final r = await _api.get(
      '/admin/pengajuan-peran',
      query: {'status': status},
    );
    return [
      for (final x in r.data as List)
        PengajuanPeran.fromJson(x as Map<String, dynamic>),
    ];
  }

  Future<void> putuskan(String id, {required bool setujui, String? catatan}) =>
      _api.post(
        '/admin/pengajuan-peran/$id/putuskan',
        body: {'setujui': setujui, 'catatan': ?catatan},
      );
}
