import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/api_client.dart';
import '../../../core/cache_lokal.dart';
import '../../../core/lokal/mesin_lokal.dart';
import '../../../core/lokal/model_ai.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/chips.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/smart_app_bar.dart';
import '../data/chat_repository.dart';
import 'lampiran_ui.dart';
import 'saran_chat.dart';
import 'statistik_chat.dart';
import '../../../core/widgets/teks_markdown.dart';
import '../../pengaturan/presentation/sumber_jawaban.dart';
import '../../../core/widgets/state_widgets.dart';
import 'chat_controller.dart';

class ChatPage extends StatefulWidget {
  const ChatPage({super.key});

  @override
  State<ChatPage> createState() => _ChatPageState();
}

class _ChatPageState extends State<ChatPage> {
  final _c = Get.find<ChatController>();
  final _isi = TextEditingController();

  @override
  void initState() {
    super.initState();
    _pendengarKembali = ever(_c.pesanKembali, _isiKembali);
    _c.buka();
    unawaited(_siapkanModelAkun());
    // Model AI luring dimuat di latar belakang hanya bila mode luring aktif atau jaringan putus, bukan saat aplikasi dibuka.
    if (Get.find<MesinLokal>().aktif.value ||
        Get.find<MesinLokal>().aiLokalAktif ||
        Get.find<CacheLokal>().luring.value) {
      Get.find<PengelolaModelAi>().siapkanDiLatarBelakang();
    }
  }

  /// Model tersimpan di perangkat, tetapi data beasiswa dan profil dihapus saat keluar akun. Bila model sudah
  /// terpasang dan data akun ini belum ada, data diunduh agar model bisa dipakai.
  Future<void> _siapkanModelAkun() async {
    try {
      final ai = Get.find<PengelolaModelAi>();
      await ai.muat();
      if (ai.dipakai && !Get.find<MesinLokal>().siap) {
        await Get.find<ApiClient>().sinkronkan();
      }
    } on Object {
      // hanya persiapan; jawaban server tetap jalan
    }
  }

  late final Worker _pendengarKembali;

  void _isiKembali(String? teks) {
    if (teks == null || _isi.text.isNotEmpty) return; // ketikan baru tidak ditimpa
    _isi.text = teks;
    _isi.selection = TextSelection.collapsed(offset: teks.length);
  }

  @override
  void dispose() {
    _pendengarKembali.dispose();
    _gulir.dispose();
    _isi.dispose();
    _fokus.dispose();
    super.dispose();
  }

  final _gulir = ScrollController();
  final _fokus = FocusNode();

