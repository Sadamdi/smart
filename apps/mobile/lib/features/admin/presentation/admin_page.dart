import 'dart:async';

import 'package:flutter/material.dart';
import 'package:get/get.dart';

import '../../../core/widgets/laut.dart';
import '../../../core/widgets/pemandangan.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/dependensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/widgets/ilustrasi_gerak.dart';
import '../../../core/widgets/state_widgets.dart';
import '../../../core/widgets/tombol_bulat.dart';
import '../../../core/widgets/tombol_profil.dart';
import '../data/admin_repository.dart';
import 'kelola_akses.dart';

/// Panel admin ringan: Ringkasan (pekerjaan yang menunggu), Antrean validasi (terbitkan atau tolak), dan Sumber
/// (saklar aktif dan Pantau sekarang). Ubah data beasiswa yang rinci tetap di web.
class AdminPage extends StatefulWidget {
  const AdminPage({super.key});

  @override
  State<AdminPage> createState() => _AdminPageState();
}

class _AdminPageState extends State<AdminPage>
    with SingleTickerProviderStateMixin {
  late final TabController _tab = TabController(
    length: TabAdmin.values.length,
    vsync: this,
  );
  AdminRepository get _repo => Get.find<AdminRepository>();

  LaporanAdmin? _laporan;
  List<AntreanAdmin>? _antrean;
  List<SumberAdmin>? _sumber;
  List<PengajuanPeran>? _pengajuan;
  Object? _galatPengajuan;
  Object? _galat;
  bool _memuat = true;

  @override
  void initState() {
    super.initState();
    _muat();
  }

  @override
  void dispose() {
    _tab.dispose();
    super.dispose();
  }

  /// Pengajuan peran dimuat terpisah agar galatnya tidak menutup tab lain.
  Future<void> _muatPengajuan() async {
    try {
      final p = await _repo.pengajuan();
      if (mounted) {
        setState(() {
          _pengajuan = p;
          _galatPengajuan = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _galatPengajuan = e);
    }
  }

  Future<void> _muat() async {
    setState(() {
      _memuat = true;
      _galat = null;
    });
    unawaited(_muatPengajuan());
    try {
      final hasil = await Future.wait([
        _repo.laporan(),
        _repo.antrean(),
        _repo.sumber(),
      ]);
      if (!mounted) return;
      setState(() {
        _laporan = hasil[0] as LaporanAdmin;
        _antrean = hasil[1] as List<AntreanAdmin>;
        _sumber = hasil[2] as List<SumberAdmin>;
        _memuat = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _galat = e;
        _memuat = false;
      });
    }
  }

  Future<void> _jalankan(Future<void> Function() aksi, String berhasil) async {
    final pesan = ScaffoldMessenger.of(context);
    try {
      await aksi();
      pesan.showSnackBar(SnackBar(content: Text(berhasil)));
    } catch (e) {
      pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
    }
    await _muat();
  }

  Future<void> _tolak(AntreanAdmin a) async {
    final teks = await showDialog<String>(
      context: context,
      builder: (_) => const DialogAlasan(
        judul: 'Tolak beasiswa',
        tombol: 'Tolak',
        panjangMaks: 300,
        petunjuk: 'Contoh: laman menolak robot (403)',
      ),
    );
    if (teks == null || !mounted) return;
    if (teks.length < 3) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Alasan penolakan wajib diisi.')),
      );
      return;
    }
    await _jalankan(() => _repo.tolak(a.id, teks), 'Beasiswa ditolak.');
  }

  Future<void> _putuskan(PengajuanPeran p, {required bool setujui}) async {
    String? catatan;
    if (!setujui) {
      catatan = await showDialog<String>(
        context: context,
        builder: (_) => const DialogAlasan(
          judul: 'Tolak pengajuan',
          tombol: 'Kirim penolakan',
          panjangMaks: 500,
          petunjuk: 'Agar pemohon tahu langkah berikutnya',
          kunci: Key('catatan-tolak'),
        ),
      );
      if (catatan == null || !mounted) return;
      if (catatan.isEmpty) {
        // Pesan sebelumnya disingkirkan agar peringatan ini langsung terlihat.
        ScaffoldMessenger.of(context)
          ..removeCurrentSnackBar()
          ..showSnackBar(
            const SnackBar(content: Text('Alasan penolakan wajib diisi.')),
          );
        return;
      }
    }
    await _jalankan(
      () => _repo.putuskan(p.id, setujui: setujui, catatan: catatan),
      setujui ? 'Pengajuan disetujui.' : 'Pengajuan ditolak.',
    );
  }

  Widget _daftarPengajuan(TextTheme t) {
    final daftar = _pengajuan;
    if (daftar == null) {
      return _galatPengajuan == null
          ? const MemuatState(baris: 2)
          : GalatState(
              pesan: pesanGalat(_galatPengajuan!),
              cobaLagi: _muatPengajuan,
            );
    }
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _bantuan('Pengajuan admin instansi', const [
          'Periksa nama instansi dan surel pemohon sebelum menyetujui.',
          'Bila ragu, hubungi kontak resmi instansi terlebih dahulu.',
        ]),
        if (daftar.isEmpty)
          const KosongState(
            judul: 'Tidak ada pengajuan',
            pesan:
                'Pengajuan admin instansi yang menunggu akan tampil di sini.',
            ikon: Icons.verified_user_outlined,
          ),
        for (final p in daftar)
          Container(
            margin: const EdgeInsets.only(bottom: 12),
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: Warna.kartu,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: Warna.container4),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(p.namaInstansi, style: t.titleSmall),
                const SizedBox(height: 2),
                Text('${p.namaPemohon}, ${p.emailPemohon}', style: t.bodySmall),
                const SizedBox(height: 6),
                Text(
                  p.domainSurel == null
                      ? 'Domain surel resmi tidak diisi'
                      : p.domainCocok
                      ? 'Surel pemohon memakai domain ${p.domainSurel}'
                      : 'Surel pemohon tidak memakai domain ${p.domainSurel}',
                  style: t.bodySmall?.copyWith(
                    color: p.domainCocok ? Warna.sukses : Warna.navy,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                if ((p.alasan ?? '').isNotEmpty) ...[
                  const SizedBox(height: 6),
                  Text(p.alasan!, style: t.bodyMedium),
                ],
                const SizedBox(height: 10),
                Row(
                  children: [
                    FilledButton(
                      onPressed: () => _putuskan(p, setujui: true),
                      child: const Text('Setujui'),
                    ),
                    const SizedBox(width: 8),
                    OutlinedButton(
                      onPressed: () => _putuskan(p, setujui: false),
                      child: const Text('Tolak'),
                    ),
                  ],
                ),
              ],
            ),
          ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: AppBar(
        leadingWidth: 56,
        leading: Padding(
          padding: const EdgeInsets.only(left: 12),
          child: TombolBulat.kembali(context),
        ),
        title: Text('Panel admin', style: t.titleMedium),
        actions: const [TombolProfil(), SizedBox(width: 12)],
        bottom: TabBar(
          controller: _tab,
          isScrollable: true,
          tabAlignment: TabAlignment.start,
          tabs: [
            const Tab(text: 'Ringkasan'),
            Tab(text: 'Antrean (${_antrean?.length ?? 0})'),
            Tab(text: 'Sumber (${_sumber?.length ?? 0})'),
            Tab(text: 'Pengajuan (${_pengajuan?.length ?? 0})'),
            const Tab(text: 'Instansi'),
            Tab(text: 'Lupa sandi (${_laporan?.lupaSandiMenunggu ?? 0})'),
          ],
        ),
      ),
      body: _memuat && _laporan == null
          ? const MemuatHalaman()
          : _galat != null && _laporan == null
          ? GalatState(pesan: pesanGalat(_galat!), cobaLagi: _muat)
          : RefreshIndicator(
              onRefresh: _muat,
              child: TabBarView(
                controller: _tab,
                children: [
                  _ringkasan(t),
                  _daftarAntrean(t),
                  _daftarSumber(t),
                  _daftarPengajuan(t),
                  TabInstansi(bantuan: _bantuan),
                  TabLupaSandi(bantuan: _bantuan, onUbah: _muat),
                ],
              ),
            ),
    );
  }

  Widget _bantuan(String judul, List<String> baris) => Container(
    margin: const EdgeInsets.only(bottom: 14),
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: Warna.container1,
      borderRadius: BorderRadius.circular(18),
      border: Border.all(color: Warna.container4),
    ),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(Icons.help_outline_rounded, size: 18, color: Warna.primary),
            const SizedBox(width: 6),
            Expanded(
              child: Text(
                judul,
                style: const TextStyle(fontWeight: FontWeight.w700),
              ),
            ),
          ],
        ),
        for (final b in baris) ...[
          const SizedBox(height: 6),
          Text(b, style: Theme.of(context).textTheme.bodySmall),
        ],
      ],
    ),
  );

  Widget _ringkasan(TextTheme t) {
    final l = _laporan;
    if (l == null) return const SizedBox.shrink();
    final tindakan = l.tindakan;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        KepalaPemandangan(
          tertanam: true,
          judul: 'Jaga data beasiswa tetap akurat',
          keterangan: l.menunggu == 0
              ? 'Antrean kosong.'
              : '${l.menunggu} menunggu diperiksa.',
          mimik: MimikNyala.lirik(8),
          angka: [
            (
              ikon: Icons.check_rounded,
              angka: '${l.terbit}',
              label: 'Terbit',
              onTap: null,
            ),
            (
              ikon: Icons.schedule_rounded,
              angka: '${l.menunggu}',
              label: 'Menunggu',
              onTap: () => _tab.animateTo(TabAdmin.antrean.index),
            ),
            (
              ikon: Icons.public_off_rounded,
              angka: '${l.sumberGagal}',
              label: 'Gagal',
              onTap: () => _tab.animateTo(TabAdmin.sumber.index),
            ),
          ],
        ),
        const SizedBox(height: 18),
        Text('Perlu tindakan', style: t.titleMedium),
        const SizedBox(height: 8),
        if (tindakan.isEmpty)
          Text(
            'Tidak ada yang perlu dikerjakan. Antrean kosong dan semua sumber berhasil diperiksa.',
            style: t.bodyMedium,
          )
        else
          for (final x in tindakan)
            BarisKartu(
              ikon: switch (x.tab) {
                TabAdmin.antrean => Icons.check_rounded,
                TabAdmin.pengajuan => Icons.how_to_reg_outlined,
                TabAdmin.lupaSandi => Icons.key_outlined,
                _ => Icons.public_rounded,
              },
              judul: x.teks,
              onTap: () => _tab.animateTo(x.tab.index),
            ),
        const SizedBox(height: 12),
        Text(
          '${l.jumlahMahasiswa} mahasiswa dan ${l.jumlahDosen} dosen terdaftar, ${l.jumlahSumber} sumber dipantau.',
          style: t.bodySmall,
        ),
        const SizedBox(height: 18),
        _bantuan('Alur kerja admin', const [
          '1. Di tab Sumber, tekan Pantau sekarang agar sistem membaca laman resmi.',
          '2. Di tab Antrean, terbitkan atau tolak beasiswa yang masuk.',
          '3. Hanya beasiswa terbit yang tampil ke mahasiswa. Laman yang menolak robot (403) otomatis ditolak dan tidak dicoba lagi.',
        ]),
      ],
    );
  }

  bool _hanyaDitandai = false;

  Widget _daftarAntrean(TextTheme t) {
    final semua = _antrean ?? const <AntreanAdmin>[];
    final tampil = _hanyaDitandai
        ? [
            for (final a in semua)
              if (a.alasanDitandai != null) a,
          ]
        : semua;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _bantuan('Cara memakai', const [
          'Terbitkan bila data sudah benar. Tolak dengan alasan bila laman tidak dapat dipakai. Untuk memperbaiki data beasiswa yang rinci, buka versi web.',
        ]),
        Wrap(
          spacing: 8,
          children: [
            ChoiceChip(
              label: Text('Semua (${semua.length})'),
              selected: !_hanyaDitandai,
              onSelected: (_) => setState(() => _hanyaDitandai = false),
            ),
            ChoiceChip(
              label: Text(
                'Ditandai (${semua.where((a) => a.alasanDitandai != null).length})',
              ),
              selected: _hanyaDitandai,
              onSelected: (_) => setState(() => _hanyaDitandai = true),
            ),
          ],
        ),
        const SizedBox(height: 10),
        if (tampil.isEmpty)
          const Padding(
            padding: EdgeInsets.only(top: 24),
            child: KosongState(
              ilustrasi: Gulungan(),
              judul: 'Antrean kosong',
              pesan: 'Tidak ada beasiswa yang menunggu validasi.',
            ),
          ),
        for (final a in tampil)
          Card(
            margin: const EdgeInsets.only(bottom: 10),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(a.nama, style: t.titleSmall),
                  const SizedBox(height: 4),
                  Text(
                    '${a.penyelenggara ?? 'Penyelenggara belum terbaca'} | Sumber: ${a.namaSumber ?? '-'}',
                    style: t.bodySmall,
                  ),
                  if (a.alasanDitandai != null) ...[
                    const SizedBox(height: 8),
                    Text(
                      a.alasanDitandai!,
                      style: t.bodySmall?.copyWith(color: Warna.error),
                    ),
                  ],
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: FilledButton(
                          onPressed: () => _jalankan(
                            () => _repo.terbitkan(a.id),
                            'Beasiswa diterbitkan.',
                          ),
                          child: const Text('Terbitkan'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: OutlinedButton(
                          onPressed: () => _tolak(a),
                          child: const Text('Tolak'),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }

  final _hasilPantau = <String, String>{};
  final _memantau = <String>{};

  Widget _daftarSumber(TextTheme t) {
    final daftar = _sumber ?? const <SumberAdmin>[];
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _bantuan('Cara memakai', const [
          'Pantau sekarang membaca laman resmi dan menyimpan beasiswa yang ditemukan ke antrean. Saklar menghentikan atau melanjutkan pemantauan otomatis tanpa menghapus sumber.',
          'Status Gagal berarti pemeriksaan terakhir tidak berhasil. Coba pantau lagi.',
        ]),
        for (final s in daftar)
          Card(
            margin: const EdgeInsets.only(bottom: 10),
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(child: Text(s.nama, style: t.titleSmall)),
                      Switch(
                        value: s.aktif,
                        onChanged: (v) => _jalankan(
                          () => _repo.aturAktif(s.id, v),
                          v ? 'Sumber diaktifkan.' : 'Sumber dinonaktifkan.',
                        ),
                      ),
                    ],
                  ),
                  Text(
                    s.status == 'gagal'
                        ? 'Pemeriksaan terakhir gagal'
                        : s.status == 'berhasil'
                        ? 'Pemeriksaan terakhir berhasil'
                        : 'Belum pernah diperiksa',
                    style: t.bodySmall?.copyWith(
                      color: s.status == 'gagal' ? Warna.error : null,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  if (s.bisaDipantau) ...[
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        OutlinedButton.icon(
                          onPressed: _memantau.contains(s.id)
                              ? null
                              : () async {
                                  setState(() => _memantau.add(s.id));
                                  try {
                                    final h = await _repo.pantau(s.id);
                                    _hasilPantau[s.id] = h;
                                  } catch (e) {
                                    _hasilPantau[s.id] = pesanGalat(e);
                                  }
                                  _memantau.remove(s.id);
                                  await _muat();
                                },
                          icon: _memantau.contains(s.id)
                              ? const SizedBox(
                                  width: 16,
                                  height: 16,
                                  child: JamPasir(ukuran: 16),
                                )
                              : const Icon(Icons.sync_rounded, size: 18),
                          label: Text(
                            _memantau.contains(s.id)
                                ? 'Memantau'
                                : 'Pantau sekarang',
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            _hasilPantau[s.id] ?? '',
                            style: t.bodySmall,
                          ),
                        ),
                      ],
                    ),
                  ],
                ],
              ),
            ),
          ),
      ],
    );
  }
}

