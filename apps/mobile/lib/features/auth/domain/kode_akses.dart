/// Kode sekali pakai lewat email: undangan admin instansi atau atur ulang kata sandi.
library;

const undanganAdmin = 'undangan_admin_instansi';

/// Isi kode yang diperiksa pemegangnya sebelum dipakai.
class IsiKode {
  const IsiKode({
    required this.jenis,
    required this.email,
    required this.sudahPunyaAkun,
    this.namaInstansi,
    this.berlakuSampai,
  });

  factory IsiKode.fromJson(Map<String, dynamic> j) => IsiKode(
    jenis: j['jenis'] as String,
    email: j['email'] as String,
    sudahPunyaAkun: (j['sudah_punya_akun'] ?? false) as bool,
    namaInstansi: j['nama_instansi'] as String?,
    berlakuSampai: DateTime.tryParse('${j['kedaluwarsa_pada']}'),
  );

  final String jenis;
  final String email;
  final bool sudahPunyaAkun;
  final String? namaInstansi;
  final DateTime? berlakuSampai;

  bool get undangan => jenis == undanganAdmin;
}

/// Kode yang dikelola admin sistem. [kode] hanya terisi sesaat setelah dibuat; server tidak menyimpannya.
class KodeAkses {
  const KodeAkses({
    required this.id,
    required this.jenis,
    required this.email,
    required this.status,
    this.nama,
    this.namaInstansi,
    this.dibuat,
    this.berlakuSampai,
    this.kode,
    this.terkirim = false,
  });

  factory KodeAkses.fromJson(Map<String, dynamic> j) => KodeAkses(
    id: j['id'] as String,
    jenis: j['jenis'] as String,
    email: j['email'] as String,
    status: (j['status'] ?? 'diminta') as String,
    nama: j['nama'] as String?,
    namaInstansi: j['nama_instansi'] as String?,
    dibuat: DateTime.tryParse('${j['dibuat_pada']}'),
    berlakuSampai: DateTime.tryParse('${j['kedaluwarsa_pada']}'),
    kode: j['kode'] as String?,
    terkirim: (j['terkirim'] ?? false) as bool,
  );

  final String id;
  final String jenis;
  final String email;
  final String status;
  final String? nama;
  final String? namaInstansi;
  final DateTime? dibuat;
  final DateTime? berlakuSampai;
  final String? kode;

  /// False: email mati atau gagal, admin mengirim kodenya sendiri.
  final bool terkirim;

  bool get undangan => jenis == undanganAdmin;
}

const alamatWeb = String.fromEnvironment(
  'WEB_URL',
  defaultValue: 'https://smart-web-three.vercel.app',
);

/// Kode ditaruh setelah tanda pagar supaya tidak ikut terkirim ke server mana pun saat tautannya dibuka.
String tautanKode(String kode) => '$alamatWeb/kode#$kode';

/// Surat siap kirim di aplikasi email admin; isinya sama dengan versi web.
Uri suratKode(KodeAkses k) {
  final kode = k.kode ?? '';
  final (judul, awal, berlaku) = k.undangan
      ? (
          'Undangan admin ${k.namaInstansi} di SMART',
          'Anda diundang menjadi admin ${k.namaInstansi} di SMART untuk mengelola data dosen instansi.\n\nBuka tautan ini, lalu buat kata sandi Anda sendiri:',
          'Kode berlaku 7 hari dan hanya bisa dipakai sekali. Abaikan email ini bila Anda tidak merasa terkait.',
        )
      : (
          'Kode atur ulang kata sandi SMART',
          'Ada permintaan mengatur ulang kata sandi akun SMART Anda.\n\nBuka tautan ini, lalu buat kata sandi baru:',
          'Kode berlaku 24 jam dan hanya bisa dipakai sekali. Abaikan email ini bila Anda tidak memintanya.',
        );
  final isi =
      'Halo,\n\n$awal\n${tautanKode(kode)}\n\nAtau masukkan kode ini di halaman Punya kode: $kode\n\n$berlaku';
  // Uri(queryParameters:) menulis spasi sebagai "+", yang tampil apa adanya di aplikasi email.
  return Uri.parse(
    'mailto:${Uri.encodeComponent(k.email)}?subject=${Uri.encodeComponent(judul)}&body=${Uri.encodeComponent(isi)}',
  );
}
