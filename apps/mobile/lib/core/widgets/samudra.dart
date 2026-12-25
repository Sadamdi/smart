import 'package:flutter/material.dart';
import 'package:flutter_svg/flutter_svg.dart';

import '../../features/beasiswa/domain/beasiswa.dart';
import '../format.dart';
import '../theme/app_theme.dart';
import 'gambar_beasiswa.dart';
import 'tombol_bulat.dart';

/// Komponen bersama gaya Samudra (design/revamp/dasar.py).

BoxDecoration hiasKartu({double sudut = 18, Color? warna, Color? tepi}) =>
    BoxDecoration(
      color: warna ?? Warna.kartu,
      borderRadius: BorderRadius.circular(sudut),
      border: tepi == null ? null : Border.all(color: tepi, width: 2),
      boxShadow: Warna.gelap
          ? const []
          : const [
              BoxShadow(
                color: Color(0x122A1F6A),
                offset: Offset(0, 2),
                blurRadius: 12,
              ),
            ],
    );

/// Kepala layar anak: tombol kembali bulat, judul, dan aksi di kanan.
class KepalaHalaman extends StatelessWidget implements PreferredSizeWidget {
  const KepalaHalaman(this.judul, {super.key, this.aksi = const []});

  final String judul;
  final List<Widget> aksi;

  @override
  Size get preferredSize => const Size.fromHeight(64);

  @override
  Widget build(BuildContext context) => AppBar(
    toolbarHeight: 64,
    leadingWidth: 68,
    leading: Center(child: TombolBulat.kembali(context)),
    titleSpacing: 4,
    title: Text(judul, style: Theme.of(context).textTheme.titleLarge),
    actions: [...aksi, const SizedBox(width: 12)],
  );
}

/// Kotak berikon 40 dp di depan baris menu.
class UbinIkon extends StatelessWidget {
  const UbinIkon(this.ikon, {super.key, this.warna, this.latar});

  final IconData ikon;
  final Color? warna;
  final Color? latar;

  @override
  Widget build(BuildContext context) => Container(
    width: 40,
    height: 40,
    decoration: BoxDecoration(
      color: latar ?? Warna.container4,
      borderRadius: BorderRadius.circular(13),
    ),
    child: Icon(ikon, size: 21, color: warna ?? Warna.primary),
  );
}

/// Baris kartu: depan, judul, keterangan, dan ekor. Dipakai menu, tindakan, dan daftar pendek.
class BarisKartu extends StatelessWidget {
  const BarisKartu({
    super.key,
    required this.judul,
    this.keterangan,
    this.ikon,
    this.depan,
    this.ekor,
    this.onTap,
    this.warnaIkon,
    this.latarIkon,
    this.tepi,
  });

  final String judul;
  final String? keterangan;
  final IconData? ikon;
  final Widget? depan;

  /// Bila null dan [onTap] ada, tampil panah.
  final Widget? ekor;
  final VoidCallback? onTap;
  final Color? warnaIkon;
  final Color? latarIkon;
  final Color? tepi;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final muka =
        depan ??
        (ikon == null
            ? null
            : UbinIkon(ikon!, warna: warnaIkon, latar: latarIkon));
    final akhir =
        ekor ??
        (onTap == null
            ? null
            : Icon(Icons.arrow_forward_rounded, size: 18, color: Warna.navy));
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: DecoratedBox(
        decoration: hiasKartu(tepi: tepi),
        child: Material(
          type: MaterialType.transparency,
          child: InkWell(
            borderRadius: BorderRadius.circular(18),
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  if (muka != null) ...[muka, const SizedBox(width: 12)],
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(judul, style: t.titleSmall),
                        if (keterangan != null)
                          Text(keterangan!, style: t.bodySmall),
                      ],
                    ),
                  ),
                  if (akhir != null) ...[const SizedBox(width: 8), akhir],
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Baris beasiswa: gambar berinisial, nama, penyelenggara, sisa hari, jumlah syarat, dan bookmark.
class BarisBeasiswa extends StatelessWidget {
  const BarisBeasiswa({
    super.key,
    required this.beasiswa,
    required this.onBuka,
    this.tersimpan,
    this.onSimpan,
    this.sekarang,
  });

