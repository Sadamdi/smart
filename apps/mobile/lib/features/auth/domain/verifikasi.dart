/// Perubahan akun yang perlu dibuktikan lewat email.
enum TujuanVerifikasi {
  emailAkun('email_akun', 'Verifikasi email'),
  gantiSandi('ganti_sandi', 'Ganti kata sandi'),
  gantiEmail('ganti_email', 'Ganti email'),
  hapusAkun('hapus_akun', 'Hapus akun');

  const TujuanVerifikasi(this.kode, this.judul);

  final String kode, judul;
}

/// Kode sudah dikirim server. [perlu] false berarti pengiriman email mati, jadi perubahan langsung dikerjakan.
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

/// Dikirim bersama perubahannya. Tanpa [kode] bila sudah disetujui lewat tautan di email.
class BuktiVerifikasi {
  const BuktiVerifikasi({this.id, this.kode});

  final String? id, kode;

  Map<String, dynamic> toJson() => {'verifikasi_id': ?id, 'kode': ?kode};
}