/// Dialog isian alasan penolakan. Pengendali teks dimiliki dialog ini
/// sehingga baru dibuang setelah animasi penutupan selesai. Mengembalikan
/// teks yang sudah dipangkas, atau null bila dibatalkan.
class DialogAlasan extends StatefulWidget {
  const DialogAlasan({
    super.key,
    required this.judul,
    required this.tombol,
    required this.panjangMaks,
    required this.petunjuk,
    this.kunci,
  });

  final String judul;
  final String tombol;
  final int panjangMaks;
  final String petunjuk;
  final Key? kunci;

  @override
  State<DialogAlasan> createState() => _DialogAlasanState();
}

class _DialogAlasanState extends State<DialogAlasan> {
  final _isian = TextEditingController();

  @override
  void dispose() {
    _isian.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Text(widget.judul),
      content: TextField(
        key: widget.kunci,
        controller: _isian,
        maxLength: widget.panjangMaks,
        decoration: InputDecoration(
          labelText: 'Alasan penolakan',
          hintText: widget.petunjuk,
        ),
      ),
      actions: [
        TextButton(
          onPressed: () => Navigator.pop(context),
          child: const Text('Batal'),
        ),
        FilledButton(
          onPressed: () => Navigator.pop(context, _isian.text.trim()),
          child: Text(widget.tombol),
        ),
      ],
    );
  }
}