  final BeasiswaRingkas beasiswa;
  final VoidCallback onBuka;
  final bool? tersimpan;
  final VoidCallback? onSimpan;
  final DateTime? sekarang;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final tenggat = beasiswa.tenggat;
    final sisa = tenggat == null ? null : sisaHari(tenggat, sekarang: sekarang);
    final kel = beasiswa.kelayakan;
    final genting = sisa != null && sisa >= 0 && sisa <= 7;
    Widget butir(IconData ikon, String teks, {bool merah = false}) => Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(ikon, size: 14, color: merah ? Warna.error : Warna.primary),
        const SizedBox(width: 4),
        Text(
          teks,
          style: t.bodySmall?.copyWith(
            color: merah ? Warna.error : Warna.muted,
            fontWeight: merah ? FontWeight.w700 : FontWeight.w500,
          ),
        ),
      ],
    );
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: DecoratedBox(
        decoration: hiasKartu(),
        child: Material(
          type: MaterialType.transparency,
          child: InkWell(
            borderRadius: BorderRadius.circular(18),
            onTap: onBuka,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(12, 12, 4, 12),
              child: Row(
                children: [
                  GambarBeasiswa(beasiswa, ukuran: 56),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          beasiswa.nama,
                          style: t.titleSmall,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),
                        if ((beasiswa.penyelenggara ?? '').isNotEmpty)
                          Text(
                            beasiswa.penyelenggara!,
                            style: t.bodySmall,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        const SizedBox(height: 4),
                        Wrap(
                          spacing: 10,
                          children: [
                            butir(
                              Icons.schedule_rounded,
                              sisa == null
                                  ? 'Tanpa tenggat'
                                  : sisa < 0
                                  ? 'Ditutup'
                                  : sisa == 0
                                  ? 'Hari ini'
                                  : '$sisa hari',
                              merah: genting,
                            ),
                            if (kel != null && kel.adaSyarat)
                              butir(
                                Icons.check_rounded,
                                '${kel.terpenuhi}/${kel.total} syarat',
                              ),
                          ],
                        ),
                      ],
                    ),
                  ),
                  if (onSimpan != null)
                    IconButton(
                      tooltip: tersimpan == true
                          ? 'Hapus dari tersimpan'
                          : 'Simpan beasiswa',
                      onPressed: onSimpan,
                      icon: Icon(
                        tersimpan == true
                            ? Icons.bookmark_rounded
                            : Icons.bookmark_border_rounded,
                        color: tersimpan == true
                            ? Warna.tandaSimpan
                            : Warna.navy,
                      ),
                    )
                  else
                    const SizedBox(width: 8),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Kotak cari membulat dengan tombol saring.
class KotakCari extends StatelessWidget {
  const KotakCari({
    super.key,
    required this.petunjuk,
    this.pengendali,
    this.onUbah,
    this.onTap,
    this.onSaring,
    this.fokus,
    this.otomatisFokus = false,
    this.onKirim,
    this.onHapus,
  });

  final FocusNode? fokus;
  final bool otomatisFokus;
  final ValueChanged<String>? onKirim;

  /// Bila diisi, tampil tombol silang untuk mengosongkan kotak.
  final VoidCallback? onHapus;

  final String petunjuk;
  final TextEditingController? pengendali;
  final ValueChanged<String>? onUbah;

  /// Bila diisi, kotak hanya menjadi tombol (Beranda).
  final VoidCallback? onTap;
  final VoidCallback? onSaring;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: hiasKartu(),
    child: TextField(
      controller: pengendali,
      focusNode: fokus,
      autofocus: otomatisFokus,
      onChanged: onUbah,
      onSubmitted: onKirim,
      onTap: onTap,
      readOnly: onTap != null,
      textInputAction: TextInputAction.search,
      decoration: InputDecoration(
        hintText: petunjuk,
        prefixIcon: const Icon(Icons.search_rounded),
        suffixIcon: onHapus != null
            ? IconButton(
                tooltip: 'Kosongkan pencarian',
                onPressed: onHapus,
                icon: const Icon(Icons.close_rounded, size: 20),
              )
            : onSaring == null
            ? null
            : Padding(
                padding: const EdgeInsets.all(6),
                child: IconButton.filled(
                  tooltip: 'Saring',
                  onPressed: onSaring,
                  icon: const Icon(Icons.filter_alt_outlined, size: 18),
                  style: IconButton.styleFrom(
                    backgroundColor: Warna.aksi,
                    foregroundColor: Warna.diAksi,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
              ),
        fillColor: Colors.transparent,
        border: InputBorder.none,
        enabledBorder: InputBorder.none,
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(18),
          borderSide: BorderSide(color: Warna.primary, width: 2),
        ),
      ),
    ),
  );
}

/// Spanduk ajakan bergradien dengan ilustrasi di kanan.
class Spanduk extends StatelessWidget {
  const Spanduk({
    super.key,
    required this.judul,
    required this.isi,
    required this.gambar,
    this.label,
    this.onTap,
    this.ikon = Icons.arrow_forward_rounded,
    this.bawah,
  });

  final String judul;
  final String isi;

  /// Nama berkas di assets/gambar tanpa akhiran.
  final String gambar;
  final String? label;
  final VoidCallback? onTap;
  final IconData ikon;
  final Widget? bawah;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.fromLTRB(18, 18, 10, 18),
      decoration: BoxDecoration(
        gradient: Gradien.senja,
        borderRadius: BorderRadius.circular(24),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  judul,
                  style: t.titleLarge?.copyWith(
                    fontSize: 19,
                    color: Warna.putih,
                  ),
                ),
                const SizedBox(height: 4),
                Text(isi, style: t.bodySmall?.copyWith(color: Warna.heroTeks)),
                ?bawah,
                if (label != null) ...[
                  const SizedBox(height: 12),
                  FilledButton.icon(
                    onPressed: onTap,
                    icon: Icon(ikon, size: 18),
                    label: Text(label!),
                    style: FilledButton.styleFrom(
                      minimumSize: const Size(0, 44),
                    ),
                  ),
                ],
              ],
            ),
          ),
          const SizedBox(width: 6),
          ExcludeSemantics(
            child: SvgPicture.asset('assets/gambar/$gambar.svg', width: 108),
          ),
        ],
      ),
    );
  }
}

