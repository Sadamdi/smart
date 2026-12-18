import 'package:flutter/material.dart';

import '../../features/beasiswa/domain/beasiswa.dart';
import '../../features/rekomendasi/domain/rekomendasi.dart';
import '../theme/app_theme.dart';
import 'chips.dart';
import 'cincin_skor.dart';
import 'pita_tenggat.dart';

/// Varian kartu: ringkas untuk daftar, lengkap untuk pilihan utama di Beranda.
enum VarianKartu { ringkas, lengkap }

/// Batas butir alasan dan kekurangan pada varian ringkas.
const maksRingkas = 2;

/// Kartu beasiswa untuk Jelajah, Rekomendasi, dan Beranda.
/// Memuat nama, penyelenggara, tenggat, dan bila dari mesin rekomendasi:
/// kategori, jumlah syarat terpenuhi, dan syarat yang masih kurang.
/// Estimasi peluang sengaja tidak ditampilkan (keputusan 18 Desember 2026).
class KartuBeasiswa extends StatelessWidget {
  const KartuBeasiswa({
    super.key,
    required this.beasiswa,
    this.kategori,
    this.alasan = const [],
    this.catatan = const [],
    this.kelayakan,
    this.tersimpan,
    this.onSimpan,
    required this.onBuka,
    this.sekarang,
    this.varian = VarianKartu.ringkas,
  });

  final BeasiswaRingkas beasiswa;
  final Kategori? kategori;
  final List<String> alasan;
  final List<String> catatan;

  /// Penilaian untuk kartu; bila null dipakai milik [beasiswa] (Jelajah), dan bila itu juga null tampil ikon bintang.
  final Kelayakan? kelayakan;
  final bool? tersimpan;
  final VoidCallback? onSimpan;
  final VoidCallback onBuka;
  final DateTime? sekarang;
  final VarianKartu varian;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final kel = kelayakan ?? beasiswa.kelayakan;
    final kat =
        kategori ??
        (kel?.kategori == null ? null : Kategori.dari(kel!.kategori!));
    final warnaSkor = warnaKategoriSkor(kat?.kode);
    final lengkap = varian == VarianKartu.lengkap;
    final batas = lengkap ? null : maksRingkas;
    final alasanTampil = batas == null ? alasan : alasan.take(batas).toList();
    final kurangTampil = batas == null ? catatan : catatan.take(batas).toList();
    final sisaButir =
        alasan.length -
        alasanTampil.length +
        catatan.length -
        kurangTampil.length;

    return DecoratedBox(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(Jari.kartu),
        boxShadow: bayanganKartu,
      ),
      child: Material(
        type: MaterialType.transparency,
        child: InkWell(
          borderRadius: BorderRadius.circular(Jari.kartu),
          onTap: onBuka,
          child: Ink(
            padding: EdgeInsets.all(lengkap ? 20 : 16),
            decoration: BoxDecoration(
              color: Warna.kartu,
              borderRadius: BorderRadius.circular(Jari.kartu),
              border: Border.all(color: Warna.container4),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Container(
                      width: 44,
                      height: 44,
                      margin: const EdgeInsets.only(right: 12),
                      alignment: Alignment.center,
                      decoration: BoxDecoration(
                        color: Warna.container2,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Icon(
                        Icons.school_outlined,
                        size: 24,
                        color: Warna.primary,
                      ),
                    ),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            beasiswa.nama,
                            style: t.titleMedium?.copyWith(
                              fontSize: lengkap ? 17 : 15,
                              height: 1.25,
                            ),
                            maxLines: 3,
                            overflow: TextOverflow.ellipsis,
                          ),
                          if ((beasiswa.penyelenggara ?? '').isNotEmpty) ...[
                            const SizedBox(height: 4),
                            Text(
                              beasiswa.penyelenggara!,
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: t.bodySmall,
                            ),
                          ],
                        ],
                      ),
                    ),
                    if (onSimpan != null)
                      Semantics(
                        label: tersimpan == true
                            ? 'Hapus dari tersimpan'
                            : 'Simpan beasiswa',
                        button: true,
                        child: Tooltip(
                          message: tersimpan == true
                              ? 'Hapus dari tersimpan'
                              : 'Simpan beasiswa',
                          child: InkResponse(
                            onTap: onSimpan,
                            radius: 24,
                            child: Padding(
                              padding: const EdgeInsets.all(2),
                              child: Icon(
                                tersimpan == true
                                    ? Icons.bookmark_rounded
                                    : Icons.bookmark_border_rounded,
                                size: 26,
                                color: tersimpan == true
                                    ? Warna.primary
                                    : Warna.muted,
                              ),
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
                const SizedBox(height: 14),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: [
                    if ((beasiswa.jenjang ?? '').isNotEmpty)
                      Lencana(beasiswa.jenjang!),
                    if (kat != null) Lencana.kategori(kat),
                  ],
                ),
                const SizedBox(height: 10),
                PitaTenggat(tenggat: beasiswa.tenggat, sekarang: sekarang),
                if (kel != null) ...[
                  const SizedBox(height: 10),
                  if (kel.adaSyarat)
                    Row(
                      children: [
                        TitikSyarat(
                          terpenuhi: kel.terpenuhi,
                          total: kel.total,
                          warna: warnaSkor,
                        ),
                        Flexible(
                          child: Text(
                            'Syarat terpenuhi ${kel.terpenuhi} dari ${kel.total}',
                            style: t.bodySmall?.copyWith(
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                      ],
                    )
                  else
                    Text(
                      'Syarat belum tercatat, cek laman resmi',
                      style: t.bodySmall?.copyWith(fontWeight: FontWeight.w600),
                    ),
                ],
                if (alasanTampil.isNotEmpty) ...[
                  const SizedBox(height: 12),
                  _Bagian(
                    judul: 'Kenapa sesuai',
                    ikon: Icons.check_circle_outline,
                    warna: Warna.sukses,
                    butir: alasanTampil,
                  ),
                ],
                if (kurangTampil.isNotEmpty) ...[
                  const SizedBox(height: 10),
                  _Bagian(
                    judul: 'Yang masih kurang',
                    ikon: Icons.error_outline,
                    warna: Warna.error,
                    butir: kurangTampil,
                    latar: Warna.container1,
                  ),
                ],
                if (sisaButir > 0) ...[
                  const SizedBox(height: 8),
                  Text(
                    'dan $sisaButir lainnya di halaman detail',
                    style: t.bodySmall?.copyWith(color: Warna.muted),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Bagian extends StatelessWidget {
  const _Bagian({
    required this.judul,
    required this.ikon,
    required this.warna,
    required this.butir,
    this.latar,
  });

  final String judul;
  final IconData ikon;
  final Color warna;
  final List<String> butir;
  final Color? latar;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Container(
      width: double.infinity,
      padding: latar == null ? EdgeInsets.zero : const EdgeInsets.all(10),
      decoration: latar == null
          ? null
          : BoxDecoration(
              color: latar,
              borderRadius: BorderRadius.circular(Jari.kartuDalam),
            ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            judul,
            style: t.labelSmall?.copyWith(color: Warna.muted, letterSpacing: 0),
          ),
          for (final b in butir) ...[
            const SizedBox(height: 4),
            Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Padding(
                  padding: const EdgeInsets.only(top: 1),
                  child: Icon(ikon, size: 14, color: warna),
                ),
                const SizedBox(width: 6),
                Expanded(child: Text(b, style: t.bodySmall, maxLines: 3)),
              ],
            ),
          ],
        ],
      ),
    );
  }
}
