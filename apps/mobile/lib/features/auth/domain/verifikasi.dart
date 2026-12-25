/// Perubahan akun yang perlu dibuktikan lewat email.
enum TujuanVerifikasi {
  emailAkun('email_akun', 'Verifikasi email'),
  gantiSandi('ganti_sandi', 'Ganti kata sandi'),
  gantiEmail('ganti_email', 'Ganti email'),
  hapusAkun('hapus_akun', 'Hapus akun');

  const TujuanVerifikasi(this.kode, this.judul);

  final String kode, judul;
}

/// Isi permintaan kode. Ganti email: tanpa [emailBaru] kodenya ke alamat lama; dengan [emailBaru] kodenya ke alamat baru,
/// disertai [izin] dari langkah pertama, atau [sandi] bila alamat lama belum pernah terbukti.
class MintaVerifikasi {
  const MintaVerifikasi(this.tujuan, {this.emailBaru, this.izin, this.sandi});

  final TujuanVerifikasi tujuan;
  final String? emailBaru, izin, sandi;

  String get judul =>
      emailBaru == null ? tujuan.judul : 'Konfirmasi email baru';

  String? get penjelasan => emailBaru != null
      ? 'Satu langkah lagi: pastikan alamat barunya benar.'
      : switch (tujuan) {
          TujuanVerifikasi.gantiEmail => 'Demi keamanan, kode dikirim ke email lamamu dulu. Sesudah itu kamu bisa menulis email baru.',
          TujuanVerifikasi.gantiSandi => 'Sesudah kodenya benar, kamu langsung bisa membuat kata sandi baru.',
          _ => null,
        };

  Map<String, dynamic> toJson() => {
    'tujuan': tujuan.kode,
    'email_baru': ?emailBaru,
    'izin_id': ?izin,
    'kata_sandi': ?sandi,
  };
}

/// Kode sudah dikirim server. [perlu] false berarti pengiriman email mati, jadi buktinya kata sandi akun.
class PermintaanVerifikasi {
  const PermintaanVerifikasi({
    required this.perlu,
    this.id,
    this.dikirimKe,
    this.berlakuDetik = 0,
    this.jedaDetik = 0,
  });

  factory PermintaanVerifikasi.fromJson(Map<String, dynamic> j) =>
      PermintaanVerifikasi(
        perlu: j['perlu'] == true,
        id: j['id'] as String?,
        dikirimKe: j['dikirim_ke'] as String?,
        berlakuDetik: (j['berlaku_detik'] as num?)?.toInt() ?? 0,
        jedaDetik: (j['jeda_detik'] as num?)?.toInt() ?? 0,
      );

  final bool perlu;
  final String? id, dikirimKe;
  final int berlakuDetik, jedaDetik;
}

/// Dikirim bersama perubahannya. Tanpa [kode] bila sudah disetujui lewat kode sebelumnya atau tautan di email.
class BuktiVerifikasi {
  const BuktiVerifikasi({this.id, this.kode, this.sandi});

  final String? id, kode, sandi;

  Map<String, dynamic> toJson() => {
    'verifikasi_id': ?id,
    'kode': ?kode,
    'kata_sandi': ?sandi,
  };
}