/// Deretan kategori bulat (jenjang, luar negeri, segera).
class DeretKategori extends StatelessWidget {
  const DeretKategori(this.butir, {super.key});

  final List<(IconData, String, VoidCallback)> butir;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        for (final (ikon, label, tekan) in butir)
          Expanded(
            child: Semantics(
              button: true,
              child: InkWell(
                borderRadius: BorderRadius.circular(18),
                onTap: tekan,
                child: Column(
                  children: [
                    Container(
                      width: 56,
                      height: 56,
                      decoration: hiasKartu(),
                      child: Icon(ikon, color: Warna.primary),
                    ),
                    const SizedBox(height: 6),
                    Text(
                      label,
                      style: t.bodySmall,
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            ),
          ),
      ],
    );
  }
}

/// Ubin angka: ikon, angka besar, label.
class UbinAngka extends StatelessWidget {
  const UbinAngka(this.ikon, this.angka, this.label, {super.key, this.onTap});

  final IconData ikon;
  final String angka;
  final String label;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return DecoratedBox(
      decoration: hiasKartu(),
      child: Material(
        type: MaterialType.transparency,
        child: InkWell(
          borderRadius: BorderRadius.circular(18),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(ikon, size: 20, color: Warna.primary),
                const SizedBox(height: 6),
                Text(angka, style: t.headlineMedium?.copyWith(fontSize: 24)),
                Text(label, style: t.bodySmall, maxLines: 2),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Deretan ubin angka sama lebar dan sama tinggi.
class DeretAngka extends StatelessWidget {
  const DeretAngka(this.ubin, {super.key});

  final List<Widget> ubin;

  @override
  Widget build(BuildContext context) => IntrinsicHeight(
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final (i, u) in ubin.indexed) ...[
          if (i > 0) const SizedBox(width: 10),
          Expanded(child: u),
        ],
      ],
    ),
  );
}

/// Inisial nama dalam lingkaran.
class Avatar extends StatelessWidget {
  const Avatar(this.nama, {super.key, this.ukuran = 44});

  final String nama;
  final double ukuran;

  @override
  Widget build(BuildContext context) {
    final kata = nama.trim().split(RegExp(r'\s+')).where((k) => k.isNotEmpty);
    final inisial = kata.take(2).map((k) => k[0].toUpperCase()).join();
    return Container(
      width: ukuran,
      height: ukuran,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: Warna.container4,
        shape: BoxShape.circle,
      ),
      child: Text(inisial, style: Theme.of(context).textTheme.titleSmall),
    );
  }
}

String salam([DateTime? sekarang]) {
  final j = (sekarang ?? DateTime.now()).hour;
  if (j < 11) return 'Selamat pagi';
  if (j < 15) return 'Selamat siang';
  if (j < 19) return 'Selamat sore';
  return 'Selamat malam';
}