  /// Percakapan yang masih kosong: ajakan bertanya di tengah, latar tetap polos.
  Widget _mulai(TextTheme t) {
    final lama = _c.daftarSesi.value ?? const <SesiChat>[];
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            FilledButton.icon(
              onPressed: _c.bisaMenjawab ? _fokus.requestFocus : null,
              icon: const Icon(Icons.chat_bubble_outline_rounded),
              label: const Text('Mulai bertanya'),
            ),
            const SizedBox(height: 10),
            Text(
              'Tanyakan syarat, tenggat, atau berkas beasiswa.',
              textAlign: TextAlign.center,
              style: t.bodySmall,
            ),
            if (lama.isNotEmpty) ...[
              const SizedBox(height: 16),
              TextButton(
                onPressed: () => _c.pilihSesi(lama.first),
                child: Text(
                  'Lanjutkan: ${lama.first.judul}',
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
              TextButton(
                onPressed: () => context.push('/chat/sesi'),
                child: const Text('Lihat riwayat'),
              ),
            ],
          ],
        ),
      ),
    );
  }

  /// Gelembung jawaban yang sedang mengalir; kosong = model sedang menyiapkan jawaban.
  Widget _gelembungAlir(String teks) {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_gulir.hasClients) {
        _gulir.jumpTo(_gulir.position.maxScrollExtent);
      }
    });
    if (teks.isEmpty) {
      return Align(
        alignment: Alignment.centerLeft,
        child: Container(
          margin: const EdgeInsets.only(bottom: 8),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
          decoration: BoxDecoration(
            color: Warna.kartu,
            borderRadius: BorderRadius.circular(18),
            border: Border.all(color: Warna.container4),
          ),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              const SizedBox(
                width: 14,
                height: 14,
                child: CircularProgressIndicator(strokeWidth: 2),
              ),
              const SizedBox(width: 10),
              Text(
                'Menyiapkan jawaban',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      );
    }
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        constraints: BoxConstraints(
          maxWidth: MediaQuery.sizeOf(context).width * 0.82,
        ),
        margin: const EdgeInsets.only(bottom: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(
          color: Warna.kartu,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: Warna.container4),
        ),
        child: TeksMarkdown(teks),
      ),
    );
  }

  Future<void> _kirimPesan() async {
    final teks = _isi.text.trim();
    if (teks.isEmpty || _c.mengirim.value) return;
    // Dikosongkan sekarang juga: membuat sesi baru bisa memakan beberapa detik dan teksnya sudah tampil di gelembung.
    _isi.clear();
    await _c.kirim(teks);
  }

  Widget _gelembung(
    String teks, {
    required bool saya,
    TextStyle? gaya,
    List<({String id, String nama})> rujukan = const [],
    String sumber = 'server',
    List<({String nama, String? teks, String? path})> lampiran = const [],
  }) {
    return Align(
      alignment: saya ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: BoxConstraints(
          maxWidth: MediaQuery.sizeOf(context).width * 0.82,
        ),
        margin: const EdgeInsets.only(bottom: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(
          color: saya ? Warna.primary : Warna.kartu,
          borderRadius: BorderRadius.circular(18),
          border: saya ? null : Border.all(color: Warna.container4),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            if (saya && lampiran.isNotEmpty) ...[
              for (final l in lampiran)
                Padding(
                  padding: const EdgeInsets.only(bottom: 6),
                  child: ChipLampiranPesan(
                    nama: l.nama,
                    teks: l.teks,
                    path: l.path,
                  ),
                ),
              if (teks.trim().isNotEmpty) const SizedBox(height: 2),
            ],
            if (!saya) ...[
              Text(
                'Asisten SMART',
                style: Theme.of(context).textTheme.labelSmall?.copyWith(
                  color: Warna.primary,
                  fontWeight: FontWeight.w800,
                ),
              ),
              const SizedBox(height: 4),
            ],
            if (saya)
              Text(
                teks,
                style: (gaya ?? Theme.of(context).textTheme.bodyMedium)
                    ?.copyWith(fontSize: 14, height: 1.45, color: Colors.white),
              )
            else
              TeksMarkdown(tanpaBlokSumber(teks)),
            if (!saya) ...[
              const SizedBox(height: 8),
              Wrap(
                spacing: 10,
                runSpacing: 6,
                crossAxisAlignment: WrapCrossAlignment.center,
                children: [
                  if (rujukan.isNotEmpty)
                    ActionChip(
                      avatar: Icon(
                        Icons.menu_book_outlined,
                        size: 16,
                        color: Warna.primary,
                      ),
                      label: Text('${rujukan.length} sumber'),
                      visualDensity: VisualDensity.compact,
                      tooltip: 'Lihat sumber jawaban',
                      onPressed: () => _bukaSumber(rujukan),
                    ),
                  _LencanaSumber(sumber),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }

  Future<void> _bukaSumber(List<({String id, String nama})> rujukan) async {
    final id = await showModalBottomSheet<String>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      useSafeArea: true,
      builder: (ctx) => SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text('Sumber jawaban', style: Theme.of(ctx).textTheme.titleLarge),
            const SizedBox(height: 4),
            Text(
              'Data beasiswa SMART yang dipakai. Tautan laman resmi ada di halaman detailnya.',
              style: Theme.of(ctx).textTheme.bodySmall,
            ),
            const SizedBox(height: 14),
            for (final r in rujukan)
              BarisKartu(
                ikon: Icons.school_outlined,
                judul: r.nama,
                onTap: () => Navigator.pop(ctx, r.id),
              ),
          ],
        ),
      ),
    );
    if (id != null && mounted) context.push('/beasiswa/$id');
  }

  OutlineInputBorder _pil(Color c, [double w = 1]) => OutlineInputBorder(
    borderRadius: BorderRadius.circular(26),
    borderSide: BorderSide(color: c, width: w),
  );

  void _info(String t) =>
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(t)));

  Future<void> _menu(String k) async {
    try {
      switch (k) {
        case 'asisten':
          context.push('/pengaturan/model-ai');
        case 'memori':
          context.push('/memori');
        case 'ganti_nama':
          await _gantiNama();
        case 'hapus_sesi':
          await _hapusSesiIni();
        case 'cadang':
          _info(await _c.cadangkan());
        case 'pulih':
          _info(await _c.pulihkan());
        case 'hapus':
          await _c.hapusRiwayat();
          if (!mounted) return;
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: const Text('Riwayat dihapus'),
              persist: false,
              action: SnackBarAction(
                label: 'Urungkan',
                onPressed: () async => _info(await _c.urungkanHapus()),
              ),
            ),
          );
        case 'statistik':
          await tampilkanStatistikChat(
            context,
            awal: _c.statistikLokal(),
            muat: _c.statistik,
          );
      }
    } catch (e) {
      _info(pesanGalat(e));
    }
  }

  Future<void> _gantiNama() async {
    if (_c.sesiId.value == null) {
      _info('Kirim pesan dulu agar percakapan ini punya nama.');
      return;
    }
    final c = TextEditingController(text: _c.sesiJudul.value);
    final baru = await showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Ganti nama percakapan'),
        content: TextField(
          controller: c,
          autofocus: true,
          maxLength: 60,
          textInputAction: TextInputAction.done,
          onSubmitted: (v) => Navigator.pop(ctx, v),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Batal'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx, c.text),
            child: const Text('Simpan'),
          ),
        ],
      ),
    );
    if (baru == null || baru.trim().isEmpty) return;
    await _c.ubahJudul(baru);
  }

  Future<void> _hapusSesiIni() async {
    final id = _c.sesiId.value;
    if (id == null) return;
    final s = (_c.daftarSesi.value ?? const <SesiChat>[]).firstWhere(
      (x) => x.id == id,
      orElse: () =>
          SesiChat(id: id, judul: _c.sesiJudul.value, diubah: DateTime.now()),
    );
    await _c.hapusSesi(s);
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: const Text('Percakapan dihapus'),
        persist: false,
        action: SnackBarAction(
          label: 'Urungkan',
          onPressed: () async => _info(await _c.urungkanHapus()),
        ),
      ),
    );
  }

  /// Baris di bawah kepala halaman: percakapan yang dibuka (ketuk untuk memilih), sumber jawaban AI, baru, dan menu.
  Widget _barisSesi(TextTheme t) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(16, 0, 4, 4),
      child: Row(
        children: [
          Expanded(
            child: InkWell(
              borderRadius: BorderRadius.circular(20),
              onTap: () => context.push('/chat/sesi'),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 9,
                ),
                decoration: BoxDecoration(
                  color: Warna.kartu,
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(color: Warna.container4),
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: Text(
                        _c.sesiJudul.value,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: t.titleSmall?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                    const Icon(Icons.expand_more_rounded, size: 18),
                  ],
                ),
              ),
            ),
          ),
          const SizedBox(width: 8),
          const _PilihanAi(),
          IconButton(
            tooltip: 'Percakapan baru',
            onPressed: _c.mengirim.value ? null : _c.sesiBaru,
            icon: const Icon(Icons.add_comment_outlined),
          ),
          PopupMenuButton<String>(
            tooltip: 'Menu chat',
            onSelected: _menu,
            itemBuilder: (_) => const [
              PopupMenuItem(
                value: 'ganti_nama',
                child: Text('Ganti nama percakapan'),
              ),
              PopupMenuItem(
                value: 'hapus_sesi',
                child: Text('Hapus percakapan ini'),
              ),
              PopupMenuDivider(),
              PopupMenuItem(
                value: 'asisten',
                child: Text('Pengaturan Asisten'),
              ),
              PopupMenuItem(value: 'statistik', child: Text('Statistik chat')),
              PopupMenuItem(value: 'memori', child: Text('Memori Pintar')),
              PopupMenuItem(value: 'cadang', child: Text('Cadangkan riwayat')),
              PopupMenuItem(value: 'pulih', child: Text('Pulihkan riwayat')),
              PopupMenuItem(value: 'hapus', child: Text('Hapus semua riwayat')),
            ],
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final tersedia = _c.bisaMenjawab;
    final riwayat = _c.riwayat.state.value;
    final kirim = _c.mengirim.value;
    final galat = _c.galat.value;
    final papan =
        MediaQuery.viewInsetsOf(context).bottom >
        0; // papan ketik terbuka: sembunyikan hiasan

    return Scaffold(
      appBar: const SmartAppBar(judul: 'Asisten'),
      body: Column(
        children: [
          _barisSesi(t),
          if (!tersedia)
            Container(
              width: double.infinity,
              color: Warna.errorSoft,
              padding: const EdgeInsets.all(12),
              child: Text(
                'Asisten belum dapat menjawab saat ini. Anda tetap dapat menelusuri beasiswa dan melihat rekomendasi.',
                style: TextStyle(color: Warna.error),
              ),
            ),
          Expanded(
            child: riwayat.when(
              loading: () => const MemuatState(),
              error: (e, _) => Center(child: Text(pesanGalat(e))),
              data: (daftar) =>
                  daftar.isEmpty && _c.pesanSementara.value == null
                  ? _mulai(t)
                  : ListView(
                      controller: _gulir,
                      padding: const EdgeInsets.all(16),
                      children: [
                        for (final p in daftar) ...[
                          _gelembung(p.pesan, saya: true, lampiran: p.lampiran),
                          _gelembung(
                            p.jawaban ?? 'Belum ada jawaban.',
                            saya: false,
                            gaya: t.bodyMedium,
                            rujukan: p.rujukan,
                            sumber: p.sumber,
                          ),
                        ],
                        if (_c.pesanSementara.value != null) ...[
                          _gelembung(
                            _c.pesanSementara.value!,
                            saya: true,
                            lampiran: _c.lampiranSementara.toList(),
                          ),
                          _gelembungAlir(_c.jawabanSementara.value),
                        ],
                      ],
                    ),
            ),
          ),
          if (galat != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Text(galat, style: TextStyle(color: Warna.error)),
            ),
          if (_c.catatan.value != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Text(_c.catatan.value!, style: t.bodySmall),
            ),
          if (!papan)
            SizedBox(
              height: 42,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16),
                children: [
                  for (final q
                      in _c.saranModel.isNotEmpty && _c.lampiran.isEmpty
                          ? _c.saranModel
                          : saranBerikut(
                              riwayat.value ?? const [],
                              lampiran: _c.lampiran.isNotEmpty,
                              data: _c.saranData,
                            ))
                    Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 300),
                        child: ChipFilter(
                          label: q,
                          terpilih: false,
                          onTap: () {
                            _isi.text = q;
                            _kirimPesan();
                          },
                        ),
                      ),
                    ),
                ],
              ),
            ),
          if (_c.lampiran.isNotEmpty || _c.mengunggah.value) ...[
            SizedBox(
              height: 60,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 16),
                children: [
                  for (final l in _c.lampiran)
                    Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: KartuLampiran(
                        nama: l.nama,
                        ukuran: l.ukuran,
                        status: l.catatan,
                        onHapus: () => _c.lepas(l),
                        onTap: () => tampilkanPratinjauLampiran(
                          context,
                          nama: l.nama,
                          teks: l.teks,
                          path: l.pathAsli,
                        ),
                      ),
                    ),
                  if (_c.mengunggah.value)
                    Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: KartuLampiran(
                        nama: _c.mengunggahNama.value ?? 'Berkas',
                        membaca: true,
                      ),
                    ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 0),
              child: Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  '${_c.lampiran.length}/$lampiranMaksBerkas berkas  ·  maks ${ukuranTeks(lampiranMaksByte)} per berkas',
                  style: t.bodySmall?.copyWith(fontSize: 11),
                ),
              ),
            ),
          ],
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
              child: Row(
                children: [
                  IconButton(
                    tooltip:
                        'Lampirkan berkas (maks $lampiranMaksBerkas berkas, ${ukuranTeks(lampiranMaksByte)} per berkas). ${ChatController.keteranganJenis}',
                    onPressed:
                        kirim ||
                            _c.lampiran.length >= ChatController.lampiranMaks
                        ? null
                        : _c.lampirkan,
                    icon: Icon(Icons.attach_file_rounded, color: Warna.primary),
                  ),
                  Expanded(
                    child: TextField(
                      controller: _isi,
                      focusNode: _fokus,
                      minLines: 1,
                      maxLines: 4,
                      textInputAction: TextInputAction.send,
                      onSubmitted: (_) => _kirimPesan(),
                      decoration: InputDecoration(
                        hintText: 'Tulis pertanyaanmu',
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 20,
                          vertical: 16,
                        ),
                        border: _pil(Warna.outline),
                        enabledBorder: _pil(Warna.outline),
                        focusedBorder: _pil(Warna.primary, 2),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  IconButton.filled(
                    tooltip: kirim ? 'Hentikan jawaban' : 'Kirim',
                    style: IconButton.styleFrom(
                      backgroundColor: Warna.primary,
                      foregroundColor: Warna.putih,
                      minimumSize: const Size(48, 52),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(20),
                      ),
                    ),
                    onPressed: kirim ? _c.hentikan : _kirimPesan,
                    icon: Icon(kirim ? Icons.stop_rounded : Icons.send),
                  ),
                ],
              ),
            ),
          ),
          if (!papan)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: FittedBox(
                fit: BoxFit.scaleDown,
                child: Text(
                  'Jawaban AI bisa keliru dan bukan jaminan diterima beasiswa.',
                  maxLines: 1,
                  style: t.bodySmall?.copyWith(
                    fontSize: 11,
                    color: Warna.muted,
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

/// Penanda asal jawaban: server, model AI di ponsel, atau data lokal.
class _LencanaSumber extends StatelessWidget {
  const _LencanaSumber(this.sumber);

  final String sumber;

  @override
  Widget build(BuildContext context) {
    final (ikon, teks) = switch (sumber) {
      'ponsel' => (Icons.smartphone_rounded, 'Dijawab model AI di ponsel'),
      'lokal' => (Icons.storage_rounded, 'Dijawab dari data di ponsel'),
      _ => (Icons.cloud_outlined, 'Dijawab layanan AI server'),
    };
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(ikon, size: 14, color: Warna.muted),
        const SizedBox(width: 4),
        Flexible(
          child: Text(teks, style: Theme.of(context).textTheme.labelSmall),
        ),
      ],
    );
  }
}

/// Pilihan sumber jawaban di kepala halaman: Otomatis, Ponsel, atau Server (panel penjelasan saat ditekan).
class _PilihanAi extends StatelessWidget {
  const _PilihanAi();

  static const _label = {
    'otomatis': ('Otomatis', Icons.auto_awesome_rounded),
    'ponsel': ('Di ponsel', Icons.smartphone_rounded),
    'server': ('Server', Icons.cloud_outlined),
  };

  @override
  Widget build(BuildContext context) {
    final mesin = Get.find<MesinLokal>();
    return ListenableBuilder(
      listenable: Listenable.merge([mesin.modeAi, mesin.aktif]),
      builder: (context, _) {
        // Mode luring tidak menghubungi server, jadi jawaban selalu dari ponsel.
        final kunci = mesin.aktif.value ? 'ponsel' : mesin.modeAi.value;
        final (teks, ikon) = _label[kunci]!;
        return Padding(
          padding: const EdgeInsets.only(right: 4),
          child: ActionChip(
            avatar: Icon(ikon, size: 16, color: Warna.primary),
            label: Text(teks),
            labelStyle: const TextStyle(fontWeight: FontWeight.w700),
            visualDensity: VisualDensity.compact,
            onPressed: () => _buka(context, mesin),
          ),
        );
      },
    );
  }

  void _buka(BuildContext context, MesinLokal mesin) {
    showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      builder: (ctx) => SafeArea(
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              PilihanSumberJawaban(onDipilih: () => Navigator.pop(ctx)),
              ListTile(
                leading: const Icon(Icons.tune),
                title: Text(
                  'Pengaturan Asisten',
                  style: Theme.of(ctx).textTheme.titleSmall
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
                subtitle: const Text('Unduh model dan mode luring'),
                trailing: const Icon(Icons.chevron_right),
                onTap: () {
                  Navigator.pop(ctx);
                  context.push('/pengaturan/model-ai');
                },
              ),
              const SizedBox(height: 8),
            ],
          ),
        ),
      ),
    );
  }
}
