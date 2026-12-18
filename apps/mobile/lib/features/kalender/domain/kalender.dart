import '../../../core/format.dart';
import '../../beasiswa/domain/beasiswa.dart';

class Acara {
  const Acara({
    required this.jenis,
    required this.tanggal,
    required this.judul,
    required this.refId,
    required this.selesai,
    this.kategori,
  });

  final String jenis; // tenggat, tugas, atau rekomendasi
  final String? kategori;
  final DateTime tanggal;
  final String judul;
  final String refId;
  final bool selesai;

  bool get tenggat => jenis != 'tugas';
  bool get rekomendasi => jenis == 'rekomendasi';

  factory Acara.fromJson(Map<String, dynamic> j) => Acara(
    jenis: j['jenis'] as String,
    tanggal: urai(j['tanggal'] as String?) ?? DateTime.now(),
    judul: j['judul'] as String,
    refId: j['ref_id'] as String,
    selesai: (j['selesai'] ?? false) as bool,
    kategori: j['kategori'] as String?,
  );
}

class BerkasChecklist {
  const BerkasChecklist({
    required this.id,
    required this.namaBerkas,
    required this.selesai,
  });

  final String id;
  final String namaBerkas;
  final bool selesai;

  BerkasChecklist ubah(bool selesai) =>
      BerkasChecklist(id: id, namaBerkas: namaBerkas, selesai: selesai);

  factory BerkasChecklist.fromJson(Map<String, dynamic> j) => BerkasChecklist(
    id: j['id'] as String,
    namaBerkas: j['nama_berkas'] as String,
    selesai: (j['selesai'] ?? false) as bool,
  );
}

class ChecklistBeasiswa {
  const ChecklistBeasiswa({required this.beasiswa, required this.berkas});

  final BeasiswaRingkas beasiswa;
  final List<BerkasChecklist> berkas;

  int get jumlahSelesai => berkas.where((b) => b.selesai).length;

  factory ChecklistBeasiswa.fromJson(Map<String, dynamic> j) =>
      ChecklistBeasiswa(
        beasiswa: BeasiswaRingkas.fromJson(
          j['beasiswa'] as Map<String, dynamic>,
        ),
        berkas: [
          for (final x in (j['berkas'] as List? ?? []))
            BerkasChecklist.fromJson(x as Map<String, dynamic>),
        ],
      );
}

class Tugas {
  const Tugas({
    required this.id,
    required this.judul,
    required this.tanggal,
    required this.selesai,
  });

  final String id;
  final String judul;
  final DateTime tanggal;
  final bool selesai;

  factory Tugas.fromJson(Map<String, dynamic> j) => Tugas(
    id: j['id'] as String,
    judul: j['judul'] as String,
    tanggal: urai(j['tanggal'] as String?) ?? DateTime.now(),
    selesai: (j['selesai'] ?? false) as bool,
  );
}

/// Ringkasan angka untuk bagian atas Kalender.
class RingkasanKalender {
  const RingkasanKalender({
    required this.tenggatDekat,
    required this.berkasSiap,
    required this.berkasTotal,
    required this.tugasAktif,
  });

  /// Tenggat beasiswa (tersimpan atau rekomendasi) dari hari ini sampai tujuh hari ke depan.
  final int tenggatDekat;
  final int berkasSiap;
  final int berkasTotal;

  /// Tugas pribadi yang belum dicentang selesai.
  final int tugasAktif;

  factory RingkasanKalender.hitung(
    List<Acara> acara,
    List<ChecklistBeasiswa> checklist, {
    DateTime? sekarang,
  }) {
    final n = sekarang ?? DateTime.now();
    final hariIni = DateTime(n.year, n.month, n.day);
    final batas = hariIni.add(const Duration(days: 7));
    var siap = 0;
    var total = 0;
    for (final c in checklist) {
      siap += c.jumlahSelesai;
      total += c.berkas.length;
    }
    return RingkasanKalender(
      tenggatDekat: acara.where((a) {
        if (!a.tenggat) return false;
        final d = DateTime(a.tanggal.year, a.tanggal.month, a.tanggal.day);
        return !d.isBefore(hariIni) && !d.isAfter(batas);
      }).length,
      berkasSiap: siap,
      berkasTotal: total,
      tugasAktif: acara.where((a) => !a.tenggat && !a.selesai).length,
    );
  }
}
