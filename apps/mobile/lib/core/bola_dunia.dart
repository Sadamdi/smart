import 'dart:convert';
import 'dart:math' as math;
import 'dart:typed_data';

/// Hitungan bola dunia: proyeksi ortografik (bumi dilihat dari jauh), tanpa pustaka 3D.
/// Web memakai hitungan yang sama di src/lib/globe.ts; ubah keduanya bersama.
typedef Titik3 = (double, double, double);

const double perbesarMaks = 14;
const double _rad = math.pi / 180;

class Pandangan {
  const Pandangan(this.bujur, this.lintang, [this.perbesar = 1]);

  final double bujur, lintang, perbesar;

  Pandangan salin({double? bujur, double? lintang, double? perbesar}) =>
      Pandangan(
        bujur ?? this.bujur,
        lintang ?? this.lintang,
        perbesar ?? this.perbesar,
      );
}

/// Perkiraan pusat tiap provinsi (bujur, lintang), untuk titik beasiswa dalam negeri.
const pusatProvinsi = <String, (double, double)>{
  'Aceh': (96.9, 4.2),
  'Sumatera Utara': (99.0, 2.4),
  'Sumatera Barat': (100.5, -0.9),
  'Riau': (101.8, 0.5),
  'Kepulauan Riau': (104.5, 0.9),
  'Jambi': (102.7, -1.6),
  'Bengkulu': (102.4, -3.6),
  'Sumatera Selatan': (104.1, -3.2),
  'Kepulauan Bangka Belitung': (106.4, -2.4),
  'Lampung': (105.0, -4.9),
  'Banten': (106.1, -6.4),
  'DKI Jakarta': (106.8, -6.2),
  'Jawa Barat': (107.6, -6.9),
  'Jawa Tengah': (110.2, -7.2),
  'DI Yogyakarta': (110.4, -7.9),
  'Jawa Timur': (112.7, -7.7),
  'Bali': (115.1, -8.4),
  'Nusa Tenggara Barat': (117.4, -8.7),
  'Nusa Tenggara Timur': (121.1, -8.7),
  'Kalimantan Barat': (111.1, -0.1),
  'Kalimantan Tengah': (113.4, -1.6),
  'Kalimantan Selatan': (115.4, -3.0),
  'Kalimantan Timur': (116.4, 0.5),
  'Kalimantan Utara': (116.2, 3.1),
  'Sulawesi Utara': (124.5, 1.2),
  'Gorontalo': (122.4, 0.7),
  'Sulawesi Tengah': (121.0, -1.2),
  'Sulawesi Barat': (119.3, -2.5),
  'Sulawesi Selatan': (120.0, -4.0),
  'Sulawesi Tenggara': (122.1, -4.1),
  'Maluku Utara': (127.8, 0.7),
  'Maluku': (129.4, -3.2),
  'Papua Barat Daya': (131.7, -1.0),
  'Papua Barat': (133.5, -2.2),
  'Papua Tengah': (136.2, -3.7),
  'Papua': (139.3, -2.7),
  'Papua Pegunungan': (139.4, -4.2),
  'Papua Selatan': (139.5, -7.1),
};

class CincinPeta {
  CincinPeta(this.derajat) : ruang = Float64List(derajat.length ~/ 2 * 3) {
    for (var i = 0; i < derajat.length ~/ 2; i++) {
      final (x, y, z) = keRuang(derajat[2 * i], derajat[2 * i + 1]);
      ruang[3 * i] = x;
      ruang[3 * i + 1] = y;
      ruang[3 * i + 2] = z;
    }
  }

  /// Bujur dan lintang berselang-seling.
  final Float64List derajat;

  /// Titik yang sama pada bola berjari-jari 1.
  final Float64List ruang;

  bool memuat(double x, double y) {
    final q = derajat;
    var ada = false;
    for (var i = 0, j = q.length - 2; i < q.length; j = i, i += 2) {
      if ((q[i + 1] > y) != (q[j + 1] > y) &&
          x < (q[j] - q[i]) * (y - q[i + 1]) / (q[j + 1] - q[i + 1]) + q[i]) {
        ada = !ada;
      }
    }
    return ada;
  }
}

class PetaDunia {
  PetaDunia(this.negara, this.pusat);

