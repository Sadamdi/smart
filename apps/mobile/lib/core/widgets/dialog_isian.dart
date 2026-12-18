import 'package:flutter/material.dart';

/// Dialog satu kolom teks. Pengendali teksnya dimiliki dialog ini dan dilepas di
/// [State.dispose], setelah animasi tutup selesai, sehingga pemanggil tidak perlu
/// membuat atau melepas pengendali sendiri. Mengembalikan teks yang sudah dirapikan,
/// atau null bila dibatalkan.
class DialogIsian extends StatefulWidget {
  const DialogIsian({
    super.key,
    required this.judul,
    this.tombol = 'Simpan',
    this.petunjuk,
    this.label,
    this.awal = '',
    this.panjangMaks,
    this.barisMaks = 1,
    this.kunciKolom,
  });

  final String judul;
  final String tombol;
  final String? petunjuk;
  final String? label;
  final String awal;
  final int? panjangMaks;
  final int barisMaks;
  final Key? kunciKolom;

  @override
  State<DialogIsian> createState() => _DialogIsianState();
}

class _DialogIsianState extends State<DialogIsian> {
  late final _isian = TextEditingController(text: widget.awal);

  @override
  void dispose() {
    _isian.dispose();
    super.dispose();
  }

  void _kirim() => Navigator.pop(context, _isian.text.trim());

  @override
  Widget build(BuildContext context) => AlertDialog(
    title: Text(widget.judul),
    content: TextField(
      key: widget.kunciKolom,
      controller: _isian,
      autofocus: true,
      maxLength: widget.panjangMaks,
      maxLines: widget.barisMaks,
      textCapitalization: TextCapitalization.sentences,
      decoration: InputDecoration(
        labelText: widget.label,
        hintText: widget.petunjuk,
      ),
      onSubmitted: widget.barisMaks == 1 ? (_) => _kirim() : null,
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Batal'),
      ),
      FilledButton(onPressed: _kirim, child: Text(widget.tombol)),
    ],
  );
}
