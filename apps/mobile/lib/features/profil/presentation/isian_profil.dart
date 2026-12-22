import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/theme/app_theme.dart';
import 'profil_controller.dart';

/// Komponen isian profil yang dipakai bersama oleh profil mahasiswa dan data diri dosen.

/// Negara bawaan domisili; provinsi hanya berlaku bila negara ini.
const negaraAsal = 'Indonesia';

/// Judul kartu dengan garis emas di kiri, seperti di web.
class JudulBagianProfil extends StatelessWidget {
  const JudulBagianProfil(this.judul, {super.key});

  final String judul;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Row(
      children: [
        Container(
          width: 4,
          height: 20,
          decoration: BoxDecoration(
            color: const Color(0xFFF5B73B),
            borderRadius: BorderRadius.circular(Jari.bulat),
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: Semantics(
            header: true,
            child: Text(judul, style: t.titleMedium),
          ),
        ),
      ],
    );
  }
}

BoxDecoration hiasanKartuProfil() => BoxDecoration(
  color: Warna.kartu,
  borderRadius: BorderRadius.circular(20),
  border: Border.all(color: Warna.container4),
  boxShadow: bayanganKartu,
);

class KolomIsian extends StatelessWidget {
  const KolomIsian(
    this.c,
    this.label, {
    this.validator,
    this.angka = false,
    this.hint,
    super.key,
  });

  final TextEditingController c;
  final String label;
  final String? Function(String?)? validator;
  final bool angka;
  final String? hint;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: c,
        validator: validator,
        keyboardType: angka
            ? const TextInputType.numberWithOptions(decimal: true)
            : TextInputType.text,
        decoration: InputDecoration(labelText: label, hintText: hint),
      ),
    );
  }
}

/// Pilihan dengan daftar tetap.
class PilihanIsian extends StatelessWidget {
  const PilihanIsian({
    super.key,
    required this.label,
    required this.nilai,
    required this.pilihan,
    required this.onChanged,
  });

  final String label;
  final String? nilai;
  final List<String> pilihan;
  final ValueChanged<String?> onChanged;

  @override
  Widget build(BuildContext context) {
    // Nilai yang tidak ada di daftar (mis. daftar gagal dimuat) tetap ditampilkan agar tidak hilang diam-diam.
    final daftar = [
      if (nilai != null && !pilihan.contains(nilai)) nilai!,
      ...pilihan,
    ];
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: DropdownButtonFormField<String>(
        key: ValueKey('$label|${daftar.length}'),
        initialValue: nilai,
        isExpanded: true,
        decoration: InputDecoration(labelText: label),
        items: [
          for (final x in daftar)
            DropdownMenuItem(
              value: x,
              child: Text(x, overflow: TextOverflow.ellipsis),
            ),
        ],
        onChanged: onChanged,
      ),
    );
  }
}

/// Domisili: negara, provinsi (hanya Indonesia), dan kota. Daftar negara dan provinsi milik [ProfilController];
/// layar pemakai memanggil `wilayah.pastikan()` sebelum menampilkannya.
class IsianDomisili extends StatelessWidget {
  const IsianDomisili({
    super.key,
    required this.negara,
    required this.provinsi,
    required this.kota,
    required this.onUbah,
  });

  final String negara;
  final String? provinsi;
  final TextEditingController kota;

  /// Negara dan provinsi terbaru; provinsi kosong bila negara bukan Indonesia.
  final void Function(String negara, String? provinsi) onUbah;

  @override
  Widget build(BuildContext context) => Obx(() {
    final wilayah = Get.find<ProfilController>().wilayah;
    final status = wilayah.state.value;
    final ref = status.data;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (status.memuat && ref == null)
          const Padding(
            padding: EdgeInsets.only(bottom: 12),
            child: LinearProgressIndicator(),
          ),
        if (status.adaGalat)
          Padding(
            padding: const EdgeInsets.only(bottom: 12),
            child: Row(
              children: [
                Expanded(
                  child: Text(
                    'Daftar negara dan provinsi belum termuat.',
                    style: TextStyle(color: Warna.error),
                  ),
                ),
                TextButton(
                  onPressed: wilayah.muat,
                  child: const Text('Coba lagi'),
                ),
              ],
            ),
          ),
        PilihanIsian(
          label: 'Negara domisili *',
          nilai: negara,
          pilihan: ref?.negara ?? const [],
          onChanged: (v) {
            final n = v ?? negaraAsal;
            onUbah(n, n == negaraAsal ? provinsi : null);
          },
        ),
        if (negara == negaraAsal)
          PilihanIsian(
            label: 'Provinsi (opsional)',
            nilai: provinsi,
            pilihan: ref?.provinsi ?? const [],
            onChanged: (v) => onUbah(negara, v),
          ),
        KolomIsian(
          kota,
          'Kota atau kabupaten *',
          validator: (v) => (v ?? '').trim().length > 120
              ? 'Kota paling banyak 120 karakter.'
              : null,
        ),
      ],
    );
  });
}

/// Satu kartu berisi beberapa pasang label dan nilai, dipisah garis tipis.
class KartuDataProfil extends StatelessWidget {
  const KartuDataProfil({super.key, required this.judul, required this.baris});

  final String judul;
  final List<(String, String?)> baris;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 14, 16, 6),
      decoration: hiasanKartuProfil(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          JudulBagianProfil(judul),
          const SizedBox(height: 4),
          for (final (i, b) in baris.indexed) ...[
            if (i > 0) const Divider(),
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 10),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    flex: 4,
                    child: Text(
                      b.$1,
                      style: t.bodySmall?.copyWith(fontSize: 13),
                    ),
                  ),
                  Expanded(
                    flex: 6,
                    child: Text(
                      (b.$2 == null || b.$2!.isEmpty) ? 'Belum diisi' : b.$2!,
                      textAlign: TextAlign.end,
                      style: (b.$2 == null || b.$2!.isEmpty)
                          ? t.bodySmall
                          : t.titleSmall?.copyWith(fontWeight: FontWeight.w600),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }
}