  /// Isi assets/data/dunia.json: koordinat dalam sepersepuluh derajat.
  factory PetaDunia.dariJson(String teks) {
    final j = jsonDecode(teks) as Map<String, dynamic>;
    final bentuk = j['bentuk'] as Map<String, dynamic>;
    final pusat = j['pusat'] as Map<String, dynamic>;
    return PetaDunia(
      {
        for (final e in bentuk.entries)
          e.key: [
            for (final q in e.value as List)
              CincinPeta(
                Float64List.fromList([
                  for (final v in q as List) (v as num) / 10,
                ]),
              ),
          ],
      },
      {
        for (final e in pusat.entries)
          e.key: (
            ((e.value as List)[0] as num) / 10,
            ((e.value as List)[1] as num) / 10,
          ),
      },
    );
  }

  final Map<String, List<CincinPeta>> negara;
  final Map<String, (double, double)> pusat;

  String? negaraDi(double bujur, double lintang) {
    for (final e in negara.entries) {
      for (final c in e.value) {
        // Cincin yang menyeberangi garis tanggal memakai bujur di luar -180 sampai 180.
        if (c.memuat(bujur, lintang) ||
            c.memuat(bujur + 360, lintang) ||
            c.memuat(bujur - 360, lintang)) {
          return e.key;
        }
      }
    }
    return null;
  }
}

Titik3 keRuang(double bujur, double lintang) {
  final c = math.cos(lintang * _rad);
  return (
    c * math.cos(bujur * _rad),
    c * math.sin(bujur * _rad),
    math.sin(lintang * _rad),
  );
}

/// Arah kanan, atas, dan depan layar untuk satu pandangan.
class Sumbu {
  Sumbu(Pandangan p)
    : _sa = math.sin(p.bujur * _rad),
      _ca = math.cos(p.bujur * _rad),
      _sb = math.sin(p.lintang * _rad),
      _cb = math.cos(p.lintang * _rad);

  final double _sa, _ca, _sb, _cb;

  /// x ke kanan, y ke atas, z ke arah mata; z negatif berarti di balik bola.
  Titik3 proyeksi(double a, double b, double c) => (
    -_sa * a + _ca * b,
    -_sb * _ca * a - _sb * _sa * b + _cb * c,
    _cb * _ca * a + _cb * _sa * b + _sb * c,
  );

  /// Titik pada piringan berjari-jari 1 menjadi bujur dan lintang, atau null di luar bola.
  (double, double)? balik(double x, double y) {
    final d = x * x + y * y;
    if (d > 1) return null;
    final z = math.sqrt(1 - d);
    final a = -_sa * x - _sb * _ca * y + _cb * _ca * z;
    final b = _ca * x - _sb * _sa * y + _cb * _sa * z;
    final c = _cb * y + _sb * z;
    return (math.atan2(b, a) / _rad, math.asin(c.clamp(-1.0, 1.0)) / _rad);
  }
}

class PinNegara {
  const PinNegara(this.kode, this.jumlah, this.x, this.y);

  final String kode;
  final int jumlah;
  final double x, y;
}

class KelompokPin {
  KelompokPin(this.kode, this.jumlah, this.x, this.y);

  final List<String> kode;
  int jumlah;
  final double x, y;

  double jarak(double a, double b) =>
      math.sqrt((x - a) * (x - a) + (y - b) * (y - b));
}

/// Angka yang terlalu berdekatan digabung supaya tetap terbaca dan bisa diketuk.
List<KelompokPin> kelompokkanPin(List<PinNegara> pin, double jarak) {
  final urut = [...pin]
    ..sort((a, b) {
      final j = b.jumlah.compareTo(a.jumlah);
      return j != 0 ? j : a.kode.compareTo(b.kode);
    });
  final hasil = <KelompokPin>[];
  for (final p in urut) {
    final dekat = hasil.where((k) => k.jarak(p.x, p.y) < jarak).firstOrNull;
    if (dekat == null) {
      hasil.add(KelompokPin([p.kode], p.jumlah, p.x, p.y));
    } else {
      dekat.kode.add(p.kode);
      dekat.jumlah += p.jumlah;
    }
  }
  return hasil;
}

/// Titik pada garis lengkung terdekat dari a ke b; t dari 0 sampai 1.
Titik3 antara(Titik3 a, Titik3 b, double t) {
  final w = math.acos(
    (a.$1 * b.$1 + a.$2 * b.$2 + a.$3 * b.$3).clamp(-1.0, 1.0),
  );
  if (w < 1e-4) return b;
  final p = math.sin((1 - t) * w) / math.sin(w);
  final q = math.sin(t * w) / math.sin(w);
  return (a.$1 * p + b.$1 * q, a.$2 * p + b.$2 * q, a.$3 * p + b.$3 * q);
}

/// Bujur tujuan yang ditulis ulang agar bola berputar lewat arah terdekat.
double bujurTerdekat(double dari, double ke) =>
    dari + ((ke - dari + 180) % 360) - 180;
