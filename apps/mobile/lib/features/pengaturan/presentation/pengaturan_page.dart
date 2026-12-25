import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:go_router/go_router.dart';

import '../../../core/dependensi.dart';
import '../../../core/preferensi.dart';
import '../../../core/theme/app_theme.dart';
import '../../../core/tema_controller.dart';
import '../../../core/update/app_update_checker.dart';
import '../../../core/update/versi_aplikasi.dart';
import '../../../core/widgets/samudra.dart';
import '../../../core/widgets/tab_segmen.dart';
import '../../auth/presentation/auth_controller.dart';
import '../../auth/presentation/lembar_verifikasi.dart';
import 'pengaturan_controller.dart';

class PengaturanPage extends StatefulWidget {
  const PengaturanPage({super.key});

  @override
  State<PengaturanPage> createState() => _PengaturanPageState();
}

class _PengaturanPageState extends State<PengaturanPage> {
  final _ctrl = Get.put(PengaturanController());

  @override
  void dispose() {
    Get.delete<PengaturanController>();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Obx(() => _bangun(context));

  Widget _bangun(BuildContext context) {
    final p = Get.find<AuthController>().pengguna;
    final tema = Get.find<TemaController>();
    final pref = Get.find<PreferensiLokal>();
    final pesan = ScaffoldMessenger.of(context);

    Future<void> ubah({required bool email, required bool push}) async {
      if (email && !p!.emailTerverifikasi) {
        try {
          if (!await verifikasiEmailAkun(context)) return;
        } catch (e) {
          pesan.showSnackBar(SnackBar(content: Text(pesanGalat(e))));
          return;
        }
      }
      final galat = await _ctrl.ubahPreferensi(email: email, push: push);
      if (galat != null) {
        pesan.showSnackBar(SnackBar(content: Text(galat)));
      }
    }

    final t = Theme.of(context).textTheme;
    return Scaffold(
      appBar: const KepalaHalaman('Pengaturan'),
      body: p == null
          ? const SizedBox.shrink()
          : ListView(
              padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
              children: [
                _Grup(
                  judul: 'Tampilan',
                  anak: TabSegmen<ThemeMode>(
                    label: 'Tampilan',
                    nilai: tema.mode.value,
                    pilihan: const [
                      PilihanSegmen(ThemeMode.system, 'Sistem'),
                      PilihanSegmen(ThemeMode.light, 'Terang'),
                      PilihanSegmen(ThemeMode.dark, 'Gelap'),
                    ],
                    onPilih: tema.atur,
                  ),
                ),
                _Grup(
                  judul: 'Bentuk rekomendasi',
                  anak: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      TabSegmen<String>(
                        label: 'Bentuk rekomendasi',
                        nilai: pref.tampilan.value,
                        pilihan: const [
                          PilihanSegmen(
                            'kartu',
                            'Kartu',
                            ikon: Icons.style_outlined,
                          ),
                          PilihanSegmen(
                            'daftar',
                            'Daftar',
                            ikon: Icons.view_agenda_outlined,
                          ),
                        ],
                        onPilih: pref.aturTampilan,
                      ),
                      const SizedBox(height: 8),
                      Text(
                        pref.tampilan.value == 'kartu'
                            ? 'Satu per satu: geser kanan untuk menyimpan, kiri untuk melewati.'
                            : 'Semua sekaligus, urut dari yang paling sesuai profilmu.',
                        style: t.bodySmall,
                      ),
                    ],
                  ),
                ),
                _Grup(
                  judul: 'Pengingat tenggat',
                  anak: Column(
                    children: [
                      _Kartu(
                        child: SwitchListTile(
                          contentPadding: const EdgeInsets.symmetric(
                            horizontal: 16,
                          ),
                          title: Text(
                            'Pengingat lewat email',
                            style: _judulBaris(t),
                          ),
                          value: p.notifEmail,
                          onChanged: (v) => ubah(email: v, push: p.notifPush),
                        ),
                      ),
                      const SizedBox(height: 8),
                      _Kartu(
                        child: SwitchListTile(
                          contentPadding: const EdgeInsets.symmetric(
                            horizontal: 16,
                          ),
                          title: Text(
                            'Notifikasi di aplikasi',
                            style: _judulBaris(t),
                          ),
                          value: p.notifPush,
                          onChanged: (v) => ubah(email: p.notifEmail, push: v),
                        ),
                      ),
                    ],
                  ),
                ),
                _Grup(
                  judul: 'Akun',
                  anak: _Kartu(
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 16,
                      ),
                      leading: const UbinIkon(Icons.lock_outline_rounded),
                      title: Text(
                        'Email dan kata sandi',
                        style: _judulBaris(t),
                      ),
                      subtitle: Text(
                        p.email,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: t.bodySmall?.copyWith(fontSize: 11),
                      ),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/pengaturan/keamanan'),
                    ),
                  ),
                ),
                if (p.admin)
                  _Grup(
                    judul: 'Admin',
                    anak: _Kartu(
                      child: ListTile(
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 16,
                        ),
                        leading: const UbinIkon(
                          Icons.admin_panel_settings_outlined,
                        ),
                        title: Text('Panel admin', style: _judulBaris(t)),
                        subtitle: Text(
                          'Antrean validasi, sumber, dan ringkasan',
                          style: t.bodySmall?.copyWith(fontSize: 11),
                        ),
                        trailing: const Icon(Icons.chevron_right_rounded),
                        onTap: () => context.push('/admin'),
                      ),
                    ),
                  ),
                if (!p.admin && !p.adminInstansi)
                  _Grup(
                    judul: 'Instansi',
                    anak: _Kartu(
                      child: ListTile(
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 16,
                        ),
                        leading: const UbinIkon(Icons.apartment_outlined),
                        title: Text(
                          'Ajukan admin instansi',
                          style: _judulBaris(t),
                        ),
                        subtitle: Text(
                          'Untuk staf yang mengelola data dosen di kampus atau lembaga',
                          style: t.bodySmall?.copyWith(fontSize: 11),
                        ),
                        trailing: const Icon(Icons.chevron_right_rounded),
                        onTap: () => context.push('/instansi/ajukan'),
                      ),
                    ),
                  ),
                _Grup(
                  judul: 'Asisten',
                  anak: _Kartu(
                    child: ListTile(
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 16,
                      ),
                      leading: const UbinIkon(
                        Icons.chat_bubble_outline_rounded,
                      ),
                      title: Text('Pengaturan Asisten', style: _judulBaris(t)),
                      subtitle: Text(
                        'Sumber jawaban, model di ponsel, dan mode luring',
                        style: t.bodySmall?.copyWith(fontSize: 11),
                      ),
                      trailing: const Icon(Icons.chevron_right_rounded),
                      onTap: () => context.push('/pengaturan/model-ai'),
                    ),
                  ),
                ),
                _Grup(
                  judul: 'Aplikasi',
                  anak: Column(
                    children: [
                      const _Kartu(child: TileVersiAplikasi()),
                      const SizedBox(height: 8),
                      _Kartu(
                        child: ListTile(
                          contentPadding: const EdgeInsets.symmetric(
                            horizontal: 16,
                          ),
                          leading: const UbinIkon(Icons.system_update_outlined),
                          title: Text(
                            'Periksa pembaruan',
                            style: _judulBaris(t),
                          ),
                          subtitle: Text(
                            'Unduh versi terbaru bila tersedia',
                            style: t.bodySmall?.copyWith(fontSize: 11),
                          ),
                          onTap: () => AppUpdateChecker.manual(context),
                        ),
                      ),
                      const SizedBox(height: 8),
                      _Kartu(
                        child: ListTile(
                          contentPadding: const EdgeInsets.symmetric(
                            horizontal: 16,
                          ),
                          leading: const UbinIkon(Icons.article_outlined),
                          title: Text('Catatan rilis', style: _judulBaris(t)),
                          onTap: () =>
                              AppUpdateChecker.tampilkanCatatan(context),
                        ),
                      ),
                    ],
                  ),
                ),
                Text(
                  'Pengingat di dalam aplikasi selalu aktif. Sistem tidak pernah menyatakan Anda pasti diterima pada suatu beasiswa.',
                  style: t.bodySmall,
                ),
              ],
            ),
    );
  }
}

TextStyle? _judulBaris(TextTheme t) =>
    t.bodyMedium?.copyWith(fontWeight: FontWeight.w500);

/// Kartu putih bergaris tipis, radius 14, untuk satu baris pengaturan.
class _Kartu extends StatelessWidget {
  const _Kartu({required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(
        color: Warna.kartu,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: Warna.container4),
      ),
      clipBehavior: Clip.antiAlias,
      child: Material(type: MaterialType.transparency, child: child),
    );
  }
}

/// Pilihan tampilan: latar kapsul lembut, segmen aktif berwarna utama.
class _Grup extends StatelessWidget {
  const _Grup({required this.judul, required this.anak});

  final String judul;
  final Widget anak;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Padding(
            padding: const EdgeInsets.only(bottom: 10),
            child: Text(judul, style: Theme.of(context).textTheme.titleMedium),
          ),
          anak,
        ],
      ),
    );
  }
}
